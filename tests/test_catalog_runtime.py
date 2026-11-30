"""Shared ReefTech catalog client, Home Assistant side.

`catalog_runtime.py` is a copy of reeftech-catalog/client/, synced by
`scripts/sync_client.py`. It is checked here through the hub: a fake GitHub
publishes releases, and the tests follow what the shared pack, the merged view,
the websocket commands and the catalog entities make of them.
"""

from __future__ import annotations

import json
from collections.abc import AsyncGenerator, Callable, Iterator
from typing import Any

import pytest
from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.maintenance_hub import catalog_pack as pack_module
from custom_components.maintenance_hub.catalog import CATALOG_SPEC, CATEGORY
from custom_components.maintenance_hub.catalog_pack import (
    MANIFEST_FORMAT,
    PackClient,
    PackEntry,
    PackError,
    parse_manifest,
    register_section,
)
from custom_components.maintenance_hub.catalog_runtime import (
    SIGNAL_USER_CATALOG_CHANGED,
    CatalogSpec,
    CatalogUpdater,
    SharedPack,
    async_acquire_pack,
    async_release_pack,
    async_setup_catalog,
    async_unload_catalog,
    catalog_entities,
    get_shared_pack,
    get_updater,
    get_updaters,
)
from custom_components.maintenance_hub.const import DOMAIN

from .conftest import FakeUrlManager, make_entry, setup_entry
from .test_catalog_client import record, zip_blob

pytestmark = pytest.mark.usefixtures("frontend")

SECTION = "equipment"
TASK: dict[str, Any] = {
    "name": {"en": "Wash the drum"},
    "icon": "mdi:washing-machine",
    "schedule": {"type": "interval", "unit": "months", "every": {"default": 3}},
}

#: Serves a release (its manifest and its archives) instead of GitHub
Publish = Callable[[dict[str, Any], dict[str, bytes]], None]


def a_release(
    version: str = "2026.11.0", minimum: str | None = None
) -> tuple[dict[str, Any], dict[str, bytes]]:
    """A small `equipment` release; its content changes with its version."""
    category = {
        "name": {"en": f"Washer {version}"},
        "scopes": ["home"],
        "icon": "mdi:washing-machine",
        "maintenance": [{"task": "wash"}],
    }
    blobs = {
        "tasks": zip_blob({"wash.json": json.dumps(TASK)}),
        "category.washer": zip_blob(
            {"category.json": json.dumps(category), "image.webp": b"webp"}
        ),
    }
    data: dict[str, Any] = {
        "format": 1,
        "section": SECTION,
        "version": version,
        "notes": f"# equipment {version}",
        "entries": {
            name: record(blob, name, name.split(".", 1)[0])
            for name, blob in blobs.items()
        },
    }
    if minimum is not None:
        data["min_integration"] = {DOMAIN: minimum}
    return data, blobs


@pytest.fixture
def publish(monkeypatch: pytest.MonkeyPatch) -> Publish:
    """Let a test publish a release on a GitHub that is not reached."""

    def _publish(data: dict[str, Any], blobs: dict[str, bytes]) -> None:
        async def latest(client: PackClient) -> Any:
            return parse_manifest(data, client.section)

        async def entry(client: PackClient, item: PackEntry) -> bytes:
            return blobs[item.name]

        monkeypatch.setattr(PackClient, "latest", latest)
        monkeypatch.setattr(PackClient, "entry", entry)

    return _publish


@pytest.fixture
def section_registry() -> Iterator[None]:
    """Undo what a test declares: the tables of the client are global."""
    tables = (
        pack_module.KIND_LAYOUT,
        pack_module.SECTION_KINDS,
        pack_module.SECTION_REPOS,
    )
    saved = [dict(table) for table in tables]
    yield
    for table, before in zip(tables, saved, strict=True):
        table.clear()
        table.update(before)  # type: ignore[arg-type]


async def settle(hass: HomeAssistant) -> None:
    """Let the checks finish: they run as background tasks.

    `async_block_till_done` leaves those alone unless it is asked for them.
    """
    await hass.async_block_till_done(wait_background_tasks=True)


def entity_id(hass: HomeAssistant, platform: str, unique_id: str) -> str:
    """The entity the catalog registered for a platform."""
    found = er.async_get(hass).async_get_entity_id(platform, DOMAIN, unique_id)
    assert found is not None
    return found


