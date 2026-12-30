"""The links, the tooltips and the marks."""

import re
from pathlib import Path

from .utils import EXAMPLE
from .utils import LISTS
from .utils import RULE
from .utils import TERM
from .utils import VALID
from .utils import build_page
from .utils import build_statements


def test_defined_words(tmp_path: Path) -> None:
    text = "\nFile items and ``file item``.\n\nA file item\n-----------\n\n"
    page = LISTS + VALID + text
    _, warnings, html = build_page(tmp_path, page)

    assert not warnings
    prose = html[html.index("<p>", html.rindex("</details>")) :]
    terms = re.findall(r'<a class="[^"]*nx-term[^>]*>', prose)
    assert len(terms) == 1
    assert 'href="#data.item.draft"' in terms[0]
    assert 'title="A file item is a group or a field."' in terms[0]


def test_link_at_first_use(tmp_path: Path) -> None:
    explanation = """
   .. explanation::

      A file item, and an HDF5 file item.
"""
    text = "\nGuide\n-----\n\nA file item is not another file item.\n"
    page = LISTS + TERM + RULE + explanation + EXAMPLE + text
    _, warnings, html = build_page(tmp_path, page)

    assert not warnings
    words = r'href="#data.item.draft"[^>]*><span>[Ff]ile items?<'
    table, term_box, rule_box, prose = re.split(r"<section ", html)[-4:]
    assert len(re.findall(words, table)) == 2  # one in the row of each statement
    assert len(re.findall(words, term_box)) == 1
    assert len(re.findall(words, rule_box)) == 1
    assert len(re.findall(words, prose)) == 1


def test_link_each_result_of_an_example(tmp_path: Path) -> None:
    term = "\n.. term:: check.coverage.ignored\n   :words: ignored\n\n   Ignored.\n"
    example = "\n.. example::\n\n   a  # ignored\n     b  # ignored\n"
    _, _, html = build_page(tmp_path, VALID + term + example)

    block = re.findall(r"<pre[^>]*>(.*?)</pre>", html, re.DOTALL)[-1]
    assert len(re.findall('nx-coverage"><a [^>]*><span>ignored<', block)) == 2


def test_words_of_file_formats(tmp_path: Path) -> None:
    text = "\nAn HDF5 file item and a user\nfile item.\n"
    page = LISTS + VALID + text
    _, _, html = build_page(tmp_path, page)

    prose = html[html.rindex("</details>") :]
    assert "HDF5 file item" in prose
    assert "nx-term" not in prose


def test_guide_words(tmp_path: Path) -> None:
    text = """
Guide
-----

An :word:`area, areas` is a part of an ID.

Other
-----

Two areas, and one area. The file item in ``area``.
"""
    _, warnings, html = build_page(tmp_path, LISTS + VALID + text)

    assert not warnings
    prose = html[html.rindex("<section") :]
    links = r'href="#([^"]*)" title="([^"]*)"><span>([^<]*)<'
    assert re.findall(links, prose) == [
        ("label-area", "An area is a part of an ID.", "areas"),
        ("data.item.draft", "A file item is a group or a field.", "file item"),
    ]


def test_label_tooltips(tmp_path: Path) -> None:
    text = """
Guide
-----

- A :word:`term, terms` says what a word means.

======================= ========
Subject                 About
======================= ========
:label:`item`           items
:label:`storage-<name>` formats
======================= ========

======================= ========
Name                    Tells
======================= ========
:label:`.kinds`         the kinds
======================= ========
"""
    storage = TERM.replace("data.item", "storage-hdf5.item.kinds")
    page = LISTS + storage.replace("file item", "word") + text
    _, warnings, html = build_page(tmp_path, page)

    assert not warnings
    box = html[html.index('class="nx-statement') : html.index("<details>")]
    links = (
        r'<a class="[^"]*nx-term[^>]*#label-([\w-]+)" title="([^"]*)"><span>([^<]*)<'
    )
    assert re.findall(links, box) == [
        ("storage", "About: formats", "storage-hdf5"),
        ("item", "About: items", "item"),
        ("name-kinds", "Tells: the kinds", "kinds"),
        ("term", "A term says what a word means.", "Term"),
    ]


