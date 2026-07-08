"""Classe Flotte : conteneur agrégeant des véhicules créés en dehors d'elle.

Contient également la persistance JSON de l'état complet de la flotte
(véhicules + historique d'entretien de chacun).
"""

import json
import logging
from typing import List

from .entretien import Entretien
from .enums import StatutVehicule
from .exceptions import DonneeInvalideError
from .vehicules import Moto, Utilitaire, VehiculeBase, Voiture

logger = logging.getLogger(__name__)


class Flotte:
    """Agrège une liste de véhicules créés indépendamment (agrégation)."""

    def __init__(self) -> None:
        self._vehicules: List[VehiculeBase] = []

    def ajouter_vehicule(self, vehicule: VehiculeBase) -> None:
        """Ajoute un véhicule déjà existant à la flotte."""
        if any(v.immatriculation == vehicule.immatriculation for v in self._vehicules):
            raise DonneeInvalideError(f"Immatriculation déjà présente dans la flotte : {vehicule.immatriculation}")
        self._vehicules.append(vehicule)
        logger.info("Véhicule ajouté à la flotte : %s", vehicule.immatriculation)

    @property
    def vehicules(self) -> List[VehiculeBase]:
        return list(self._vehicules)

    def trouver(self, immatriculation: str) -> VehiculeBase:
        """Recherche un véhicule par immatriculation."""
        for vehicule in self._vehicules:
            if vehicule.immatriculation == immatriculation:
                return vehicule
        raise DonneeInvalideError(f"Véhicule introuvable : {immatriculation}")

    def vehicules_disponibles(self) -> List[VehiculeBase]:
        """Retourne les véhicules actuellement disponibles."""
        return [v for v in self._vehicules if v.statut == StatutVehicule.DISPONIBLE]

    def vehicules_necessitant_entretien(self) -> List[VehiculeBase]:
        """Retourne les véhicules dont l'entretien est requis."""
        return [v for v in self._vehicules if v.necessite_entretien()]

    def rapport_disponibilite(self) -> dict:
        """Compte le nombre de véhicules par statut."""
        rapport = {statut.value: 0 for statut in StatutVehicule}
        for vehicule in self._vehicules:
            rapport[vehicule.statut.value] += 1
        return rapport

    def exporter_json(self, chemin: str) -> None:
        """Exporte l'état complet de la flotte (véhicules + entretiens) en JSON."""
        data = []
        for vehicule in self._vehicules:
            entree = {
                "type": vehicule.__class__.__name__,
                "immatriculation": vehicule.immatriculation,
                "marque": vehicule.marque,
                "modele": vehicule.modele,
                "kilometrage": vehicule.kilometrage,
                "statut": vehicule.statut.value,
                "historique_entretien": [e.to_dict() for e in vehicule.historique_entretien],
            }
            if isinstance(vehicule, Voiture):
                entree.update({"nb_places": vehicule.nb_places, "categorie": vehicule.categorie})
            elif isinstance(vehicule, Utilitaire):
                entree.update({"charge_utile_kg": vehicule.charge_utile_kg})
            elif isinstance(vehicule, Moto):
                entree.update({"cylindree": vehicule.cylindree})
            data.append(entree)

        with open(chemin, "w", encoding="utf-8") as fichier:
            json.dump(data, fichier, ensure_ascii=False, indent=2)
        logger.info("Flotte exportée vers %s (%d véhicules)", chemin, len(data))

    @classmethod
    def importer_json(cls, chemin: str) -> "Flotte":
        """Reconstruit une Flotte complète depuis un export JSON."""
        flotte = cls()
        with open(chemin, "r", encoding="utf-8") as fichier:
            data = json.load(fichier)

        for entree in data:
            type_vehicule = entree["type"]
            if type_vehicule == "Voiture":
                vehicule: VehiculeBase = Voiture(
                    entree["immatriculation"], entree["marque"], entree["modele"],
                    entree["nb_places"], entree.get("categorie", "economique"), entree["kilometrage"],
                )
            elif type_vehicule == "Utilitaire":
                vehicule = Utilitaire(
                    entree["immatriculation"], entree["marque"], entree["modele"],
                    entree["charge_utile_kg"], entree["kilometrage"],
                )
            elif type_vehicule == "Moto":
                vehicule = Moto(
                    entree["immatriculation"], entree["marque"], entree["modele"],
                    entree["cylindree"], entree["kilometrage"],
                )
            else:
                raise DonneeInvalideError(f"Type de véhicule inconnu dans le JSON : {type_vehicule}")

            vehicule.statut = StatutVehicule(entree["statut"])
            for entretien_data in entree.get("historique_entretien", []):
                vehicule.ajouter_entretien(Entretien.from_dict(entretien_data))
            flotte.ajouter_vehicule(vehicule)

        logger.info("Flotte importée depuis %s (%d véhicules)", chemin, len(flotte.vehicules))
        return flotte
