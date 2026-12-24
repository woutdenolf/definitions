from xml.etree import ElementTree

import pytest

from ..nxdl import find_definition
from ..nxdl import iter_definitions
from ..nxdl import nxdl_schema
from ..nxdl import validate_definition
from ..nxdl import validate_nxdl
from .utils import pytest_path_param_id


def test_iter_definitions():
    all_files = set(iter_definitions())
    assert all_files
    base_files = set(iter_definitions("base_classes"))
    assert base_files
    assert not (base_files - all_files)


def test_find_definition():
    assert find_definition("NXroot")
    assert not find_definition("NXwrong")
    assert not find_definition("NXroot", "applications")


@pytest.fixture(scope="module")
def xml_schema():
    return nxdl_schema()


def test_nxdl_syntax():
    validate_nxdl()


@pytest.mark.parametrize(
    "nxdl_file", list(iter_definitions()), ids=pytest_path_param_id
)
def test_nexus_syntax(nxdl_file, xml_schema):
    validate_definition(nxdl_file, xml_schema)


def test_classes_that_ignore_everything():
    """See the statement language.class.ignore-all"""
    roots = [ElementTree.parse(path).getroot() for path in iter_definitions()]
    ignores = (
        "ignoreDeclared",
        "ignoreExtraGroups",
        "ignoreExtraFields",
        "ignoreExtraAttributes",
    )
    ignoring = [
        root for root in roots if all(root.get(name) == "true" for name in ignores)
    ]
    assert {root.get("name") for root in ignoring} == {"NXcollection", "NXpdb"}

    kinds = ("group", "field", "attribute", "link", "choice")
    declaring = {
        root.get("name")
        for root in ignoring
        for child in root
        if child.tag.partition("}")[2] in kinds
    }
    assert not declaring
