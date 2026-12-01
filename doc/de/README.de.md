<p align="center">
  <img src="../../custom_components/maintenance_hub/brand/logo.png" alt="Maintenance Hub" width="420">
</p>

# Maintenance Hub
> <a href="https://elwinmage.github.io/elwintech/de/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Teil von [**ElwinTech**](https://elwinmage.github.io/elwintech/de/) — das ganze Haus in Home Assistant, mit seiner animierten 3D-Ansicht: Gebäude, Wasser, Aquarium, Wartung und Infrastruktur.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/commits/main)
[![ruff](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/main.yml?branch=main&style=flat-square&label=ruff)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![hassfest + HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/hass_and_hacs.yml?branch=main&style=flat-square&label=hassfest%20%2B%20HACS)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/hass_and_hacs.yml)
[![Coverage](../../badges/coverage.svg)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Verfügbare Sprachen:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Behalten Sie die wiederkehrende Wartung Ihres Zuhauses in Home Assistant im
Blick — Pool, Heizung, Klimaanlage, Haushaltsgeräte, Garten — und sehen Sie
alles in einer einzigen Karte.

> Die Oberfläche der Integration und der Katalog liegen auf Englisch und
> Französisch vor. Menü- und Entitätsnamen stehen hier auf Englisch, so wie sie
> angezeigt werden.

- **Standorte → Geräte → Aufgaben**: Hauptwohnsitz, Ferienhaus, Pool…; jedes
  Gerät ist ein vorhandenes Home-Assistant-Gerät oder eines, das Sie selbst
  benennen.
- **Ein gemeinsamer Gerätekatalog**: über hundert fertige Aufgaben und rund
  vierzig Gerätearten (Poolpumpe, Salzelektrolyse, Pool-Wärmepumpe, Heizkessel,
  Klimaanlage, Rauchmelder, Bewässerung…), auf Englisch und Französisch, von
  der Integration heruntergeladen und aktuell gehalten.
- **Gleitend oder saisonal**: „alle 2 Wochen seit dem letzten Mal“ oder „jedes
  Jahr am 15. Oktober“ (Einwintern, Heizungswartung…).
- **Gesetzliche Pflichten** sind gekennzeichnet (Heizungswartung,
  Schornsteinfeger, Wartung von Wärmepumpe / Klimaanlage…).
- **Ein Sensor je Aufgabe**: Sein Zustand ist der Fälligkeitstermin, ein
  einfacher `time`-Auslöser reagiert also darauf.
- **Eine To-do-Liste je Standort** mit den bald fälligen Aufgaben; das Abhaken
  eines Eintrags erfasst die Wartung.
- **Die Karte wird mit der Integration geliefert**: Den Ressourcen Ihres
  Dashboards muss nichts hinzugefügt werden. Sie zeigt auch die
  Aquarienaufgaben von
  [ha-reefbeat-component](https://github.com/Elwinmage/ha-reefbeat-component),
  [ha-aquamedic-component](https://github.com/Elwinmage/ha-aquamedic-component)
  und [reef_maintenance](https://github.com/Elwinmage/ha-reef-maintenance-component).

<p align="center">
  <img src="../images/card.png" alt="Die Maintenance-Hub-Karte: Aufgaben nach Standort und Gerät gruppiert, mit Demonstrationsdaten" width="548">
</p>

## Installation

HACS → ⋮ → *Custom repositories* → `https://github.com/Elwinmage/ha-maintenance-hub`,
Kategorie **Integration**. Installieren, Home Assistant neu starten, dann
*Einstellungen → Geräte & Dienste → Integration hinzufügen → Maintenance Hub*.

## Konfiguration

1. **Einen Standort anlegen** (ein Integrationseintrag je Standort).
2. Den Eintrag **konfigurieren** → *Add a device*:
   - ein vorhandenes Home-Assistant-Gerät wählen oder einen Namen eingeben;
   - optional eine Geräteart aus dem Katalog wählen: Ihre Aufgaben sind dann
     vorausgewählt. Beide Listen sind wie der Katalog gruppiert, *Pool › Pool
     pump › Pre-filter basket*;
   - Katalogaufgaben ankreuzen und/oder eigene eingeben, eine je Feld:
     `Grease the shaft` (jeden Monat) oder `Grease the shaft ; 6 ; months`.
3. Die Intervalle in der Karte anpassen (Kalendersymbol in jeder Zeile).

## Karte

```yaml
type: custom:maintenance-hub-card
title: Maintenance          # optional
locations: []               # IDs oder Namen der Einträge, leer = alle Standorte
include_reef: true          # auch die Aquarienaufgaben zeigen
reef_location: Aquarium     # Name der Aquariengruppe
sort: device                # device | due
hide_ok: false
hide_muted: false
show_reset: true
show_notify: true
show_interval: true
```

Alles ist im visuellen Editor verfügbar.

## Dienste

| Dienst | Felder |
|---|---|
| `maintenance_hub.reset` | `entity_id`, `last_reset` (optional) |
| `maintenance_hub.set_frequency` | `entity_id`, `unit` (days, weeks, months, years), `value`, `anchor` (`MM-DD`, nur bei Jahren, leer zum Löschen) |
| `maintenance_hub.set_notify` | `entity_id`, `notify` |

Beispiel, von einem NFC-Tag, das auf der Poolpumpe klebt:

```yaml
action: maintenance_hub.reset
target:
  entity_id: sensor.pool_pump_clean_pump_pre_filter_basket
```

## Der Gerätekatalog

Die Aufgaben und die Gerätearten stammen aus dem Abschnitt `equipment` von
[reeftech-catalog](https://github.com/Elwinmage/reeftech-catalog), den die
Integration herunterlädt und mit allen anderen Integrationen teilt, die ihn
lesen (`reef_maintenance`, `redsea`): ein Download für alle, und eine
Aktualisierung, die alle sehen. Vor dem ersten Download und offline wird
stattdessen die mit der Integration gelieferte Kopie verwendet.

Ein Standort trägt die Entitäten des Katalogs: *Equipment catalog*
(Aktualisierung verfügbar), *Automatic catalog updates* (Schalter) und
*Update catalog now* (Schaltfläche).

**Eine Aufgabe oder eine Geräteart hinzufügen** geht mit
[catalog-editor](https://github.com/Elwinmage/catalog-editor): Er schreibt sie
in die gemeinsame Benutzerebene, wo sie sofort berücksichtigt werden, und
bietet an, sie dem Katalog per Pull Request vorzuschlagen.

Eine eigene `maintenance_hub/catalog.json` wird nicht mehr gelesen (die
Versionen vor dem gemeinsamen Katalog hatten eine); verschieben Sie deren
Aufgaben in den Editor.

## Entwicklung

- Integration: `pytest` (100 % Abdeckung), `ruff`, `pyright`.
- Karte: `frontend/` (Lit + [ha-maintenance-ui](https://github.com/Elwinmage/ha-maintenance-ui)).
  `npm run build` schreibt das Bundle nach
  `custom_components/maintenance_hub/frontend/`, das versioniert ist.
- Entwurf: [doc/SPEC.md](../../doc/SPEC.md).
