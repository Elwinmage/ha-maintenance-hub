<p align="center">
  <img src="../../custom_components/maintenance_hub/brand/logo.png" alt="Maintenance Hub" width="420">
</p>

# Maintenance Hub
> <a href="https://elwinmage.github.io/elwintech/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Fait partie d'[**ElwinTech**](https://elwinmage.github.io/elwintech/) — toute la maison dans Home Assistant, avec sa vue 3D animée : bâtiment, eau, aquarium, entretien et infrastructure.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/commits/main)
[![ruff](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/main.yml?branch=main&style=flat-square&label=ruff)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![hassfest + HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/hass_and_hacs.yml?branch=main&style=flat-square&label=hassfest%20%2B%20HACS)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/hass_and_hacs.yml)
[![Coverage](../../badges/coverage.svg)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Langues disponibles :**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Suivez l'entretien récurrent de votre maison dans Home Assistant — piscine,
chauffage, climatisation, électroménager, jardin — et voyez tout dans une seule
carte.

- **Emplacements → appareils → tâches** : maison principale, maison de
  vacances, piscine… ; chaque appareil est un appareil Home Assistant existant
  ou un appareil que vous nommez vous-même.
- **Un catalogue d'équipements partagé** : plus d'une centaine de tâches
  prêtes à l'emploi et une quarantaine de types d'équipement (pompe de piscine,
  électrolyseur, pompe à chaleur de piscine, chaudière, climatiseur, détecteurs
  de fumée, arrosage…), en anglais et en français, téléchargés et tenus à jour
  par l'intégration.
- **Glissant ou saisonnier** : « toutes les 2 semaines depuis la dernière
  fois », ou « chaque année le 15 octobre » (hivernage, entretien de
  chaudière…).
- **Obligations réglementaires** signalées (entretien de chaudière, ramonage,
  entretien de pompe à chaleur / climatisation…).
- **Un capteur par tâche** : son état est l'échéance, donc un simple
  déclencheur `time` se déclenche dessus.
- **Une liste de tâches par emplacement** avec les tâches bientôt dues ; cocher
  un élément enregistre l'entretien.
- **La carte est fournie avec l'intégration** : rien à ajouter aux ressources
  de votre tableau de bord. Elle montre aussi les tâches d'aquarium de
  [ha-reefbeat-component](https://github.com/Elwinmage/ha-reefbeat-component),
  [ha-aquamedic-component](https://github.com/Elwinmage/ha-aquamedic-component)
  et [reef_maintenance](https://github.com/Elwinmage/ha-reef-maintenance-component).

<p align="center">
  <img src="../images/card_fr.png" alt="La carte Maintenance Hub : les tâches regroupées par emplacement et par appareil, avec des données de démonstration" width="548">
</p>

## Installation

HACS → ⋮ → *Dépôts personnalisés* → `https://github.com/Elwinmage/ha-maintenance-hub`,
catégorie **Intégration**. Installer, redémarrer Home Assistant, puis
*Paramètres → Appareils et services → Ajouter une intégration → Maintenance Hub*.

## Configuration

1. **Créer un emplacement** (une entrée d'intégration par emplacement).
2. **Configurer** l'entrée → *Ajouter un appareil* :
   - choisir un appareil Home Assistant existant, ou saisir un nom ;
   - choisir éventuellement un type d'équipement dans le catalogue : ses tâches
     sont présélectionnées. Les deux listes sont regroupées comme le catalogue,
     *Piscine › Pompe de piscine › Panier de préfiltre* ;
   - cocher des tâches du catalogue et/ou saisir les vôtres, une par champ :
     `Graisser l'arbre` (tous les mois) ou `Graisser l'arbre ; 6 ; months`.
3. Ajuster les fréquences depuis la carte (icône de calendrier sur chaque ligne).

## Carte

```yaml
type: custom:maintenance-hub-card
title: Maintenance          # optionnel
locations: []               # identifiants ou noms d'entrée, vide = tous les emplacements
include_reef: true          # montrer aussi les tâches d'aquarium
reef_location: Aquarium     # nom du groupe aquarium
sort: device                # device | due
hide_ok: false
hide_muted: false
show_reset: true
show_notify: true
show_interval: true
```

Tout est accessible depuis l'éditeur visuel.

## Services

| Service | Champs |
|---|---|
| `maintenance_hub.reset` | `entity_id`, `last_reset` (optionnel) |
| `maintenance_hub.set_frequency` | `entity_id`, `unit` (days, weeks, months, years), `value`, `anchor` (`MM-DD`, années seulement, vide pour l'effacer) |
| `maintenance_hub.set_notify` | `entity_id`, `notify` |

Exemple, depuis une étiquette NFC collée sur la pompe de piscine :

```yaml
action: maintenance_hub.reset
target:
  entity_id: sensor.pool_pump_clean_pump_pre_filter_basket
```

## Le catalogue d'équipements

Les tâches et les types d'équipement viennent de la section `equipment` de
[reeftech-catalog](https://github.com/Elwinmage/reeftech-catalog), téléchargée
par l'intégration et partagée avec toutes les autres intégrations qui la lisent
(`reef_maintenance`, `redsea`) : un seul téléchargement pour tout le monde, et
une mise à jour vue par tous. Avant le premier téléchargement, et hors ligne,
c'est la copie livrée avec l'intégration qui est utilisée.

Un emplacement porte les entités du catalogue : *Equipment catalog* (mise à
jour disponible), *Mise à jour automatique du catalogue* (interrupteur) et
*Mettre à jour le catalogue* (bouton).

**Ajouter une tâche ou un type d'équipement** se fait avec
[catalog-editor](https://github.com/Elwinmage/catalog-editor) : il les écrit
dans la couche utilisateur partagée, où ils sont pris en compte aussitôt, et
propose de les soumettre au catalogue par une pull request.

Un `maintenance_hub/catalog.json` personnel n'est plus lu (les versions d'avant
le catalogue partagé en avaient un) ; déplacez ses tâches dans l'éditeur.

## Développement

- Intégration : `pytest` (100 % de couverture), `ruff`, `pyright`.
- Carte : `frontend/` (Lit + [ha-maintenance-ui](https://github.com/Elwinmage/ha-maintenance-ui)).
  `npm run build` écrit le bundle dans
  `custom_components/maintenance_hub/frontend/`, qui est versionné.
- Conception : [doc/SPEC.md](../../doc/SPEC.md).
