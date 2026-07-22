import requests
from bs4 import BeautifulSoup
import time
import random
import json
import logging
from pathlib import Path
from typing import List, Dict, Any

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ATBScraper:
    """Moteur de scraping résilient pour Africa Travel Book (Objectif 25 Phase 2)."""
    
    BASE_URL = "https://africatravelbook.com/listings"
    OUTPUT_FILE = Path("data/atb_partners_extracted.json")
    
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Firefox/110.0"
    ]

    def __init__(self):
        self.session = requests.Session()
        self.results: List[Dict[str, Any]] = []

    def _get_headers(self) -> Dict[str, str]:
        return {
            "User-Agent": random.choice(self.USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "fr,fr-FR;q=0.8,en-US;q=0.5,en;q=0.3",
            "Referer": "https://africatravelbook.com/"
        }

    def scrape_page(self, page_num: int) -> bool:
        """Extrait les données d'une seule page de résultats."""
        url = f"{self.BASE_URL}/page/{page_num}/" if page_num > 1 else self.BASE_URL
        logger.info(f"Scraping de la page {page_num}...")

        try:
            # Throttling : délai aléatoire entre 1.5 et 4 secondes
            time.sleep(random.uniform(1.5, 4.0))
            
            response = self.session.get(url, headers=self._get_headers(), timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            items = soup.find_all('div', class_='listing-item') # Sélecteur type ATB

            if not items:
                logger.warning(f"Aucun élément trouvé sur la page {page_num}.")
                return False

            for item in items:
                try:
                    # Extraction sécurisée (Fallback vers N/A)
                    partner = {
                        'partner_name': item.find('h3').get_text(strip=True) if item.find('h3') else "Inconnu",
                        'category': item.find('span', class_='category').get_text(strip=True) if item.find('span', class_='category') else "Logement",
                        'region': item.find('div', class_='location').get_text(strip=True) if item.find('div', class_='location') else "Afrique",
                        'rate': item.find('span', class_='price').get_text(strip=True) if item.find('span', class_='price') else "0",
                        'description': item.find('div', class_='short-desc').get_text(strip=True) if item.find('div', class_='short-desc') else "",
                        'media_url': item.find('img')['src'] if item.find('img') else ""
                    }
                    self.results.append(partner)
                except Exception as e:
                    logger.error(f"Erreur lors du parsing d'un item : {e}")

            return True
        except requests.RequestException as e:
            logger.error(f"Erreur réseau sur la page {page_num} : {e}")
            return False

    def run(self, max_pages: int = 5):
        """Lance le cycle complet d'extraction."""
        logger.info(f"Démarrage de l'extraction (Max: {max_pages} pages)")
        
        for p in range(1, max_pages + 1):
            if not self.scrape_page(p):
                break
        
        self.save_to_json()

    def save_to_json(self):
        """Sauvegarde les résultats pour le parseur de OpenDataService."""
        if not self.results:
            logger.warning("Aucune donnée à sauvegarder.")
            return

        self.OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.OUTPUT_FILE, 'w', encoding='utf-8') as f:
                json.dump({"results": self.results}, f, indent=4, ensure_ascii=False)
            logger.info(f"Extraction terminée : {len(self.results)} partenaires sauvegardés dans {self.OUTPUT_FILE}")
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde JSON : {e}")

if __name__ == "__main__":
    scraper = ATBScraper()
    # On limite à 2 pages pour le test initial
    scraper.run(max_pages=2)