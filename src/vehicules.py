"""Hiérarchie de classes représentant les véhicules de la flotte.

VehiculeBase est une classe abstraite (ABC) qui impose un contrat via
calculer_tarif_jour() et necessite_entretien(). Voiture, Utilitaire et Moto
en héritent avec leurs propres règles tarifaires et d'entretien.
"""

import logging
from abc import ABC, abstractmethod
from typing import List

from .entretien import Entretien
from .enums import StatutVehicule
from .exceptions import DonneeInvalideError

logger = logging.getLogger(__name__)

SEUIL_KM_ENTRETIEN = 10_000  # kilométrage déclenchant un besoin d'entretien


class VehiculeBase(ABC):
    """Classe abstraite commune à tous les véhicules de la flotte."""

    def __init__(self, immatriculation: str, marque: str, modele: str, kilometrage: int = 0) -> None:
        if not immatriculation:
            raise DonneeInvalideError("L'immatriculation ne peut pas être vide.")
        if kilometrage < 0:
            raise DonneeInvalideError("Le kilométrage ne peut pas être négatif.")

        self.immatriculation = immatriculation
        self.marque = marque
        self.modele = modele
        self.kilometrage = kilometrage
        self.statut = StatutVehicule.DISPONIBLE
        # Composition : le véhicule crée et possède son propre historique d'entretien.
        self._historique_entretien: List[Entretien] = []

    @abstractmethod
    def calculer_tarif_jour(self) -> float:
        """Retourne le tarif de location journalier de base, en FCFA."""
        raise NotImplementedError

    @abstractmethod
    def necessite_entretien(self) -> bool:
        """Indique si le véhicule doit passer un entretien."""
        raise NotImplementedError

    def ajouter_entretien(self, entretien: Entretien) -> None:
        """Enregistre un nouvel entretien pour ce véhicule (composition)."""
        self._historique_entretien.append(entretien)
        logger.info("Entretien ajouté pour %s : %s", self.immatriculation, entretien.type_intervention)

    @property
    def historique_entretien(self) -> List[Entretien]:
        """Copie défensive de l'historique d'entretien."""
        return list(self._historique_entretien)

    def km_depuis_dernier_entretien(self) -> int:
        """Calcule le kilométrage parcouru depuis le dernier entretien connu."""
        if not self._historique_entretien:
            return self.kilometrage
        dernier = self._historique_entretien[-1]
        return self.kilometrage - dernier.kilometrage_au_moment

    def changer_statut(self, nouveau_statut: StatutVehicule) -> None:
        """Change le statut du véhicule et journalise la transition."""
        logger.info(
            "Véhicule %s : statut %s -> %s",
            self.immatriculation, self.statut.value, nouveau_statut.value,
        )
        self.statut = nouveau_statut

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}({self.immatriculation}, "
            f"{self.marque} {self.modele}, statut={self.statut.value})"
        )


class Voiture(VehiculeBase):
    """Voiture particulière, avec une catégorie économique ou premium."""

    def __init__(
        self, immatriculation: str, marque: str, modele: str,
        nb_places: int, categorie: str = "economique", kilometrage: int = 0,
    ) -> None:
        super().__init__(immatriculation, marque, modele, kilometrage)
        if nb_places <= 0:
            raise DonneeInvalideError("Le nombre de places doit être positif.")
        self.nb_places = nb_places
        self.categorie = categorie

    def calculer_tarif_jour(self) -> float:
        return 25_000.0 if self.categorie == "premium" else 15_000.0

    def necessite_entretien(self) -> bool:
        return self.km_depuis_dernier_entretien() >= SEUIL_KM_ENTRETIEN


class Utilitaire(VehiculeBase):
    """Véhicule utilitaire, tarifé notamment selon sa charge utile."""

    def __init__(
        self, immatriculation: str, marque: str, modele: str,
        charge_utile_kg: float, kilometrage: int = 0,
    ) -> None:
        super().__init__(immatriculation, marque, modele, kilometrage)
        if charge_utile_kg <= 0:
            raise DonneeInvalideError("La charge utile doit être positive.")
        self.charge_utile_kg = charge_utile_kg

    def calculer_tarif_jour(self) -> float:
        return 20_000.0 + (self.charge_utile_kg / 1000) * 2_000.0

    def necessite_entretien(self) -> bool:
        # Les utilitaires sont plus sollicités : seuil d'entretien plus bas.
        return self.km_depuis_dernier_entretien() >= SEUIL_KM_ENTRETIEN * 0.7


class Moto(VehiculeBase):
    """Moto, tarifée selon sa cylindrée."""

    def __init__(
        self, immatriculation: str, marque: str, modele: str,
        cylindree: int, kilometrage: int = 0,
    ) -> None:
        super().__init__(immatriculation, marque, modele, kilometrage)
        if cylindree <= 0:
            raise DonneeInvalideError("La cylindrée doit être positive.")
        self.cylindree = cylindree

    def calculer_tarif_jour(self) -> float:
        return 8_000.0 if self.cylindree <= 125 else 12_000.0

    def necessite_entretien(self) -> bool:
        return self.km_depuis_dernier_entretien() >= SEUIL_KM_ENTRETIEN * 0.5
