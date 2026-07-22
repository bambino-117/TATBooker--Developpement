import os
import shutil
import requests
import hashlib
from PIL import Image, ImageTk
import logging
from datetime import datetime
import threading
from pathlib import Path
from typing import Optional, Tuple, Any
import datas.settings_service as settings_mgr

logger = logging.getLogger(__name__)

# Résolution absolue des dossiers (Objectif 54)
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = os.path.join(BASE_DIR, "data", "logos")
CACHE_DIR = os.path.join(BASE_DIR, "cache", "logos")

# S'assurer que les répertoires nécessaires existent
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

def select_local_image(ui_delegate: Any) -> Optional[str]:
    """Ouvre une boîte de dialogue via le délégué UI pour sélectionner une image et la copie localement."""
    file_path = ui_delegate.ask_open_file(
        title="Sélectionner un logo",
        file_types=[("Images", "*.png;*.jpg;*.jpeg;*.gif;*.bmp")]
    )
    if not file_path:
        return None

    try:
        ext = os.path.splitext(file_path)[1]
        # Générer un nom de fichier unique basé sur le hash du chemin pour éviter les doublons
        filename = f"local_{hashlib.md5(file_path.encode()).hexdigest()[:10]}{ext}"
        dest_path = os.path.join(DATA_DIR, filename)
        
        shutil.copy2(file_path, dest_path)
        logger.info(f"Image locale importée avec succès : {dest_path}")
        return dest_path
    except Exception as e:
        logger.error(f"Erreur lors de l'import de l'image locale : {e}")
        return None

def load_image_to_tk(path_or_url: str, size: Tuple[int, int] = (80, 80)) -> Any:
    """Charge une image depuis un chemin local ou une URL, gère le cache et retourne un PhotoImage Tkinter."""
    if not path_or_url:
        return None

    start_time = datetime.now()
    try:
        # Cas 1 : URL Distante (avec mise en cache)
        if str(path_or_url).startswith(("http://", "https://")):
            url_hash = hashlib.md5(str(path_or_url).encode()).hexdigest()
            cache_path = os.path.join(CACHE_DIR, f"url_{url_hash}.png")
            
            if not os.path.exists(cache_path):
                # Objectif 13 : Mode Hors Ligne - Skip download si actif
                if settings_mgr.get_setting("Company", "offline_mode") == "True":
                    logger.debug(f"Image Service: Mode Hors Ligne actif, téléchargement annulé pour {path_or_url}")
                    return None

                logger.info(f"Image Service: Téléchargement distant -> {path_or_url[:50]}...")
                response = requests.get(path_or_url, timeout=5, stream=True)
                response.raise_for_status()
                img = Image.open(response.raw)
                img.save(cache_path)
            
            img = Image.open(cache_path)
        
        # Cas 2 : Chemin Local
        else:
            if not os.path.exists(path_or_url):
                return None
            img = Image.open(path_or_url)

        # Redimensionnement haute qualité
        img = img.resize(size, Image.Resampling.LANCZOS)
        tk_img = ImageTk.PhotoImage(img)
        
        duration = (datetime.now() - start_time).total_seconds()
        logger.debug(f"Image chargée en {duration}s : {str(path_or_url)[:30]}")
        return tk_img

    except Exception as e:
        logger.error(f"Échec du chargement de l'image ({path_or_url}) : {e}")
        return None

def load_image_and_apply_to_widget_async(
    label_widget: Any, 
    path_or_url: str, 
    size: Tuple[int, int], 
    theme_manager: Any, 
    network_activity_callback: Any, 
    notify: bool = False
):
    """
    Charge une image de manière asynchrone et l'applique à un widget Tkinter,
    en gérant les indicateurs réseau et les bordures thématiques.
    """
    def worker():
        network_activity_callback(1)
        tk_img = load_image_to_tk(path_or_url, size)
        if tk_img:
            # Utilisation de after pour garantir que la mise à jour UI est thread-safe
            label_widget.after(0, lambda: _apply_image_to_widget(label_widget, tk_img, theme_manager))
        network_activity_callback(-1)
    
    threading.Thread(target=worker, daemon=True).start()

def _apply_image_to_widget(label, tk_img, theme_manager):
    """
    Applique l'image chargée au widget et gère les bordures thématiques.
    Cette fonction est appelée dans le thread principal via after().
    """
    if not label.winfo_exists():
        return
    label.config(image=tk_img, text="")
    label.image = tk_img
    
    # Délégation de la bordure au service de thème (Objectif 34)
    theme_manager.apply_thematic_border(label)
