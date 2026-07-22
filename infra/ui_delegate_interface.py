from typing import Protocol, List, Tuple, Optional, Callable, Any

class UIDelegate(Protocol):
    """
    Interface définissant les interactions utilisateur abstraites.
    Permet au contrôleur d'être indépendant de la bibliothèque UI (Tkinter, Webview, etc.).
    """
    def set_status(self, message: str, level: str = "info") -> None:
        """Met à jour le message d'état global."""
        ...

    def show_toast(self, message: str, level: str = "info") -> None:
        """Affiche une notification éphémère."""
        ...

    def show_feedback(self, title: str, message: str, level: str = "info") -> None:
        """Affiche un retour d'information à l'utilisateur."""
        ...

    def ask_yes_no(self, title: str, message: str) -> bool:
        """Demande une confirmation binaire à l'utilisateur."""
        ...

    def confirm(self, title: str, message: str) -> bool:
        """Demande une confirmation binaire à l'utilisateur (alias de ask_yes_no)."""
        ...

    def ask_open_file(self, title: str, file_types: List[Tuple[str, str]]) -> Optional[str]:
        """Ouvre un dialogue de sélection de fichier."""
        ...

    def select_file(self, title: str, file_types: List[Tuple[str, str]]) -> Optional[str]:
        """Ouvre un dialogue de sélection de fichier (alias de ask_open_file)."""
        ...

    def ask_save_as_file(self, title: str, initial_file: str, file_types: List[Tuple[str, str]]) -> Optional[str]:
        """Ouvre un dialogue de sauvegarde de fichier."""
        ...

    def run_on_main_thread(self, func: Callable[..., Any], *args: Any) -> None:
        """
        Exécute une fonction sur le thread principal de l'UI.
        Essentiel pour la thread-safety lors des retours de threads asynchrones.
        """
        ...

    def save_file(self, title: str, initial_file: str, file_types: List[Tuple[str, str]]) -> Optional[str]:
        """Ouvre un dialogue de sauvegarde de fichier (alias de ask_save_as_file)."""
        ...

    def _update_network_activity_count(self, delta: int) -> None:
        """Met à jour le compteur d'activité réseau (indicateur visuel)."""
        ...

    def update_network_indicator(self, is_online: bool) -> None:
        """Met à jour l'indicateur d'état de la connexion."""
        ...

    def notify(self, message: str, level: str = "info") -> None:
        """Alias pour l'envoi de notification."""
        ...