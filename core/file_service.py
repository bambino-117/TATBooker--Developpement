import os
import shutil
import time
from pathlib import Path
from typing import Optional, Tuple
from infra.ui_delegate_interface import UIDelegate


class FileService:
    """
    Service pour la gestion des opérations sur les fichiers (sélection, copie).
    """

    def __init__(self, ui_delegate: UIDelegate, root_dir: Path):
        self.ui = ui_delegate
        self.uploads_path = root_dir / "webapp" / "assets" / "uploads"
        self.partners_img_path = self.uploads_path / "partners"
        os.makedirs(self.partners_img_path, exist_ok=True)

    def select_and_copy_image(self, partner_id: Optional[int]) -> Optional[Tuple[str, str]]:
        """
        Ouvre une boîte de dialogue pour sélectionner une image, la copie
        dans le dossier des uploads et retourne son chemin relatif.

        Args:
            partner_id (Optional[int]): L'ID du partenaire, pour le nommage.

        Returns:
            Optional[Tuple[str, str]]: Un tuple contenant le chemin web relatif et le nom du fichier, ou None si annulé.
        """
        file_types = ("Fichiers Image (*.jpg;*.jpeg;*.png;*.gif)",)
        file_path_tuple = self.ui.ask_open_file("Sélectionner une image", file_types)

        if not file_path_tuple:
            return None

        source_path_str = file_path_tuple[0]
        source_path = Path(source_path_str)
        
        # Générer un nom de fichier unique pour éviter les conflits
        timestamp = int(time.time())
        prefix = f"partner_{partner_id}" if partner_id else "new_partner"
        new_filename = f"{prefix}_{timestamp}{source_path.suffix}"
        
        destination_path = self.partners_img_path / new_filename

        try:
            shutil.copy(source_path, destination_path)
            
            # Retourner le chemin relatif accessible depuis le HTML
            web_path = f"assets/uploads/partners/{new_filename}"
            
            return web_path, new_filename

        except Exception as e:
            print(f"[FileService] Erreur lors de la copie de l'image : {e}")
            return None