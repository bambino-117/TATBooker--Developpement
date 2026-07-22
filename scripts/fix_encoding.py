import os
import codecs

def fix_powershell_encoding(file_path: str):
    """
    Vérifie l'encodage d'un fichier PowerShell et le convertit en UTF-8 avec BOM si nécessaire.
    Certains systèmes PowerShell nécessitent un BOM pour interpréter correctement l'UTF-8.
    """
    if not os.path.exists(file_path):
        print(f"Erreur : Le fichier '{file_path}' n'existe pas.")
        return

    print(f"Vérification de l'encodage de '{file_path}'...")

    # Tenter de lire le fichier avec différents encodages
    try:
        with open(file_path, 'rb') as f:
            raw_bytes = f.read()

        # Détecter l'encodage (simple détection pour les cas courants)
        # On privilégie utf-8-sig (UTF-8 avec BOM) car c'est souvent ce que PowerShell attend
        # Sinon, on essaie utf-8, puis cp1252 (Windows par défaut)
        try:
            content = raw_bytes.decode('utf-8-sig')
            detected_encoding = 'utf-8-sig'
        except UnicodeDecodeError:
            try:
                content = raw_bytes.decode('utf-8')
                detected_encoding = 'utf-8'
            except UnicodeDecodeError:
                content = raw_bytes.decode('cp1252')
                detected_encoding = 'cp1252'

        if detected_encoding != 'utf-8-sig':
            print(f"Encodage détecté : {detected_encoding}. Conversion en UTF-8 avec BOM...")
            with open(file_path, 'w', encoding='utf-8-sig') as f:
                f.write(content)
            print(f"Succès : '{file_path}' a été converti en UTF-8 avec BOM.")
        else:
            print(f"Le fichier '{file_path}' est déjà en UTF-8 avec BOM. Aucune action nécessaire.")
    except Exception as e:
        print(f"Une erreur est survenue lors du traitement du fichier : {e}")

if __name__ == "__main__":
    powershell_script_path = os.path.join(os.path.dirname(__file__), 'build_pipeline.ps1')
    fix_powershell_encoding(powershell_script_path)