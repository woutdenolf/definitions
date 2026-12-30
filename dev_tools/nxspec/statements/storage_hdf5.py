"""Area ``storage-hdf5``."""

from typing import Any
from typing import Optional

import h5py

from ..content import WRONG_CLASS
from .area import Area

AREA = Area()

CLASS_ATTRIBUTE = "NX_class"
_NOT_ATTRIBUTES = {"group": (CLASS_ATTRIBUTE, "target"), "field": ("units", "target")}


@AREA.implements("storage-hdf5.item")
def item_kind(obj: Any) -> Optional[str]:
    """None if the HDF5 object is not an item, such as an HDF5 datatype."""
    if isinstance(obj, h5py.Group):
        return "group"
    return "field" if isinstance(obj, h5py.Dataset) else None


@AREA.implements("storage-hdf5.attribute", "storage-hdf5.field.units")
def is_attribute(kind: str, name: str) -> bool:
    """If an HDF5 attribute of a group or a field is an attribute of the content."""
    return name not in _NOT_ATTRIBUTES[kind]


@AREA.implements("storage-hdf5.group.class")
def class_without_attribute(is_root: bool) -> Optional[str]:
    """The class of a group without the HDF5 attribute ``NX_class``."""
    return "NXroot" if is_root else None


@AREA.implements("storage-hdf5.group.class")
def class_from_value(value: Any) -> str:
    """The class of a group from the value of its HDF5 attribute ``NX_class``."""
    is_class = isinstance(value, str) and value != ""
    return value if is_class else WRONG_CLASS
