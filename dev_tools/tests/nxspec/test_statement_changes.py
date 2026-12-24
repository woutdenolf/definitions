"""How three fake statements change from one release to the next. The rule uses the
middle term, and the middle term uses the basic term."""

import re
from pathlib import Path
from typing import Any
from typing import Dict
from typing import Literal
from typing import NamedTuple

import pytest

from ...docs.statement_changes import code_to_review
from ...docs.statement_changes import statement_changes
from ...docs.statement_changes import unlisted_removals
from .utils import VALID
from .utils import build_page

State = Literal["proposed", "decided", "new text", "new words", "absent", "removed"]
"""The state of a statement in a release:

- new text: decided, with another text.
- new words: decided, and defines other words with the same text.
- absent: not in the release.
- removed: not in the release, but in its list of removed statements.
"""


class Case(NamedTuple):
    scenario: str

    basic: str
    """The state of the basic term, or its states before and after the change."""

    middle: str
    """The same for the middle term."""

    rule: str
    """The same for the rule."""

    report: str
    """The statements in each section of the report."""

    unlisted: str
    """The statements that must be in the list of removed statements, but are not."""


# fmt: off
CASES = [
    #    scenario                   basic                   middle                 rule                    report                                         unlisted
    Case("nothing changes"        , "decided"             , "decided"            , "decided"             , ""                                           , ""),
    Case("new rule"               , "decided"             , "decided"            , "absent -> proposed"  , "new: rule"                                  , ""),
    Case("vote on a rule"         , "decided"             , "decided"            , "proposed -> decided" , "status: rule"                               , ""),

    Case("rule gets new text"     , "decided"             , "decided"            , "decided -> new text" , "changed: rule"                              , ""),
    Case("term gets new text"     , "decided -> new text" , "decided"            , "decided"             , "changed: basic, users: middle rule"         , ""),
    Case("term defines new words" , "decided -> new words", "decided"            , "decided"             , "changed: basic, users: middle rule"         , ""),

    Case("proposed rule removed"  , "decided"             , "decided"            , "proposed -> absent"  , "removed: rule"                              , ""),
    Case("decided rule removed"   , "decided"             , "decided"            , "decided -> removed"  , "removed: rule"                              , ""),
    Case("decided rule disappears", "decided"             , "decided"            , "decided -> absent"   , "removed: rule"                              , "rule"),
    Case("term removed"           , "decided -> removed"  , "decided"            , "decided"             , "removed: basic, users: middle rule"         , ""),
    Case("terms merged"           , "decided -> new text" , "decided -> removed" , "decided"             , "changed: basic, removed: middle, users: rule", ""),

    Case("removed term restored"  , "removed -> decided"  , "decided"            , "decided"             , "restored: basic, users: middle rule"        , ""),
    Case("removed term forgotten" , "removed -> absent"   , "decided"            , "decided"             , ""                                           , "basic"),
]
# fmt: on


@pytest.mark.parametrize(
    "case", [pytest.param(case, id=case.scenario) for case in CASES]
)
def test_scenario(case: Case) -> None:
    old, new = _release(case, 0), _release(case, -1)

    assert _summary(statement_changes(old, new)) == case.report
    assert " ".join(unlisted_removals(old, new)) == case.unlisted


def test_code_to_review() -> None:
    """The code of the rule has no changes, although its term has another text."""
    case = Case("", "decided -> removed", "decided -> new text", "decided", "", "")
    code = {"basic": ["a.f"], "middle": ["a.g", "b.g"], "rule": ["a.h"]}

    assert code_to_review(_release(case, 0), _release(case, -1), code) == """
Code of changed and removed statements: 2

- `basic`: `a.f`
- `middle`: `a.g`, `b.g`"""


def _release(case: Case, index: int) -> Dict[str, Any]:
    """The content of ``nxspec.json`` before (0) or after (-1) the change."""
    states = {
        name: getattr(case, name).split(" -> ")[index]
        for name in ("basic", "middle", "rule")
    }
    present = [name for name in states if states[name] not in ("absent", "removed")]
    return {
        "release": "v2027.01",
        "statements": {
            name: {
                "kind": "rule" if name == "rule" else "term",
                "status": "proposed" if states[name] == "proposed" else "decided",
                "statement": "new" if states[name] == "new text" else "old",
                "words": ["new" if states[name] == "new words" else "old"],
                "uses": present[max(number - 1, 0) : number],
            }
            for number, name in enumerate(present)
        },
        "removed": {name: {} for name in states if states[name] == "removed"},
        "examples": [],
    }


def _summary(report: str) -> str:
    titles = {
        "New statements": "new",
        "Restored statements": "restored",
        "Changed statements": "changed",
        "Removed statements": "removed",
        "Another status": "status",
        "Statements that use these": "users",
    }
    sections = re.findall(r"^(\w.*): \d+\n\n((?:- .*\n?)+)", report, re.MULTILINE)
    return ", ".join(
        f"{titles[title.partition(',')[0]]}: {' '.join(re.findall('`(.*?)`', items))}"
        for title, items in sections
    )


def test_report_of_changes(tmp_path: Path) -> None:
    old, _, _ = build_page(tmp_path / "old", VALID)
    moved = "Other text.\n" + VALID
    new, _, _ = build_page(tmp_path / "new", moved.replace("SHOULD", "MUST"))

    assert statement_changes(old, new) == """\
Changes from v2026.01 to v2026.01

Changed statements: 1

- `content.group.class` (proposed)

Examples with another result: 1

- index, example at line 20: `entry`: not-recommended, content.group.class -> \
invalid, content.group.class

Examples that are not in both versions: 0"""
