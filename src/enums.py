"""Enumérations utilisées dans le domaine de la gestion de flotte."""

from enum import Enum


class StatutVehicule(Enum):
    """Statut courant d'un véhicule dans la flotte."""

    DISPONIBLE = "disponible"
    LOUE = "loue"
    EN_MAINTENANCE = "en_maintenance"
    HORS_SERVICE = "hors_service"


class CategorieClient(Enum):
    """Catégorie du client qui loue un véhicule (impacte le tarif)."""

    PARTICULIER = "particulier"
    ENTREPRISE = "entreprise"
    EVENEMENTIEL = "evenementiel"