UPDATE = ("update", "catalog_equipment")
SWITCH = ("switch", "catalog_equipment_auto_update")
BUTTON = ("button", "catalog_equipment_update_now")


@pytest.fixture
async def frontend(hass: HomeAssistant) -> AsyncGenerator[FakeUrlManager]:
    """`frontend` faked as everywhere else, but `http` set up for real.

    The websocket commands of the card are reached through it, which the mock
    of the other test modules cannot serve.
    """
    assert await async_setup_component(hass, "http", {})
    hass.config.components.add("frontend")
    manager = FakeUrlManager()
    hass.data[DATA_EXTRA_MODULE_URL] = manager  # type: ignore[assignment]
    yield manager


@pytest.fixture(autouse=True)
async def _unload_the_locations(hass: HomeAssistant) -> AsyncGenerator[None]:
    """Unload the locations before the test ends.

    Unloading the one hosting the catalog hands its entities to the next
    location, which reloads: the tear-down of `hass` would otherwise find that
    one half set up and refuse to unload it.
    """
    yield
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is ConfigEntryState.LOADED:
            await hass.config_entries.async_unload(entry.entry_id)
        await settle(hass)


@pytest.fixture
async def shared(hass: HomeAssistant) -> AsyncGenerator[SharedPack]:
    """Hold the shared pack for the whole test, the way an editor would.

    A location reloads when the catalog changes, and gives the pack back on
    its way out: without a second holder the next set-up starts a brand new
    pack, which checks and installs again in the middle of the first install.
    """
    pack = await async_acquire_pack(hass, SECTION, "tests", auto=False)
    yield pack
    async_release_pack(hass, SECTION, "tests")


# -- installing a release -----------------------------------------------------


async def test_a_release_is_installed_and_rebuilds_the_view(
    hass: HomeAssistant, publish: Publish, shared: SharedPack
) -> None:
    """The install is driven on the catalog alone, then a location reads it.

    A location loaded during an install reloads on the notification the
    install sends when it starts, and the updater it builds then reads the
    pack as it stands at that moment: its view would be the one from before
    the install, which has nothing to do with what is checked here.
    """
    entry = make_entry()
    entry.add_to_hass(hass)
    updater = await async_setup_catalog(hass, entry, CATALOG_SPEC)
    assert shared.installed is None

    publish(*a_release())
    await shared.async_check()

    assert shared.installed is not None
    assert shared.installed.version == "2026.11.0"
    assert not shared.update_available
    assert shared.last_error is None
    assert (shared.root / "manifest.json").is_file()

    assert updater.uses_shared and updater.compatible
    assert not updater.update_available
    washer = updater.view["categories"]["washer"]
    assert washer["name"] == {"en": "Washer 2026.11.0"}
    assert washer["image"] is not None
    assert washer["image"].startswith("/reeftech_catalog_pack/equipment/")
    assert updater.view["tasks"]["wash"]["name"] == {"en": "Wash the drum"}
    await async_unload_catalog(hass, entry, CATALOG_SPEC)

    # A location set up on that catalog takes the washer among its templates
    location = await setup_entry(hass, make_entry())
    await settle(hass)
    assert f"{CATEGORY}washer" in location.runtime_data.catalog.templates
    assert shared.wants_auto


