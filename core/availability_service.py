import logging
from datetime import datetime, date, timedelta
from typing import Dict, Any, List
import datas.database_manager as db_mgr

# Utilisation de workalendar pour la gestion mondiale des jours fériés et ouvrés
try:
    from workalendar.europe import France
    from workalendar.africa import SouthAfrica
    from workalendar.africa import Kenya
    from workalendar.africa import Namibia
    from workalendar.europe import Belgium
    
    WORKALENDAR_AVAILABLE = True
except ImportError:
    WORKALENDAR_AVAILABLE = False

# Initialisation du logging
logger = logging.getLogger(__name__)

class AvailabilityService:
    """
    Service d'orchestration pour la vérification des disponibilités.
    Centralise les requêtes vers la base locale (ICS) et les connecteurs API tiers (Google/Outlook).
    """

    def __init__(self) -> None:
        print("[DEBUG] availability_service: Initialisation du service de disponibilité.")

    def get_partner_availabilities(self, partner_id: int, start_date: str, end_date: str) -> Dict[str, Any]:
        """
        Vérifie si un partenaire est disponible pour une période donnée.
        
        Args:
            partner_id: ID unique du partenaire.
            start_date: Date de début au format ISO (YYYY-MM-DD...).
            end_date: Date de fin au format ISO.
            
        Returns:
            Dictionnaire contenant l'état 'available' et la liste des 'conflicts'.
        """
        print(f"[DEBUG] availability_service: Vérification disponibilité : Partenaire {partner_id} ({start_date} -> {end_date}).")
        
        try:
            # 1. Vérification des infos partenaire et configuration API
            partner_query = "SELECT nom, localisation, iso_country, api_google_calendar, api_outlook_calendar FROM partenaires WHERE id = ?"
            partner = db_mgr.execute_query(partner_query, (partner_id,), fetch=True)
            
            if not partner:
                print(f"[ERROR] availability_service: Échec vérification : Partenaire {partner_id} introuvable.")
                logger.warning(f"Échec vérification disponibilité : Partenaire {partner_id} introuvable.")
                return {"available": False, "error": "Partenaire non trouvé"}
            
            partner_info = dict(partner[0]) # Conversion en dictionnaire pour support .get()
            country_code = self._guess_country_code(partner_info)
            
            # 2. Requête sur les indisponibilités locales (ICS synchronisés, bloquages manuels)
            # Logique d'intersection : (StartEvent < EndRequested) AND (EndEvent > StartRequested)
            query = """
                SELECT start, end, summary, source 
                FROM disponibilites 
                WHERE partenaire_id = ? 
                AND status = 'busy'
                AND (start < ? AND end > ?)
            """
            local_conflicts = db_mgr.execute_query(query, (partner_id, end_date, start_date), fetch=True)
            
            conflicts_list = []
            if local_conflicts:
                for row in local_conflicts:
                    conflicts_list.append({
                        "start": row['start'],
                        "end": row['end'],
                        "summary": row['summary'],
                        "source": row['source']
                    })

            # 3. Vérification des jours fériés (Détection automatique)
            holiday_conflicts = self._check_public_holidays(country_code, start_date, end_date)
            conflicts_list.extend(holiday_conflicts)

            # 4. TODO: Appel synchrone aux APIs externes si configurées (Google/Outlook)
            # En Architecture Lean V2.90, nous privilégions la lecture des données synchronisées en cache DB.
            
            is_available = len(conflicts_list) == 0
            print(f"[DEBUG] availability_service: Disponibilité pour {partner_info['nom']} : {'LIBRE' if is_available else 'OCCUPÉ'}.")
            logger.info(f"Disponibilité pour {partner_info['nom']} : {'LIBRE' if is_available else 'OCCUPÉ'}")
            
            return {
                "available": is_available,
                "partner_name": partner_info['nom'],
                "conflicts": conflicts_list,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            print(f"[ERROR] availability_service: Erreur lors de la vérification : {e}")
            logger.error(f"Erreur lors de la vérification de disponibilité : {e}")
            return {"available": False, "error": str(e)}

    def _guess_country_code(self, partner_info: Dict[str, Any]) -> str:
        """
        Détermine le code pays ISO. 
        Priorité à la colonne 'iso_country' si elle est renseignée, 
        sinon fallback sur la détection par localité.
        """
        # 1. Priorité à la colonne explicite
        iso_val = partner_info.get('iso_country')
        if iso_val and isinstance(iso_val, str) and len(iso_val.strip()) == 2:
            code = iso_val.strip().upper()
            print(f"[DEBUG] availability_service: Code pays détecté par iso_country : {code}.")
            return code

        # 2. Fallback historique (Détection par texte)
        localisation = partner_info.get('localisation', '')
        loc_lower = str(localisation).lower()
        if any(city in loc_lower for city in ['paris', 'lyon', 'marseille', 'france']):
            print(f"[DEBUG] availability_service: Code pays déduit par localité : FR.")
            return 'FR'
        print(f"[DEBUG] availability_service: Code pays par défaut : ZA.")
        return 'ZA'  # Afrique du Sud par défaut pour TATBooker

    def _get_calendar_instance(self, country_code: str):
        """Retourne une instance de calendrier workalendar selon le pays."""
        if not WORKALENDAR_AVAILABLE:
            return None
        
        # Mapping des classes de calendriers
        calendars = {
            'FR': France,
            'ZA': SouthAfrica,
            'KE': Kenya,
            'NA': Namibia
        }
        
        cal_class = calendars.get(country_code)
        return cal_class() if cal_class else None

    def _check_public_holidays(self, country_code: str, start_iso: str, end_iso: str) -> List[Dict[str, Any]]:
        """Identifie les jours fériés et non ouvrés dans l'intervalle demandé."""
        conflicts = []
        if not start_iso or not end_iso:
            return conflicts
            
        try:
            s_date = datetime.fromisoformat(start_iso.split('T')[0]).date()
            e_date = datetime.fromisoformat(end_iso.split('T')[0]).date()
            
            cal = self._get_calendar_instance(country_code)
            
            if cal:
                # Optimisation : Extraction unique des jours fériés pour la période
                holidays_dict = {d: name for d, name in cal.holidays(s_date.year)}
                if e_date.year != s_date.year:
                    holidays_dict.update({d: name for d, name in cal.holidays(e_date.year)})

                curr = s_date
                while curr <= e_date:
                    # 1. Vérification si c'est un jour férié
                    if curr in holidays_dict:
                        conflicts.append({
                            "start": curr.isoformat(),
                            "end": curr.isoformat(),
                            "summary": f"Jour Férié ({country_code}) : {holidays_dict[curr]}",
                            "source": "legal_calendar"
                        })
                    # 2. Vérification si c'est un jour ouvré
                    elif not cal.is_working_day(curr):
                        conflicts.append({
                            "start": curr.isoformat(),
                            "end": curr.isoformat(),
                            "summary": f"Jour non ouvré (Week-end {country_code})",
                            "source": "legal_calendar"
                        })
                    curr += timedelta(days=1)
            else:
                print(f"[DEBUG] availability_service: Workalendar ou pays {country_code} non supporté. Fallback minimal.")
                logger.warning(f"Workalendar indisponible ou pays {country_code} non supporté. Fallback minimal.")
                fixed_holidays = [(1, 1, "New Year's Day"), (12, 16, "Day of Reconciliation"), 
                                 (12, 25, "Christmas Day"), (12, 26, "Day of Goodwill")]
                
                curr = s_date
                while curr <= e_date:
                    for m, d, name in fixed_holidays:
                        if curr.month == m and curr.day == d:
                            conflicts.append({
                                "start": curr.isoformat(),
                                "end": curr.isoformat(),
                                "summary": f"Férié (Fixe) : {name}",
                                "source": "fallback_calendar"
                            })
                    curr += timedelta(days=1)
        except Exception as e:
            print(f"[ERROR] availability_service: Erreur détection fériés : {e}")
            logger.error(f"Erreur détection fériés : {e}")
        return conflicts

    def _is_holiday(self, cal, target_date: date):
        """Helper pour extraire le nom du jour férié si présent."""
        holidays_list = cal.holidays(target_date.year)
        for h_date, h_name in holidays_list:
            if h_date == target_date:
                return True, h_name
        return False, None