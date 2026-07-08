"""Exceptions personnalisées pour le domaine métier de la gestion de flotte."""


class VehiculeIndisponibleError(Exception):
    """Levée quand on tente de louer un véhicule qui n'est pas disponible."""


class DonneeInvalideError(Exception):
    """Levée quand une donnée fournie (par un utilisateur ou un fichier) est invalide."""
