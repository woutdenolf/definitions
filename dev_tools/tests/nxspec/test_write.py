"""How a statement, an example and a removed statement are shown and exported."""

import re
import textwrap
from html import unescape
from pathlib import Path

from ...ext import nxspec
from .utils import EXAMPLE
from .utils import REMOVED
from .utils import RULE
from .utils import TERM
from .utils import VALID
from .utils import build_page


def test_valid_statements(tmp_path: Path) -> None:
    exported, warnings, html = build_page(tmp_path, VALID)

    assert not warnings
    assert exported["statements"]["content.group.class"] == {
        "kind": "rule",
        "status": "proposed",
        "statement": "Each file item SHOULD have a class.",
        "docname": "index",
        "uses": ["content.item"],
        "encoded-by": [],
    }
    assert exported["format-version"] == 1
    assert exported["release"] == "v2026.01"
    assert re.search(r'<a [^>]*href="#content.item"[^>]*>\S*file item<', html)
    term = (
        r'<a class="nx-term [^>]*href="#content.item"[^>]*><span>file item</span></a>'
    )
    assert re.search(f"Defines: <strong>{term}</strong></p>", html)
    assert "<p>A file item is a group" in html
    assert html.count("For: items that are not ignored") == 1
    collapsed = re.findall(r"<details>.*?</details>", html, re.DOTALL)
    fields = r"<dt[^>]*>(Use[^<]*)<.*?#([\w.-]+)"
    others = [re.findall(fields, text, re.DOTALL) for text in collapsed]
    assert others == [
        [("Used by", "content.group.class")],
        [("Uses", "content.item")],
    ]
    assert re.findall(r'"nx-kind">(\w+)<', html) == ["Term", "Rule"]
    assert re.findall(r'"nx-status">(\w+)<', html) == ["proposed", "proposed"]


def test_links_to_votes(tmp_path: Path) -> None:
    votes = """
   :decision: 2027 <https://a.org/1#x>
   :related-votes:
      2020, names of
      groups <https://a.org/2>
      2024 <https://a.org/3>
"""
    text = VALID.replace("   :words", votes.lstrip("\n") + "   :words")
    exported, warnings, html = build_page(tmp_path, text)

    assert not warnings
    statement = exported["statements"]["content.item"]
    assert statement["status"] == "decided"
    assert statement["decision"] == [{"text": "2027", "url": "https://a.org/1#x"}]
    assert statement["related-votes"] == [
        {"text": "2020, names of groups", "url": "https://a.org/2"},
        {"text": "2024", "url": "https://a.org/3"},
    ]
    links = re.findall(r'href="(https://a.org[^"]*)">([^<]*)<', html)
    assert links == [
        ("https://a.org/1#x", "2027"),
        ("https://a.org/2", "2020, names of groups"),
        ("https://a.org/3", "2024"),
    ]


def test_removed_statement(tmp_path: Path) -> None:
    replacement = TERM.replace("content.item", "content.item.new-kinds")
    replacement = replacement.replace("file items", "kinds")
    page = replacement + RULE + EXAMPLE + REMOVED
    exported, warnings, html = build_page(tmp_path, page)

    assert not warnings
    assert exported["removed"]["content.item"]["last-release"] == "v2027.01"
    assert re.search(r'id="content.item".*#content.item.new-kinds', html)
    assert ">content.item<" in html  # "item" is no link in the ID


def test_additions(tmp_path: Path) -> None:
    rule = RULE + EXAMPLE
    other = rule.replace("content.group.class", "content.group.name")
    additions = """
.. explanation::

   Each file item MUST be explained.

.. example::

   correct

.. example::

   wrong  # content.group.class, content.group.name
"""
    text = TERM + other + RULE + textwrap.indent(additions, "   ")
    exported, warnings, html = build_page(tmp_path, text)

    assert not warnings
    statement = exported["statements"]["content.group.class"]["statement"]
    assert statement == "Each file item SHOULD have a class."
    box = re.search(r'id="content.group.class">.*?</section>', html, re.DOTALL).group()
    box = re.sub(r'title="[^"]*"', "", box)
    parts = ("SHOULD", "Explanation", "Follows", "Breaks", "nx-highlight", "<details>")
    assert re.findall("|".join(parts), box) == list(parts)


def test_example_results(tmp_path: Path) -> None:
    example = """
.. example::

   entry  # content.group.class
     data  # undescribed, content.group.class, content.group.name
       @NX_class = 5
       x = "a # b"  # ignored
     y = 1
       @NX_class = "z"  # undescribed
"""
    coverage = """
.. term:: check.coverage.ignored
   :words: ignored

   Something is ignored if it is not judged.
"""
    rule = RULE + EXAMPLE
    other = rule.replace("content.group.class", "content.group.name")
    page = TERM + rule + other + coverage + example
    exported, warnings, html = build_page(tmp_path, page)

    assert not warnings
    lines = exported["examples"][-1]["file"]
    assert [(line["text"], line["coverage"], line["breaks"]) for line in lines] == [
        ("entry", "described", ["content.group.class"]),
        ("  data", "undescribed", ["content.group.class", "content.group.name"]),
        ("    @NX_class = 5", None, []),
        ('    x = "a # b"', "ignored", []),
        ("  y = 1", "described", []),
        ('    @NX_class = "z"', "undescribed", []),
    ]
    block = re.findall(r"<pre[^>]*>(.*?)</pre>", html, re.DOTALL)[-1]
    assert unescape(re.sub("<[^>]*>", "", block)).strip().splitlines() == [
        "entry                # described, content.group.class",
        "  data               # undescribed, content.group.class,",
        "                     # content.group.name",
        "    @NX_class = 5",
        '    x = "a # b"      # ignored',
        "  y = 1              # described",
        '    @NX_class = "z"  # undescribed',
    ]
    assert re.findall('href="#([^"]*)"', block) == [
        "content.group.class",
        "content.group.class",
        "content.group.name",
        "check.coverage.ignored",
        "check.coverage.ignored",
    ]


def test_example_format(tmp_path: Path) -> None:
    example = EXAMPLE.replace(".. example::", ".. example::\n      :format: zarr")
    exported, warnings, html = build_page(tmp_path, TERM + RULE + example)

    assert not warnings
    assert exported["examples"][0]["format"] == "zarr"
    assert "<strong>Breaks the rule, in Zarr</strong>" in html


def test_highlight_of_broken_rule(tmp_path: Path) -> None:
    other = (RULE + EXAMPLE).replace("content.group.class", "content.group.name")
    example = """
   .. example::

      a  # content.group.name
      b  # content.group.class
"""
    _, _, html = build_page(tmp_path, TERM + other + RULE + EXAMPLE + example)

    block = re.findall(r"<pre[^>]*>(.*?)</pre>", html, re.DOTALL)[-1]
    assert re.findall(r'<span class="nx-highlight">(.)</span>', block) == ["b"]


def test_examples_of_docstring(tmp_path: Path) -> None:
    blocks = re.findall(r"::\n\n((?:(?: {4}.*)?\n)+)", nxspec.__doc__)
    pages = [textwrap.dedent(block) for block in blocks if "<xs:" not in block]
    exported, warnings, html = build_page(tmp_path, "\n".join(pages))

    assert len(pages) == 4
    assert not warnings
    assert len(exported["statements"]) == 2
    titles = re.findall("(Follows|Breaks) the rule", html)
    assert titles == ["Follows", "Breaks"]