def test_keyword_links(tmp_path: Path) -> None:
    text = (
        "\n- :label:`SHOULD`: recommended.\n- :label:`SHOULD NOT`: not recommended.\n"
    )
    text += "\nA rule with ``SHOULD NOT``.\n"
    _, warnings, html = build_page(tmp_path, VALID + text)

    assert not warnings
    assert re.findall(r'href="#(label-[^"]*)" title="([^"]*)"', html) == [
        ("label-SHOULD", "SHOULD: recommended."),
        ("label-SHOULD-NOT", "SHOULD NOT: not recommended."),
    ]


def test_section_tooltips(tmp_path: Path) -> None:
    text = """
.. _my-section:

The colors
----------

See :ref:`this section <my-section>`, :ref:`my-section` and :doc:`this page <index>`.
"""
    _, warnings, html = build_page(tmp_path, VALID + text)

    assert not warnings
    links = re.findall(r"<a ([^>]*)>", html[html.index("<p>See <a") :])[:3]
    titles = [re.findall('title="([^"]*)"', link) for link in links]
    assert titles == [["The colors"], [], ["Rules"]]
    assert "nx-term" not in "".join(links)


def test_class_tooltip(tmp_path: Path) -> None:
    text = "\n:ref:`NXroot`\n\n.. _NXroot:\n\nNXroot\n------\n"
    page = LISTS + VALID + text
    _, warnings, html = build_page(tmp_path, page)

    assert not warnings
    assert 'title="The root of a NeXus file."' in html


def test_section_numbers(tmp_path: Path) -> None:
    srcdir = tmp_path / "source"
    srcdir.mkdir()
    toctree = ".. toctree::\n   :numbered:\n\n   rules\n"
    (srcdir / "index.rst").write_text("Manual\n======\n\n" + toctree)
    page = "Rules\n=====\n" + VALID + "\nOther\n-----\n"
    (srcdir / "rules.rst").write_text(page)
    build_statements(srcdir)

    html = (srcdir / "_build" / "html" / "rules.html").read_text()
    titles = re.findall(r"<h\d>(.*?)<a class=\"headerlink", html)
    assert [re.sub("<[^>]*>", "", title) for title in titles] == [
        "1. Rules",
        "data.item.draft",
        "data.group.class.draft",
        "1.1. Other",
    ]


def test_example_validity(tmp_path: Path) -> None:
    must = (RULE + EXAMPLE).replace("data.group.class", "data.group.name")
    must = must.replace("SHOULD", "MUST")
    example = """
.. example::
   :highlight: 1, 2, 4

   a:NXentry
     b  # ignored
   c = 1  # data.group.class
   :NXdata  # data.group.class, data.group.name
     @NX_class = 5
"""
    terms = "".join(
        f"\n.. term:: {term}\n   :words: {word}\n\n   Meaning of it.\n"
        for term, word in (
            ("check.validity.invalid", "invalid"),
            ("check.validity.not-recommended", "valid but not recommended"),
            ("check.validity.valid", "valid"),
            ("check.coverage.ignored", "ignored"),
        )
    )
    exported, warnings, html = build_page(tmp_path, VALID + must + terms + example)

    assert not warnings
    validity = [line["validity"] for line in exported["examples"][-1]["file"]]
    assert validity == ["valid", None, "not-recommended", "invalid", None]
    block = re.findall(r"<pre[^>]*>(.*?)</pre>", html, re.DOTALL)[-1]
    link = (
        r'<a class="nx-term[^"]*" href="#([^"]*)" title="(This[^"]*)">'
        r"<span>(.*?)</span>"
    )
    assert re.findall(link, block) == [
        ("check.validity.valid.draft", "This item is valid.", "a"),
        ("check.coverage.ignored.draft", "This item is ignored.", "b"),
        (
            "check.validity.not-recommended.draft",
            "This item is valid but not recommended.",
            "c",
        ),
        ("check.validity.invalid.draft", "This item is invalid.", ":"),
    ]
    marks = r'<a class="nx-mark (nx-[\w-]+) [^>]*title="([^"]*)"'
    assert re.findall(marks, block) == [
        ("nx-valid", "Meaning of it."),
        ("nx-invalid", "Meaning of it."),
    ]
    assert re.findall(r'<span class="(nx-highlight[^"]*)"', block) == [
        "nx-highlight nx-valid",
        "nx-highlight",
        "nx-highlight nx-invalid",
    ]
