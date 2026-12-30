"""The warnings for a mistake in the statements."""

import re
from pathlib import Path
from typing import NamedTuple

import pytest

from .utils import RULE
from .utils import TERM
from .utils import VALID
from .utils import build_page

_CIRCLE = """
.. term:: data.group.kinds
   :words: group

   A group contains file items.
"""


class Mistake(NamedTuple):
    correct: str
    """The text to replace in a correct page."""

    wrong: str
    """The text that replaces it."""

    message: str
    """A part of the warning."""


# fmt: off
_MISTAKES = [
    #       correct                         wrong                       message
    Mistake("data.group"               , "group"                   , "invalid ID"),
    Mistake("data.group"               , "storage-hdf3.group"      , "invalid ID"),
    Mistake("data.group"               , "data.entry"           , "invalid ID"),
    Mistake("group.class"                 , "group.className"         , "invalid ID"),
    Mistake("group.class"                 , "group.class--name"       , "invalid ID"),
    Mistake("group.class"                 , "group.class.name"        , "invalid ID"),
    Mistake("data.group.class"         , "convention.nxdata"       , "invalid ID"),

    Mistake("SHOULD"                      , "should"                  , "expected exactly one key word"),
    Mistake("item is"                     , "item MUST be"            , "a term has no key word"),

    Mistake("   :words: file item, file items\n", ""                      , "a term defines a word"),

    Mistake("entry  # data.group.class", "entry"                   , "no example that breaks it"),
    Mistake("entry:NXentry"               , "x  # data.group.class", "no example that follows it"),
    Mistake("# data.group"             , "# data.x"                , "an example breaks 'data.x"),
    Mistake("# data"                      , "# ignored, data"      , "it is not judged"),

    Mistake("data.item"                , "nxdl.item"               , "data.group.class depends on how a file is written: nxdl.item"),
    Mistake("a group or"                  , "an HDF5 group or"        , "data.item depends on how a file is written: HDF5"),
]

_WRONG_ADDITIONS = [
    # addition to a correct page             message
    (RULE                                  , "duplicate ID"),
    (TERM.replace(".item", ".item.other")  , "already defines 'file item'"),
    (_CIRCLE                               , "use each other"),
    (".. mapping:: data.item.a\n\n   A.\n", "a mapping is about how a file is written"),
    (RULE.replace("data.", "storage-hdf5."), "a file format has no rules of its own"),
    ("A :word:`group`.\n"                  , "data.item uses 'group', which only the guide explains"),
    ("A :word:`file item`.\n"              , "data.item and the guide both define 'file item'"),
]

# fmt: on


@pytest.mark.parametrize("mistake", _MISTAKES, ids=lambda mistake: mistake.wrong)
def test_mistakes(tmp_path: Path, mistake: Mistake) -> None:
    text = VALID.replace(mistake.correct, mistake.wrong)
    _, warnings, _ = build_page(tmp_path, text)

    assert mistake.message in warnings


@pytest.mark.parametrize(
    "addition, message", _WRONG_ADDITIONS, ids=[row[1] for row in _WRONG_ADDITIONS]
)
def test_wrong_additions(tmp_path: Path, addition: str, message: str) -> None:
    _, warnings, _ = build_page(tmp_path, VALID + addition)

    assert message in warnings


def test_wrong_vote(tmp_path: Path) -> None:
    title = ".. rule:: data.group.class\n"
    text = VALID.replace(title, f"{title}   :related-votes: vote\n")
    _, warnings, _ = build_page(tmp_path, text)

    assert "expected 'text <address>'" in warnings


def test_rule_about_nexus_needs_no_example(tmp_path: Path) -> None:
    rule = ".. rule:: language.class.name\n\n   A name MUST start with NX.\n"
    _, warnings, html = build_page(tmp_path, ".. list-of-rules::\n" + rule)

    assert not warnings
    assert (
        "language.class.name" not in re.search("<table.*?</table>", html, re.S).group()
    )


_XSD = """<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
  <xs:complexType name="group">
    <xs:attribute name="kind">
      <xs:annotation>
        <xs:appinfo>
          <statement>{}</statement>
        </xs:appinfo>
      </xs:annotation>
    </xs:attribute>
  </xs:complexType>
</xs:schema>
"""


@pytest.mark.parametrize(
    "cited, message",
    [
        ("data.group.class.draft", ""),
        (
            "data.group.unknown.draft",
            "group/kind in test.xsd cites 'data.group.unknown.draft'",
        ),
        (
            "data.group.class.1",
            "group/kind in test.xsd cites 'data.group.class.1'",
        ),
    ],
)
def test_xsd_citation(tmp_path: Path, cited: str, message: str) -> None:
    xsd = tmp_path / "test.xsd"
    xsd.write_text(_XSD.format(cited))
    exported, warnings, html = build_page(tmp_path, VALID, xsd=[str(xsd)])

    assert message in warnings
    assert bool(message) == bool(warnings)
    encoded_by = exported["statements"]["data.group.class.draft"]["encoded-by"]
    is_encoded = "unknown" not in cited
    assert encoded_by == (["test.xsd#group/kind"] if is_encoded else [])
    assert ("Encoded by" in html) == is_encoded
