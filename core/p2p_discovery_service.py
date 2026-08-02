import socket
import threading
import time
import datetime
import json
import logging
from typing import Dict, Any, Optional
from typing import Callable

logger = logging.getLogger(__name__)

class P2PDiscoveryService:
    """
    Service de découverte de pairs sur le réseau local.
    - Utilise UDP broadcast pour la découverte.
    - Utilise TCP pour la messagerie fiable.
    """
    BROADCAST_PORT = 31337  # Port pour la communication de découverte
    MESSAGE_PORT = 31339     # Port pour les messages TCP
    BROADCAST_INTERVAL = 10  # Annoncer la présence toutes les 10 secondes
    PEER_TIMEOUT = BROADCAST_INTERVAL * 3 # Supprimer un pair s'il n'est pas vu pendant 3 intervalles

    def __init__(self, user_id: int, employee_id: str, role: str, message_callback: Optional[Callable] = None):
        self.user_id = user_id
        self.employee_id = employee_id
        self.role = role
        self.peers: Dict[str, Dict[str, Any]] = {}
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()
        self.message_callback = message_callback
        self._tcp_thread: Optional[threading.Thread] = None

    def start(self):
        """Démarre le service de découverte dans un thread séparé."""
        if self._running:
            logger.warning("[P2P] Le service de découverte est déjà en cours d'exécution.")
            return

        logger.info("[P2P] Démarrage du service de découverte...")
        self._running = True
        self._thread = threading.Thread(target=self._run_discovery_loop, daemon=True)
        self._thread.start()
        # Démarrer le serveur d'écoute pour les messages TCP
        self._tcp_thread = threading.Thread(target=self._listen_for_messages, daemon=True)
        self._tcp_thread.start()

    def stop(self):
        """Arrête le service de découverte."""
        if not self._running:
            return
        
        logger.info("[P2P] Arrêt du service de découverte...")
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
        
        # Arrêter le serveur TCP
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect(('127.0.0.1', self.MESSAGE_PORT))
        except ConnectionRefusedError:
            pass # Le serveur s'est déjà arrêté
        
        if self._tcp_thread:
            self._tcp_thread.join(timeout=2)

    def get_peers(self) -> Dict[str, Dict[str, Any]]:
        """Retourne une copie de la liste des pairs découverts."""
        with self._lock:
            return self.peers.copy()

    def send_message(self, peer_ip: str, payload: Dict[str, Any]):
        """Envoie un message JSON à un pair via TCP."""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(5)
                s.connect((peer_ip, self.MESSAGE_PORT))
                s.sendall(json.dumps(payload).encode('utf-8'))
            logger.info(f"[P2P-MSG] Message envoyé à {peer_ip}: {payload.get('type')}")
        except Exception as e:
            logger.error(f"[P2P-MSG] Erreur d'envoi du message à {peer_ip}: {e}")

    def _listen_for_messages(self):
        """Démarre un serveur TCP pour écouter les messages entrants."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_socket.bind(('', self.MESSAGE_PORT))
            server_socket.listen(5)
            logger.info(f"[P2P-MSG] Serveur de messagerie en écoute sur le port {self.MESSAGE_PORT}...")

            while self._running:
                try:
                    client_socket, addr = server_socket.accept()
                    # Gérer chaque message dans un thread pour ne pas bloquer
                    handler_thread = threading.Thread(target=self._handle_message, args=(client_socket,), daemon=True)
                    handler_thread.start()
                except Exception as e:
                    if not self._running:
                        logger.info("[P2P-MSG] Le socket de messagerie s'est fermé comme prévu.")
                        break
                    logger.error(f"[P2P-MSG] Erreur sur le socket serveur de messagerie: {e}")

    def _handle_message(self, client_socket: socket.socket):
        """Gère la réception d'un message TCP."""
        with client_socket:
            try:
                data = client_socket.recv(4096) # Buffer size
                if not data:
                    return
                
                payload = json.loads(data.decode('utf-8'))
                logger.info(f"[P2P-MSG] Message reçu: {payload.get('type')}")

                if self.message_callback:
                    self.message_callback(payload)

            except json.JSONDecodeError:
                logger.error("[P2P-MSG] Message reçu invalide (non-JSON).")
            except Exception as e:
                logger.error(f"[P2P-MSG] Erreur lors de la réception du message: {e}", exc_info=True)

    def _run_discovery_loop(self):
        """Boucle principale qui écoute les annonces et annonce sa propre présence."""
        logger.info(f"[P2P] Thread de découverte démarré pour l'utilisateur {self.user_id} ({self.employee_id}).")
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.settimeout(1) # Timeout pour permettre au thread de s'arrêter proprement

        try:
            # Essayer de lier le socket pour écouter les messages
            # Utiliser '' pour écouter sur toutes les interfaces disponibles
            sock.bind(('', self.BROADCAST_PORT))
            logger.info(f"[P2P] Socket UDP lié à port {self.BROADCAST_PORT} pour écoute.")
        except socket.error as e:
            logger.error(f"[P2P] Impossible de lier le socket UDP au port {self.BROADCAST_PORT}: {e}. Le service P2P ne pourra pas recevoir de messages.")
            # Si on ne peut pas lier, on peut quand même essayer d'envoyer, mais la réception sera compromise.
            # Pour l'instant, on arrête le service si la liaison échoue.
            self._running = False
            return

        while self._running:
            # 1. Annoncer sa propre présence
            try:
                message = json.dumps({
                    "user_id": self.user_id,
                    "employee_id": self.employee_id,
                    "role": self.role,
                    "timestamp": datetime.datetime.now().isoformat()
                }).encode('utf-8')
                sock.sendto(message, ('<broadcast>', self.BROADCAST_PORT))
                logger.debug(f"[P2P] Annonce envoyée: {self.employee_id}")
            except Exception as e:
                logger.error(f"[P2P] Erreur lors de l'envoi de l'annonce: {e}")

            # 2. Écouter les annonces des autres pairs
            start_time = time.time()
            while time.time() - start_time < self.BROADCAST_INTERVAL and self._running:
                try:
                    data, addr = sock.recvfrom(1024) # Buffer size 1024 bytes
                    peer_ip = addr[0]
                    
                    # Ignorer les messages de soi-même
                    if peer_ip == socket.gethostbyname(socket.gethostname()):
                        continue

                    peer_info = json.loads(data.decode('utf-8'))
                    
                    if peer_info["user_id"] != self.user_id: # Ne pas s'ajouter soi-même à la liste des pairs
                        with self._lock:
                            self.peers[peer_info["employee_id"]] = {
                                "user_id": peer_info["user_id"],
                                "employee_id": peer_info["employee_id"],
                                "role": peer_info.get("role", "Employee"), # Fallback pour compatibilité
                                "ip_address": peer_ip,
                                "last_seen": datetime.datetime.now()
                            }
                        logger.debug(f"[P2P] Pair découvert: {peer_info['employee_id']} ({peer_ip})")
                except socket.timeout:
                    pass # Pas de données reçues dans le délai, continuer la boucle
                except Exception as e:
                    logger.error(f"[P2P] Erreur lors de la réception/traitement de l'annonce: {e}")
            
            # 3. Nettoyer les pairs inactifs
            self._cleanup_inactive_peers()

        logger.info("[P2P] Thread de découverte arrêté.")
        sock.close()

    def _cleanup_inactive_peers(self):
        """Supprime les pairs qui n'ont pas été vus depuis PEER_TIMEOUT."""
        current_time = datetime.datetime.now()
        with self._lock:
            inactive_peers = [
                employee_id for employee_id, info in self.peers.items()
                if (current_time - info["last_seen"]).total_seconds() > self.PEER_TIMEOUT
            ]
            for employee_id in inactive_peers:
                logger.info(f"[P2P] Pair inactif supprimé: {employee_id}")
                del self.peers[employee_id]