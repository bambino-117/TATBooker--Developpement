import os
import sys
import warnings
import webview
import logging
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
from infra.webapp.handlers.database_handler import DatabaseHandler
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
    logger.info("[START] Démarrage de la Web Experience TATBooker...")

    # 1. Initialisation du contrôleur principal et du délégué UI
    controller = AppController()
    ui_delegate = WebUIDelegate()
    controller.ui = ui_delegate
    session = SessionManager()
    window_manager = WindowManager()

    # 2. Démarrage des services core (ce qui enregistre les services dans le locator)
    controller.initializer.startup()

    # 2. Initialisation du Bridge API avec les services du contrôleur
    availability_svc = AvailabilityService()
    api_bridge = Bridge(controller.service_locator, ui_delegate)
    api_bridge.register_handler('auth', AuthHandler(session, ui_delegate, window_manager, controller.service_locator, controller))
    api_bridge.register_handler('settings', SettingsHandler(session, ui_delegate))
    api_bridge.register_handler('dashboard', DashboardHandler(controller.service_locator, ui_delegate))
    file_svc = controller.service_locator.get('file_service') if controller.service_locator.has('file_service') else None
    api_bridge.register_handler('partners', PartnerHandler(session, ui_delegate, availability_svc, file_svc))
    api_bridge.register_handler('prospects', ProspectHandler(controller.service_locator, ui_delegate))
    api_bridge.register_handler('tour', TourHandler(session, ui_delegate, availability_svc, controller))
    api_bridge.register_handler('database', DatabaseHandler())
    api_bridge.exit_app = lambda: sys.exit(0)

    if hasattr(ps_mgr, 'set_ui_delegate'): ps_mgr.set_ui_delegate(ui_delegate)
    if hasattr(prospect_mgr, 'set_ui_delegate'): prospect_mgr.set_ui_delegate(ui_delegate)

    root_path = os.path.dirname(os.path.abspath(__file__))
    webapp_dir = os.path.join(root_path, 'webapp')

    storage_path = os.path.join(os.environ.get('LOCALAPPDATA', root_path), 'TATBooker', 'webview_cache')
    os.makedirs(storage_path, exist_ok=True)

    main_window = webview.create_window(
        'TATBooker',
        url=os.path.join(webapp_dir, 'index.html'),
        js_api=api_bridge,
        width=1200, height=800, min_size=(1000, 700), hidden=True, background_color='#1E2837'
    )

    login_window = webview.create_window(
        'TATBooker Connexion', url=os.path.join(webapp_dir, 'splash.html'),
        js_api=api_bridge, fullscreen=True, frameless=True,
        transparent=True, on_top=True
    )

    # 4. Injection des fenêtres dans les gestionnaires
    window_manager.set_windows(login_window, main_window)
    ui_delegate.set_window(main_window)

    logger.info(f"[APP] Lancement Moteur Pywebview (Cache: {storage_path})")
    webview.start(debug=True, http_server=True, storage_path=storage_path)

if __name__ == '__main__':
    start_webapp()
