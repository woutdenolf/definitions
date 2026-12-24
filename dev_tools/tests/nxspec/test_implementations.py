"""The code in ``dev_tools/nxspec/statements`` is complete."""

import re

from ...nxspec.statements.areas import implementations
from .utils import SPEC_DIR

NO_CODE = {
    "it only gives a word to a part of a data file, of NeXus or of a statement": """
        data.file data.file.content data.group data.group.class
        data.field data.field.units data.attribute data.item.location
        data.item.missing data.root data.item data.item.below
        data.item.name data.item.value data.item.data-type
        data.item.shape data.item.properties
        language.class language.item language.name language.group.type nxdl.file storage-hdf5.file
        check.validity.rule check.validity.key-word
    """,
    "the code that follows the paths does this": """
        check.item.kind check.item.path check.item.parent
    """,
    "each data file follows it": "data.root.name",
    "it is about NXDL files": """
        language.name.length language.item.name-pattern language.class.name-pattern
        language.class.ignore-all
    """,
    "the reader of HDF5 files does this": """
        storage-hdf5.item.name storage-hdf5.item.location
    """,
    "the NeXus classes of this repository are always used": "check.file.release",
    "there is no reader for this file format": """
        storage-hdf4.file storage-hdf4.item storage-hdf4.item.name
        storage-hdf4.attribute storage-hdf4.item.location
        storage-hdf4.group.class storage-hdf4.field.units
        storage-xml.file storage-xml.item storage-xml.item.name
        storage-xml.attribute storage-xml.item.location
        storage-xml.group.class storage-xml.field.type storage-xml.field.units
        storage-zarr.file storage-zarr.item storage-zarr.item.name
        storage-zarr.attribute storage-zarr.item.location
        storage-zarr.group.class storage-zarr.field.units
    """,
}


def test_each_statement_has_code_or_a_reason() -> None:
    """If this fails, add the code of a new statement, or its ID to ``NO_CODE``."""
    pages = (SPEC_DIR / "statements").rglob("*.rst")
    pattern = re.compile(r"^\.\. (?:rule|term|mapping):: (\S+)", re.MULTILINE)
    statement_ids = [i for page in pages for i in pattern.findall(page.read_text())]
    without_code = [i for text in NO_CODE.values() for i in text.split()]

    assert sorted([*implementations(), *without_code]) == sorted(statement_ids)
