# Gestion d'une flotte de véhicules en location

Projet de fin de semestre — POO & Persistance des données
ISI Dakar, L2 Réseaux Informatiques — Module Python (M. HAMANE), 2025-2026
**Sujet D**

## Description

Une société de location de véhicules gère une flotte hétérogène (voitures,
utilitaires, motos), des contrats de location, un suivi de maintenance, et
un besoin de connaître à tout moment la disponibilité de chaque véhicule.

Le projet implémente :

- Une hiérarchie orientée objet : `VehiculeBase` (classe abstraite) avec
  `Voiture`, `Utilitaire`, `Moto` en classes filles.
- Deux `Enum` : `StatutVehicule` et `CategorieClient`.
- Une relation d'**agrégation** : `Flotte` contient des `Vehicule` créés
  indépendamment.
- Une relation de **composition** : chaque `Vehicule` crée et possède son
  propre historique d'`Entretien`.
- La persistance des données en **JSON** (export/import de la flotte), en
  **CSV** (export des locations) et en **SQLite** (3 tables liées par clé
  étrangère : `vehicules`, `locations`, `entretiens`, avec 4 requêtes
  métier).
- Des exceptions personnalisées (`VehiculeIndisponibleError`,
  `DonneeInvalideError`), du logging, des type hints et des docstrings sur
  l'ensemble du code.

## Installation

Aucune dépendance externe n'est requise (bibliothèque standard uniquement).

```bash
git clone https://github.com/<pseudo>/gestion-flotte-location.git
cd gestion-flotte-location
python3 --version   # Python 3.10 ou supérieur recommandé
```

## Utilisation

Lancer le scénario de démonstration complet :

```bash
python3 main.py
```

Cela va :
1. Construire une flotte de 8 véhicules (3 voitures, 3 utilitaires, 2 motos).
2. Réserver puis clôturer une location (avec un cas de retard générant une
   pénalité, et un cas d'exception pour véhicule indisponible).
3. Exporter la flotte en JSON (`data/flotte.json`) puis la recharger.
4. Exporter les locations clôturées en CSV (`data/locations.csv`).
5. Synchroniser les données avec une base SQLite (`data/flotte.db`) et
   exécuter les 4 requêtes métier (véhicules disponibles à une date,
   chiffre d'affaires par catégorie, historique d'entretien par véhicule,
   top véhicules les plus loués).

Les logs sont écrits à la fois dans la console et dans `data/app.log`.

## Structure du projet

```
gestion-flotte-location/
├── main.py                    # Scénario de démonstration
├── requirements.txt
├── README.md
├── CONTRIBUTIONS.md
├── .gitignore
├── data/                      # Fichiers générés (JSON, CSV, SQLite, logs)
└── src/
    ├── __init__.py
    ├── enums.py                # StatutVehicule, CategorieClient
    ├── exceptions.py           # Exceptions personnalisées
    ├── entretien.py             # Classe Entretien (composition)
    ├── vehicules.py             # VehiculeBase (ABC), Voiture, Utilitaire, Moto
    ├── flotte.py                 # Flotte (agrégation) + persistance JSON
    ├── location.py               # Location, GestionnaireLocations + export CSV
    └── persistance_bdd.py        # Schéma SQLite + 4 requêtes métier
```

## Auteurs

- Mouhamed Diouf
- Papa Fara Mbodj
