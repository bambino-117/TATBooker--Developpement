import webview
import os

"""
visual_redesign_reference.py

Ce script sert de référence visuelle pour les nouveaux standards UI/UX de TATBooker.
Il lance une fenêtre webview affichant un guide de style HTML/CSS qui illustre
les principes du "Glassmorphism" et les nouveaux composants.

Ceci est un outil de développement pour assurer la cohérence visuelle
des futures implémentations.

Usage: python scripts/visual_redesign_reference.py
"""

if __name__ == '__main__':
    # Le chemin est relatif à l'emplacement du script
    html_file = os.path.join(os.path.dirname(__file__), 'visual_reference.html')

    webview.create_window(
        'TATBooker - Guide de Style UI/UX (Référence)',
        url=html_file,
        width=1200, height=800
    )
    webview.start(debug=True)