import logging
import re
import os
import subprocess
import sys
import tempfile
from typing import Dict, Optional

import requests
from packaging.version import parse as parse_version

logger = logging.getLogger(__name__)

class UpdateService:
    """
    Service pour vérifier la disponibilité de mises à jour de l'application.
    """
    def __init__(self, local_version_file: str, manifest_url: str):
        self.local_version_file = local_version_file
        self.root_dir = os.path.dirname(local_version_file)
        self.manifest_url = manifest_url
        self.user_agent = "TATBooker_Update_Checker/1.0"

    def get_local_version(self) -> Optional[str]:
        """Extrait la version la plus récente depuis le fichier historique.md."""
        try:
            with open(self.local_version_file, 'r', encoding='utf-8') as f:
                content = f.read()
            # Regex pour trouver la première version au format [Vx.y.z]
            match = re.search(r'\[V(\d+\.\d+\.\d+)\]', content)
            if match:
                version = match.group(1)
                logger.info(f"Version locale détectée : {version}")
                return version
            logger.warning("Aucune version trouvée dans historique.md")
            return None
        except FileNotFoundError:
            logger.error(f"Fichier de version locale introuvable : {self.local_version_file}")
            return None
        except Exception as e:
            logger.error(f"Erreur lors de la lecture de la version locale : {e}")
            return None

    def get_remote_manifest(self) -> Optional[Dict]:
        """Récupère le manifeste de version depuis l'URL distante."""
        try:
            headers = {"User-Agent": self.user_agent}
            response = requests.get(self.manifest_url, headers=headers, timeout=10)
            response.raise_for_status()
            manifest = response.json()
            logger.info(f"Manifeste distant récupéré : {manifest}")
            return manifest
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur réseau lors de la récupération du manifeste : {e}")
            return None
        except Exception as e:
            logger.error(f"Erreur lors du parsing du manifeste distant : {e}")
            return None

    def check_for_updates(self) -> Dict:
        """Vérifie si une mise à jour est disponible."""
        local_version_str = self.get_local_version()
        remote_manifest = self.get_remote_manifest()

        if not local_version_str or not remote_manifest:
            return {"update_available": False, "error": "Impossible de vérifier les versions."}

        remote_version_str = remote_manifest.get('version')
        if not remote_version_str:
            return {"update_available": False, "error": "Le manifeste distant est invalide."}

        local_v = parse_version(local_version_str)
        remote_v = parse_version(remote_version_str)

        if remote_v > local_v:
            logger.info(f"Mise à jour disponible : {local_v} -> {remote_v}")
            return {"update_available": True, "current_version": str(local_v), "latest_version": str(remote_v), "notes": remote_manifest.get("notes", []), "url": remote_manifest.get("url", "")}
        else:
            logger.info("L'application est à jour.")
            return {"update_available": False, "current_version": str(local_v)}

    def download_update(self, url: str, destination_folder: str) -> Optional[str]:
        """
        Télécharge un fichier depuis une URL vers un dossier de destination.
        Retourne le chemin complet du fichier téléchargé ou None en cas d'erreur.
        """
        try:
            local_filename = os.path.join(destination_folder, os.path.basename(url))
            logger.info(f"Début du téléchargement de la mise à jour depuis {url} vers {local_filename}")
            
            with requests.get(url, stream=True, headers={"User-Agent": self.user_agent}, timeout=120) as r:
                r.raise_for_status()
                with open(local_filename, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
            
            logger.info(f"Téléchargement terminé : {local_filename}")
            return local_filename
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur réseau lors du téléchargement de la mise à jour : {e}")
            return None
        except Exception as e:
            logger.error(f"Erreur inattendue lors du téléchargement : {e}")
            return None

    def launch_bootstrapper(self, downloaded_package_path: str) -> bool:
        """
        Lance le script bootstrapper approprié pour la plateforme actuelle.
        """
        bootstrapper_script_name = None
        if sys.platform == "win32":
            bootstrapper_script_name = "bootstrapper_win.ps1"
        elif sys.platform == "darwin":
            bootstrapper_script_name = "bootstrapper_mac.sh"
        else:
            logger.error(f"Plateforme non supportée pour la mise à jour automatique : {sys.platform}")
            return False

        bootstrapper_path = os.path.join(self.root_dir, '..', 'scripts', bootstrapper_script_name)
        
        if not os.path.exists(bootstrapper_path):
            logger.error(f"Script bootstrapper introuvable : {bootstrapper_path}")
            return False

        try:
            logger.info(f"Lancement du bootstrapper : {bootstrapper_path} avec l'argument {downloaded_package_path}")
            pid = str(os.getpid())
            if sys.platform == "win32":
                subprocess.Popen(['powershell.exe', '-ExecutionPolicy', 'Bypass', '-File', bootstrapper_path, downloaded_package_path, pid],
                                 creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP, close_fds=True)
            else: # darwin
                subprocess.Popen(['/bin/bash', bootstrapper_path, downloaded_package_path, pid], start_new_session=True, close_fds=True)
            return True
        except Exception as e:
            logger.error(f"Erreur lors du lancement du bootstrapper : {e}")
            return False