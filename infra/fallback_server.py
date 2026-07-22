from flask import Flask, render_template, redirect
import datas.partner_service as partner_service
import threading
import os
import sys
import subprocess
import logging

logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(__file__), 'templates'))

# Le template HTML est maintenant fourni par un fichier dédié pour éviter les risques XSS.

@app.route('/')
def home():
    try:
        partners = partner_service.get_all_partners()
        return render_template('fallback.html', partners=partners)
    except Exception as e:
        logger.error(f"[FALLBACK] Échec de récupération des partenaires : {e}")
        return f"<h1>Erreur de Secours</h1><p>Impossible d'accéder aux données : {e}</p>"

@app.route('/restart')
def restart():
    """Tente de relancer l'application principale."""
    try:
        # Calcul du chemin racine (TATBooker/) depuis infra/
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        script_path = os.path.join(base_dir, "main_webapp.py")
        subprocess.Popen([sys.executable, script_path])
        os._exit(0) # Ferme le processus actuel (UI plantée)
    except Exception as e:
        return f"Erreur lors du redémarrage : {e}"

def start_fallback():
    """Lance le serveur dans un thread séparé."""
    logger.info("Démarrage du serveur de secours sur http://localhost:8765")
    threading.Thread(target=lambda: app.run(port=8765, debug=False, use_reloader=False), daemon=True).start()