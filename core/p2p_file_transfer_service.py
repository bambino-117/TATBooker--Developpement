import socket
import threading
import os
import json
import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)

class P2PFileTransferService:
    """
    Service pour l'envoi et la réception de fichiers en Peer-to-Peer.
    Utilise des sockets TCP pour des transferts fiables.
    """
    FILE_TRANSFER_PORT = 31338
    BUFFER_SIZE = 4096

    def __init__(self, receive_dir: str, progress_callback: Optional[Callable] = None):
        self.receive_dir = receive_dir
        self.progress_callback = progress_callback
        self._running = False
        self._thread: Optional[threading.Thread] = None
        os.makedirs(self.receive_dir, exist_ok=True)

    def start_listening(self):
        """Démarre le serveur d'écoute pour les fichiers entrants."""
        if self._running:
            logger.warning("[P2P-File] Le service d'écoute de fichiers est déjà actif.")
            return

        logger.info(f"[P2P-File] Démarrage du serveur d'écoute sur le port {self.FILE_TRANSFER_PORT}")
        self._running = True
        self._thread = threading.Thread(target=self._listen_for_files, daemon=True)
        self._thread.start()

    def stop_listening(self):
        """Arrête le serveur d'écoute."""
        if not self._running:
            return
        
        logger.info("[P2P-File] Arrêt du serveur d'écoute.")
        self._running = False
        # On peut se connecter à soi-même pour débloquer le socket.accept()
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect(('127.0.0.1', self.FILE_TRANSFER_PORT))
        except ConnectionRefusedError:
            pass # Le serveur s'est déjà arrêté, c'est normal.
        
        if self._thread:
            self._thread.join(timeout=2)

    def _listen_for_files(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
            server_socket.bind(('', self.FILE_TRANSFER_PORT))
            server_socket.listen(5)
            logger.info(f"[P2P-File] En attente de connexions sur le port {self.FILE_TRANSFER_PORT}...")

            while self._running:
                try:
                    client_socket, addr = server_socket.accept()
                    logger.info(f"[P2P-File] Connexion entrante de {addr}")
                    # Gérer chaque client dans un thread séparé pour ne pas bloquer
                    handler_thread = threading.Thread(target=self._handle_receive, args=(client_socket,), daemon=True)
                    handler_thread.start()
                except Exception as e:
                    if self._running:
                        logger.error(f"[P2P-File] Erreur sur le socket serveur: {e}")
                    else:
                        logger.info("[P2P-File] Le socket serveur s'est fermé comme prévu.")
                        break

    def _handle_receive(self, client_socket: socket.socket):
        """Gère la réception d'un fichier."""
        with client_socket:
            try:
                # 1. Recevoir les métadonnées (taille + nom)
                metadata_bytes = client_socket.recv(self.BUFFER_SIZE)
                metadata = json.loads(metadata_bytes.decode('utf-8'))
                filename = os.path.basename(metadata['filename'])
                filesize = metadata['filesize']

                filepath = os.path.join(self.receive_dir, filename)
                logger.info(f"[P2P-File] Réception de '{filename}' ({filesize} bytes)...")

                # 2. Recevoir le fichier
                bytes_received = 0
                with open(filepath, 'wb') as f:
                    while bytes_received < filesize:
                        chunk = client_socket.recv(self.BUFFER_SIZE)
                        if not chunk:
                            break
                        f.write(chunk)
                        bytes_received += len(chunk)
                
                logger.info(f"[P2P-File] Fichier '{filename}' reçu avec succès.")
                if self.progress_callback:
                    self.progress_callback("success", filename, filepath)

            except Exception as e:
                logger.error(f"[P2P-File] Erreur lors de la réception du fichier: {e}", exc_info=True)
                if self.progress_callback:
                    self.progress_callback("error", str(e))

    def send_file(self, peer_ip: str, filepath: str):
        """Envoie un fichier à un pair."""
        if not os.path.exists(filepath):
            logger.error(f"[P2P-File] Fichier non trouvé: {filepath}")
            return

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            logger.info(f"[P2P-File] Connexion à {peer_ip}:{self.FILE_TRANSFER_PORT} pour envoyer '{os.path.basename(filepath)}'")
            s.connect((peer_ip, self.FILE_TRANSFER_PORT))
            
            filesize = os.path.getsize(filepath)
            metadata = json.dumps({"filename": os.path.basename(filepath), "filesize": filesize}).encode('utf-8')
            s.sendall(metadata)

            with open(filepath, 'rb') as f:
                while (chunk := f.read(self.BUFFER_SIZE)):
                    s.sendall(chunk)
            logger.info(f"[P2P-File] Fichier '{os.path.basename(filepath)}' envoyé avec succès.")