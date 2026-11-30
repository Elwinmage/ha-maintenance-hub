"""Catalog reading and device/state models."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from homeassistant.core import HomeAssistant

from custom_components.maintenance_hub import _warn_legacy_catalog
from custom_components.maintenance_hub.catalog import (
    CATEGORY,
    ITEM,
    Catalog,
    _builtin_view,
    async_catalog_view,
    build_catalog,
    frequency_of,
    legacy_catalog_file,
    localize,
    migrate_devices,
    migrate_states,
    migrate_task_key,
)
from custom_components.maintenance_hub.schedule import Frequency
from custom_components.maintenance_hub.storage import (
    CUSTOM_DEFAULT,
    TaskState,
    build_devices,
    custom_task_key,
    new_device_id,
)


@pytest.fixture(scope="module")
def catalog() -> Catalog:
    """The catalog of the snapshot shipped with the integration."""
    return build_catalog(_builtin_view())


def test_builtin_catalog_is_consistent(catalog: Catalog) -> None:
    assert len(catalog.tasks) >= 100
    assert len(catalog.templates) >= 40
    for task in catalog.tasks.values():
        assert task.names.get("en"), task.key
        assert task.icon.startswith(("mdi:", "redsea:"))
    for template in catalog.templates.values():
        assert template.key.startswith((CATEGORY, ITEM))
        assert template.names.get("en"), template.key


def test_every_scope_is_kept(catalog: Catalog) -> None:
    """The hub shows a house, a pool and an aquarium alike."""
    for key in (f"{CATEGORY}boiler", f"{CATEGORY}pool_pump", f"{CATEGORY}aquarium"):
        assert key in catalog.templates
    assert f"{ITEM}eheim-thermocontrol-200" in catalog.templates


def test_regulatory_and_seasonal_flags(catalog: Catalog) -> None:
    boiler = catalog.tasks["boiler_service"]
    assert boiler.regulatory
    assert catalog.tasks["pool_winterize"].frequency == Frequency("years", 1, "10-15")
    assert not catalog.tasks["pool_prefilter_clean"].regulatory


def test_template_override(catalog: Catalog) -> None:
    """A kind of equipment may change the schedule of a task of the library."""
    assert catalog.task_frequency("boiler_service").anchor is None
    stove = catalog.task_frequency("boiler_service", f"{CATEGORY}pellet_stove")
    assert stove == Frequency("years", 1, "09-15")
    # A template not listing the task, or an unknown template, keeps the base.
    assert catalog.task_frequency("boiler_service", f"{CATEGORY}dryer").anchor is None
    assert catalog.task_frequency("boiler_service", "nope").anchor is None


def test_template_name(catalog: Catalog) -> None:
    key = f"{CATEGORY}pool_heat_pump"
    assert catalog.templates[key].name("fr") == "Pompe à chaleur de piscine"
    assert catalog.template_name(key, "en") == "Pool heat pump"
    assert catalog.template_name("nope", "en") is None
    assert catalog.template_name(None, "en") is None


def test_task_tree(catalog: Catalog) -> None:
    """A task hangs under the deepest branch its kinds of equipment share."""
    # one kind asks for it: scope and kind
    assert catalog.paths["ac_filters_clean"] == ("home", f"{CATEGORY}air_conditioner")
    assert (
        catalog.task_label("ac_filters_clean", "fr")
        == "Maison › Climatisation › Nettoyer les filtres des unités intérieures"
    )
    # several kinds of one scope (boiler and pellet stove): the scope
    assert catalog.paths["chimney_sweep"] == ("home",)
    assert catalog.task_label("chimney_sweep", "fr") == "Maison › Ramonage"
    # the evaporator of a heat pump is cleaned in a house and in a pool
    assert catalog.paths["heat_pump_evaporator_clean"] == ()
    assert catalog.task_label("heat_pump_evaporator_clean", "fr").startswith(
        "Commun › "
    )
    # a kind of equipment is named under its scope too
    assert (
        catalog.templates[f"{CATEGORY}air_conditioner"].label("fr")
        == "Maison › Climatisation"
    )
    # a task of no kind at all, and a scope the catalog invented
    assert catalog.task_label("nope", "en") == "Common › nope"


def test_template_label_without_scope() -> None:
    catalog = build_catalog(
        {
            "tasks": {},
            "categories": {"kind": {"name": {"en": "Kind"}, "icon": "mdi:home"}},
        }
    )
    assert catalog.templates[f"{CATEGORY}kind"].label("en") == "Kind"


def test_frequency_of() -> None:
    assert frequency_of(
        {"type": "interval", "unit": "weeks", "every": {"default": 2}}
    ) == Frequency("weeks", 2)
    assert frequency_of({"type": "seasonal", "month": 4, "day": 1}) == Frequency(
        "years", 1, "04-01"
    )
    with pytest.raises(TypeError):
        frequency_of("every week")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        frequency_of({"type": "interval", "unit": "hours", "every": {"default": 1}})


def test_broken_entries_are_ignored() -> None:
    """A task the hub cannot schedule is left out, the others are kept."""
    view = {
        "tasks": {
            "good": {
                "name": {"en": "Good"},
                "schedule": {
                    "type": "interval",
                    "unit": "weeks",
                    "every": {"default": 1},
                },
            },
            "bad": {"name": {"en": "Bad"}, "schedule": {"type": "interval"}},
        },
        "categories": {
            "kind": {
                "name": {"en": "Kind"},
                "scopes": ["home"],
                "icon": "mdi:home",
                "maintenance": [{"task": "good"}, {"task": "bad"}],
            }
        },
        "items": {
            "acme-1": {"category": "kind", "brand": "Acme", "model": "1"},
        },
    }
    catalog = build_catalog(view)
    assert set(catalog.tasks) == {"good"}
    kind = catalog.templates[f"{CATEGORY}kind"]
    assert [ref.key for ref in kind.tasks] == ["good"]
    assert kind.scopes == ("home",)
    item = catalog.templates[f"{ITEM}acme-1"]
    assert item.names == {"en": "Acme 1"}
    assert [ref.key for ref in item.tasks] == ["good"]
    # a model of a brand takes the scope of its category, and its branch
    assert item.scopes == ("home",)
    assert item.parent == f"{CATEGORY}kind"
    assert catalog.paths == {"good": ("home", f"{CATEGORY}kind")}


def test_localize() -> None:
    names = {"en": "Clean", "fr": "Nettoyer"}
    assert localize(names, "fr", "k") == "Nettoyer"
    assert localize(names, "fr-CA", "k") == "Nettoyer"
    assert localize(names, "de", "k") == "Clean"
    assert localize({"fr": "Nettoyer"}, "de", "k") == "Nettoyer"
    assert localize({}, "de", "k") == "k"


def test_migration_maps_templates_and_tasks() -> None:
    """A device written before the catalog keeps its tasks and their history."""
    devices = migrate_devices(
        [
            {
                "id": "d1",
                "name": "Piscine",
                "template": "pool_filtration",
                "tasks": [
                    {"key": "pool_backwash"},
                    {"key": "pool_filter_backwash"},
                    {"key": "custom_graisser", "label": "Graisser"},
                ],
            },
            {"id": "d2", "name": "Libre", "template": None, "tasks": []},
        ]
    )
    assert devices[0]["template"] == f"{CATEGORY}pool_pump"
    # the two names of the same task are merged, the custom one is untouched
    assert [t["key"] for t in devices[0]["tasks"]] == [
        "pool_filter_backwash",
        "custom_graisser",
    ]
    assert devices[1]["template"] is None

    assert migrate_task_key("custom_pool_backwash") == "custom_pool_backwash"
    assert migrate_states({"d1|softener_salt": {"notify": True}}) == {
        "d1|softener_salt_refill": {"notify": True}
    }


def test_legacy_catalog_file() -> None:
    assert legacy_catalog_file("/config").parts[-2:] == (
        "maintenance_hub",
        "catalog.json",
    )


def test_build_devices(catalog: Catalog) -> None:
    devices = build_devices(
        {
            "devices": [
                {
                    "id": "d1",
                    "name": "Poêle",
                    "template": f"{CATEGORY}pellet_stove",
                    "tasks": [
                        {"key": "boiler_service"},
                        {"key": "boiler_service"},
                        {
                            "key": "custom_graisser",
                            "label": "Graisser",
                            "unit": "weeks",
                            "value": 3,
                        },
                        {
                            "key": "custom_bad",
                            "label": "Bad",
                            "unit": "hours",
                            "value": 3,
                        },
                        {"key": "vanished"},
                    ],
                }
            ]
        },
        catalog,
        "fr",
    )
    (dev,) = devices
    assert dev.ha_device_id is None
    assert dev.model == "Poêle à granulés ou à bois"
    keys = [t.key for t in dev.tasks]
    assert keys == ["boiler_service", "custom_graisser", "custom_bad", "vanished"]
    boiler, custom, bad, vanished = dev.tasks
    assert boiler.name == "Entretien de la chaudière"
    assert boiler.regulatory and boiler.default.anchor == "09-15"
    assert custom.is_custom and custom.name == "Graisser"
    assert custom.default == Frequency("weeks", 3)
    assert bad.default == CUSTOM_DEFAULT
    assert vanished.name == "vanished" and vanished.default == CUSTOM_DEFAULT


def test_custom_task_key() -> None:
    assert custom_task_key("Graisser l'axe", []) == "custom_graisser_l_axe"
    assert custom_task_key("Graisser", ["custom_graisser"]) == "custom_graisser_2"
    assert custom_task_key("!!!", []).startswith("custom_")
    assert len(new_device_id()) == 6


def test_task_state_roundtrip() -> None:
    moment = datetime(2026, 10, 19, 9, 30, tzinfo=ZoneInfo("Europe/Paris"))
    state = TaskState(Frequency("years", 1, "10-15"), moment, False)
    assert TaskState.from_dict(state.as_dict(), CUSTOM_DEFAULT) == state


def test_task_state_broken_frequency() -> None:
    state = TaskState.from_dict({"unit": "x", "value": 1}, CUSTOM_DEFAULT)
    assert state.frequency == CUSTOM_DEFAULT
    assert state.last_reset is None
    assert state.notify is True


def test_legacy_user_catalog_is_reported(tmp_path, caplog) -> None:
    """The user catalog of the old versions is not read, and says so."""
    folder = tmp_path / "maintenance_hub"
    folder.mkdir()
    (folder / "catalog.json").write_text("{}", encoding="utf-8")
    _warn_legacy_catalog(str(tmp_path))
    assert "catalog editor" in caplog.text


def test_an_item_keeps_the_name_of_the_catalog() -> None:
    """An item named in the catalog does not fall back on brand and model."""
    view = {
        "items": {
            "acme-1": {
                "category": "kind",
                "brand": "Acme",
                "model": "1",
                "name": {"en": "Washer", "fr": "Lave-linge"},
            }
        }
    }
    item = build_catalog(view).templates[f"{ITEM}acme-1"]
    assert item.names == {"en": "Washer", "fr": "Lave-linge"}


async def test_the_builtin_snapshot_is_read_without_an_updater(
    hass: HomeAssistant,
) -> None:
    """Before any location is set up, the hub reads the snapshot it ships."""
    view = await async_catalog_view(hass)
    assert "pool_pump" in view["categories"]
    assert "pool_prefilter_clean" in view["tasks"]
