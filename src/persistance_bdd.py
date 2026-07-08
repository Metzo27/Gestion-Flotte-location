"""Persistance SQLite : création du schéma, synchronisation et requêtes métier.

Trois tables liées par clé étrangère : vehicules, locations, entretiens.
Quatre requêtes métier (au-delà d'un simple SELECT *) sont fournies en bas de fichier.
"""

import logging
import sqlite3
from contextlib import closing
from datetime import date
from typing import List, Tuple

logger = logging.getLogger(__name__)


def initialiser_bdd(chemin_db: str) -> None:
    """Crée les tables nécessaires si elles n'existent pas déjà."""
    with closing(sqlite3.connect(chemin_db)) as connexion:
        with connexion:
            connexion.execute("""
                CREATE TABLE IF NOT EXISTS vehicules (
                    immatriculation TEXT PRIMARY KEY,
                    type_vehicule TEXT NOT NULL,
                    marque TEXT NOT NULL,
                    modele TEXT NOT NULL,
                    statut TEXT NOT NULL
                )
            """)
            connexion.execute("""
                CREATE TABLE IF NOT EXISTS locations (
                    id_location INTEGER PRIMARY KEY,
                    immatriculation TEXT NOT NULL,
                    client_nom TEXT NOT NULL,
                    categorie_client TEXT NOT NULL,
                    date_debut TEXT NOT NULL,
                    date_fin_prevue TEXT NOT NULL,
                    date_fin_reelle TEXT,
                    statut TEXT NOT NULL,
                    montant REAL,
                    FOREIGN KEY (immatriculation) REFERENCES vehicules (immatriculation)
                )
            """)
            connexion.execute("""
                CREATE TABLE IF NOT EXISTS entretiens (
                    id_entretien INTEGER PRIMARY KEY AUTOINCREMENT,
                    immatriculation TEXT NOT NULL,
                    date_entretien TEXT NOT NULL,
                    type_intervention TEXT NOT NULL,
                    cout REAL NOT NULL,
                    FOREIGN KEY (immatriculation) REFERENCES vehicules (immatriculation)
                )
            """)
    logger.info("Base de données initialisée : %s", chemin_db)


def synchroniser_flotte(chemin_db: str, flotte) -> None:
    """Insère/actualise les véhicules et leur historique d'entretien en base."""
    with closing(sqlite3.connect(chemin_db)) as connexion:
        with connexion:
            for vehicule in flotte.vehicules:
                connexion.execute(
                    "INSERT OR REPLACE INTO vehicules VALUES (?, ?, ?, ?, ?)",
                    (vehicule.immatriculation, vehicule.__class__.__name__,
                     vehicule.marque, vehicule.modele, vehicule.statut.value),
                )
                connexion.execute(
                    "DELETE FROM entretiens WHERE immatriculation = ?",
                    (vehicule.immatriculation,),
                )
                for entretien in vehicule.historique_entretien:
                    connexion.execute(
                        "INSERT INTO entretiens (immatriculation, date_entretien, type_intervention, cout) "
                        "VALUES (?, ?, ?, ?)",
                        (vehicule.immatriculation, entretien.date_entretien.isoformat(),
                         entretien.type_intervention, entretien.cout),
                    )
    logger.info("Flotte synchronisée avec la base de données.")


def synchroniser_locations(chemin_db: str, gestionnaire) -> None:
    """Insère/actualise les locations en base."""
    with closing(sqlite3.connect(chemin_db)) as connexion:
        with connexion:
            for location in gestionnaire.locations:
                connexion.execute(
                    "INSERT OR REPLACE INTO locations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (location.id_location, location.vehicule.immatriculation, location.client_nom,
                     location.categorie_client.value, location.date_debut.isoformat(),
                     location.date_fin_prevue.isoformat(),
                     location.date_fin_reelle.isoformat() if location.date_fin_reelle else None,
                     location.statut, location.montant),
                )
    logger.info("Locations synchronisées avec la base de données.")


# ---------------------------------------------------------------------------
# Requêtes métier (4 requêtes distinctes, au-delà d'un simple SELECT *)
# ---------------------------------------------------------------------------

def vehicules_disponibles_a_date(chemin_db: str, date_cible: date) -> List[Tuple]:
    """Retourne les véhicules sans location active à la date donnée."""
    with closing(sqlite3.connect(chemin_db)) as connexion:
        curseur = connexion.execute("""
            SELECT v.immatriculation, v.type_vehicule, v.marque, v.modele
            FROM vehicules v
            WHERE v.immatriculation NOT IN (
                SELECT l.immatriculation FROM locations l
                WHERE l.date_debut <= ? AND l.date_fin_prevue >= ? AND l.statut != 'cloturee'
            )
        """, (date_cible.isoformat(), date_cible.isoformat()))
        return curseur.fetchall()


def chiffre_affaires_par_categorie(chemin_db: str) -> List[Tuple]:
    """Retourne le chiffre d'affaires total, groupé par type de véhicule."""
    with closing(sqlite3.connect(chemin_db)) as connexion:
        curseur = connexion.execute("""
            SELECT v.type_vehicule, SUM(l.montant) AS chiffre_affaires
            FROM locations l
            JOIN vehicules v ON v.immatriculation = l.immatriculation
            WHERE l.statut = 'cloturee'
            GROUP BY v.type_vehicule
            ORDER BY chiffre_affaires DESC
        """)
        return curseur.fetchall()


def historique_entretien_par_vehicule(chemin_db: str, immatriculation: str) -> List[Tuple]:
    """Retourne l'historique d'entretien complet d'un véhicule donné."""
    with closing(sqlite3.connect(chemin_db)) as connexion:
        curseur = connexion.execute("""
            SELECT date_entretien, type_intervention, cout
            FROM entretiens
            WHERE immatriculation = ?
            ORDER BY date_entretien
        """, (immatriculation,))
        return curseur.fetchall()


def top_vehicules_les_plus_loues(chemin_db: str, limite: int = 5) -> List[Tuple]:
    """Retourne les véhicules les plus loués (nombre de contrats)."""
    with closing(sqlite3.connect(chemin_db)) as connexion:
        curseur = connexion.execute("""
            SELECT v.immatriculation, v.marque, v.modele, COUNT(l.id_location) AS nb_locations
            FROM locations l
            JOIN vehicules v ON v.immatriculation = l.immatriculation
            GROUP BY v.immatriculation
            ORDER BY nb_locations DESC
            LIMIT ?
        """, (limite,))
        return curseur.fetchall()
