"""The reports and the commands about approved and changed statements."""

import re
from pathlib import Path
from typing import Any
from typing import Dict
from typing import Iterator
from typing import List

import pytest

from ...__main__ import main
from ...docs.statement_changes import code_report
from ...docs.statement_changes import exported_statements
from ...docs.statement_changes import history_report
from ...docs.statement_changes import statement_changes
from ...docs.statement_changes import vote_report
from ...ext.nxspec._approved import Approved
from ...ext.nxspec._approved import approve
from ...ext.nxspec._approved import read_approved
from ...ext.nxspec._approved import write_approved
from ...globals.directories import get_source_root
from ...globals.directories import set_source_root
from .utils import EXAMPLE
from .utils import LISTS
from .utils import RULE
from .utils import VALID
from .utils import build_page

_APPROVED = Path("manual", "source", "specification", "approved.json")
_VOTE = {"text": "2027, a vote", "url": "https://a.org/1"}
_OTHER_BRANCH = {"statement": "Another text.", "approved": "another vote"}
_KEY_WORD = """
.. term:: check.validity.key-word
   :words: key word

   A word in capitals.
"""
_PAGE = LISTS + "\n.. list-of-replaced::\n" + VALID


@pytest.fixture
def exported(tmp_path: Path) -> Dict[str, Any]:
    return build_page(tmp_path / "start", _PAGE)[0]


@pytest.fixture
def approved(exported: Dict[str, Any]) -> Approved:
    return _approve({}, exported)


def test_approved_page(tmp_path: Path, approved: Approved) -> None:
    exported, warnings, html = build_page(tmp_path, _PAGE, approved=approved)

    assert not warnings
    assert list(exported["statements"]) == ["data.group.class.1", "data.item.1"]
    assert exported["statements"]["data.group.class.1"]["status"] == "decided"
    assert re.findall(r'<section [^>]*id="(data\.[^"]*)"', html) == [
        "data.item.1",
        "data.group.class.1",
    ]
    assert html.count('href="https://a.org/1">2027, a vote<') == 2
    assert "<p>None.</p>" in html
    assert ".draft" not in html
    linked = set(re.findall(r'href="#(data\.[^"]*)"', html))
    assert linked == {"data.item.1", "data.group.class.1"}


def test_page_with_another_term(tmp_path: Path, approved: Approved) -> None:
    """Until the vote, the old texts still have their address."""
    page = _PAGE.replace("a group or a field", "a group")
    exported, warnings, html = build_page(tmp_path, page, approved=approved)

    assert not warnings
    assert list(exported["statements"]) == [
        "data.group.class.draft",
        "data.item.draft",
    ]
    assert _old_texts(html) == {
        "data.group.class.1": "Each file item SHOULD have a class. Uses: data.item.1",
        "data.item.1": "A file item is a group or a field.",
    }
    assert html.count('>Earlier<span class="colon">') == 2
    # The words of an old text have no hyperlink: they can have another meaning now
    old_texts = re.findall(r'"nx-replaced[^>]*>(.*?)(?:Uses|</div>)', html, re.DOTALL)
    assert [text for text in old_texts if "href" in text] == []
    assert html.count("Not replaced: the new text is a draft.") == 2


def test_page_after_a_second_vote(tmp_path: Path, approved: Approved) -> None:
    page = _PAGE.replace("SHOULD have a class", "MUST have a class (:ref:`data.item`)")
    exported, _, _ = build_page(tmp_path / "vote", page, approved=approved)
    approved = _approve(approved, exported)

    page = _PAGE.replace(RULE + EXAMPLE, "")
    exported, _, _ = build_page(tmp_path / "removed", page, approved=approved)
    approved = _approve(approved, exported)
    exported, warnings, html = build_page(tmp_path / "end", page, approved=approved)

    assert not warnings
    assert list(exported["statements"]) == ["data.item.1"]
    assert list(exported["replaced"]) == [
        "data.group.class.1",
        "data.group.class.2",
    ]
    assert _old_texts(html) == {
        "data.group.class.1": "Each file item SHOULD have a class. Uses: data.item.1",
        # The term can change, but this text always uses the first one
        "data.group.class.2": "Each file item MUST have a class (data.item.1). Uses: data.item.1",
    }
    text = re.sub("<[^>]*>", "", html)
    assert "; never in a release; by data.group.class.2" in text
    assert "; never in a release; removed" in html


def test_reason_of_a_new_number(tmp_path: Path, approved: Approved) -> None:
    """The rule has the same text as before."""
    page = _PAGE.replace("a group or a field", "a group")
    exported, _, _ = build_page(tmp_path / "vote", page, approved=approved)
    approved = _approve(approved, exported)
    _, warnings, html = build_page(tmp_path / "end", page, approved=approved)

    assert not warnings
    text = re.sub("<[^>]*>", "", html)
    assert "; by data.group.class.2, which uses data.item.2" in text
    assert "; by data.item.2, which uses" not in text


def test_rule_uses_the_key_words(tmp_path: Path) -> None:
    exported, _, _ = build_page(tmp_path, VALID + _KEY_WORD)

    statement = exported["statements"]["data.group.class.draft"]
    assert "check.validity.key-word.draft" in statement["uses"]


