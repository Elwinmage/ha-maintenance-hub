"""Equipment catalog of the hub (see doc/SPEC.md §7).

The task library and the device templates are the `equipment` section of
reeftech-catalog, read through the shared client (`catalog_runtime` +
`catalog_pack`): one download for every integration of the family, and the
entries added with the catalog editor are picked up from the shared user layer.
Offline, and before the first download, the snapshot shipped with the
integration (`catalog_builtin/`) is used instead.

A template is a reference to the catalog, stored in `entry.options`:

    category:<id>   a generic kind of equipment (pool pump, boiler, dishwasher)
    item:<id>       a precise model of a brand (Eheim thermocontrol 200)

The hub keeps every scope of the catalog: a house, a pool and an aquarium all
have their kinds of equipment here (reef_maintenance keeps `aquarium` alone).
Entries written before the catalog existed carry a template and task keys of the
bundled `catalog.json`; LEGACY_TEMPLATES and LEGACY_TASKS map them onto their
catalog equivalent, applied by the config entry migration.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Final

from homeassistant.core import HomeAssistant

from .catalog_pack import Layer, build_view, resolve_maintenance
from .catalog_runtime import BUILTIN_DIR, CatalogSpec, get_updater
from .const import (
    CONF_KEY,
    CONF_TASKS,
    CONF_TEMPLATE,
    CUSTOM_PREFIX,
    DEFAULT_ICON,
    DOMAIN,
    FALLBACK_LANGUAGE,
    UNIT_YEARS,
)
from .schedule import Frequency, validate_frequency

_LOGGER = logging.getLogger(__name__)

#: Section of reeftech-catalog holding the equipment, its kinds and its tasks
SECTION: Final[str] = "equipment"

#: What the hub reads from the catalog (no scope filter: house, pool and aquarium)
CATALOG_SPEC: Final = CatalogSpec(DOMAIN, SECTION, "ReefTech equipment catalog")

#: Prefixes of a stored catalog reference
ITEM: Final[str] = "item:"
CATEGORY: Final[str] = "category:"

#: Name of a scope of the catalog, the first level of the lists offered to the
#: user (scope -> kind of equipment -> task). The catalog only holds ids.
SCOPE_NAMES: Final[dict[str, dict[str, str]]] = {
    "aquarium": {"en": "Aquarium", "fr": "Aquarium"},
    "pool": {"en": "Pool", "fr": "Piscine"},
    "home": {"en": "Home", "fr": "Maison"},
}

#: Branch of the tasks the scopes share (chimney sweeping of a house and of a
#: pool house, calibrating a probe of an aquarium and of a pool)
COMMON_NAME: Final[dict[str, str]] = {"en": "Common", "fr": "Commun"}

#: Between two levels of a label ("Pool › Pool pump › Pre-filter basket")
SEPARATOR: Final[str] = " › "


def scope_name(scope: str, language: str) -> str:
    """Name of a scope in `language`, its id when the catalog adds one."""
    return localize(SCOPE_NAMES.get(scope, {}), language, scope)


#: Template of a device of a version 1 entry -> its catalog equivalent. The
#: bundled catalog grouped a few kinds of equipment under one template; the
#: catalog has one category per kind, so the closest one is taken (the tasks of
#: the device are kept as they are, only their defaults come from the category).
LEGACY_TEMPLATES: Final[dict[str, str]] = {
    "pool_filtration": f"{CATEGORY}pool_pump",
    "pool_cartridge_filtration": f"{CATEGORY}pool_filter_cartridge",
    "pool_treatment": f"{CATEGORY}pool_dosing",
    "pool_salt_chlorinator": f"{CATEGORY}pool_salt_chlorinator",
    "pool_robot": f"{CATEGORY}pool_robot",
    "pool_cover": f"{CATEGORY}pool_cover",
    "pool_heat_pump": f"{CATEGORY}pool_heat_pump",
    "air_conditioner": f"{CATEGORY}air_conditioner",
    "heat_pump_air_water": f"{CATEGORY}heat_pump",
    "gas_boiler": f"{CATEGORY}boiler",
    "central_heating": f"{CATEGORY}heating_circuit",
    "pellet_stove": f"{CATEGORY}pellet_stove",
    "smoke_detectors": f"{CATEGORY}smoke_detector",
    "co_detector": f"{CATEGORY}co_detector",
    "electrical_panel": f"{CATEGORY}electrical_panel",
    "ventilation": f"{CATEGORY}ventilation",
    "ventilation_dual_flow": f"{CATEGORY}ventilation_dual_flow",
    "water_heater": f"{CATEGORY}water_heater",
    "water_softener": f"{CATEGORY}water_softener",
    "water_inlet_filter": f"{CATEGORY}water_filter",
    "house_exterior": f"{CATEGORY}house_exterior",
    "range_hood": f"{CATEGORY}range_hood",
    "dishwasher": f"{CATEGORY}dishwasher",
    "washing_machine": f"{CATEGORY}washing_machine",
    "dryer": f"{CATEGORY}dryer",
    "fridge": f"{CATEGORY}fridge",
    "irrigation": f"{CATEGORY}irrigation",
    "robot_mower": f"{CATEGORY}robot_mower",
}

#: Task of a version 1 entry -> the task of the catalog holding the same job
#: (the others kept their key when they were ported to the catalog)
LEGACY_TASKS: Final[dict[str, str]] = {
    "pool_backwash": "pool_filter_backwash",
    "pool_reopen": "pool_restart",
    "vmc_vents_clean": "vmc_vent_clean",
    "vmc_filters_replace": "vmc_filter_replace",
    "softener_salt": "softener_salt_refill",
    "softener_resin_disinfect": "softener_service",
    "pool_hp_evaporator_clean": "heat_pump_evaporator_clean",
}


# =============================================================================
# Model
# =============================================================================


@dataclass(frozen=True, slots=True)
class CatalogTask:
    """One task of the library."""

    key: str
    names: dict[str, str]
    frequency: Frequency
    icon: str = DEFAULT_ICON
    regulatory: bool = False

    def name(self, language: str) -> str:
        """Return the name in `language`, falling back on English."""
        return localize(self.names, language, self.key)


@dataclass(frozen=True, slots=True)
class TemplateTask:
    """A library task referenced by a template, with optional overrides."""

    key: str
    overrides: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class CatalogTemplate:
    """A kind of equipment of the catalog: a category, or the model of a brand."""

    key: str
    names: dict[str, str]
    scopes: tuple[str, ...]
    icon: str
    tasks: tuple[TemplateTask, ...]
    #: For a model of a brand, the category it is a model of
    parent: str | None = None

    def name(self, language: str) -> str:
        """Return the name in `language`, falling back on English."""
        return localize(self.names, language, self.key)

    def label(self, language: str) -> str:
        """Name under its scope: "Pool › Pool pump"."""
        if not self.scopes:
            return self.name(language)
        return scope_name(self.scopes[0], language) + SEPARATOR + self.name(language)


@dataclass(slots=True)
class Catalog:
    """The catalog as the hub reads it."""

    tasks: dict[str, CatalogTask] = field(default_factory=dict)
    templates: dict[str, CatalogTemplate] = field(default_factory=dict)
    #: Task id -> where it sits in the tree: (scope,), (scope, template key),
    #: or () for a task the kinds of equipment do not agree on (see task_path)
    paths: dict[str, tuple[str, ...]] = field(default_factory=dict)

    def task_frequency(self, key: str, template: str | None = None) -> Frequency:
        """Return the default frequency of a task, template overrides applied."""
        base = self.tasks[key].frequency
        tpl = self.templates.get(template) if template else None
        if tpl is None:
            return base
        for ref in tpl.tasks:
            if ref.key == key:
                return _apply_overrides(base, ref.overrides)
        return base

    def template_name(self, template: str | None, language: str) -> str | None:
        """Name of a template, None when it is unknown or there is none."""
        tpl = self.templates.get(template) if template else None
        return tpl.name(language) if tpl is not None else None

    def task_label(self, key: str, language: str) -> str:
        """Name of a task under its branch: "Pool › Pool pump › Pre-filter"."""
        task = self.tasks.get(key)
        name = task.name(language) if task is not None else key
        path = self.paths.get(key, ())
        if not path:
            return localize(COMMON_NAME, language, "Common") + SEPARATOR + name
        levels: list[str] = []
        for level, step in enumerate(path):
            if level == 0:
                levels.append(scope_name(step, language))
            else:
                template = self.templates.get(step)
                levels.append(template.name(language) if template else step)
        return SEPARATOR.join([*levels, name])


def localize(names: dict[str, str], language: str, default: str) -> str:
    """Pick a name for `language` ("fr", "fr-FR"…), English as fallback."""
    if not names:
        return default
    if language in names:
        return names[language]
    short = language.split("-")[0].split("_")[0]
    if short in names:
        return names[short]
    return names.get(FALLBACK_LANGUAGE) or next(iter(names.values()))


def _apply_overrides(base: Frequency, overrides: dict[str, Any]) -> Frequency:
    return Frequency(
        unit=str(overrides.get("unit", base.unit)),
        value=int(overrides.get("value", base.value)),
        anchor=overrides.get("anchor", base.anchor) or None,
    )


# =============================================================================
# Reading the catalog
# =============================================================================


def frequency_of(schedule: dict[str, Any]) -> Frequency:
    """Turn a catalog schedule into a frequency of the hub.

    An `interval` keeps its unit and its default period; a `seasonal` task is a
    yearly one anchored on its date. Raises ValueError on a schedule the hub
    cannot run.
    """
    if not isinstance(schedule, dict):
        raise TypeError(f"not a schedule: {schedule!r}")
    if schedule.get("type") == "seasonal":
        month, day = int(schedule["month"]), int(schedule["day"])
        frequency = Frequency(UNIT_YEARS, 1, f"{month:02d}-{day:02d}")
    else:
        every = schedule["every"]
        frequency = Frequency(str(schedule["unit"]), max(1, int(every["default"])))
    validate_frequency(frequency)
    return frequency


def _overrides_of(schedule: dict[str, Any]) -> dict[str, Any]:
    """The frequency of a resolved task, as overrides of the library one."""
    frequency = frequency_of(schedule)
    return {
        "unit": frequency.unit,
        "value": frequency.value,
        "anchor": frequency.anchor,
    }


def _task_of(key: str, raw: dict[str, Any]) -> CatalogTask | None:
    try:
        frequency = frequency_of(raw.get("schedule") or {})
    except (KeyError, TypeError, ValueError) as err:
        _LOGGER.warning("Ignoring task %s of the catalog: %s", key, err)
        return None
    return CatalogTask(
        key=key,
        names=dict(raw.get("name") or {}),
        frequency=frequency,
        icon=str(raw.get("icon") or DEFAULT_ICON),
        regulatory=bool(raw.get("regulatory", False)),
    )


def _template_tasks(
    view: dict[str, Any], item_id: str | None, category_id: str | None
) -> tuple[TemplateTask, ...]:
    """The tasks a kind of equipment comes with, overrides of the kind applied."""
    refs: list[TemplateTask] = []
    for entry in resolve_maintenance(view, item_id, category_id):
        key = str(entry["task"])
        try:
            refs.append(TemplateTask(key, _overrides_of(entry.get("schedule") or {})))
        except (KeyError, TypeError, ValueError) as err:
            _LOGGER.warning(
                "Ignoring task %s of %s: %s", key, item_id or category_id, err
            )
    return tuple(refs)


def _item_names(raw: dict[str, Any], item_id: str) -> dict[str, str]:
    names = dict(raw.get("name") or {})
    if names:
        return names
    label = " ".join(part for part in (raw.get("brand"), raw.get("model")) if part)
    return {FALLBACK_LANGUAGE: label or item_id}


def build_catalog(view: dict[str, Any]) -> Catalog:
    """Turn a merged catalog view into the catalog the hub works with."""
    catalog = Catalog()
    for key, raw in (view.get("tasks") or {}).items():
        task = _task_of(str(key), raw)
        if task is not None:
            catalog.tasks[task.key] = task

    categories = view.get("categories") or {}
    for category_id, raw in categories.items():
        key = f"{CATEGORY}{category_id}"
        catalog.templates[key] = CatalogTemplate(
            key=key,
            names=dict(raw.get("name") or {}),
            scopes=tuple(sorted(str(scope) for scope in raw.get("scopes") or ())),
            icon=str(raw.get("icon") or DEFAULT_ICON),
            tasks=_template_tasks(view, None, str(category_id)),
        )

    for item_id, raw in (view.get("items") or {}).items():
        key = f"{ITEM}{item_id}"
        category_id = str(raw.get("category") or "")
        category = categories.get(category_id, {})
        catalog.templates[key] = CatalogTemplate(
            key=key,
            names=_item_names(raw, str(item_id)),
            scopes=tuple(
                sorted(
                    str(scope)
                    for scope in raw.get("scopes") or category.get("scopes") or ()
                )
            ),
            icon=str(raw.get("icon") or DEFAULT_ICON),
            tasks=_template_tasks(view, str(item_id), None),
            parent=f"{CATEGORY}{category_id}" if category else None,
        )

    catalog.paths = task_paths(catalog)
    return catalog


def task_paths(catalog: Catalog) -> dict[str, tuple[str, ...]]:
    """Where each task sits in the tree the user picks from.

    A task is held by the kinds of equipment listing it, so its branch is the
    deepest one every one of them shares: the kind itself when it is the only
    one to ask for the task, its scope when several kinds of one scope do, and
    the root when the task crosses scopes (chimney sweeping of a house and of a
    pool house) or when no kind lists it at all.
    """
    uses: dict[str, set[tuple[str, str]]] = {}
    for template in catalog.templates.values():
        # an item is a model of its category: both hang under the same branch
        kind = template.parent or template.key
        for scope in template.scopes:
            for ref in template.tasks:
                uses.setdefault(ref.key, set()).add((scope, kind))

    paths: dict[str, tuple[str, ...]] = {}
    for key in catalog.tasks:
        pairs = uses.get(key, set())
        scopes = {scope for scope, _ in pairs}
        kinds = {kind for _, kind in pairs}
        if len(scopes) != 1:
            paths[key] = ()
        elif len(kinds) == 1:
            paths[key] = (next(iter(scopes)), next(iter(kinds)))
        else:
            paths[key] = (next(iter(scopes)),)
    return paths


def _builtin_view() -> dict[str, Any]:
    """Build the view from the snapshot shipped here (blocking file IO)."""
    layer = Layer("builtin", BUILTIN_DIR, "", "builtin")
    return build_view([layer], SECTION, CATALOG_SPEC.scopes)


async def async_catalog_view(hass: HomeAssistant) -> dict[str, Any]:
    """The merged catalog view: the live one, else the built-in snapshot."""
    updater = get_updater(hass, DOMAIN)
    if updater is not None:
        return await updater.async_view()
    return await hass.async_add_executor_job(_builtin_view)


async def async_load_catalog(hass: HomeAssistant) -> Catalog:
    """The catalog the hub works with, from whichever layers are available."""
    return build_catalog(await async_catalog_view(hass))


# =============================================================================
# Migration of the entries written before the catalog
# =============================================================================


def migrate_task_key(key: str) -> str:
    """The catalog id of a task key stored by a version 1 entry."""
    if key.startswith(CUSTOM_PREFIX):
        return key
    return LEGACY_TASKS.get(key, key)


def migrate_devices(devices: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Device definitions of a version 1 entry, pointing at the catalog."""
    migrated: list[dict[str, Any]] = []
    for raw in devices:
        device = dict(raw)
        template = device.get(CONF_TEMPLATE)
        if template:
            device[CONF_TEMPLATE] = LEGACY_TEMPLATES.get(template, template)
        tasks: list[dict[str, Any]] = []
        seen: set[str] = set()
        for raw_task in device.get(CONF_TASKS, []):
            task = dict(raw_task)
            task[CONF_KEY] = migrate_task_key(str(task[CONF_KEY]))
            if task[CONF_KEY] in seen:
                continue
            seen.add(task[CONF_KEY])
            tasks.append(task)
        device[CONF_TASKS] = tasks
        migrated.append(device)
    return migrated


def migrate_states(raw: dict[str, Any]) -> dict[str, Any]:
    """Stored task states of a version 1 entry, under their new keys."""
    migrated: dict[str, Any] = {}
    for key, state in raw.items():
        device_id, _, task_key = str(key).partition("|")
        migrated[f"{device_id}|{migrate_task_key(task_key)}"] = state
    return migrated


def legacy_catalog_file(config_dir: str) -> Path:
    """The user catalog of the versions before the shared catalog."""
    return Path(config_dir) / DOMAIN / "catalog.json"
