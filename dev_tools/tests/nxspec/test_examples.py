"""Checks the expected result of each example in the chapter "NeXus Specification"."""

import shutil
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

import pytest

from ...ext.nxspec._approved import without_number
from ...nxspec.content import Item
from ...nxspec.content import different_items
from ...nxspec.example import read_example
from ...nxspec.hdf5 import read_hdf5
from ...nxspec.hdf5 import write_hdf5
from ...nxspec.validate import Result
from ...nxspec.validate import validate_content
from .utils import SPEC_DIR
from .utils import build_statements
from .utils import describe


@pytest.fixture(scope="module")
def examples(tmp_path_factory: pytest.TempPathFactory) -> List[Dict[str, Any]]:
    srcdir = tmp_path_factory.mktemp("examples") / "source"
    shutil.copytree(SPEC_DIR, srcdir)
    exported, _ = build_statements(srcdir)
    return exported["examples"]


def test_expected_results(examples: List[Dict[str, Any]]) -> None:
    assert examples
    for example in examples:
        root, paths = read_example([line["text"] for line in example["file"]])
        expected = [
            (
                paths[number],
                line["coverage"],
                sorted(map(without_number, line["breaks"])),
            )
            for number, line in enumerate(example["file"])
            if line["coverage"]
        ]
        results = [
            (_shown_path(result), result.coverage, sorted(result.broken))
            for result in validate_content(root)
        ]
        where = f"{example['docname']}.rst, example at line {example['line']}"
        shown = set(paths.values())
        assert sorted(r for r in results if r[0] in shown) == sorted(expected), where
        # The guide says that a path without a line breaks no rule
        assert [r for r in results if r[0] not in shown and r[2]] == [], where


def test_hdf5_file_of_example(examples: List[Dict[str, Any]], tmp_path: Path) -> None:
    """An HDF5 file with the content of an example has the same content."""
    roots = [read_example([x["text"] for x in e["file"]])[0] for e in examples]
    roots = [root for root in roots if _can_store_in_hdf5(root)]
    assert roots
    for number, root in enumerate(roots):
        write_hdf5(tmp_path / f"{number}.h5", root)
        content = read_hdf5(tmp_path / f"{number}.h5")
        assert describe(content) == describe(root)


def _can_store_in_hdf5(root: Item) -> bool:
    """If there is one root, a field contains only attributes, an attribute contains
    nothing, and each item has its own name, which is not empty."""
    if root.other_roots:
        return False
    for item in different_items(root).values():
        for child in item.content:
            attributes = all(
                c.kind == "attribute" and not c.content for c in child.content
            )
            if child.kind in ("field", "attribute") and not (
                attributes and (child.kind == "field" or not child.content)
            ):
                return False
        steps = [child.step for child in item.content]
        if len(steps) != len(set(steps)) or not all(c.name for c in item.content):
            return False
    return True


def _shown_path(result: Result) -> str:
    """An example shows only the last group to which ``default`` leads."""
    steps = [
        step.split("/")[-1] if previous == "@default" else step
        for previous, step in zip(("", *result.path), result.path)
    ]
    return "/" + "/".join(steps)
