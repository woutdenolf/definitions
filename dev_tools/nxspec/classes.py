"""The NXDL files of this repository, without what their XML elements mean."""

from dataclasses import dataclass
from functools import lru_cache
from typing import Dict
from typing import Optional
from typing import Tuple
from xml.etree.ElementTree import Element
from xml.etree.ElementTree import parse

from ..globals.directories import get_nxdl_root

NXDL = "{http://definition.nexusformat.org/nxdl/3.1}"
_NXDL_DIRS = ("base_classes", "applications", "contributed_definitions")


@dataclass(frozen=True)
class NexusItem:
    """A NeXus item. A NeXus link has the kind, the type and the elements of its target."""

    kind: str
    name: Optional[str]
    type: Optional[str]
    # specified, partial or any
    name_type: str
    # More than one if the NeXus item is also in an extended class
    elements: Tuple[Element, ...]


@lru_cache(maxsize=None)
def nxdl_files() -> Dict[str, Element]:
    """The root element of each NXDL file, by the name of the file."""
    return {
        path.name.partition(".")[0]: parse(path).getroot()
        for directory in _NXDL_DIRS
        for path in (get_nxdl_root() / directory).glob("*.nxdl.xml")
    }
