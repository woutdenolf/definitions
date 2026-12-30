"""The numbers of three fake statements. The rule uses the middle term, and the middle
term uses the basic term. The NIAC approved all three: they have the number 1."""

from typing import Any
from typing import Dict
from typing import NamedTuple

import pytest

from ...ext.nxspec._approved import Approved
from ...ext.nxspec._approved import Statements
from ...ext.nxspec._approved import approve
from ...ext.nxspec._approved import correct
from ...ext.nxspec._approved import corrections
from ...ext.nxspec._approved import full_ids
from ...ext.nxspec._approved import history_errors
from ...ext.nxspec._approved import last_release
from ...ext.nxspec._approved import replaced_statements

_USES = {"basic": [], "middle": ["basic"], "rule": ["middle"]}


class Case(NamedTuple):
    scenario: str

    texts: str
    """The text of the basic term, the middle term and the rule. "-" is removed."""

    before_vote: str
    """The numbers of the statements on the pages."""

    after_vote: str
    """The same after the vote."""

    replaced: str
    """The statements that do not apply after the vote."""


# fmt: off
CASES = [
    #    scenario                 texts          before_vote           after_vote  replaced
    Case("nothing changes"      , "old old old", "1 1 1"            , "1 1 1"  , ""),
    Case("other rule"           , "old old new", "1 1 draft"        , "1 1 2"  , "rule.1"),
    Case("other middle term"    , "old new old", "1 draft draft"    , "1 2 2"  , "middle.1 rule.1"),
    Case("other basic term"     , "new old old", "draft draft draft", "2 2 2"  , "basic.1 middle.1 rule.1"),
    Case("two other statements" , "new old new", "draft draft draft", "2 2 2"  , "basic.1 middle.1 rule.1"),
    Case("rule removed"         , "old old -"  , "1 1"              , "1 1"    , "rule.1"),
]
# fmt: on


@pytest.mark.parametrize(
    "case", [pytest.param(case, id=case.scenario) for case in CASES]
)
def test_vote(case: Case) -> None:
    approved = _approve({}, "old old old")
    assert _numbers(approved, case.texts) == case.before_vote

    approved = _approve(approved, case.texts)

    assert _numbers(approved, case.texts) == case.after_vote
    ids = full_ids(approved, _statements(case.texts))
    assert " ".join(replaced_statements(approved, ids.values())) == case.replaced


def test_two_votes_before_a_release() -> None:
    approved = _approve({}, "old old old", release="v1")
    approved = _approve(approved, "old old new", release="v2")
    approved = _approve(approved, "old old newer", release="v2")
    approved = _approve(approved, "old old newest", release="v3")

    assert _numbers(approved, "old old newest") == "1 1 4"
    texts = approved["rule"][:3]
    assert [text["statement"] for text in texts] == ["old", "new", "newer"]
    assert [last_release(text) for text in texts] == ["v2", None, "v3"]


def test_restored_statement_gets_the_next_number() -> None:
    approved = _approve(_approve({}, "old old old"), "old old -")
    assert _numbers(approved, "old old old") == "1 1 draft"

    approved = _approve(approved, "old old old", drafts=["rule"])

    assert _numbers(approved, "old old old") == "1 1 2"


def test_replacement_of_a_removed_statement() -> None:
    approved = _approve({}, "old old old")
    approved = _approve(approved, "old new -", replaced_by={"rule": ["middle"]})

    assert approved["rule"][-1]["replaced"]["by"] == ["middle.2"]


def test_approved_statement_uses_no_draft() -> None:
    with pytest.raises(ValueError, match="rule uses middle.draft: also approve this"):
        _approve({}, "old old old", drafts=["basic", "rule"])


@pytest.mark.parametrize(
    "options, message",
    [
        ({"drafts": ["basic"]}, "basic is not a draft"),
        ({"drafts": ["unknown"]}, "unknown is not a draft"),
        ({"replaced_by": {"basic": ["middle"]}}, "basic is not a removed statement"),
        (
            {"replaced_by": {"rule": ["unknown"]}},
            "unknown replaces rule, but it is not",
        ),
    ],
)
def test_wrong_ids(options: Dict[str, Any], message: str) -> None:
    approved = _approve({}, "old old old")

    with pytest.raises(ValueError, match=message):
        _approve(approved, "old old -", **options)


def test_correction() -> None:
    approved = _approve({}, "old old old")

    approved = correct(approved, _statements("Old old old"), "basic")

    assert _numbers(approved, "Old old old") == "1 1 1"
    assert approved["basic"][0]["statement"] == "Old"


@pytest.mark.parametrize(
    "statement, field, value, message",
    [
        ("basic", "words", ["other"], "defines other words"),
        ("basic", "kind", "mapping", "has another kind"),
        ("basic", "uses", ["rule"], "uses other statements"),
        ("rule", "results", {"entry": [False]}, "has another result: rule"),
    ],
)
def test_no_correction(statement: str, field: str, value: Any, message: str) -> None:
    """The text and something else change. For the rule, it is the text of its term."""
    approved = _approve({}, "old old old")
    statements = _statements("new old old")
    statements[statement][field] = value

    with pytest.raises(ValueError, match=message):
        correct(approved, statements, "basic")


def test_history() -> None:
    """The branch and the target branch start with the same approved statements."""
    start = _approve({}, "old old old", release="v1")
    branch = _approve(start, "old old new", release="v1")
    other = _approve(start, "old old newer", release="v1", vote="another vote")
    corrected = correct(start, _statements("Old old old"), "basic")

    assert history_errors(start, branch, "v1") == []
    assert history_errors(other, branch, "v1") == [
        "rule.1 is different on the target branch",
        "rule.2 is different on the target branch",
    ]
    assert history_errors(branch, start, "v1") == [
        "rule.1 is different on the target branch",
        "rule.2 is different on the target branch",
    ]
    assert history_errors(start, branch, "v2") == ["rule.2 is not for the next release"]
    assert history_errors(start, corrected, "v1") == []
    assert corrections(start, corrected) == ["basic.1"]


def _statements(texts: str) -> Statements:
    return {
        name: {
            "kind": "rule" if name == "rule" else "term",
            "statement": text,
            "words": [] if name == "rule" else [name],
            "uses": _USES[name],
            "results": {"entry": [True]} if name == "rule" else {},
        }
        for name, text in zip(_USES, texts.split())
        if text != "-"
    }


def _numbers(approved: Approved, texts: str) -> str:
    ids = full_ids(approved, _statements(texts))
    return " ".join(full_id.split(".")[1] for full_id in ids.values())


def _approve(approved: Approved, texts: str, **options: Any) -> Approved:
    """Without ``drafts``, the NIAC also approves all new statements."""
    statements = _statements(texts)
    arguments: Dict[str, Any] = {
        "drafts": statements.keys() - approved.keys(),
        "release": "v1",
        "replaced_by": {},
        "vote": "a vote",
        **options,
    }
    arguments["vote"] = {"text": arguments["vote"], "url": "https://a.org"}
    return approve(approved, statements, **arguments)
