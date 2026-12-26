"""Links the code of an area to the IDs of its statements."""

from typing import Any
from typing import Callable
from typing import Dict
from typing import List

from ..paths import ItemOnPath

# True if an item follows the rule, or if the rule is not about this item
Rule = Callable[[ItemOnPath], bool]
_Decorator = Callable[[Callable[..., Any]], Callable[..., Any]]


class Area:
    def __init__(self) -> None:
        self.rules: Dict[str, Rule] = {}
        # The names of the functions that implement each statement
        self.functions: Dict[str, List[str]] = {}

    def rule(self, statement_id: str) -> Callable[[Rule], Rule]:
        def add(function: Rule) -> Rule:
            self.rules[statement_id] = function
            return self.implements(statement_id)(function)

        return add

    def implements(self, *statement_ids: str) -> _Decorator:
        """For a term or a mapping."""

        def add(function: Callable[..., Any]) -> Callable[..., Any]:
            name = f"{function.__module__}.{function.__qualname__}"
            for statement_id in statement_ids:
                self.functions.setdefault(statement_id, []).append(name)
            return function

        return add
