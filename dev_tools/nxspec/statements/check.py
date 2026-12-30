"""Area ``check``."""

from typing import Dict
from typing import FrozenSet
from typing import Iterable
from typing import List
from typing import Optional
from typing import Tuple

from ..classes import NexusItem
from ..content import Item
from ..paths import ItemOnPath
from .area import Area
from .area import Rule
from .convention import default_steps
from .convention import is_default
from .language import allows_name
from .language import class_items
from .language import ignores
from .language import is_application_definition
from .language import is_base_class
from .language import nexus_items

AREA = Area()

_EXTRA = {
    "group": ["ExtraGroups"],
    "field": ["ExtraFields"],
    "attribute": ["ExtraAttributes"],
    "missing": ["ExtraGroups", "ExtraFields"],
}


@AREA.rule("check.group.base-class")
def has_base_class(place: ItemOnPath) -> bool:
    is_group = place.item.kind == "group" and not place.is_root
    has_class = bool(place.item.class_name)
    return not (is_group and has_class) or is_base_class(place.item.class_name)


@AREA.rule("check.group.described")
def is_described_group(place: ItemOnPath) -> bool:
    is_group = place.item.kind == "group" and not place.is_root
    has_name = place.item.name is not None
    must_be_described = is_group and has_name and is_base_class(place.item.class_name)
    return not must_be_described or place.coverage == "described"


@AREA.rule("check.field.described")
def is_described_field(place: ItemOnPath) -> bool:
    return place.item.kind != "field" or place.coverage == "described"


@AREA.rule("check.attribute.described")
def is_described_attribute(place: ItemOnPath) -> bool:
    return place.item.kind != "attribute" or place.coverage == "described"


@AREA.implements("check.item.default-path")
def default_path_groups(place: ItemOnPath) -> List[Item]:
    """The groups in the steps of an attribute ``default``. Empty for another item."""
    # The last group is ignored if the attribute is ignored: check.coverage.ignored
    if place.coverage == "ignored" or not is_default(place):
        return []
    return default_steps(place)


@AREA.implements("check.group.comparison-class")
def comparison_class(group: ItemOnPath) -> Optional[str]:
    return "NXroot" if group.is_root else group.item.class_name


@AREA.implements("check.item.match")
def matches(nexus_item: NexusItem, item: Item) -> bool:
    if item.kind != nexus_item.kind or item.name is None:
        return False
    if item.kind == "group" and item.class_name != nexus_item.type:
        return False
    return allows_name(nexus_item, item.name)


@AREA.implements("check.position.candidate")
def candidates(parent: ItemOnPath) -> List[NexusItem]:
    """The candidates for each item with this parent."""
    if parent.item.kind != "group":
        return [item for match in parent.matching for item in nexus_items(match)]
    found = list(class_items(comparison_class(parent)))
    for nexus_group in parent.corresponding:
        found += nexus_items(nexus_group)
    return found


@AREA.implements(
    "check.position.corresponds",
    "check.position.entry",
    "check.position.application",
)
def corresponding_groups(parent: ItemOnPath, group: Item) -> Tuple[NexusItem, ...]:
    """The NeXus groups that a group below the root group corresponds to."""
    found = [item for item in candidates(parent) if matches(item, group)]
    if group.class_name in ("NXentry", "NXsubentry"):
        definition = group.find("field", "definition")
        if definition and is_application_definition(definition.value):
            items = class_items(definition.value)
            found += [item for item in items if item.type == "NXentry"]
    return tuple(found)


@AREA.implements("check.coverage.ignored")
def ignores_all_below(parent: ItemOnPath) -> bool:
    """If each item with this parent is ignored, whatever the item is."""
    if parent.coverage == "ignored":
        return True
    if parent.is_root:
        return False
    if parent.item.name is None:
        return True
    return parent.item.kind == "group" and not is_base_class(parent.item.class_name)


@AREA.implements("check.coverage.ignored-by-class")
def is_ignored_by_class(parent: ItemOnPath, item: Item, is_declared: bool) -> bool:
    if parent.item.kind != "group":
        return False
    ignored = ["Declared"] if is_declared else _EXTRA[item.kind]
    return all(ignores(comparison_class(parent), what) for what in ignored)


@AREA.implements(
    "check.position.declared",
    "check.coverage",
    "check.coverage.ignored",
    "check.coverage.described",
    "check.coverage.undescribed",
)
def coverage(parent: ItemOnPath, item: Item, matching: Tuple[NexusItem, ...]) -> str:
    """``matching`` are the candidates that match the item."""
    if ignores_all_below(parent) or is_ignored_by_class(parent, item, bool(matching)):
        return "ignored"
    return "described" if matching else "undescribed"


@AREA.implements("check.validity.breaks", "check.validity.judged")
def broken_rules(place: ItemOnPath, rules: Dict[str, Rule]) -> FrozenSet[str]:
    if place.coverage == "ignored":
        return frozenset()
    return frozenset(i for i, is_followed in rules.items() if not is_followed(place))


@AREA.implements(
    "check.validity",
    "check.validity.judged",
    "check.validity.invalid",
    "check.validity.not-recommended",
    "check.validity.valid",
)
def validity(item_coverage: str, key_words: Iterable[str]) -> str:
    """``key_words`` are those of the broken rules. "ignored" if it is not judged."""
    if item_coverage == "ignored":
        return "ignored"
    if {"MUST", "MUST NOT"} & set(key_words):
        return "invalid"
    if {"SHOULD", "SHOULD NOT"} & set(key_words):
        return "not recommended"
    return "valid"


@AREA.implements("check.validity.file")
def is_valid_file(validities: Iterable[str]) -> bool:
    """``validities`` are those of all items on all paths."""
    return "invalid" not in validities
