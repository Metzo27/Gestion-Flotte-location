"""Point d'entrée : scénario de démonstration complet du projet.

Construit une flotte, effectue des locations (dont un cas d'exception et
un retard générant une pénalité), exporte/importe en JSON, exporte en CSV,
synchronise avec SQLite et exécute les 4 requêtes métier.
"""

import logging
from datetime import date, timedelta
from pathlib import Path

from src import persistance_bdd as bdd
from src.entretien import Entretien
from src.enums import CategorieClient
from src.exceptions import DonneeInvalideError, VehiculeIndisponibleError
from src.flotte import Flotte
from src.location import GestionnaireLocations
from src.vehicules import Moto, Utilitaire, Voiture

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
CHEMIN_DB = str(DATA_DIR / "flotte.db")
CHEMIN_JSON = str(DATA_DIR / "flotte.json")
CHEMIN_CSV = str(DATA_DIR / "locations.csv")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.FileHandler(DATA_DIR / "app.log", encoding="utf-8"), logging.StreamHandler()],
)
logger = logging.getLogger("main")


def construire_flotte_demo() -> Flotte:
    """Construit une flotte de démonstration avec 8 véhicules, 3 types différents."""
    flotte = Flotte()
    vehicules = [
        Voiture("DK-1234-AA", "Toyota", "Corolla", 5, "economique", 15_000),
        Voiture("DK-2345-AB", "Hyundai", "Elantra", 5, "economique", 8_000),
        Voiture("DK-3456-AC", "Mercedes", "Classe C", 5, "premium", 5_000),
        Utilitaire("DK-4567-AD", "Renault", "Master", 1_200, 22_000),
        Utilitaire("DK-5678-AE", "Ford", "Transit", 1_500, 18_000),
        Utilitaire("DK-6789-AF", "Iveco", "Daily", 2_000, 30_000),
        Moto("DK-7890-AG", "Yamaha", "MT-125", 125, 4_000),
        Moto("DK-8901-AH", "Honda", "CB500", 500, 6_000),
    ]
    for vehicule in vehicules:
        flotte.ajouter_vehicule(vehicule)

    # Historique d'entretien (composition) sur deux véhicules.
    flotte.trouver("DK-1234-AA").ajouter_entretien(
        Entretien(date(2026, 3, 1), "Vidange", 25_000, 12_000)
    )
    flotte.trouver("DK-6789-AF").ajouter_entretien(
        Entretien(date(2026, 5, 15), "Révision complète", 90_000, 28_000)
    )
    return flotte


def demo() -> None:
    """Exécute le scénario de démonstration de bout en bout."""
    logger.info("=== Démarrage démo : Gestion d'une flotte de véhicules en location ===")
    flotte = construire_flotte_demo()
    gestionnaire = GestionnaireLocations()
    aujourdhui = date(2026, 7, 8)

    voiture = flotte.trouver("DK-1234-AA")

    try:
        location = gestionnaire.reserver(
            voiture, "Mouhamed Diouf", CategorieClient.PARTICULIER,
            aujourdhui, aujourdhui + timedelta(days=3),
        )
    except (VehiculeIndisponibleError, DonneeInvalideError) as erreur:
        logger.error("Erreur lors de la réservation : %s", erreur)
        return

    # Cas d'exception attendu : le même véhicule est déjà loué.
    try:
        gestionnaire.reserver(
            voiture, "Papa Fara Mbodj", CategorieClient.ENTREPRISE,
            aujourdhui, aujourdhui + timedelta(days=2),
        )
    except VehiculeIndisponibleError as erreur:
        logger.info("Exception correctement levée pour véhicule indisponible : %s", erreur)

    # Retour avec un jour de retard -> pénalité appliquée automatiquement.
    gestionnaire.cloturer(location.id_location, aujourdhui + timedelta(days=4))

    logger.info("Rapport de disponibilité de la flotte : %s", flotte.rapport_disponibilite())
    logger.info("Véhicules nécessitant un entretien : %s", flotte.vehicules_necessitant_entretien())

    flotte.exporter_json(CHEMIN_JSON)
    flotte_rechargee = Flotte.importer_json(CHEMIN_JSON)
    logger.info("Flotte rechargée depuis JSON : %d véhicules", len(flotte_rechargee.vehicules))

    gestionnaire.exporter_csv(CHEMIN_CSV, statut="cloturee")

    bdd.initialiser_bdd(CHEMIN_DB)
    bdd.synchroniser_flotte(CHEMIN_DB, flotte)
    bdd.synchroniser_locations(CHEMIN_DB, gestionnaire)

    logger.info("Véhicules disponibles aujourd'hui : %s", bdd.vehicules_disponibles_a_date(CHEMIN_DB, aujourdhui))
    logger.info("Chiffre d'affaires par catégorie : %s", bdd.chiffre_affaires_par_categorie(CHEMIN_DB))
    logger.info(
        "Historique d'entretien DK-1234-AA : %s",
        bdd.historique_entretien_par_vehicule(CHEMIN_DB, "DK-1234-AA"),
    )
    logger.info("Top véhicules les plus loués : %s", bdd.top_vehicules_les_plus_loues(CHEMIN_DB))

    logger.info("=== Fin de la démo ===")


if __name__ == "__main__":
    demo()
