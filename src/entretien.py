"""Modélise une intervention d'entretien sur un véhicule.

Un objet Entretien est toujours créé et possédé par un Vehicule
(relation de composition : son cycle de vie est lié à celui du véhicule).
"""

from dataclasses import dataclass
from datetime import date


@dataclass
class Entretien:
    """Une intervention d'entretien effectuée sur un véhicule."""

    date_entretien: date
    type_intervention: str
    cout: float
    kilometrage_au_moment: int

    def to_dict(self) -> dict:
        """Sérialise l'entretien en dictionnaire (pour export JSON)."""
        return {
            "date_entretien": self.date_entretien.isoformat(),
            "type_intervention": self.type_intervention,
            "cout": self.cout,
            "kilometrage_au_moment": self.kilometrage_au_moment,
        }

    @staticmethod
    def from_dict(data: dict) -> "Entretien":
        """Reconstruit un Entretien depuis un dictionnaire (import JSON)."""
        return Entretien(
            date_entretien=date.fromisoformat(data["date_entretien"]),
            type_intervention=data["type_intervention"],
            cout=data["cout"],
            kilometrage_au_moment=data["kilometrage_au_moment"],
        )
