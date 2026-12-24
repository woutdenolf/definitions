"""The content of an HDF5 file, and the command that checks it."""

from pathlib import Path
from typing import Dict
from typing import Set

import h5py
import numpy
import pytest

from ...__main__ import main
from ...nxspec.hdf5 import read_hdf5
from ...nxspec.validate import validate_content


@pytest.fixture
def filename(tmp_path: Path) -> Path:
    filename = tmp_path / "data.h5"
    with h5py.File(filename, "w") as root:
        _add_group(root, "entry", "NXentry")
    return filename


def _add_group(parent: h5py.Group, name: str, nx_class: object) -> h5py.Group:
    group = parent.create_group(name)
    group.attrs["NX_class"] = nx_class
    return group


def _broken_rules(filename: Path) -> Dict[str, Set[str]]:
    results = validate_content(read_hdf5(filename), all_paths=False)
    return {"/" + "/".join(r.path): set(r.broken) for r in results if r.broken}


@pytest.mark.parametrize(
    "nx_class, is_base_class",
    [
        ("NXdata", True),
        (numpy.bytes_("NXdata"), True),
        (["NXdata"], False),
        ("", False),
        (5, False),
    ],
)
def test_class(filename: Path, nx_class: object, is_base_class: bool) -> None:
    with h5py.File(filename, "a") as root:
        _add_group(root["entry"], "data", nx_class)

    expected = {} if is_base_class else {"/entry/data": {"check.group.base-class"}}
    assert _broken_rules(filename) == expected


def test_properties_are_not_attributes(filename: Path) -> None:
    with h5py.File(filename, "a") as root:
        title = root["entry"].create_dataset("title", data="Water")
        title.attrs.update({"units": "m", "target": "/entry/title", "my_note": "x"})

    assert _broken_rules(filename) == {
        "/entry/title/@my_note": {"check.attribute.described"}
    }


@pytest.mark.parametrize("kind", ["hard", "soft", "external"])
def test_two_locations(filename: Path, kind: str) -> None:
    """The same sample is ignored on one path and judged on the other."""
    with h5py.File(filename, "a") as root:
        entry = root["entry"]
        stuff = _add_group(entry, "stuff", "NXcollection")
        raw = _add_group(stuff, "raw", "NXsample")
        raw["my_value"] = 5
        entry["sample"] = {
            "hard": raw,
            "soft": h5py.SoftLink(raw.name),
            "external": h5py.ExternalLink(str(filename), raw.name),
        }[kind]

    assert _broken_rules(filename) == {
        "/entry/sample/my_value": {"check.field.described"}
    }


@pytest.mark.parametrize("kind", ["hard", "soft", "external", "other file"])
def test_location_of_root_group(filename: Path, kind: str) -> None:
    """The root group has the class NXroot, also without ``NX_class``."""
    other = filename.with_name("other.h5")
    h5py.File(other, "w").close()

    with h5py.File(filename, "a") as root:
        root["entry/top"] = {
            "hard": root["/"],
            "soft": h5py.SoftLink("/"),
            "external": h5py.ExternalLink(str(filename), "/"),
            "other file": h5py.ExternalLink(str(other), "/"),
        }[kind]

    assert _broken_rules(filename) == {"/entry/top": {"check.group.described"}}


def test_missing_item(filename: Path) -> None:
    with h5py.File(filename, "a") as root:
        root["entry/scan"] = h5py.SoftLink("/entry/missing")

        # NXdata ignores extra fields, but not extra groups
        data = _add_group(root["entry"], "data", "NXdata")
        data["x"] = h5py.SoftLink("/entry/missing")

        notes = _add_group(root["entry"], "notes", "NXcollection")
        notes["ignored"] = h5py.SoftLink("/entry/missing")

    assert _broken_rules(filename) == {
        "/entry/scan": {"data.item.existence"},
        "/entry/data/x": {"data.item.existence"},
    }


def test_group_in_itself(filename: Path) -> None:
    with h5py.File(filename, "a") as root:
        data = _add_group(root["entry"], "data", "NXdata")
        data["again"] = data

    assert _broken_rules(filename) == {}


def test_definition_and_default(filename: Path) -> None:
    """The reader gives the strings that the check needs."""
    with h5py.File(filename, "a") as root:
        root["entry"].attrs["default"] = "missing"
        root["entry/definition"] = "NXmxx"

    assert _broken_rules(filename) == {
        "/entry/@default": {"convention.default.last-group"},
        "/entry/definition": {"convention.definition.application"},
    }


def test_nexus_link(filename: Path) -> None:
    """NXcxi_ptycho has a NeXus link ``data_1`` in ``detector_1``."""
    with h5py.File(filename, "a") as root:
        root["entry/definition"] = "NXcxi_ptycho"
        instrument = _add_group(root["entry"], "instrument_1", "NXinstrument")
        detector = _add_group(instrument, "detector_1", "NXdetector")
        detector["data_1"] = [1, 2]
        detector["data_2"] = [1, 2]

    assert _broken_rules(filename) == {
        "/entry/instrument_1/detector_1/data_2": {"check.field.described"}
    }


def test_two_application_definitions(filename: Path) -> None:
    """Only NXtomo describes ``y_translation``."""
    with h5py.File(filename, "a") as root:
        root["entry/definition"] = "NXtomo"
        sample = _add_group(root["entry"], "sample", "NXsample")
        sample["y_translation"] = [0, 1]
        _add_group(root, "raw", "NXentry")["sample"] = sample

    assert _broken_rules(filename) == {
        "/raw/sample/y_translation": {"check.field.described"}
    }


def test_command(filename: Path, capsys: pytest.CaptureFixture) -> None:
    assert main(["", "validate", str(filename)]) == 0
    with h5py.File(filename, "a") as root:
        root["entry/my_value"] = 5
        root["entry/my-value"] = 5
    assert main(["", "validate", str(filename)]) == 1

    lines = capsys.readouterr().out.splitlines()
    assert "not recommended  /entry/my_value  check.field.described.draft" in lines
    assert "2 valid, 1 invalid, 1 not recommended" in lines


@pytest.mark.parametrize(
    "option, has_rule_text, has_valid_items, has_all_paths",
    [
        ("-v", True, False, False),
        ("-vv", True, True, False),
        ("-vvv", True, True, True),
    ],
)
def test_verbose_command(
    filename: Path,
    capsys: pytest.CaptureFixture,
    option: str,
    has_rule_text: bool,
    has_valid_items: bool,
    has_all_paths: bool,
) -> None:
    with h5py.File(filename, "a") as root:
        root["entry/my_value"] = 5
        root["entry2"] = root["entry"]
    main(["", "validate", str(filename), option])

    lines = capsys.readouterr().out.splitlines()
    assert ("  A field SHOULD be described." in lines) == has_rule_text
    assert ("valid            /entry" in lines) == has_valid_items
    other_path = "not recommended  /entry2/my_value  check.field.described.draft"
    assert (other_path in lines) == has_all_paths


def test_generate_command(tmp_path: Path) -> None:
    filename = tmp_path / "random.h5"
    assert main(["", "generate", str(filename)]) == 0
    assert [item.name for item in read_hdf5(filename).content if item.kind == "group"]
