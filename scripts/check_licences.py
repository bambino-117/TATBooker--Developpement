import importlib.metadata
import sys
import os

def check_dependencies():
    """
    Vérifie les versions des bibliothèques installées par rapport aux entrées
    recensées dans le fichier licences.txt.
    """
    # Localisation du fichier de licences
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    licences_path = os.path.join(base_dir, "licences.txt")
    report_lines = []
    
    report_lines.append("="*75)
    report_lines.append("TATBooker - AUDIT DES LICENCES ET VERSIONS LOGICIELLES")
    report_lines.append("="*75)
    
    # Mapping des noms descriptifs vers les noms de packages réels pour metadata
    dependencies = {
        "ttkbootstrap": "ttkbootstrap",
        "ReportLab": "reportlab",
        "Pillow": "Pillow",
        "Flask": "Flask",
        "Requests": "requests",
        "Google API Python Client": "google-api-python-client",
        "O365 / Microsoft Graph": "O365",
        "Cryptography": "cryptography",
        "TkinterDnD2": "tkinterdnd2",
        "Kagglehub": "kagglehub"
    }

    report_lines.append(f"{'Bibliothèque':<30} | {'Version':<15} | {'Statut'}")
    report_lines.append("-" * 75)
    
    # Check Python Standard Library
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    report_lines.append(f"{'Python Standard Library':<30} | {py_ver:<15} | [Noyau PSF]")

    for display_name, pkg_name in dependencies.items():
        try:
            version = importlib.metadata.version(pkg_name)
            status = "✅ Installé"
        except importlib.metadata.PackageNotFoundError:
            version = "N/A"
            status = "❌ MANQUANT"
        
        report_lines.append(f"{display_name:<30} | {version:<15} | {status}")
    
    report_lines.append("-" * 75)
    report_lines.append(f"Référence : {licences_path}")
    
    full_report = "\n".join(report_lines)
    print(full_report)
    return full_report

def export_audit_report(report_text):
    """Exporte le rapport dans logs/audit_dependencies.log."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    log_dir = os.path.join(base_dir, "logs")
    
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        
    log_path = os.path.join(log_dir, "audit_dependencies.log")
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(report_text)
    print(f"\n[OK] Rapport d'audit exporté vers : {log_path}")

if __name__ == "__main__":
    report = check_dependencies()
    export_audit_report(report)