def test_vote_report(tmp_path: Path, approved: Approved) -> None:
    page = _PAGE.replace("a group or a field", "a group")
    exported, _, _ = build_page(tmp_path, page, approved=approved)

    assert vote_report(approved, exported_statements(exported)) == """\
These statements need a vote of the NIAC and a new number

Other text: 1

- `data.item.1` -> `data.item.2`

They use a statement with another meaning: 1

- `data.group.class.1` -> `data.group.class.2`, uses `data.item`"""


def test_no_vote_needed(tmp_path: Path, approved: Approved) -> None:
    page = _PAGE + "\nOther text.\n" + _KEY_WORD.replace("validity.key-word", "item.x")
    exported, _, _ = build_page(tmp_path, page, approved=approved)

    assert vote_report(approved, exported_statements(exported)) == ""


def test_history_report(exported: Dict[str, Any], approved: Approved) -> None:
    release = exported["release"]

    assert history_report({}, approved, release) == ("", True)
    text, is_correct = history_report(approved, {}, release)
    assert "- data.item.1 is different on the target branch" in text
    assert not is_correct


def test_code_report() -> None:
    code = {"basic": ["a.f"], "middle": ["a.g", "b.g"], "rule": ["a.h"]}

    assert code_report(["middle", "basic", "unknown"], code) == """
Code to review: 2

- `basic`: `a.f`
- `middle`: `a.g`, `b.g`"""


def test_changes_between_releases(tmp_path: Path, exported: Dict[str, Any]) -> None:
    moved = "Other text.\n" + _PAGE
    new, _, _ = build_page(tmp_path / "new", moved.replace("SHOULD", "MUST"))

    assert statement_changes(exported, new) == """\
Changes from v2026.01 to v2026.01

Changed: 1

- `data.group.class.draft` -> `data.group.class.draft`

Examples with another result: 1

- index, example at line 25: `entry`: not-recommended, data.group.class -> \
invalid, data.group.class

Examples that are not in both versions: 0"""


@pytest.fixture
def repository(tmp_path: Path) -> Iterator[Path]:
    """The files that the commands read and write."""
    original = get_source_root()
    root = tmp_path / "repository"
    (root / "manual" / "source" / "specification").mkdir(parents=True)
    write_approved(root / _APPROVED, {})
    yield root
    set_source_root(original)


def test_commands(repository: Path, capsys: pytest.CaptureFixture) -> None:
    xsd = repository / "nxdl.xsd"
    xsd.write_text("<statement>data.group.class.draft</statement>")
    vote = ["--vote", "2027, a vote <https://a.org/1>"]

    def run(page: str, action: str, *options: str) -> int:
        """Build the page with the approved statements and run the command."""
        number = len(list(repository.iterdir()))
        approved = read_approved(repository / _APPROVED)
        srcdir = repository / str(number)
        build_page(srcdir, page, approved=approved)
        exported = srcdir / "source" / "_build" / "html" / "nxspec.json"
        command = ["", "statements", "--source-root", str(repository), action]
        return main([*command, "--exported", str(exported), *options])

    assert run(_PAGE, "check") == 0
    assert run(_PAGE, "approve", *vote, "data.group.class") == 1
    assert "data.group.class uses data.item.draft" in capsys.readouterr().out
    assert run(_PAGE, "approve", *vote, "data.group.class", "data.item") == 0
    assert xsd.read_text() == "<statement>data.group.class.1</statement>"

    other_term = _PAGE.replace("a group or a field", "a group")
    assert run(other_term, "check") == 1
    assert "`data.group.class.1` -> `data.group.class.2`" in (capsys.readouterr().out)
    assert run(other_term, "approve", *vote) == 0
    assert run(other_term, "check") == 0
    assert xsd.read_text() == "<statement>data.group.class.2</statement>"

    corrected = other_term.replace("is a group", "is one group")
    assert run(corrected, "check") == 1
    assert run(corrected, "correct", "data.item") == 0
    target = ("--target", str(repository / _APPROVED))
    assert run(corrected, "check", *target) == 0
    write_approved(repository / "other.json", {"data.item": [_OTHER_BRANCH]})
    target = ("--target", str(repository / "other.json"))
    assert run(corrected, "check", *target) == 1
    assert xsd.read_text() == "<statement>data.group.class.2</statement>"


def _approve(approved: Approved, exported: Dict[str, Any]) -> Approved:
    """The NIAC approves everything on the page."""
    statements = exported_statements(exported)
    drafts: List[str] = [name for name in statements if name not in approved]
    release = exported["release"]
    return approve(approved, statements, drafts, _VOTE, release, {})


def _old_texts(html: str) -> Dict[str, str]:
    rows = re.findall(r'<tr[^>]* id="([^"]+)">(.*?)</tr>', html, re.DOTALL)
    return {
        full_id: " ".join(re.sub("<[^>]*>", "", row.split("</td>")[1]).split())
        for full_id, row in rows
        if "nx-replaced" in row
    }
