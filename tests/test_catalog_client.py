"""Shared ReefTech catalog client, the part without Home Assistant.

`catalog_pack.py` and `catalog_conversion.py` are copies of
reeftech-catalog/client/, synced by `scripts/sync_client.py`. They are the
gate every catalog release goes through, so they are checked here on their
own: what a manifest may say, what an archive may contain, how the layers
merge and which tasks an equipment ends up with.
"""

from __future__ import annotations

import hashlib
import io
import json
import zipfile
from collections.abc import AsyncIterator, Iterator
from pathlib import Path, PurePosixPath
from typing import Any, Self, cast

import aiohttp
import pytest

from custom_components.maintenance_hub import catalog_pack as pack
from custom_components.maintenance_hub.catalog_conversion import (
    convert,
    reading_range,
    table_bounds,
    to_value,
)
from custom_components.maintenance_hub.catalog_pack import (
    MANIFEST_FILE,
    MAX_ENTRY_BYTES,
    MAX_ENTRY_FILES,
    MAX_JSON_BYTES,
    REPO,
    Layer,
    PackClient,
    PackEntry,
    PackError,
    build_view,
    commit,
    copy_pack,
    download,
    extract_entry,
    is_compatible,
    parse_manifest,
    plan,
    prepare_staging,
    read_installed,
    read_layer,
    register_section,
    repo_of,
    resolve_maintenance,
    select,
    staging_dir,
    usable_icon,
    verify,
)

SECTION = "equipment"
VERSION = "2026.11.0"

TASK_JSON: dict[str, Any] = {
    "name": {"en": "Clean"},
    "icon": "mdi:broom",
    "schedule": {"type": "interval", "unit": "weeks", "every": {"default": 1}},
}
CATEGORY_JSON: dict[str, Any] = {
    "name": {"en": "Pool pump"},
    "scopes": ["pool"],
    "icon": "mdi:pump",
    "maintenance": [{"task": "clean"}],
}
ITEM_JSON: dict[str, Any] = {
    "category": "pool_pump",
    "brand": "Acme",
    "model": "1",
    "maintenance": [{"task": "clean", "regulatory": True}],
}


@pytest.fixture(autouse=True)
def _no_catalog_download() -> None:
    """Keep the real `PackClient.latest`: this file tests the client itself."""


# -- helpers ------------------------------------------------------------------


