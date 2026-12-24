"""The tables of statements and words."""

import re
from pathlib import Path

from .utils import EXAMPLE
from .utils import LISTS
from .utils import RULE
from .utils import TERM
from .utils import VALID
from .utils import build_page
from .utils import build_statements


def test_list_of_statements(tmp_path: Path) -> None:
    srcdir = tmp_path / "source"
    (srcdir / "rules").mkdir(parents=True)
    index = "Rules\n=====\n.. toctree::\n\n   rules/content\n\n" + LISTS
    (srcdir / "index.rst").write_text(index)
    rule = RULE.replace("have a class", "have a class (:ref:`data.item`)")
    page = "Content\n=======\n" + TERM + rule + EXAMPLE
    (srcdir / "rules" / "content.rst").write_text(page)

    _, warnings = build_statements(srcdir)

    assert not warnings
    html = (srcdir / "_build" / "html" / "index.html").read_text()
    tables = [
        dict(re.findall(r'<tr[^>]* id="([^"]+)">(.*?)</tr>', table, re.DOTALL))
        for table in re.findall(r"<table.*?</table>", html, re.DOTALL)
    ]
    assert [list(rows) for rows in tables] == [
        ["data.group.class.draft"],
        ["data.item.draft"],
    ]
    rows = {**tables[0], **tables[1]}
    for entry_id, row in rows.items():
        assert f'href="rules/content.html#{entry_id}"' in row

    page = (srcdir / "_build" / "html" / "rules" / "content.html").read_text()
    assert 'href="../index.html#data.group.class.draft"' in page

    row = rows["data.group.class.draft"]
    assert "SHOULD have a class" in row
    titles = re.findall('"nx-term [^>]* title="([^"]*)"', row)
    assert titles[1:] == ["A file item is a group or a field."] * 2
    # The link of the defined words and the reference in the statement
    assert row.count('href="rules/content.html#data.item.draft"') == 2


def test_quoted_statements(tmp_path: Path) -> None:
    may = RULE.replace("class", "name").replace("SHOULD", "MAY")
    page = LISTS + VALID + may
    page += "\n.. list-of-rules::\n\n.. quote-statements:: data.item\n"
    _, warnings, html = build_page(tmp_path, page)

    assert not warnings
    tables = re.findall(r"<table.*?</table>", html, re.DOTALL)
    quoted = [re.findall(r'<td>.*?href="#([^"]+)"', table) for table in tables[2:]]
    assert [ids[0] for ids in quoted] == [
        "data.group.class.draft",
        "data.item.draft",
    ]
    assert "data.group.name" not in tables[2]
    assert "SHOULD have a class" in tables[2]
    assert [">draft<" in table for table in tables[2:]] == [True, False]


def test_quote_unknown_statement(tmp_path: Path) -> None:
    text = "\n.. quote-statements:: data.group.unknown\n"
    _, warnings, _ = build_page(tmp_path, VALID + text)

    assert "no statement 'data.group.unknown'" in warnings


def test_list_of_words(tmp_path: Path) -> None:
    text = """
.. list-of-words::

- An :word:`area, areas` is a part of an ID.
- :label:`MUST`: required.
- :label:`model`: not a word.
"""
    _, warnings, html = build_page(tmp_path, VALID + text)

    assert not warnings
    table = re.search("<tbody>.*?</tbody>", html, re.DOTALL).group()
    rows = [
        [
            " ".join(re.sub("<[^>]*>", "", cell).split())
            for cell in re.findall("<td>(.*?)</td>", row, re.DOTALL)
        ]
        for row in table.split("</tr>")[:-1]
    ]
    # fmt: off
    assert rows == [
        ["area"     , "guide word"  , "Rules"],
        ["file item", "defined word", "data.item.draft"],
        ["MUST"     , "key word"    , "Rules"],
    ]
    # fmt: on
    titles = re.findall(r'title="([^"]*)"><span>(?:area|file item|MUST)<', table)
    assert titles == [
        "An area is a part of an ID.",
        "A file item is a group or a field.",
        "MUST: required.",
    ]
