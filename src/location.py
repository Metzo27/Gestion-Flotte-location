"""Cycle de vie d'une location : réservation, clôture, calcul du tarif.

Contient également l'export CSV des contrats de location.
"""

import csv
import logging
from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional

from .enums import CategorieClient, StatutVehicule
from .exceptions import DonneeInvalideError, VehiculeIndisponibleError
from .vehicules import VehiculeBase

logger = logging.getLogger(__name__)

MULTIPLICATEUR_CATEGORIE = {
    CategorieClient.PARTICULIER: 1.0,
    CategorieClient.ENTREPRISE: 0.9,     # tarif négocié pour les entreprises
    CategorieClient.EVENEMENTIEL: 1.3,   # majoration pour la location événementielle
}

PENALITE_PAR_JOUR_DE_RETARD = 5_000.0


@dataclass
class Location:
    """Un contrat de location entre un client et un véhicule de la flotte."""

    id_location: int
    vehicule: VehiculeBase
    client_nom: str
    categorie_client: CategorieClient
    date_debut: date
    date_fin_prevue: date
    date_fin_reelle: Optional[date] = None
    statut: str = "reservee"
    montant: float = field(default=0.0)

    def nb_jours_prevus(self) -> int:
        """Nombre de jours prévus pour la location (minimum 1)."""
        return max((self.date_fin_prevue - self.date_debut).days, 1)

    def calculer_montant(self) -> float:
        """Calcule le montant total, avec pénalité de retard éventuelle (bonus)."""
        jours = self.nb_jours_prevus()
        tarif = self.vehicule.calculer_tarif_jour()
        multiplicateur = MULTIPLICATEUR_CATEGORIE[self.categorie_client]
        montant = jours * tarif * multiplicateur

        if self.date_fin_reelle and self.date_fin_reelle > self.date_fin_prevue:
            retard = (self.date_fin_reelle - self.date_fin_prevue).days
            montant += retard * PENALITE_PAR_JOUR_DE_RETARD
            logger.warning(
                "Retard de %d jour(s) pour la location #%d : pénalité appliquée",
                retard, self.id_location,
            )

        self.montant = round(montant, 2)
        return self.montant


class GestionnaireLocations:
    """Gère le cycle de vie complet des locations (réservation -> clôture)."""

    def __init__(self) -> None:
        self._locations: List[Location] = []
        self._compteur = 1

    def reserver(
        self, vehicule: VehiculeBase, client_nom: str, categorie_client: CategorieClient,
        date_debut: date, date_fin_prevue: date,
    ) -> Location:
        """Crée une réservation si le véhicule est disponible."""
        if vehicule.statut != StatutVehicule.DISPONIBLE:
            raise VehiculeIndisponibleError(
                f"Le véhicule {vehicule.immatriculation} n'est pas disponible "
                f"(statut actuel : {vehicule.statut.value})."
            )
        if date_fin_prevue <= date_debut:
            raise DonneeInvalideError("La date de fin prévue doit être postérieure à la date de début.")

        location = Location(self._compteur, vehicule, client_nom, categorie_client, date_debut, date_fin_prevue)
        self._compteur += 1
        vehicule.changer_statut(StatutVehicule.LOUE)
        location.statut = "en_cours"
        self._locations.append(location)
        logger.info("Réservation créée : location #%d pour %s", location.id_location, client_nom)
        return location

    def cloturer(self, id_location: int, date_retour: date) -> Location:
        """Clôture une location : calcule le montant final et libère le véhicule."""
        location = self._trouver(id_location)
        location.date_fin_reelle = date_retour
        location.statut = "cloturee"
        location.calculer_montant()
        location.vehicule.changer_statut(StatutVehicule.DISPONIBLE)
        logger.info("Location #%d clôturée, montant total : %.2f FCFA", id_location, location.montant)
        return location

    def _trouver(self, id_location: int) -> Location:
        for location in self._locations:
            if location.id_location == id_location:
                return location
        raise DonneeInvalideError(f"Location introuvable : {id_location}")

    @property
    def locations(self) -> List[Location]:
        return list(self._locations)

    def exporter_csv(self, chemin: str, statut: Optional[str] = None) -> None:
        """Exporte les contrats de location (filtrés par statut si précisé) en CSV."""
        locations = self._locations if statut is None else [
            l for l in self._locations if l.statut == statut
        ]
        with open(chemin, "w", newline="", encoding="utf-8") as fichier:
            writer = csv.writer(fichier)
            writer.writerow([
                "id", "immatriculation", "client", "categorie_client",
                "date_debut", "date_fin_prevue", "date_fin_reelle", "statut", "montant",
            ])
            for location in locations:
                writer.writerow([
                    location.id_location,
                    location.vehicule.immatriculation,
                    location.client_nom,
                    location.categorie_client.value,
                    location.date_debut.isoformat(),
                    location.date_fin_prevue.isoformat(),
                    location.date_fin_reelle.isoformat() if location.date_fin_reelle else "",
                    location.statut,
                    location.montant,
                ])
        logger.info("Export CSV des locations vers %s (%d lignes)", chemin, len(locations))