def zip_blob(files: dict[str, bytes | str]) -> bytes:
    """A zip archive holding `files` (deflated, so the blobs stay small)."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, body in files.items():
            archive.writestr(name, body)
    return buffer.getvalue()


def record(blob: bytes, name: str, kind: str, **extra: Any) -> dict[str, Any]:
    """The manifest record of an entry shipped as `blob`."""
    return {
        "kind": kind,
        "sha256": hashlib.sha256(blob).hexdigest(),
        "size": len(blob),
        "archive": f"{SECTION}-{VERSION}/{name}.zip",
        "since": VERSION,
        **extra,
    }


def an_entry(
    blob: bytes, name: str = "category.pool_pump", kind: str = "category"
) -> PackEntry:
    """A manifest entry built by hand, for the archive checks."""
    return PackEntry(
        name,
        kind,
        hashlib.sha256(blob).hexdigest(),
        len(blob),
        f"{SECTION}-{VERSION}/{name}.zip",
        VERSION,
    )


@pytest.fixture
def blobs() -> dict[str, bytes]:
    """One archive per entry of a small `equipment` release."""
    return {
        "tasks": zip_blob({"clean.json": json.dumps(TASK_JSON)}),
        "category.pool_pump": zip_blob(
            {"category.json": json.dumps(CATEGORY_JSON), "image.webp": b"webp"}
        ),
        "item.acme-1": zip_blob({"item.json": json.dumps(ITEM_JSON)}),
    }


@pytest.fixture
def data(blobs: dict[str, bytes]) -> dict[str, Any]:
    """A manifest of that release, as published."""
    entries = {
        name: record(blob, name, name.split(".", 1)[0]) for name, blob in blobs.items()
    }
    entries["category.pool_pump"]["scopes"] = ["pool"]
    entries["item.acme-1"]["scopes"] = ["pool"]
    return {
        "format": 1,
        "section": SECTION,
        "version": VERSION,
        "min_integration": {"maintenance_hub": "0.3.0"},
        "notes": "# equipment 2026.11.0",
        "entries": entries,
    }


def install_by_hand(root: Path, data: dict[str, Any], blobs: dict[str, bytes]) -> None:
    """Lay a release out on disk, as `commit` leaves it."""
    manifest = parse_manifest(data, SECTION)
    for name, entry in manifest.entries.items():
        extract_entry(blobs[name], entry, root / entry.rel_dir)
    (root / MANIFEST_FILE).write_text(json.dumps(data), encoding="utf-8")


# -- declaring a section ------------------------------------------------------


@pytest.fixture
def section_registry() -> Iterator[None]:
    """Undo what a test declares: the tables of the module are global."""
    tables = (pack.KIND_LAYOUT, pack.SECTION_KINDS, pack.SECTION_REPOS)
    saved = [dict(table) for table in tables]
    yield
    for table, before in zip(tables, saved, strict=True):
        table.clear()
        table.update(before)  # type: ignore[arg-type]


@pytest.mark.usefixtures("section_registry")
def test_register_section_adds_a_foreign_section() -> None:
    """Another catalog publishing its own section in this release format."""
    register_section("plants", {"plant": ("items", "plant.json")}, "me/house-catalog")
    assert pack.SECTION_KINDS["plants"] == frozenset({"plant"})
    assert pack.KIND_LAYOUT["plant"] == ("items", "plant.json")
    assert repo_of("plants") == "me/house-catalog"
    assert repo_of(SECTION) == REPO
    # Declaring it again with the same content is accepted and changes nothing
    register_section("plants", {"plant": ("items", "plant.json")}, "me/house-catalog")
    assert pack.SECTION_KINDS["plants"] == frozenset({"plant"})


@pytest.mark.usefixtures("section_registry")
def test_register_section_refuses_to_contradict_itself() -> None:
    register_section("plants", {"plant": ("items", "plant.json")}, "me/house-catalog")
    with pytest.raises(ValueError, match="already declared"):
        register_section(
            "plants", {"plant": ("items", "tree.json")}, "me/house-catalog"
        )


@pytest.mark.parametrize(
    ("section", "kinds", "repo"),
    [
        ("Plants", {"plant": ("items", "plant.json")}, "me/house"),  # bad section
        ("plants", {"plant": ("items", "plant.json")}, "nope"),  # bad repository
        ("plants", {}, "me/house"),  # no kind
        ("plants", {"Plant": ("items", "plant.json")}, "me/house"),  # bad kind
        ("plants", {"schema": ("items", "plant.json")}, "me/house"),  # reserved kind
        ("plants", {"plant": ("Items", "plant.json")}, "me/house"),  # bad folder
        ("plants", {"plant": ("items", "plant.txt")}, "me/house"),  # not a json
        ("plants", {"category": ("items", "plant.json")}, "me/house"),  # kind taken
    ],
)
@pytest.mark.usefixtures("section_registry")
def test_register_section_refuses_bad_declarations(
    section: str, kinds: dict[str, tuple[str, str]], repo: str
) -> None:
    with pytest.raises(ValueError):
        register_section(section, kinds, repo)
    assert section not in pack.SECTION_KINDS


# -- manifest -----------------------------------------------------------------


def test_parse_manifest_reads_a_release(data: dict[str, Any]) -> None:
    manifest = parse_manifest(data, SECTION)
    assert (manifest.section, manifest.version) == (SECTION, VERSION)
    assert manifest.min_integration == {"maintenance_hub": "0.3.0"}
    assert manifest.notes.startswith("# equipment")
    assert manifest.schema is None
    tasks = manifest.entries["tasks"]
    assert (tasks.entry_id, tasks.rel_dir) == ("tasks", PurePosixPath("tasks"))
    assert tasks.scopes is None
    category = manifest.entries["category.pool_pump"]
    assert category.entry_id == "pool_pump"
    assert category.rel_dir == PurePosixPath("categories/pool_pump")
    assert category.scopes == ("pool",)


def test_parse_manifest_reads_the_schema_record(data: dict[str, Any]) -> None:
    """A release may carry the JSON Schemas of its section, for the editors."""
    blob = zip_blob({"category.schema.json": "{}"})
    data["schema"] = record(blob, "schema", "schema")
    schema = parse_manifest(data, SECTION).schema
    assert schema is not None and schema.kind == "schema"


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: d.__setitem__("format", 2), "manifest format"),
        (lambda d: d.__setitem__("section", "supplements"), "manifest of section"),
        (lambda d: d.__setitem__("version", "a" * 50), "bad manifest version"),
        (lambda d: d.__setitem__("min_integration", []), "min_integration must be"),
        (lambda d: d.__setitem__("min_integration", {"x": 1}), "min_integration of x"),
        (lambda d: d.__setitem__("notes", 3), "notes must be a text"),
        (lambda d: d.pop("entries"), "entries must be an object"),
        (lambda d: d["entries"].__setitem__("tasks", []), "is not an object"),
        (
            lambda d: d["entries"]["tasks"].__setitem__("kind", "plant"),
            "not in section",
        ),
        (
            lambda d: d["entries"].__setitem__("task", d["entries"]["tasks"]),
            "entry name",
        ),
        (
            lambda d: d["entries"].__setitem__("acme", d["entries"]["item.acme-1"]),
            "entry name",
        ),
        (lambda d: d["entries"]["tasks"].__setitem__("sha256", "nope"), "bad sha256"),
        (lambda d: d["entries"]["tasks"].__setitem__("size", 0), "bad size"),
        (lambda d: d["entries"]["tasks"].__setitem__("size", True), "bad size"),
        (
            lambda d: d["entries"]["tasks"].__setitem__("size", MAX_ENTRY_BYTES + 1),
            "bad size",
        ),
        (
            lambda d: d["entries"]["tasks"].__setitem__("archive", "other-1.0/t.zip"),
            "bad archive",
        ),
        (
            lambda d: d["entries"]["tasks"].__setitem__("since", ""),
            "entry tasks version",
        ),
        (
            lambda d: d["entries"]["tasks"].__setitem__("scopes", ["ok", 2]),
            "bad scopes",
        ),
        (lambda d: d.__setitem__("schema", 3), "schema is not an object"),
    ],
)
def test_parse_manifest_refuses_a_broken_release(
    data: dict[str, Any], change: Any, message: str
) -> None:
    change(data)
    with pytest.raises(PackError, match=message):
        parse_manifest(data, SECTION)


def test_parse_manifest_refuses_what_is_not_a_manifest() -> None:
    with pytest.raises(PackError, match="unknown section"):
        parse_manifest({}, "plants")
    with pytest.raises(PackError, match="not an object"):
        parse_manifest([], SECTION)


def test_select_keeps_the_entries_a_consumer_reads(data: dict[str, Any]) -> None:
    manifest = parse_manifest(data, SECTION)
    assert select(manifest, None) is manifest
    kept = select(manifest, ["aquarium"])
    # The task library has no scope: every consumer gets it
    assert set(kept.entries) == {"tasks"}
    assert set(kept.raw["entries"]) == {"tasks"}
    assert set(select(manifest, ["pool"]).entries) == set(manifest.entries)


def test_is_compatible_compares_the_integration_version(data: dict[str, Any]) -> None:
    manifest = parse_manifest(data, SECTION)
    assert is_compatible(manifest, "maintenance_hub", "v0.4.0")
    assert is_compatible(manifest, "maintenance_hub", "0.3.0")
    assert not is_compatible(manifest, "maintenance_hub", "0.2.9")
    # No minimum for that consumer, and a version that cannot be compared
    assert is_compatible(manifest, "redsea", "0.0.1")
    assert not is_compatible(manifest, "maintenance_hub", "not a version")


# -- installed pack -----------------------------------------------------------


def test_read_installed_wants_every_entry_on_disk(
    tmp_path: Path, data: dict[str, Any], blobs: dict[str, bytes]
) -> None:
    root = tmp_path / "pack"
    assert read_installed(root, SECTION) is None  # no manifest at all
    install_by_hand(root, data, blobs)
    manifest = read_installed(root, SECTION)
    assert manifest is not None and manifest.version == VERSION
    # A folder deleted by hand, or a backup restored without the pack
    (root / "categories" / "pool_pump" / "category.json").unlink()
    assert read_installed(root, SECTION) is None
    for path in sorted((root / "tasks").glob("*.json")):
        path.unlink()
    assert read_installed(root, SECTION) is None


def test_read_installed_ignores_an_unreadable_manifest(tmp_path: Path) -> None:
    tmp_path.mkdir(exist_ok=True)
    (tmp_path / MANIFEST_FILE).write_text("{oops", encoding="utf-8")
    assert read_installed(tmp_path, SECTION) is None


def test_plan_downloads_only_what_changed(
    data: dict[str, Any], blobs: dict[str, bytes]
) -> None:
    installed = parse_manifest(data, SECTION)
    newer = json.loads(json.dumps(data))
    newer["entries"]["item.acme-1"]["sha256"] = "0" * 64
    newer["entries"]["item.new"] = record(blobs["item.acme-1"], "item.new", "item")
    keep, fetch = plan(installed, parse_manifest(newer, SECTION))
    assert [entry.name for entry in keep] == ["category.pool_pump", "tasks"]
    assert [entry.name for entry in fetch] == ["item.acme-1", "item.new"]
    # Nothing installed yet: everything is downloaded
    keep, fetch = plan(None, installed)
    assert not keep and len(fetch) == 3


def test_verify_checks_size_and_checksum(blobs: dict[str, bytes]) -> None:
    blob = blobs["tasks"]
    entry = an_entry(blob, "tasks", "tasks")
    verify(blob, entry)
    with pytest.raises(PackError, match="bytes, expected"):
        verify(blob + b"x", entry)
    with pytest.raises(PackError, match="checksum mismatch"):
        verify(b"x" * len(blob), entry)


def test_extract_entry_writes_the_files(
    tmp_path: Path, blobs: dict[str, bytes]
) -> None:
    blob = blobs["category.pool_pump"]
    extract_entry(blob, an_entry(blob), tmp_path / "pool_pump")
    assert (tmp_path / "pool_pump" / "image.webp").read_bytes() == b"webp"
    assert (
        json.loads((tmp_path / "pool_pump" / "category.json").read_text())
        == CATEGORY_JSON
    )


@pytest.mark.parametrize(
    ("blob", "message"),
    [
        (b"not a zip", "not a zip archive"),
        (zip_blob({}), "0 files"),
        (zip_blob({f"f{i}.json": "{}" for i in range(MAX_ENTRY_FILES + 1)}), "files"),
        (zip_blob({"../evil.json": "{}"}), "unexpected file"),
        (zip_blob({"sub/category.json": "{}"}), "unexpected file"),
        (zip_blob({"category.json": "{}", "run.sh": "echo"}), "unexpected file"),
        (zip_blob({"category.json": "{oops"}), "unreadable"),
        (zip_blob({"category.json": "[]"}), "is not an object"),
        (zip_blob({"image.webp": b"webp"}), "no category.json"),
        (
            zip_blob(
                {"category.json": "{}", "big.json": b"0" * (4 * MAX_ENTRY_BYTES + 1)}
            ),
            "too big once extracted",
        ),
    ],
)
def test_extract_entry_refuses_a_suspect_archive(
    tmp_path: Path, blob: bytes, message: str
) -> None:
    with pytest.raises(PackError, match=message):
        extract_entry(blob, an_entry(blob), tmp_path / "pool_pump")
    assert not (tmp_path / "pool_pump").exists()


def test_extract_entry_of_the_schema_needs_no_descriptor(tmp_path: Path) -> None:
    """The schema archive holds JSON files, with no descriptor of its own."""
    blob = zip_blob({"category.schema.json": "{}"})
    extract_entry(blob, an_entry(blob, "schema", "schema"), tmp_path / "schema")
    assert (tmp_path / "schema" / "category.schema.json").is_file()


def test_install_cycle_swaps_the_pack_in_one_move(
    tmp_path: Path, data: dict[str, Any], blobs: dict[str, bytes]
) -> None:
    """What `SharedPack.async_install` does: keep, stage, commit."""
    root = tmp_path / "pack"
    install_by_hand(root, data, blobs)
    installed = parse_manifest(data, SECTION)

    newer = json.loads(json.dumps(data))
    newer["version"] = "2026.12.0"
    newer["entries"]["item.acme-1"]["sha256"] = hashlib.sha256(b"other").hexdigest()
    latest = parse_manifest(newer, SECTION)

    keep, fetch = plan(installed, latest)
    staging = prepare_staging(root, keep)
    assert staging == staging_dir(root) == root.with_name("pack.new")
    assert (staging / "categories" / "pool_pump" / "category.json").is_file()
    assert not (staging / "items").exists()
    for entry in fetch:
        extract_entry(blobs[entry.name], entry, staging / entry.rel_dir)
    commit(root, staging, latest)

    assert not staging.exists() and not root.with_name("pack.old").exists()
    reread = read_installed(root, SECTION)
    assert reread is not None and reread.version == "2026.12.0"


def test_copy_pack_replaces_the_destination(
    tmp_path: Path, data: dict[str, Any], blobs: dict[str, bytes]
) -> None:
    source = tmp_path / "shared"
    install_by_hand(source, data, blobs)
    dest = tmp_path / "own" / "catalog"
    dest.mkdir(parents=True)
    (dest / "stale.json").write_text("{}", encoding="utf-8")
    copy_pack(source, dest)
    assert not (dest / "stale.json").exists()
    assert read_installed(dest, SECTION) is not None


# -- network ------------------------------------------------------------------


class FakeContent:
    """The chunked body of a fake response."""

    def __init__(self, chunks: list[bytes]) -> None:
        """Serve these chunks, in order."""
        self._chunks = chunks

    async def iter_chunked(self, _size: int) -> AsyncIterator[bytes]:
        """Yield the chunks."""
        for chunk in self._chunks:
            yield chunk


class FakeResponse:
    """A response `download` can read."""

    def __init__(self, status: int, chunks: list[bytes]) -> None:
        """Answer with this status and this body."""
        self.status = status
        self.content = FakeContent(chunks)

    async def __aenter__(self) -> Self:
        """Enter the `async with` of `download`."""
        return self

    async def __aexit__(self, *_exc: object) -> bool:
        """Leave it, swallowing nothing."""
        return False


class FakeSession:
    """Just enough of `aiohttp.ClientSession` for the client."""

    def __init__(
        self,
        body: bytes = b"",
        *,
        status: int = 200,
        error: Exception | None = None,
        chunk: int = 8,
    ) -> None:
        """Answer every GET with this body, status or error."""
        self._chunks = [body[i : i + chunk] for i in range(0, len(body), chunk)]
        self._status = status
        self._error = error
        self.urls: list[str] = []

    def get(self, url: str, **_kwargs: Any) -> FakeResponse:
        """Record the URL and answer."""
        self.urls.append(url)
        if self._error is not None:
            raise self._error
        return FakeResponse(self._status, self._chunks)


def session_of(fake: FakeSession) -> aiohttp.ClientSession:
    """The fake session, as the client expects to receive it."""
    return cast("aiohttp.ClientSession", fake)


async def test_download_reads_a_body() -> None:
    fake = FakeSession(b"a" * 20)
    assert await download(session_of(fake), "https://x/y", 100) == b"a" * 20
    assert fake.urls == ["https://x/y"]


@pytest.mark.parametrize(
    ("fake", "limit", "message"),
    [
        (FakeSession(status=404), 100, "HTTP 404"),
        (FakeSession(b"a" * 20), 10, "more than 10 bytes"),
        (FakeSession(error=aiohttp.ClientError("reset")), 100, "reset"),
        (FakeSession(error=TimeoutError("too slow")), 100, "too slow"),
    ],
)
async def test_download_turns_every_failure_into_a_pack_error(
    fake: FakeSession, limit: int, message: str
) -> None:
    with pytest.raises(PackError, match=message):
        await download(session_of(fake), "https://x/y", limit)


def test_pack_client_urls() -> None:
    client = PackClient(session_of(FakeSession()), SECTION)
    assert client.repo == REPO
    assert client.manifest_url.endswith(f"/download/{SECTION}-latest/{MANIFEST_FILE}")
    assert client.release_url(VERSION).endswith(f"/tag/{SECTION}-{VERSION}")
    other = PackClient(session_of(FakeSession()), SECTION, "me/fork")
    assert other.base_url == "https://github.com/me/fork/releases"


async def test_pack_client_reads_the_release(
    data: dict[str, Any], blobs: dict[str, bytes]
) -> None:
    body = json.dumps(data).encode()
    client = PackClient(session_of(FakeSession(body)), SECTION)
    manifest = await client.latest()
    assert manifest.version == VERSION

    blob = blobs["tasks"]
    entry = manifest.entries["tasks"]
    client = PackClient(session_of(FakeSession(blob)), SECTION)
    assert await client.entry(entry) == blob
    client = PackClient(session_of(FakeSession(b"wrong")), SECTION)
    with pytest.raises(PackError):
        await client.entry(entry)


@pytest.mark.parametrize("body", [b"{oops", b"\xff\xfe"])
async def test_pack_client_refuses_an_unreadable_manifest(body: bytes) -> None:
    client = PackClient(session_of(FakeSession(body)), SECTION)
    with pytest.raises(PackError, match="unreadable manifest"):
        await client.latest()


# -- merged view --------------------------------------------------------------


def write_layer(root: Path, *, thumb: bool = False) -> Layer:
    """A layer folder holding one task, one category and one item."""
    (root / "tasks").mkdir(parents=True)
    (root / "tasks" / "clean.json").write_text(json.dumps(TASK_JSON), encoding="utf-8")
    category = root / "categories" / "pool_pump"
    category.mkdir(parents=True)
    (category / "category.json").write_text(json.dumps(CATEGORY_JSON), encoding="utf-8")
    (category / "image.webp").write_bytes(b"webp")
    if thumb:
        (category / "thumb.webp").write_bytes(b"thumb")
    item = root / "items" / "acme-1"
    item.mkdir(parents=True)
    (item / "item.json").write_text(json.dumps(ITEM_JSON), encoding="utf-8")
    return Layer("builtin", root, "/hub_catalog/builtin", "v1")


def test_read_layer_reads_the_folders_of_a_section(tmp_path: Path) -> None:
    layer = write_layer(tmp_path / "builtin")
    root = layer.root
    # Everything whose id the catalog would not accept is left out
    (root / "tasks" / "Bad Name.json").write_text("{}", encoding="utf-8")
    (root / "categories" / "Nope").mkdir()
    (root / "categories" / "loose.json").write_text("{}", encoding="utf-8")
    (root / "categories" / "empty").mkdir()

    groups = read_layer(layer, SECTION)
    assert set(groups["tasks"]) == {"clean"}
    assert set(groups["categories"]) == {"pool_pump"}
    assert set(groups["items"]) == {"acme-1"}
    category = groups["categories"]["pool_pump"]
    assert category["source"] == "builtin"
    assert (
        category["image"] == "/hub_catalog/builtin/categories/pool_pump/image.webp?v=v1"
    )
    assert category["thumb"] == category["image"]
    item = groups["items"]["acme-1"]
    assert item["image"] is None and item["thumb"] is None


def test_read_layer_serves_the_thumbnail_when_there_is_one(tmp_path: Path) -> None:
    layer = write_layer(tmp_path / "user", thumb=True)
    category = read_layer(layer, SECTION)["categories"]["pool_pump"]
    assert category["thumb"].endswith("/thumb.webp?v=v1")


def test_read_layer_skips_unreadable_files(tmp_path: Path, caplog: Any) -> None:
    root = tmp_path / "user"
    (root / "tasks").mkdir(parents=True)
    (root / "tasks" / "huge.json").write_text(
        " " * (MAX_JSON_BYTES + 1), encoding="utf-8"
    )
    (root / "tasks" / "broken.json").write_text("{oops", encoding="utf-8")
    (root / "tasks" / "list.json").write_text("[]", encoding="utf-8")
    groups = read_layer(Layer("user", root, "/u", "u1"), SECTION)
    assert groups["tasks"] == {}
    assert "too big" in caplog.text
    assert "not an object" in caplog.text


def test_build_view_merges_the_layers(tmp_path: Path) -> None:
    builtin = write_layer(tmp_path / "builtin")
    user_root = tmp_path / "user"
    folder = user_root / "categories" / "pool_pump"
    folder.mkdir(parents=True)
    (folder / "category.json").write_text(
        json.dumps({**CATEGORY_JSON, "name": {"en": "My pump"}}), encoding="utf-8"
    )
    user = Layer("user", user_root, "/hub_catalog/user", "user")

    view = build_view([builtin, user], SECTION)
    assert view["categories"]["pool_pump"]["name"] == {"en": "My pump"}
    assert view["categories"]["pool_pump"]["source"] == "user"
    assert view["tasks"]["clean"]["icon"] == "mdi:broom"
    # An item with no scope of its own takes those of its category
    assert view["items"]["acme-1"]["scopes"] == ["pool"]


def test_build_view_drops_what_is_out_of_scope(tmp_path: Path) -> None:
    builtin = write_layer(tmp_path / "builtin")
    orphan = builtin.root / "items" / "orphan-1"
    orphan.mkdir(parents=True)
    (orphan / "item.json").write_text(
        json.dumps({"category": "vanished", "brand": "X"}), encoding="utf-8"
    )

    aquarium = build_view([builtin], SECTION, ["aquarium"])
    assert not aquarium["categories"] and not aquarium["items"]
    pool = build_view([builtin], SECTION, ["pool"])
    # The item of an unknown category is dropped whatever the scopes
    assert set(pool["items"]) == {"acme-1"}
    assert set(pool["categories"]) == {"pool_pump"}


def test_build_view_of_a_section_without_categories(tmp_path: Path) -> None:
    """Only `equipment` resolves categories; the other sections are a flat list."""
    root = tmp_path / "supplements"
    folder = root / "items" / "reef-energy-a"
    folder.mkdir(parents=True)
    (folder / "supplement.json").write_text(
        json.dumps({"brand": "Red Sea"}), encoding="utf-8"
    )
    view = build_view([Layer("pack", root, "/u", "v1")], "supplements", ["aquarium"])
    assert set(view["items"]) == {"reef-energy-a"}


def test_usable_icon_needs_an_available_icon_set() -> None:
    assert usable_icon("mdi:water") == "mdi:water"
    assert usable_icon("redsea:tank") is None
    assert usable_icon("redsea:tank", ("mdi", "redsea")) == "redsea:tank"
    assert usable_icon("water") is None
    assert usable_icon(None) is None


def test_resolve_maintenance_overrides_the_category_with_the_item() -> None:
    view: dict[str, Any] = {
        "tasks": {
            "clean": {
                "name": {"en": "Clean"},
                "icon": "mdi:broom",
                "schedule": {"weeks": 1},
            },
            "check": {
                "name": {"en": "Check"},
                "icon": "redsea:tank",
                "regulatory": True,
            },
        },
        "categories": {
            "pool_pump": {
                "maintenance": [
                    {"task": "clean"},
                    {"task": "check"},
                    {"task": "gone"},
                    "bad",
                ]
            }
        },
        "items": {
            "acme-1": {
                "category": "pool_pump",
                "maintenance": [
                    {"task": "clean", "schedule": {"weeks": 4}, "regulatory": True}
                ],
            },
            "acme-2": {
                "category": "pool_pump",
                "inherit_maintenance": False,
                "maintenance": [{"task": "check"}],
            },
        },
    }
    tasks = {task["task"]: task for task in resolve_maintenance(view, "acme-1")}
    assert set(tasks) == {"clean", "check"}
    assert tasks["clean"]["schedule"] == {"weeks": 4}
    assert tasks["clean"]["regulatory"] is True
    assert tasks["clean"]["icon"] == "mdi:broom"
    # The `redsea:` icon set is not available here, and the task keeps its flag
    assert tasks["check"]["icon"] is None
    assert tasks["check"]["regulatory"] is True
    assert tasks["check"]["schedule"] is None

    # An equipment refusing the tasks of its category keeps only its own
    assert [t["task"] for t in resolve_maintenance(view, "acme-2")] == ["check"]
    # By category, and with nothing to resolve
    assert len(resolve_maintenance(view, category_id="pool_pump")) == 2
    assert resolve_maintenance(view) == []


# -- water test conversion ----------------------------------------------------

TABLE: dict[str, Any] = {
    "points": [
        {"amount": 2.0, "value": 25.0},
        {"amount": 0.0, "value": 0.0},
        {"amount": 1.0, "value": 10.0},
    ]
}
TITRATION: dict[str, Any] = {"method": "titration", "table": TABLE}


def test_table_bounds_and_reading_range() -> None:
    assert table_bounds(TABLE) == (0.0, 2.0)
    assert reading_range(TITRATION) == (0.0, 25.0)
    direct = {"method": "direct", "range": {"min": 0, "max": 5}}
    assert reading_range(direct) == (0, 5)
    assert reading_range({"method": "direct"}) is None


def test_to_value_interpolates_between_two_points() -> None:
    assert to_value(TABLE, 0.0) == 0.0
    assert to_value(TABLE, 0.5) == 5.0
    assert to_value(TABLE, 1.5) == 17.5
    assert to_value(TABLE, 2.0) == 25.0


def test_to_value_never_extrapolates() -> None:
    """Outside the table of the manufacturer a dose would rest on a guess."""
    assert to_value(TABLE, -0.1) is None
    assert to_value(TABLE, 2.1) is None


def test_convert_follows_the_method_of_the_test() -> None:
    assert convert({"method": "direct"}, 8.1) == 8.1
    assert convert(TITRATION, 1.0) == 10.0
    assert convert(TITRATION, 9.0) is None
