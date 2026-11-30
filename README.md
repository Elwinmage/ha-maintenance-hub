# Maintenance Hub

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![Ruff](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml/badge.svg)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![HA and HACS](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/hass_and_hacs.yml/badge.svg)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/hass_and_hacs.yml)
![Coverage](badges/coverage.svg)

Track the recurring maintenance of your home in Home Assistant — pool, heating,
air conditioning, appliances, garden — and see it all in one card.

- **Locations → devices → tasks**: main house, holiday home, pool…; each device
  is an existing Home Assistant device or one you name yourself.
- **A shared equipment catalog**: over a hundred ready-made tasks and some
  forty kinds of equipment (pool pump, salt chlorinator, pool heat pump,
  boiler, air conditioner, smoke detectors, irrigation…), in English and
  French, downloaded and kept up to date by the integration.
- **Rolling or seasonal**: "every 2 weeks since last time", or "every year on
  October 15" (winterizing, boiler service…).
- **Regulatory obligations** flagged (boiler service, chimney sweeping, heat
  pump / AC service…).
- **One sensor per task**: its state is the deadline, so a plain `time`
  trigger fires on it.
- **One to-do list per location** with the tasks due soon; ticking an item
  records the maintenance.
- **The card comes with the integration**: nothing to add to your dashboard
  resources. It also shows the aquarium tasks of
  [ha-reefbeat-component](https://github.com/Elwinmage/ha-reefbeat-component),
  [ha-aquamedic-component](https://github.com/Elwinmage/ha-aquamedic-component)
  and [reef_maintenance](https://github.com/Elwinmage/ha-reef-maintenance-component).

## Installation

HACS → ⋮ → *Custom repositories* → `https://github.com/Elwinmage/ha-maintenance-hub`,
category **Integration**. Install, restart Home Assistant, then
*Settings → Devices & services → Add integration → Maintenance Hub*.

## Configuration

1. **Create a location** (one integration entry per location).
2. **Configure** the entry → *Add a device*:
   - pick an existing Home Assistant device, or type a name;
   - optionally pick a kind of equipment from the catalog: its tasks are
     preselected. Both lists are grouped the way the catalog is, *Pool › Pool
     pump › Pre-filter basket*;
   - tick catalog tasks and/or type your own, one per field:
     `Grease the shaft` (every month) or `Grease the shaft ; 6 ; months`.
3. Adjust frequencies from the card (calendar icon on each row).

## Card

```yaml
type: custom:maintenance-hub-card
title: Maintenance          # optional
locations: []               # entry ids or names, empty = every location
include_reef: true          # also show aquarium tasks
reef_location: Aquarium     # name of the aquarium group
sort: device                # device | due
hide_ok: false
hide_muted: false
show_reset: true
show_notify: true
show_interval: true
```

Everything is available from the visual editor.

## Services

| Service | Fields |
|---|---|
| `maintenance_hub.reset` | `entity_id`, `last_reset` (optional) |
| `maintenance_hub.set_frequency` | `entity_id`, `unit` (days, weeks, months, years), `value`, `anchor` (`MM-DD`, years only, empty to clear) |
| `maintenance_hub.set_notify` | `entity_id`, `notify` |

Example, from an NFC tag stuck on the pool pump:

```yaml
action: maintenance_hub.reset
target:
  entity_id: sensor.pool_pump_clean_pump_pre_filter_basket
```

## The equipment catalog

The tasks and the kinds of equipment come from the `equipment` section of
[reeftech-catalog](https://github.com/Elwinmage/reeftech-catalog), downloaded by
the integration and shared with every other integration reading it
(`reef_maintenance`, `redsea`): one download for everybody, and an update seen
by all. Before the first download, and offline, the snapshot shipped with the
integration is used instead.

One location carries the catalog entities: *Equipment catalog* (update
available), *Automatic catalog updates* (switch) and *Update catalog now*
(button).

**Adding a task or a kind of equipment** is done with
[catalog-editor](https://github.com/Elwinmage/catalog-editor): it writes them in
the shared user layer, where they are picked up at once, and offers to propose
them to the catalog as a pull request.

A `maintenance_hub/catalog.json` of your own is not read anymore (the versions
before the shared catalog had one); move its tasks to the editor.

## Development

- Integration: `pytest` (100 % coverage), `ruff`, `pyright`.
- Card: `frontend/` (Lit + [ha-maintenance-ui](https://github.com/Elwinmage/ha-maintenance-ui)).
  `npm run build` writes the bundle into
  `custom_components/maintenance_hub/frontend/`, which is committed.
- Design: [doc/SPEC.md](doc/SPEC.md).
