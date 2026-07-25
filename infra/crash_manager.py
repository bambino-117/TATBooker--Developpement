import json
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List

logger =logging.getLogger(__name__)

class CrashManager:
    """
    Gère la journalisation des erreurs critiques au démarrage pour déclencher
    un mode sans échec si nécessaire.
    """
    def __init__(self, storage_path: str, threshold: int = 3, window_minutes: int = 10):
        """
        Initialise le gestionnaire de crash.

        Args:
            storage_path (str): Chemin vers le fichier de log des crashs (ex: data/crash_counter.json).
            threshold (int): Nombre de crashs nécessaires pour déclencher le mode sans échec.
            window_minutes (int): Fenêtre de temps en minutes pour considérer les crashs.
        """
        self._log_path = storage_path
        self.CRASH_THRESHOLD = threshold
        self.TIME_WINDOW_MINUTES = window_minutes
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        """S'assure que le répertoire de données pour le log existe."""
        data_dir = os.path.dirname(self._log_path)
        if not os.path.exists(data_dir):
            os.makedirs(data_dir, exist_ok=True)

    def _read_log(self) -> Dict[str, Any]:
        """Lit le fichier de log des crashs."""
        if not os.path.exists(self._log_path):
            return {"crashes": []}
        try:
            with open(self._log_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            logger.warning("Fichier de compteur de crash corrompu ou illisible. Réinitialisation.")
            return {"crashes": []}

    def _write_log(self, data: Dict[str, Any]):
        """Écrit dans le fichier de log des crashs."""
        try:
            with open(self._log_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
        except IOError as e:
            logger.error(f"Impossible d'écrire dans le fichier de log des crashs: {e}")

    def record_crash(self):
        """Enregistre un nouvel échec de démarrage avec le timestamp actuel."""
        log_data = self._read_log()
        now_iso = datetime.now().isoformat()
        log_data.get("crashes", []).append(now_iso)
        self._write_log(log_data)
        logger.critical(f"Échec de démarrage enregistré à {now_iso}. Total: {len(log_data.get('crashes', []))}")

    def clear_crashes(self):
        """Nettoie le journal des crashs (appelé après un démarrage réussi)."""
        if os.path.exists(self._log_path):
            self._write_log({"crashes": []})
            logger.info("Compteur de crashs réinitialisé suite à un démarrage réussi.")

    def should_start_in_safe_mode(self) -> bool:
        """
        Détermine si l'application doit démarrer en mode sans échec en se basant
        sur le nombre de crashs récents.
        """
        log_data = self._read_log()
        crashes: List[str] = log_data.get("crashes", [])

        if not crashes:
            return False

        now = datetime.now()
        time_window = timedelta(minutes=self.TIME_WINDOW_MINUTES)
        
        recent_crashes = [c for c in crashes if now - datetime.fromisoformat(c) < time_window]

        if len(recent_crashes) >= self.CRASH_THRESHOLD:
            logger.warning(f"Seuil de crash atteint ({len(recent_crashes)} en {self.TIME_WINDOW_MINUTES} min). Démarrage en mode sans échec suggéré.")
            return True
        
        return False