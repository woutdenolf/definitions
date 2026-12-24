"""Read and write the content of an HDF5 file."""

from pathlib import Path
from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple
from typing import Union

import h5py

from .content import WRONG_CLASS
from .content import Item
from .statements import storage_hdf5
from .statements.storage_hdf5 import CLASS_ATTRIBUTE

_Object = Union[h5py.Group, h5py.Dataset]


def read_hdf5(filename: Path) -> Item:
    """The root group."""
    with h5py.File(filename, "r") as root:
        return _Reader().read(root, None)


def write_hdf5(filename: Path, root: Item) -> None:
    """Write a new file. A value that is None, which a reader leaves out, becomes 5."""
    with h5py.File(filename, "x") as file:
        _Writer().write_content(file, root)


class _Reader:
    def __init__(self) -> None:
        # The content of each HDF5 object: more than one link can lead to an object
        self._content: Dict[Tuple[int, int], List[Item]] = {}
        # An object keeps its address only as long as its file is open
        self._files: List[h5py.File] = []

    def read(self, obj: _Object, name: Optional[str]) -> Item:
        kind = storage_hdf5.item_kind(obj)
        info = h5py.h5o.get_info(obj.id)
        key = info.fileno, info.addr
        is_new = key not in self._content
        content = self._content.setdefault(key, [])
        if is_new:
            self._files.append(obj.file)
            content += [
                Item("attribute", attribute, value=_read_attribute(obj, attribute))
                for attribute in obj.attrs
                if storage_hdf5.is_attribute(kind, attribute)
            ]
            if kind == "group":
                children = [self._read_link(obj, child) for child in obj]
                content += [child for child in children if child is not None]
        if kind == "group":
            return Item(kind, name, _read_class(obj), content=content)
        return Item(kind, name, value=_read_string(obj), content=content)

    def _read_link(self, group: h5py.Group, name: str) -> Optional[Item]:
        """None if it is not a part of the content, such as an HDF5 datatype."""
        try:
            target = group[name]
        except (KeyError, OSError):
            return Item("missing", name)
        is_item = storage_hdf5.item_kind(target) is not None
        return self.read(target, name) if is_item else None


class _Writer:
    def __init__(self) -> None:
        # A second location, with the same content list, becomes a hard link
        self._written: Dict[int, h5py.HLObject] = {}

    def write_content(self, obj: h5py.HLObject, item: Item) -> None:
        self._written[id(item.content)] = obj
        if item.class_name == WRONG_CLASS:
            obj.attrs[CLASS_ATTRIBUTE] = 5
        elif item.class_name is not None:
            obj.attrs[CLASS_ATTRIBUTE] = item.class_name

        for child in item.content:
            if child.kind == "attribute":
                obj.attrs[child.name] = 5 if child.value is None else child.value
            elif child.kind == "missing":
                obj[child.name] = h5py.SoftLink("/no/target")
            elif id(child.content) in self._written:
                obj[child.name] = self._written[id(child.content)]
            else:
                self.write_content(self._create(obj, child), child)

    def _create(self, parent: h5py.Group, item: Item) -> h5py.HLObject:
        if item.kind == "group":
            return parent.create_group(item.name)
        value = 5 if item.value is None else item.value
        return parent.create_dataset(item.name, data=value)


def _read_class(group: h5py.Group) -> Optional[str]:
    if CLASS_ATTRIBUTE not in group.attrs:
        return storage_hdf5.class_without_attribute(is_root=group == group.file["/"])
    return storage_hdf5.class_from_value(_read_attribute(group, CLASS_ATTRIBUTE))


def _read_attribute(obj: _Object, name: str) -> Optional[str]:
    """None if the value is not one string."""
    dtype = obj.attrs.get_id(name).dtype
    is_string = h5py.check_string_dtype(dtype) is not None
    return _decode(obj.attrs[name]) if is_string else None


def _read_string(dataset: h5py.Dataset) -> Optional[str]:
    """None if the value is not one string."""
    is_string = h5py.check_string_dtype(dataset.dtype) is not None
    return _decode(dataset[()]) if is_string and dataset.shape == () else None


def _decode(value: Any) -> Optional[str]:
    if isinstance(value, bytes):
        return value.decode(errors="replace")
    return value if isinstance(value, str) else None
