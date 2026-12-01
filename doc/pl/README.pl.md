<p align="center">
  <img src="../../custom_components/maintenance_hub/brand/logo.png" alt="Maintenance Hub" width="420">
</p>

# Maintenance Hub
> <a href="https://elwinmage.github.io/elwintech/pl/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Część [**ElwinTech**](https://elwinmage.github.io/elwintech/pl/) — cały dom w Home Assistant, z animowanym widokiem 3D: budynek, woda, akwarium, konserwacja i infrastruktura.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/commits/main)
[![ruff](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/main.yml?branch=main&style=flat-square&label=ruff)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![hassfest + HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/hass_and_hacs.yml?branch=main&style=flat-square&label=hassfest%20%2B%20HACS)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/hass_and_hacs.yml)
[![Coverage](../../badges/coverage.svg)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Dostępne języki:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](../pt/README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Śledź cykliczną konserwację swojego domu w Home Assistant — basen, ogrzewanie,
klimatyzacja, sprzęty domowe, ogród — i zobacz wszystko w jednej karcie.

> Interfejs integracji i katalog są dostępne po angielsku i po francusku. Nazwy
> menu i encji są tu podane po angielsku, tak jak się wyświetlają.

- **Lokalizacje → urządzenia → zadania**: dom główny, dom wakacyjny, basen…;
  każde urządzenie to istniejące urządzenie Home Assistant albo takie, które
  nazywasz samodzielnie.
- **Wspólny katalog wyposażenia**: ponad sto gotowych zadań i około
  czterdziestu rodzajów wyposażenia (pompa basenowa, chlorator solny, basenowa
  pompa ciepła, kocioł, klimatyzator, czujki dymu, nawadnianie…), po angielsku
  i po francusku, pobieranych i aktualizowanych przez integrację.
- **Kroczące lub sezonowe**: „co 2 tygodnie od ostatniego razu” albo „co roku
  15 października” (zimowanie, przegląd kotła…).
- **Obowiązki wynikające z przepisów** są oznaczone (przegląd kotła,
  czyszczenie komina, przegląd pompy ciepła / klimatyzacji…).
- **Jeden czujnik na zadanie**: jego stan to termin, więc zwykły wyzwalacz
  `time` na niego reaguje.
- **Jedna lista zadań na lokalizację** z zadaniami, których termin się zbliża;
  odhaczenie pozycji zapisuje konserwację.
- **Karta jest dostarczana z integracją**: nie trzeba niczego dodawać do
  zasobów pulpitu. Pokazuje też zadania akwarium z
  [ha-reefbeat-component](https://github.com/Elwinmage/ha-reefbeat-component),
  [ha-aquamedic-component](https://github.com/Elwinmage/ha-aquamedic-component)
  i [reef_maintenance](https://github.com/Elwinmage/ha-reef-maintenance-component).

<p align="center">
  <img src="../images/card.png" alt="Karta Maintenance Hub: zadania pogrupowane według lokalizacji i urządzenia, dane demonstracyjne" width="548">
</p>

## Instalacja

HACS → ⋮ → *Custom repositories* → `https://github.com/Elwinmage/ha-maintenance-hub`,
kategoria **Integration**. Zainstaluj, uruchom ponownie Home Assistant, a potem
*Ustawienia → Urządzenia oraz usługi → Dodaj integrację → Maintenance Hub*.

## Konfiguracja

1. **Utwórz lokalizację** (jeden wpis integracji na lokalizację).
2. **Skonfiguruj** wpis → *Add a device*:
   - wybierz istniejące urządzenie Home Assistant albo wpisz nazwę;
   - opcjonalnie wybierz rodzaj wyposażenia z katalogu: jego zadania są
     wstępnie zaznaczone. Obie listy są pogrupowane tak jak katalog, *Pool ›
     Pool pump › Pre-filter basket*;
   - zaznacz zadania z katalogu i/lub wpisz własne, po jednym w polu:
     `Grease the shaft` (co miesiąc) albo `Grease the shaft ; 6 ; months`.
3. Dostosuj częstotliwości z poziomu karty (ikona kalendarza w każdym wierszu).

## Karta

```yaml
type: custom:maintenance-hub-card
title: Maintenance          # opcjonalne
locations: []               # identyfikatory lub nazwy wpisów, puste = wszystkie lokalizacje
include_reef: true          # pokaż też zadania akwarium
reef_location: Aquarium     # nazwa grupy akwarium
sort: device                # device | due
hide_ok: false
hide_muted: false
show_reset: true
show_notify: true
show_interval: true
```

Wszystko jest dostępne w edytorze wizualnym.

## Usługi

| Usługa | Pola |
|---|---|
| `maintenance_hub.reset` | `entity_id`, `last_reset` (opcjonalne) |
| `maintenance_hub.set_frequency` | `entity_id`, `unit` (days, weeks, months, years), `value`, `anchor` (`MM-DD`, tylko dla lat, puste, aby usunąć) |
| `maintenance_hub.set_notify` | `entity_id`, `notify` |

Przykład, z tagu NFC naklejonego na pompie basenowej:

```yaml
action: maintenance_hub.reset
target:
  entity_id: sensor.pool_pump_clean_pump_pre_filter_basket
```

## Katalog wyposażenia

Zadania i rodzaje wyposażenia pochodzą z sekcji `equipment` repozytorium
[reeftech-catalog](https://github.com/Elwinmage/reeftech-catalog), pobieranej
przez integrację i współdzielonej z każdą inną integracją, która ją czyta
(`reef_maintenance`, `redsea`): jedno pobranie dla wszystkich i aktualizacja
widoczna dla wszystkich. Przed pierwszym pobraniem i bez połączenia używana
jest kopia dostarczona z integracją.

Jedna lokalizacja ma encje katalogu: *Equipment catalog* (dostępna
aktualizacja), *Automatic catalog updates* (przełącznik) i *Update catalog now*
(przycisk).

**Dodanie zadania lub rodzaju wyposażenia** odbywa się w
[catalog-editor](https://github.com/Elwinmage/catalog-editor): zapisuje je on
we wspólnej warstwie użytkownika, gdzie są od razu uwzględniane, i proponuje
zgłoszenie ich do katalogu jako pull request.

Własny plik `maintenance_hub/catalog.json` nie jest już czytany (miały go
wersje sprzed wspólnego katalogu); przenieś jego zadania do edytora.

## Rozwój

- Integracja: `pytest` (100 % pokrycia), `ruff`, `pyright`.
- Karta: `frontend/` (Lit + [ha-maintenance-ui](https://github.com/Elwinmage/ha-maintenance-ui)).
  `npm run build` zapisuje bundle w
  `custom_components/maintenance_hub/frontend/`, który jest w repozytorium.
- Projekt: [doc/SPEC.md](../../doc/SPEC.md).
