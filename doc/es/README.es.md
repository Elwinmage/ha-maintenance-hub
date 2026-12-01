<p align="center">
  <img src="../../custom_components/maintenance_hub/brand/logo.png" alt="Maintenance Hub" width="420">
</p>

# Maintenance Hub
> <a href="https://elwinmage.github.io/elwintech/es/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Forma parte de [**ElwinTech**](https://elwinmage.github.io/elwintech/es/) — toda la casa en Home Assistant, con su vista 3D animada: edificio, agua, acuario, mantenimiento e infraestructura.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/commits/main)
[![ruff](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/main.yml?branch=main&style=flat-square&label=ruff)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![hassfest + HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/hass_and_hacs.yml?branch=main&style=flat-square&label=hassfest%20%2B%20HACS)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/hass_and_hacs.yml)
[![Coverage](../../badges/coverage.svg)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Idiomas disponibles:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Siga el mantenimiento periódico de su casa en Home Assistant — piscina,
calefacción, aire acondicionado, electrodomésticos, jardín — y véalo todo en
una sola tarjeta.

> La interfaz de la integración y el catálogo existen en inglés y en francés.
> Los nombres de menús y de entidades se citan aquí en inglés, tal como aparecen.

- **Ubicaciones → dispositivos → tareas**: casa principal, casa de vacaciones,
  piscina…; cada dispositivo es un dispositivo de Home Assistant ya existente o
  uno al que usted mismo pone nombre.
- **Un catálogo de equipos compartido**: más de cien tareas listas para usar y
  unos cuarenta tipos de equipo (bomba de piscina, clorador salino, bomba de
  calor de piscina, caldera, aire acondicionado, detectores de humo, riego…),
  en inglés y en francés, descargados y mantenidos al día por la integración.
- **Periódico o estacional**: «cada 2 semanas desde la última vez», o «cada
  año el 15 de octubre» (invernaje, revisión de la caldera…).
- **Obligaciones reglamentarias** señaladas (revisión de la caldera,
  deshollinado, revisión de la bomba de calor / aire acondicionado…).
- **Un sensor por tarea**: su estado es la fecha límite, así que un simple
  disparador `time` se activa con él.
- **Una lista de tareas por ubicación** con las tareas que vencen pronto;
  marcar un elemento registra el mantenimiento.
- **La tarjeta viene con la integración**: no hay nada que añadir a los
  recursos de su panel. También muestra las tareas de acuario de
  [ha-reefbeat-component](https://github.com/Elwinmage/ha-reefbeat-component),
  [ha-aquamedic-component](https://github.com/Elwinmage/ha-aquamedic-component)
  y [reef_maintenance](https://github.com/Elwinmage/ha-reef-maintenance-component).

<p align="center">
  <img src="../images/card.png" alt="La tarjeta Maintenance Hub: las tareas agrupadas por ubicación y por dispositivo, con datos de demostración" width="548">
</p>

## Instalación

HACS → ⋮ → *Custom repositories* → `https://github.com/Elwinmage/ha-maintenance-hub`,
categoría **Integration**. Instale, reinicie Home Assistant y después
*Configuración → Dispositivos y servicios → Añadir integración → Maintenance Hub*.

## Configuración

1. **Cree una ubicación** (una entrada de integración por ubicación).
2. **Configure** la entrada → *Add a device*:
   - elija un dispositivo de Home Assistant existente, o escriba un nombre;
   - elija si quiere un tipo de equipo del catálogo: sus tareas quedan
     preseleccionadas. Las dos listas se agrupan como el catálogo, *Pool › Pool
     pump › Pre-filter basket*;
   - marque tareas del catálogo y/o escriba las suyas, una por campo:
     `Grease the shaft` (cada mes) o `Grease the shaft ; 6 ; months`.
3. Ajuste las frecuencias desde la tarjeta (icono de calendario en cada fila).

## Tarjeta

```yaml
type: custom:maintenance-hub-card
title: Maintenance          # opcional
locations: []               # identificadores o nombres de entrada, vacío = todas las ubicaciones
include_reef: true          # mostrar también las tareas de acuario
reef_location: Aquarium     # nombre del grupo acuario
sort: device                # device | due
hide_ok: false
hide_muted: false
show_reset: true
show_notify: true
show_interval: true
```

Todo está disponible desde el editor visual.

## Servicios

| Servicio | Campos |
|---|---|
| `maintenance_hub.reset` | `entity_id`, `last_reset` (opcional) |
| `maintenance_hub.set_frequency` | `entity_id`, `unit` (days, weeks, months, years), `value`, `anchor` (`MM-DD`, solo años, vacío para borrarlo) |
| `maintenance_hub.set_notify` | `entity_id`, `notify` |

Ejemplo, desde una etiqueta NFC pegada en la bomba de la piscina:

```yaml
action: maintenance_hub.reset
target:
  entity_id: sensor.pool_pump_clean_pump_pre_filter_basket
```

## El catálogo de equipos

Las tareas y los tipos de equipo vienen de la sección `equipment` de
[reeftech-catalog](https://github.com/Elwinmage/reeftech-catalog), descargada
por la integración y compartida con todas las demás integraciones que la leen
(`reef_maintenance`, `redsea`): una sola descarga para todos, y una
actualización vista por todos. Antes de la primera descarga, y sin conexión,
se usa la copia incluida en la integración.

Una ubicación lleva las entidades del catálogo: *Equipment catalog*
(actualización disponible), *Automatic catalog updates* (interruptor) y
*Update catalog now* (botón).

**Añadir una tarea o un tipo de equipo** se hace con
[catalog-editor](https://github.com/Elwinmage/catalog-editor): los escribe en
la capa de usuario compartida, donde se tienen en cuenta de inmediato, y ofrece
proponerlos al catálogo mediante una pull request.

Un `maintenance_hub/catalog.json` propio ya no se lee (las versiones anteriores
al catálogo compartido tenían uno); pase sus tareas al editor.

## Desarrollo

- Integración: `pytest` (100 % de cobertura), `ruff`, `pyright`.
- Tarjeta: `frontend/` (Lit + [ha-maintenance-ui](https://github.com/Elwinmage/ha-maintenance-ui)).
  `npm run build` escribe el bundle en
  `custom_components/maintenance_hub/frontend/`, que está versionado.
- Diseño: [doc/SPEC.md](../../doc/SPEC.md).
