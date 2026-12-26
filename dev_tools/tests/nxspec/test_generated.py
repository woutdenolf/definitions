"""Generated content: the code must be correct for more than the examples."""

import tempfile
from pathlib import Path

from hypothesis import given

from ...nxspec.content import Item
from ...nxspec.hdf5 import read_hdf5
from ...nxspec.hdf5 import write_hdf5
from ...nxspec.random_content import contents
from ...nxspec.validate import validate_content
from .utils import describe


@given(contents())
def test_hdf5_file_has_the_same_content(root: Item) -> None:
    with tempfile.TemporaryDirectory() as directory:
        filename = Path(directory) / "data.h5"
        write_hdf5(filename, root)
        assert describe(read_hdf5(filename)) == describe(root)


@given(contents())
def test_what_is_after_an_ignored_item_is_ignored(root: Item) -> None:
    """check.coverage.ignored"""
    coverages = {result.path: result.coverage for result in validate_content(root)}
    for path, coverage in coverages.items():
        if path and coverages[path[:-1]] == "ignored":
            assert coverage == "ignored"


@given(contents())
def test_same_broken_rules_without_all_paths(root: Item) -> None:
    all_results = validate_content(root)
    results = validate_content(root, all_paths=False)
    assert {r.broken for r in results} == {r.broken for r in all_results}
