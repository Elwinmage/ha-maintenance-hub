<p align="center">
  <img src="../../custom_components/maintenance_hub/brand/logo.png" alt="Maintenance Hub" width="420">
</p>

# Maintenance Hub
> <a href="https://elwinmage.github.io/elwintech/it/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Fa parte di [**ElwinTech**](https://elwinmage.github.io/elwintech/it/) — tutta la casa in Home Assistant, con la sua vista 3D animata: edificio, acqua, acquario, manutenzione e infrastruttura.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/commits/main)
[![ruff](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/main.yml?branch=main&style=flat-square&label=ruff)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![hassfest + HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/hass_and_hacs.yml?branch=main&style=flat-square&label=hassfest%20%2B%20HACS)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/hass_and_hacs.yml)
[![Coverage](../../badges/coverage.svg)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Lingue disponibili:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Tenere traccia della manutenzione periodica della casa in Home Assistant —
piscina, riscaldamento, climatizzazione, elettrodomestici, giardino — e vedere
tutto in un'unica scheda.

> L'interfaccia dell'integrazione e il catalogo esistono in inglese e in
> francese. I nomi dei menu e delle entità sono citati qui in inglese, così
> come compaiono.

- **Luoghi → dispositivi → attività**: casa principale, casa delle vacanze,
  piscina…; ogni dispositivo è un dispositivo Home Assistant esistente oppure
  uno a cui si dà un nome.
- **Un catalogo di apparecchiature condiviso**: oltre cento attività pronte
  all'uso e una quarantina di tipi di apparecchiatura (pompa della piscina,
  cloratore a sale, pompa di calore per piscina, caldaia, climatizzatore,
  rilevatori di fumo, irrigazione…), in inglese e in francese, scaricati e
  tenuti aggiornati dall'integrazione.
- **A scorrimento o stagionale**: «ogni 2 settimane dall'ultima volta», oppure
  «ogni anno il 15 ottobre» (messa a riposo invernale, manutenzione della
  caldaia…).
- **Obblighi di legge** segnalati (manutenzione della caldaia, pulizia della
  canna fumaria, manutenzione della pompa di calore / del climatizzatore…).
- **Un sensore per attività**: il suo stato è la scadenza, quindi un semplice
  trigger `time` scatta su di esso.
- **Un elenco di cose da fare per luogo** con le attività in scadenza; spuntare
  una voce registra la manutenzione.
- **La scheda arriva con l'integrazione**: nulla da aggiungere alle risorse
  della plancia. Mostra anche le attività dell'acquario di
  [ha-reefbeat-component](https://github.com/Elwinmage/ha-reefbeat-component),
  [ha-aquamedic-component](https://github.com/Elwinmage/ha-aquamedic-component)
  e [reef_maintenance](https://github.com/Elwinmage/ha-reef-maintenance-component).

<p align="center">
  <img src="../images/card.png" alt="La scheda Maintenance Hub: le attività raggruppate per luogo e per dispositivo, con dati dimostrativi" width="548">
</p>

## Installazione

HACS → ⋮ → *Custom repositories* → `https://github.com/Elwinmage/ha-maintenance-hub`,
categoria **Integration**. Installare, riavviare Home Assistant, poi
*Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Maintenance Hub*.

## Configurazione

1. **Creare un luogo** (una voce di integrazione per luogo).
2. **Configurare** la voce → *Add a device*:
   - scegliere un dispositivo Home Assistant esistente, oppure digitare un nome;
   - scegliere, se si vuole, un tipo di apparecchiatura dal catalogo: le sue
     attività sono preselezionate. Le due liste sono raggruppate come il
     catalogo, *Pool › Pool pump › Pre-filter basket*;
   - spuntare attività del catalogo e/o digitare le proprie, una per campo:
     `Grease the shaft` (ogni mese) oppure `Grease the shaft ; 6 ; months`.
3. Regolare le frequenze dalla scheda (icona del calendario su ogni riga).

## Scheda

```yaml
type: custom:maintenance-hub-card
title: Maintenance          # facoltativo
locations: []               # identificativi o nomi delle voci, vuoto = tutti i luoghi
include_reef: true          # mostrare anche le attività dell'acquario
reef_location: Aquarium     # nome del gruppo acquario
sort: device                # device | due
hide_ok: false
hide_muted: false
show_reset: true
show_notify: true
show_interval: true
```

Tutto è disponibile dall'editor visuale.

## Servizi

| Servizio | Campi |
|---|---|
| `maintenance_hub.reset` | `entity_id`, `last_reset` (facoltativo) |
| `maintenance_hub.set_frequency` | `entity_id`, `unit` (days, weeks, months, years), `value`, `anchor` (`MM-DD`, solo anni, vuoto per cancellarlo) |
| `maintenance_hub.set_notify` | `entity_id`, `notify` |

Esempio, da un tag NFC incollato sulla pompa della piscina:

```yaml
action: maintenance_hub.reset
target:
  entity_id: sensor.pool_pump_clean_pump_pre_filter_basket
```

## Il catalogo delle apparecchiature

Le attività e i tipi di apparecchiatura provengono dalla sezione `equipment` di
[reeftech-catalog](https://github.com/Elwinmage/reeftech-catalog), scaricata
dall'integrazione e condivisa con tutte le altre integrazioni che la leggono
(`reef_maintenance`, `redsea`): un solo download per tutti, e un aggiornamento
visto da tutti. Prima del primo download, e offline, si usa la copia fornita
con l'integrazione.

Un luogo porta le entità del catalogo: *Equipment catalog* (aggiornamento
disponibile), *Automatic catalog updates* (interruttore) e *Update catalog now*
(pulsante).

**Aggiungere un'attività o un tipo di apparecchiatura** si fa con
[catalog-editor](https://github.com/Elwinmage/catalog-editor): li scrive nel
livello utente condiviso, dove vengono presi in conto subito, e propone di
sottoporli al catalogo con una pull request.

Un proprio `maintenance_hub/catalog.json` non viene più letto (le versioni
precedenti al catalogo condiviso ne avevano uno); spostare le sue attività
nell'editor.

## Sviluppo

- Integrazione: `pytest` (copertura al 100 %), `ruff`, `pyright`.
- Scheda: `frontend/` (Lit + [ha-maintenance-ui](https://github.com/Elwinmage/ha-maintenance-ui)).
  `npm run build` scrive il bundle in
  `custom_components/maintenance_hub/frontend/`, che è versionato.
- Progettazione: [doc/SPEC.md](../../doc/SPEC.md).
