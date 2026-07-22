import subprocess
import sys
import os
from pathlib import Path

def validate_js_syntax(js_directory: Path) -> tuple[bool, str]:
    """
    Valide la syntaxe JavaScript dans le répertoire spécifié en utilisant ESLint.

    Args:
        js_directory: Le chemin vers le répertoire contenant les fichiers JavaScript.

    Returns:
        Un tuple (bool, str) où le booléen indique le succès de la validation
        et la chaîne contient la sortie d'ESLint.
    """
    if not js_directory.is_dir():
        return False, f"Le répertoire JavaScript '{js_directory}' n'existe pas."

    # Sécurité : Ne pas bloquer la prod si Node n'est pas nécessaire
    if os.getenv("DEBUG", "False").lower() != "true":
        # En production, on skip la validation pour gagner du temps au boot
        return True, "Validation ignorée en mode production."

    # Vérifier si Node.js et ESLint sont disponibles 
    try:
        # Utiliser 'node -v' et 'npx eslint -v' pour vérifier l'existence de 'node'
        # et 'npx' (qui est généralement fourni avec npm/node)
        subprocess.run(['node', '-v'], check=True, capture_output=True, text=True)
        subprocess.run(['npx', 'eslint', '-v'], check=True, capture_output=True, text=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False, "Node.js ou ESLint (via npx) n'est pas installé ou n'est pas accessible dans le PATH. " \
                      "Pour le développement, veuillez installer Node.js et `npm install -g eslint` ou `npm install eslint` dans votre projet."

    # Exécuter ESLint
    try:
        # Utiliser npx pour exécuter eslint, ce qui permet d'utiliser une installation locale ou globale
        # --format compact pour une sortie plus concise
        # --ext .js,.jsx pour spécifier les extensions de fichiers à vérifier
        result = subprocess.run(
            ['npx', 'eslint', str(js_directory), '--format', 'compact', '--ext', '.js,.jsx'],
            capture_output=True,
            text=True,
            check=False,
            timeout=30  # Timeout de sécurité pour éviter le gel définitif (Obj 55)
        )

        if result.returncode == 0:
            return True, "Validation JavaScript réussie."
        else:
            return False, f"Erreurs de validation JavaScript :\n{result.stdout}\n{result.stderr}"

    except Exception as e:
        return False, f"Une erreur inattendue est survenue lors de la validation JavaScript : {e}"

```

```diff
