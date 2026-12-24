"""Area ``convention``."""

from typing import Any
from typing import List

from ..content import Item
from ..paths import ItemOnPath
from .area import Area
from .language import is_application_definition

AREA = Area()


@AREA.rule("convention.definition.application")
def names_an_application_definition(place: ItemOnPath) -> bool:
    if (place.item.kind, place.item.name) != ("field", "definition"):
        return True
    is_in_root = place.parent.is_root
    is_in_entry = place.parent.item.class_name in ("NXentry", "NXsubentry")
    if is_in_root or not is_in_entry:
        return True
    return is_application_definition(place.item.value)


@AREA.rule("convention.default.last-group")
def leads_to_last_group(place: ItemOnPath) -> bool:
    return not is_default(place) or bool(default_steps(place))


def is_default(place: ItemOnPath) -> bool:
    """If it is the attribute ``default`` of a group."""
    is_attribute = (place.item.kind, place.item.name) == ("attribute", "default")
    return is_attribute and place.parent.item.kind == "group"


def default_steps(place: ItemOnPath) -> List[Item]:
    """The groups to which an attribute ``default`` leads. Empty if it breaks the rule."""
    group: Item = place.parent.item
    name: Any = place.item.value
    steps: List[Item] = []
    passed = set()
    while id(group.content) not in passed:
        passed.add(id(group.content))
        step = group.find("group", name)
        if step is None:
            return []
        steps.append(step)
        if step.class_name in ("NXdata", "NXentry"):
            return steps
        default = step.find("attribute", "default")
        if default is None:
            return []
        group, name = step, default.value
    return []
