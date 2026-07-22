import http.server
import socketserver
import webbrowser
import os
from pathlib import Path
import threading
import time

# --- CONFIGURATION ---
PORT = 8080
# Le chemin est relatif à la racine du projet TATBooker
DEFAULT_TEMPLATE = "assets/templates/common/quote_template.html"
# ---------------------

def find_project_root(marker_file: str = '.gitignore') -> Path:
    """Trouve la racine du projet en cherchant un fichier marqueur."""
    current_path = Path(__file__).resolve()
    for parent in current_path.parents:
        if (parent / marker_file).exists():
            return parent
    raise FileNotFoundError(f"Impossible de trouver la racine du projet (fichier marqueur '{marker_file}' introuvable).")

if __name__ == "__main__":
    try:
        project_root = find_project_root()
        os.chdir(project_root)
        print(f"Répertoire de travail défini sur la racine du projet : {project_root}")

        # Utilise un Directory Bounded Handler pour des raisons de sécurité
        class BoundedHandler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=str(project_root), **kwargs)

        socketserver.TCPServer.allow_reuse_address = True
        
        for port_to_try in range(PORT, PORT + 10):
            try:
                with socketserver.TCPServer(("", port_to_try), BoundedHandler) as httpd:
                    print(f"✅ Serveur de prévisualisation démarré sur http://localhost:{port_to_try}")
                    url = f"http://localhost:{port_to_try}/{DEFAULT_TEMPLATE}"
                    # Ouvre le navigateur après un court délai pour laisser le temps au serveur de démarrer
                    threading.Timer(1, webbrowser.open_new_tab, args=(url,)).start()
                    print(f"Ouverture de : {url}")
                    print("Pressez Ctrl+C pour arrêter le serveur.")
                    httpd.serve_forever()
                break # Sortir de la boucle si le serveur a été lancé et arrêté proprement
            except OSError:
                print(f"⚠️ Port {port_to_try} indisponible, essai du suivant...")
        else: # Exécuté si la boucle se termine sans 'break'
            print(f"❌ Aucun port disponible entre {PORT} et {PORT + 9}.")
    except (FileNotFoundError, KeyboardInterrupt, Exception) as e:
        if not isinstance(e, KeyboardInterrupt):
            print(f"❌ Erreur : {e}")
        print("\nServeur arrêté.")