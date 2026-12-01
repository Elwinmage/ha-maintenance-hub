<p align="center">
  <img src="../../custom_components/maintenance_hub/brand/logo.png" alt="Maintenance Hub" width="420">
</p>

# Maintenance Hub
> <a href="https://elwinmage.github.io/elwintech/nl/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Onderdeel van [**ElwinTech**](https://elwinmage.github.io/elwintech/nl/) — het hele huis in Home Assistant, met zijn geanimeerde 3D-weergave: gebouw, water, aquarium, onderhoud en infrastructuur.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/commits/main)
[![ruff](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/main.yml?branch=main&style=flat-square&label=ruff)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![hassfest + HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/hass_and_hacs.yml?branch=main&style=flat-square&label=hassfest%20%2B%20HACS)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/hass_and_hacs.yml)
[![Coverage](../../badges/coverage.svg)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Beschikbare talen:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](README.nl.md)

Volg het terugkerende onderhoud van je huis in Home Assistant — zwembad,
verwarming, airco, huishoudtoestellen, tuin — en zie alles in één kaart.

> De interface van de integratie en de catalogus bestaan in het Engels en het
> Frans. De namen van menu's en entiteiten staan hier in het Engels, zoals ze
> verschijnen.

- **Locaties → apparaten → taken**: hoofdwoning, vakantiehuis, zwembad…; elk
  apparaat is een bestaand Home Assistant-apparaat of een apparaat dat je zelf
  een naam geeft.
- **Een gedeelde apparatuurcatalogus**: meer dan honderd kant-en-klare taken en
  een veertigtal soorten apparatuur (zwembadpomp, zoutelektrolyse,
  zwembadwarmtepomp, cv-ketel, airco, rookmelders, beregening…), in het Engels
  en het Frans, gedownload en actueel gehouden door de integratie.
- **Doorlopend of seizoensgebonden**: "elke 2 weken sinds de vorige keer", of
  "elk jaar op 15 oktober" (winterklaar maken, ketelonderhoud…).
- **Wettelijke verplichtingen** zijn gemarkeerd (ketelonderhoud,
  schoorsteenvegen, onderhoud van warmtepomp / airco…).
- **Eén sensor per taak**: zijn toestand is de vervaldatum, dus een gewone
  `time`-trigger gaat erop af.
- **Eén takenlijst per locatie** met de taken die binnenkort vervallen; een
  item afvinken legt het onderhoud vast.
- **De kaart wordt met de integratie meegeleverd**: je hoeft niets toe te
  voegen aan de bronnen van je dashboard. Ze toont ook de aquariumtaken van
  [ha-reefbeat-component](https://github.com/Elwinmage/ha-reefbeat-component),
  [ha-aquamedic-component](https://github.com/Elwinmage/ha-aquamedic-component)
  en [reef_maintenance](https://github.com/Elwinmage/ha-reef-maintenance-component).

<p align="center">
  <img src="../images/card.png" alt="De Maintenance Hub-kaart: taken gegroepeerd per locatie en per apparaat, met demonstratiegegevens" width="548">
</p>

## Installatie

HACS → ⋮ → *Custom repositories* → `https://github.com/Elwinmage/ha-maintenance-hub`,
categorie **Integration**. Installeer, herstart Home Assistant, en daarna
*Instellingen → Apparaten en diensten → Integratie toevoegen → Maintenance Hub*.

## Configuratie

1. **Maak een locatie aan** (één integratie-item per locatie).
2. **Configureer** het item → *Add a device*:
   - kies een bestaand Home Assistant-apparaat, of typ een naam;
   - kies eventueel een soort apparatuur uit de catalogus: de taken ervan zijn
     dan voorgeselecteerd. Beide lijsten zijn gegroepeerd zoals de catalogus,
     *Pool › Pool pump › Pre-filter basket*;
   - vink catalogustaken aan en/of typ je eigen taken, één per veld:
     `Grease the shaft` (elke maand) of `Grease the shaft ; 6 ; months`.
3. Pas de frequenties aan vanuit de kaart (kalenderpictogram op elke rij).

## Kaart

```yaml
type: custom:maintenance-hub-card
title: Maintenance          # optioneel
locations: []               # id's of namen van items, leeg = alle locaties
include_reef: true          # toon ook de aquariumtaken
reef_location: Aquarium     # naam van de aquariumgroep
sort: device                # device | due
hide_ok: false
hide_muted: false
show_reset: true
show_notify: true
show_interval: true
```

Alles is beschikbaar in de visuele editor.

## Services

| Service | Velden |
|---|---|
| `maintenance_hub.reset` | `entity_id`, `last_reset` (optioneel) |
| `maintenance_hub.set_frequency` | `entity_id`, `unit` (days, weeks, months, years), `value`, `anchor` (`MM-DD`, alleen bij jaren, leeg om te wissen) |
| `maintenance_hub.set_notify` | `entity_id`, `notify` |

Voorbeeld, vanaf een NFC-tag die op de zwembadpomp is geplakt:

```yaml
action: maintenance_hub.reset
target:
  entity_id: sensor.pool_pump_clean_pump_pre_filter_basket
```

## De apparatuurcatalogus

De taken en de soorten apparatuur komen uit de sectie `equipment` van
[reeftech-catalog](https://github.com/Elwinmage/reeftech-catalog), die de
integratie downloadt en deelt met elke andere integratie die ze leest
(`reef_maintenance`, `redsea`): één download voor iedereen, en een update die
iedereen ziet. Vóór de eerste download, en offline, wordt de kopie gebruikt die
met de integratie is meegeleverd.

Eén locatie draagt de entiteiten van de catalogus: *Equipment catalog* (update
beschikbaar), *Automatic catalog updates* (schakelaar) en *Update catalog now*
(knop).

**Een taak of een soort apparatuur toevoegen** doe je met
[catalog-editor](https://github.com/Elwinmage/catalog-editor): die schrijft ze
in de gedeelde gebruikerslaag, waar ze meteen worden opgepikt, en biedt aan ze
via een pull request aan de catalogus voor te stellen.

Een eigen `maintenance_hub/catalog.json` wordt niet meer gelezen (de versies
van vóór de gedeelde catalogus hadden er een); verplaats de taken ervan naar de
editor.

## Ontwikkeling

- Integratie: `pytest` (100 % dekking), `ruff`, `pyright`.
- Kaart: `frontend/` (Lit + [ha-maintenance-ui](https://github.com/Elwinmage/ha-maintenance-ui)).
  `npm run build` schrijft de bundel naar
  `custom_components/maintenance_hub/frontend/`, die is ingecheckt.
- Ontwerp: [doc/SPEC.md](../../doc/SPEC.md).
