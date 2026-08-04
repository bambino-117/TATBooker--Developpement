import os
import sys
import warnings
import inspect
import webview
import logging
from infra.crash_manager import CrashManager
import datas.partner_service as ps_mgr
import datas.prospect_service as prospect_mgr
from infra.app_controller import AppController
from infra.webapp.ui_delegate import WebUIDelegate
from infra.webapp.bridge import Bridge
from infra.webapp.window_manager import WindowManager
from infra.webapp.session_manager import SessionManager
from infra.webapp.handlers.auth_handler import AuthHandler
from infra.webapp.handlers.dashboard_handler import DashboardHandler
from infra.webapp.handlers.settings_handler import SettingsHandler
from infra.webapp.handlers.partner_handler import PartnerHandler
from infra.webapp.handlers.prospect_handler import ProspectHandler
from infra.webapp.handlers.tour_handler import TourHandler
from infra.webapp.handlers.system_handler import SystemHandler
from infra.webapp.handlers.database_handler import DatabaseHandler
from infra.webapp.handlers.calendar_handler import CalendarHandler
from infra.webapp.handlers.geo_handler import GeoHandler
from infra.webapp.handlers.p2p_handler import P2PHandler
from core.p2p_discovery_service import P2PDiscoveryService
from core.availability_service import AvailabilityService

warnings.filterwarnings('ignore', message='.*AccessibilityObject.*')
if hasattr(sys, 'stderr'):
    class FilteredStderr:
        def write(self, text):
            if 'AccessibilityObject' not in text and 'Empty.Empty' not in text and 'pywebview' not in text.lower():
                sys.__stderr__.write(text)
        def flush(self):
            sys.__stderr__.flush()
    sys.stderr = FilteredStderr()

logger = logging.getLogger(__name__)

