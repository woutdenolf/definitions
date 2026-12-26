"""The warnings for a mistake in the statements."""

import re
from pathlib import Path
from typing import NamedTuple

import pytest

from .utils import REMOVED
from .utils import RULE
from .utils import TERM
from .utils import VALID
from .utils import build_page

_CIRCLE = """
.. term:: content.group.kinds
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
    Mistake("content.group"               , "group"                   , "invalid ID"),
    Mistake("content.group"               , "storage-hdf3.group"      , "invalid ID"),
    Mistake("content.group"               , "content.entry"           , "invalid ID"),
    Mistake("group.class"                 , "group.className"         , "invalid ID"),
    Mistake("group.class"                 , "group.class--name"       , "invalid ID"),
    Mistake("group.class"                 , "group.class.name"        , "invalid ID"),
    Mistake("content.group.class"         , "convention.nxdata"       , "invalid ID"),

    Mistake("SHOULD"                      , "should"                  , "expected exactly one key word"),
    Mistake("item is"                     , "item MUST be"            , "a term has no key word"),

    Mistake("   :words: file item, file items\n", ""                      , "a term defines a word"),

    Mistake("entry  # content.group.class", "entry"                   , "no example that breaks it"),
    Mistake("entry:NXentry"               , "x  # content.group.class", "no example that follows it"),
    Mistake("# content.group"             , "# content.x"             , "an example breaks 'content.x"),
    Mistake("# content"                   , "# ignored, content"      , "it is not judged"),

    Mistake("content.item"                , "nxdl.item"               , "content.group.class depends on how a file is written: nxdl.item"),
    Mistake("a group or"                  , "an HDF5 group or"        , "content.item depends on how a file is written: HDF5"),
]

_WRONG_ADDITIONS = [
    # addition to a correct page             message
    (RULE                                  , "duplicate ID"),
    (TERM.replace(".item", ".item.other")  , "already defines 'file item'"),
    (_CIRCLE                               , "use each other"),
    (".. mapping:: content.item.a\n\n   A.\n", "a mapping is about how a file is written"),
    (RULE.replace("content", "storage-hdf5"), "a file format has no rules of its own"),
    ("A :word:`group`.\n"                  , "content.item uses 'group', which only the guide explains"),
    ("A :word:`file item`.\n"              , "content.item and the guide both define 'file item'"),
    (REMOVED                               , "content.item exists, but it is in the list"),
    (".. removed:: content.item.old\n"     , "expected :last-release: and :decision:"),
]

_WRONG_OPTIONS = [
    # option of the rule                message
    (":decision: 2027 <https://a.org>", "is decided, but it uses content.item"),
    (":related-votes: vote"           , "expected 'text <address>'"),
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


@pytest.mark.parametrize("option, message", _WRONG_OPTIONS)
def test_wrong_options(tmp_path: Path, option: str, message: str) -> None:
    title = ".. rule:: content.group.class\n"
    text = VALID.replace(title, f"{title}   {option}\n")
    _, warnings, _ = build_page(tmp_path, text)

    assert message in warnings


def test_rule_about_nexus_needs_no_example(tmp_path: Path) -> None:
    rule = ".. rule:: model.class.name\n\n   A name MUST start with NX.\n"
    _, warnings, html = build_page(tmp_path, ".. list-of-rules::\n" + rule)

    assert not warnings
    assert "model.class.name" not in re.search("<table.*?</table>", html, re.S).group()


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
        ("content.group.class", ""),
        (
            "content.group.unknown",
            "group/kind in test.xsd cites 'content.group.unknown'",
        ),
    ],
)
def test_xsd_citation(tmp_path: Path, cited: str, message: str) -> None:
    xsd = tmp_path / "test.xsd"
    xsd.write_text(_XSD.format(cited))
    exported, warnings, html = build_page(tmp_path, VALID, xsd=[str(xsd)])

    assert message in warnings
    assert bool(message) == bool(warnings)
    encoded_by = exported["statements"]["content.group.class"]["encoded-by"]
    assert encoded_by == ([] if message else ["test.xsd#group/kind"])
    assert ("Encoded by" in html) == (not message)