async def test_a_release_too_new_is_announced_but_not_used(
    hass: HomeAssistant,
    publish: Publish,
    shared: SharedPack,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A release asking for a newer integration leaves the view alone."""
    await setup_entry(hass, make_entry())
    publish(*a_release(minimum="99.0.0"))
    await shared.async_check()
    await settle(hass)

    assert shared.installed is not None
    updater = get_updater(hass, DOMAIN)
    assert updater is not None
    assert not updater.compatible and not updater.uses_shared
    assert updater.installed is None
    assert updater.update_available
    assert "washer" not in updater.view["categories"]
    assert "or newer" in caplog.text

    with pytest.raises(HomeAssistantError) as raised:
        await updater.async_install()
    assert raised.value.translation_key == "catalog_incompatible"


async def test_the_previous_pack_is_kept_for_an_integration_left_behind(
    hass: HomeAssistant, publish: Publish
) -> None:
    """The pack an integration could read stays in the folder of its domain.

    Driven without a location, so that no reload comes between the two
    releases: what is checked here is `_preserve`, nothing else.
    """
    publish(*a_release())
    pack = await async_acquire_pack(hass, SECTION, DOMAIN, auto=True)
    updater = CatalogUpdater(hass, CATALOG_SPEC, "0.4.0", pack, auto_update=True)
    await updater.async_start()
    await settle(hass)
    assert updater.uses_shared

    publish(*a_release("2026.12.0", minimum="99.0.0"))
    await pack.async_check(force=True)
    await settle(hass)

    assert pack.installed is not None
    assert pack.installed.version == "2026.12.0"
    assert not updater.uses_shared
    assert updater.legacy_installed is not None
    assert updater.installed is not None
    assert updater.installed.version == "2026.11.0"
    washer = updater.view["categories"]["washer"]
    assert washer["name"] == {"en": "Washer 2026.11.0"}
    assert washer["image"] is not None
    assert washer["image"].startswith("/maintenance_hub_catalog/pack/")

    # A release it can read again: its own folder is emptied, the shared pack
    # serves once more
    publish(*a_release("2026.13.0"))
    await pack.async_check(force=True)
    await settle(hass)
    assert updater.uses_shared
    assert updater.legacy_installed is None
    assert not list(updater.root.iterdir())
    updater.async_stop()


async def test_a_download_that_fails_keeps_the_pack_in_place(
    hass: HomeAssistant,
    publish: Publish,
    shared: SharedPack,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    await setup_entry(hass, make_entry())
    publish(*a_release())

    async def refused(_client: PackClient, _item: PackEntry) -> bytes:
        raise PackError("download refused")

    monkeypatch.setattr(PackClient, "entry", refused)
    await shared.async_check()
    await settle(hass)

    updater = get_updater(hass, DOMAIN)
    assert updater is not None
    assert updater.last_error == "download refused"
    assert updater.installed is None and not updater.in_progress
    assert updater.progress is None
    with pytest.raises(HomeAssistantError) as raised:
        await updater.async_install()
    assert raised.value.translation_key == "catalog_install_failed"


async def test_nothing_is_installed_before_a_check_succeeds(
    hass: HomeAssistant,
) -> None:
    """GitHub is unreachable in the tests unless a release is published."""
    await setup_entry(hass, make_entry())
    updater = get_updater(hass, DOMAIN)
    pack = get_shared_pack(hass, SECTION)
    assert updater is not None and pack is not None
    assert updater.latest is None and not updater.update_available
    assert not pack.update_available
    assert updater.compatible and updater.installed is None
    assert updater.last_error is not None

    with pytest.raises(HomeAssistantError) as raised:
        await updater.async_install()
    assert raised.value.translation_key == "catalog_unknown"
    with pytest.raises(PackError, match="not been checked"):
        await pack.async_install()

    # An install already running is not started a second time
    pack.latest = parse_manifest(a_release()[0], SECTION)
    pack.in_progress = True
    await pack.async_install()
    assert pack.installed is None


async def test_a_holder_follows_the_shared_pack(
    hass: HomeAssistant, shared: SharedPack
) -> None:
    """What an editor holding the pack gets: a call on every change."""
    seen: list[int] = []
    remove = shared.async_add_listener(lambda: seen.append(1))
    await shared.async_check()
    assert seen == [1]
    remove()
    await shared.async_check()
    assert seen == [1]


# -- the catalog entities -----------------------------------------------------


async def test_the_update_entity_shows_a_release_it_cannot_install(
    hass: HomeAssistant, publish: Publish, shared: SharedPack
) -> None:
    await setup_entry(hass, make_entry())
    publish(*a_release(minimum="99.0.0"))
    await shared.async_check()
    await settle(hass)

    update_id = entity_id(hass, *UPDATE)
    state = hass.states.get(update_id)
    assert state is not None
    assert state.state == "on"
    assert state.attributes["installed_version"] == "0"
    assert state.attributes["latest_version"] == "2026.11.0"
    assert state.attributes["auto_update"] is True
    assert state.attributes["in_progress"] is False
    assert state.attributes["update_percentage"] is None
    assert "99.0.0 or newer" in state.attributes["release_summary"]
    assert state.attributes["release_url"].endswith("/tag/equipment-2026.11.0")

    with pytest.raises(HomeAssistantError) as raised:
        await hass.services.async_call(
            "update", "install", {"entity_id": update_id}, blocking=True
        )
    assert raised.value.translation_key == "catalog_incompatible"


async def test_the_update_entity_checks_and_reads_the_notes(
    hass: HomeAssistant,
    publish: Publish,
    shared: SharedPack,
    hass_ws_client: WebSocketGenerator,
) -> None:
    assert await async_setup_component(hass, "homeassistant", {})
    await setup_entry(hass, make_entry())
    publish(*a_release())
    update_id = entity_id(hass, *UPDATE)

    # *Check for updates*: the release is installed, automatic updates being on
    await hass.services.async_call(
        "homeassistant", "update_entity", {"entity_id": update_id}, blocking=True
    )
    await settle(hass)
    state = hass.states.get(update_id)
    assert state is not None
    assert state.state == "off"
    assert state.attributes["installed_version"] == "2026.11.0"
    assert state.attributes["release_summary"] is None

    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "update/release_notes", "entity_id": update_id}
    )
    assert (await client.receive_json())["result"] == "# equipment 2026.11.0"
    # A release published without notes has nothing to show
    assert shared.latest is not None
    shared.latest.notes = ""
    await client.send_json_auto_id(
        {"type": "update/release_notes", "entity_id": update_id}
    )
    assert (await client.receive_json())["result"] is None


async def test_the_switch_turns_automatic_installs_off_and_on(
    hass: HomeAssistant, publish: Publish, shared: SharedPack
) -> None:
    await setup_entry(hass, make_entry())
    switch_id = entity_id(hass, *SWITCH)
    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": switch_id}, blocking=True
    )
    await settle(hass)
    updater = get_updater(hass, DOMAIN)
    assert updater is not None and not updater.auto_update
    assert not shared.wants_auto
    state = hass.states.get(switch_id)
    assert state is not None and state.state == "off"

    # A release published meanwhile is announced, not installed
    publish(*a_release())
    await shared.async_check()
    await settle(hass)
    updater = get_updater(hass, DOMAIN)
    assert updater is not None
    assert updater.update_available and updater.installed is None

    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": switch_id}, blocking=True
    )
    await settle(hass)
    updater = get_updater(hass, DOMAIN)
    assert updater is not None
    assert updater.auto_update and not updater.update_available
    state = hass.states.get(switch_id)
    assert state is not None and state.state == "on"


async def test_the_button_takes_a_release_at_once(
    hass: HomeAssistant,
    publish: Publish,
    shared: SharedPack,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    await setup_entry(hass, make_entry())
    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": entity_id(hass, *SWITCH)}, blocking=True
    )
    # Turning it off reloads the location: let it come back with its button
    await settle(hass)
    button_id = entity_id(hass, *BUTTON)
    publish(*a_release())

    await hass.services.async_call(
        "button", "press", {"entity_id": button_id}, blocking=True
    )
    await settle(hass)
    updater = get_updater(hass, DOMAIN)
    assert updater is not None
    assert updater.installed is not None
    assert updater.installed.version == "2026.11.0"

    async def offline(_client: PackClient) -> Any:
        raise PackError("offline")

    monkeypatch.setattr(PackClient, "latest", offline)
    with pytest.raises(HomeAssistantError) as raised:
        await hass.services.async_call(
            "button", "press", {"entity_id": button_id}, blocking=True
        )
    assert raised.value.translation_key == "catalog_check_failed"


# -- the websocket commands of the card ---------------------------------------


async def test_the_websocket_serves_the_catalog(
    hass: HomeAssistant, publish: Publish, hass_ws_client: WebSocketGenerator
) -> None:
    """Driven on the catalog alone: a location reloading on an install would
    answer with the view it had read before the install."""
    entry = make_entry()
    entry.add_to_hass(hass)
    updater = await async_setup_catalog(hass, entry, CATALOG_SPEC)
    publish(*a_release())
    await updater.shared.async_check()

    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": f"{DOMAIN}/catalog"})
    message = await client.receive_json()
    assert message["success"]
    result = message["result"]
    assert result["section"] == SECTION
    assert result["format"] == MANIFEST_FORMAT
    assert result["version"] == "2026.11.0"
    assert result["updating"] is False
    assert "washer" in result["data"]["categories"]

    # `refresh` reads the folders again
    await client.send_json_auto_id({"type": f"{DOMAIN}/catalog", "refresh": True})
    assert (await client.receive_json())["success"]

    # A section this domain does not read
    await client.send_json_auto_id({"type": f"{DOMAIN}/catalog", "section": "plants"})
    message = await client.receive_json()
    assert message["error"]["code"] == "not_loaded"
    assert "plants" in message["error"]["message"]
    await async_unload_catalog(hass, entry, CATALOG_SPEC)


async def test_the_websocket_follows_the_state_of_the_catalog(
    hass: HomeAssistant, publish: Publish, hass_ws_client: WebSocketGenerator
) -> None:
    """The card is told when an install starts and when it is over.

    Driven on the catalog alone, without a location set up: a location reloads
    on every catalog change, which builds a new updater and leaves the
    subscription of the card behind.
    """
    entry = make_entry()
    entry.add_to_hass(hass)
    updater = await async_setup_catalog(hass, entry, CATALOG_SPEC)

    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": f"{DOMAIN}/catalog/subscribe"})
    assert (await client.receive_json())["success"]
    assert (await client.receive_json())["event"] == {
        "version": None,
        "updating": False,
    }

    publish(*a_release())
    await updater.shared.async_check()
    # The progress of a download leaves `{version, updating}` as it was: between
    # the two events below, nothing is sent
    assert (await client.receive_json())["event"] == {"version": None, "updating": True}
    assert (await client.receive_json())["event"] == {
        "version": "2026.11.0",
        "updating": False,
    }

    await client.send_json_auto_id(
        {"type": f"{DOMAIN}/catalog/subscribe", "section": "plants"}
    )
    assert (await client.receive_json())["error"]["code"] == "not_loaded"
    await async_unload_catalog(hass, entry, CATALOG_SPEC)


async def test_the_websocket_resolves_the_tasks_of_an_equipment(
    hass: HomeAssistant, publish: Publish, hass_ws_client: WebSocketGenerator
) -> None:
    entry = make_entry()
    entry.add_to_hass(hass)
    updater = await async_setup_catalog(hass, entry, CATALOG_SPEC)
    publish(*a_release())
    await updater.shared.async_check()

    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": f"{DOMAIN}/catalog/maintenance", "category_id": "washer"}
    )
    message = await client.receive_json()
    assert message["success"]
    (task,) = message["result"]["tasks"]
    assert task["task"] == "wash"
    assert task["name"] == {"en": "Wash the drum"}
    assert task["icon"] == "mdi:washing-machine"
    assert task["regulatory"] is False

    # The command stays registered once the last location is gone
    await async_unload_catalog(hass, entry, CATALOG_SPEC)
    await client.send_json_auto_id(
        {"type": f"{DOMAIN}/catalog/maintenance", "category_id": "washer"}
    )
    assert (await client.receive_json())["error"]["code"] == "not_loaded"


# -- several locations, several sections ---------------------------------------


async def test_the_catalog_entities_belong_to_the_first_location(
    hass: HomeAssistant,
) -> None:
    first = await setup_entry(hass, make_entry())
    # Let the first check, and the reload it causes, finish before adding a
    # second location: what is checked here is not that churn
    await settle(hass)
    second = await setup_entry(hass, make_entry(name="Piscine", entry_id="loc2"))
    await settle(hass)
    updater = get_updater(hass, DOMAIN)
    assert updater is not None
    assert updater.entry_ids == [first.entry_id, second.entry_id]
    assert updater.owner_entry_id == first.entry_id

    assert len(catalog_entities(hass, first, DOMAIN, "update")) == 1
    assert len(catalog_entities(hass, first, DOMAIN, "switch")) == 1
    assert len(catalog_entities(hass, first, DOMAIN, "button")) == 1
    assert catalog_entities(hass, first, DOMAIN, "sensor") == []
    # One catalog for the domain: the other locations host nothing
    for platform in ("update", "switch", "button"):
        assert catalog_entities(hass, second, DOMAIN, platform) == []


async def test_the_catalog_moves_to_the_location_that_stays(
    hass: HomeAssistant,
) -> None:
    first = await setup_entry(hass, make_entry())
    # Let the first check, and the reload it causes, finish before adding a
    # second location: what is checked here is not that churn
    await settle(hass)
    second = await setup_entry(hass, make_entry(name="Piscine", entry_id="loc2"))
    await settle(hass)

    assert await hass.config_entries.async_unload(first.entry_id)
    await settle(hass)
    updater = get_updater(hass, DOMAIN)
    assert updater is not None
    assert updater.entry_ids == [second.entry_id]
    assert hass.states.get(entity_id(hass, *SWITCH)) is not None

    # Forgetting a location that was never registered does nothing
    await async_unload_catalog(hass, first, CATALOG_SPEC)
    assert get_updater(hass, DOMAIN) is updater

    # The last location gives the catalog back
    assert await hass.config_entries.async_unload(second.entry_id)
    await settle(hass)
    assert get_updater(hass, DOMAIN) is None
    assert get_updaters(hass, DOMAIN) == []
    assert get_shared_pack(hass, SECTION) is None


async def test_the_pack_is_shared_between_its_holders(hass: HomeAssistant) -> None:
    """An editor takes the pack beside the integrations reading it."""
    await setup_entry(hass, make_entry())
    pack = get_shared_pack(hass, SECTION)
    assert pack is not None

    again = await async_acquire_pack(hass, SECTION, "editor", check_hours=1)
    assert again is pack
    assert pack.holders["editor"] == (False, 1)
    async_release_pack(hass, SECTION, "editor")
    assert "editor" not in pack.holders

    # A holder that gave it back already, or a section nobody reads
    async_release_pack(hass, SECTION, "editor")
    async_release_pack(hass, "plants", "editor")
    assert get_shared_pack(hass, SECTION) is pack

    # The last holder stops the periodic checks
    async_release_pack(hass, SECTION, DOMAIN)
    assert get_shared_pack(hass, SECTION) is None


@pytest.mark.usefixtures("section_registry")
async def test_a_domain_reading_a_second_section(hass: HomeAssistant) -> None:
    """Its folders, URLs and entity name carry the name of the section."""
    entry = await setup_entry(hass, make_entry())
    register_section("plants", {"plant": ("items", "plant.json")}, "me/house-catalog")
    spec = CatalogSpec(
        DOMAIN,
        "plants",
        "House plants",
        by_section=True,
        device_title=CATALOG_SPEC.title,
    )
    second = await async_setup_catalog(hass, entry, spec)
    await settle(hass)

    assert {updater.spec.section for updater in get_updaters(hass, DOMAIN)} == {
        SECTION,
        "plants",
    }
    assert get_updater(hass, DOMAIN, "plants") is second
    assert second.spec.suffix == "_plants"
    assert second.user_root.name == "catalog_user_plants"
    assert second.spec.repository == "me/house-catalog"
    assert second.client.repo == "me/house-catalog"

    # The entity of a section shows its name; the one the device is named after
    # takes the name of the device
    names = {
        entity.unique_id: entity.name
        for entity in catalog_entities(hass, entry, DOMAIN, "update")
    }
    assert names == {"catalog_equipment": None, "catalog_plants": "House plants"}
    # One switch and one button for the domain, on its first section
    assert len(catalog_entities(hass, entry, DOMAIN, "switch")) == 1

    await async_unload_catalog(hass, entry, spec)
    assert get_updater(hass, DOMAIN, "plants") is None
    assert get_shared_pack(hass, "plants") is None


async def test_a_writer_of_the_shared_user_layer_asks_for_a_reload(
    hass: HomeAssistant,
) -> None:
    """What a catalog editor does after writing in the shared user folder."""
    await setup_entry(hass, make_entry())
    updater = get_updater(hass, DOMAIN)
    assert updater is not None
    folder = updater.shared_root / "categories" / "mine"

    def _write() -> None:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "category.json").write_text(
            json.dumps({"name": {"en": "Mine"}, "scopes": ["home"], "icon": "mdi:cog"}),
            encoding="utf-8",
        )

    await hass.async_add_executor_job(_write)

    # Another section: this updater has nothing to reload
    async_dispatcher_send(hass, SIGNAL_USER_CATALOG_CHANGED, "plants")
    await settle(hass)
    assert "mine" not in updater.view["categories"]

    async_dispatcher_send(hass, SIGNAL_USER_CATALOG_CHANGED, SECTION)
    await settle(hass)
    assert updater.user_revision == 1
    mine = updater.view["categories"]["mine"]
    assert mine["source"] == "user"
    assert mine["image"] is None