def start_webapp():
    """Initialise le contrôleur et lance le moteur pywebview."""
    # --- Gestion du mode sans échec (Objectif 57) ---
    root_path = os.path.dirname(os.path.abspath(__file__))
    crash_log_path = os.path.join(root_path, 'data', 'crash_counter.json')
    crash_manager = CrashManager(storage_path=crash_log_path)

    # Détection du mode sans échec (manuel via argument ou automatique via crashs)
    manual_safe_mode = '--safe-mode' in sys.argv
    auto_safe_mode = crash_manager.should_start_in_safe_mode()
    safe_mode = manual_safe_mode or auto_safe_mode

    if safe_mode:
        log_level = logging.DEBUG
        reason = "manuel" if manual_safe_mode else "automatique suite à des erreurs répétées"
        logger.warning(f"[SAFE MODE] Démarrage en mode sans échec (déclenchement {reason}).")
    else:
        log_level = logging.INFO

    logger.info(f"[START] Démarrage de la Web Experience TATBooker... (Safe Mode: {safe_mode})")

    # 1. Initialisation du contrôleur principal et du délégué UI
    controller = AppController()
    ui_delegate = WebUIDelegate()
    controller.ui = ui_delegate

    try:
        # 2. Démarrage des services core (ce qui enregistre les services dans le locator)
        # Le mode sans échec est passé à l'initialiseur pour qu'il charge les services appropriés.
        controller.initializer.startup(safe_mode=safe_mode)

        # Si le démarrage réussit, on nettoie le compteur de crashs.
        crash_manager.clear_crashes()

        # 3. Initialisation du Bridge API et de l'UI
        session = SessionManager()
        window_manager = WindowManager()
        # Enregistrement du session manager dans le locator pour un accès global 
        controller.service_locator.register('session_manager', session)

        # Le bridge sera enregistré dans le locator plus bas, une fois configuré.
        availability_svc = AvailabilityService()
        api_bridge = Bridge(controller.service_locator, ui_delegate)
        api_bridge.register_handler('auth', AuthHandler(session, ui_delegate, window_manager, controller.service_locator, controller, safe_mode=safe_mode))
        api_bridge.register_handler('settings', SettingsHandler(session, ui_delegate)) # Garder pour les actions de maintenance
        api_bridge.register_handler('dashboard', DashboardHandler(controller.service_locator, ui_delegate))
        file_svc = controller.service_locator.get('file_service') if controller.service_locator.has('file_service') else None
        api_bridge.register_handler('partners', PartnerHandler(session, ui_delegate, availability_svc, file_svc))
        api_bridge.register_handler('prospects', ProspectHandler(controller.service_locator, ui_delegate))
        api_bridge.register_handler('tour', TourHandler(session, ui_delegate, availability_svc, controller))
        api_bridge.register_handler('database', DatabaseHandler(ui_delegate)) # Passer le délégué pour le streaming de logs
        api_bridge.register_handler('calendar', CalendarHandler(controller.service_locator))
        api_bridge.register_handler('geo', GeoHandler())
        api_bridge.register_handler('p2p', P2PHandler(controller.service_locator))
        api_bridge.register_handler('system', SystemHandler(controller.service_locator))

        # Enregistrement du bridge configuré pour que les handlers puissent y accéder en retour.
        controller.service_locator.register('api_bridge', api_bridge)
        api_bridge.exit_app = lambda: sys.exit(0)

        if hasattr(ps_mgr, 'set_ui_delegate'): ps_mgr.set_ui_delegate(ui_delegate)
        if hasattr(prospect_mgr, 'set_ui_delegate'): prospect_mgr.set_ui_delegate(ui_delegate)

        webapp_dir = os.path.join(root_path, 'webapp')
        storage_path = os.path.join(os.environ.get('LOCALAPPDATA', root_path), 'TATBooker', 'webview_cache')
        os.makedirs(storage_path, exist_ok=True)

        # Définir le chemin de l'icône de manière robuste et multi-plateforme
        if sys.platform == 'darwin': # macOS
            icon_filename = 'logo_tat_coloured.icns'
        elif sys.platform.startswith('linux'): # Linux
            icon_filename = 'logo_tat_coloured.png'
        else: # Windows (win32) et autres
            icon_filename = 'logo tat coloured.ico'

        icon_path = os.path.join(webapp_dir, 'assets', icon_filename)

        create_window_args = {
            'title': 'TATBooker' + (' (Mode Sans Échec)' if safe_mode else ''),
            'url': os.path.join(webapp_dir, 'index.html'),
            'js_api': api_bridge,
            'width': 1200,
            'height': 800,
            'min_size': (1000, 700),
            'hidden': True,
            'background_color': '#1E2837',
        }
        if 'icon' in inspect.signature(webview.create_window).parameters:
            create_window_args['icon'] = icon_path
        main_window = webview.create_window(**create_window_args)

        # Fonction de nettoyage à la fermeture de l'application
        def on_closing():
            logger.info("[APP] Fenêtre principale en cours de fermeture. Arrêt des services...")
            if controller.service_locator.has('p2p_service'):
                p2p_service = controller.service_locator.get('p2p_service')
                p2p_service.stop()
            if controller.service_locator.has('p2p_file_service'):
                p2p_file_service = controller.service_locator.get('p2p_file_service')
                p2p_file_service.stop_listening()
            return True # Autorise la fermeture de la fenêtre
        main_window.events.closing += on_closing

        login_window_args = {
            'title': 'TATBooker Connexion',
            'url': os.path.join(webapp_dir, 'splash.html'),
            'js_api': api_bridge,
            'fullscreen': True,
            'frameless': True,
            'transparent': True,
            'on_top': True,
        }
        if 'icon' in inspect.signature(webview.create_window).parameters:
            login_window_args['icon'] = icon_path
        login_window = webview.create_window(**login_window_args)

        window_manager.set_windows(login_window, main_window)
        ui_delegate.set_window(main_window)

        logger.info(f"[APP] Lancement Moteur Pywebview (Cache: {storage_path})")
        webview.start(debug=True, http_server=True, storage_path=storage_path)

    except Exception as e:
        # En cas d'erreur fatale au démarrage, on l'enregistre.
        logger.critical(f"CRASH FATAL AU DÉMARRAGE: {e}", exc_info=True)
        crash_manager.record_crash()
        # On pourrait afficher une fenêtre d'erreur simple ici avant de quitter.
        webview.create_window(
            'Erreur Critique',
            html=f"<h1>Erreur fatale</h1><p>L'application n'a pas pu démarrer.</p>"
                 f"<p>Après plusieurs échecs, un mode sans échec sera proposé.</p>"
                 f"<pre>{e}</pre>"
        )
        webview.start()
        sys.exit(1)

if __name__ == '__main__':
    start_webapp()
