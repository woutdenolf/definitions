"""The pages of the chapter agree with each other, with ``nxdl.xsd`` and with the code."""

import re
from collections import Counter
from pathlib import Path

from ...utils import nxdl_utils
from .utils import SPEC_DIR


def test_area_is_page() -> None:
    statement = re.compile(r"^\.\. (?:rule|term|mapping):: ([\w-]+)\.", re.M)
    for page in (SPEC_DIR / "statements").rglob("*.rst"):
        area = "-".join(page.relative_to(SPEC_DIR / "statements").with_suffix("").parts)
        assert set(statement.findall(page.read_text())) <= {area}


def test_labels_have_text() -> None:
    pages = [path.read_text() for path in SPEC_DIR.rglob("*.rst")]
    explained = set(re.findall(r":(?:label|word):`(\.?[\w -]*\w)", "".join(pages)))
    ids = re.findall(
        r"^\.\. (?:rule|term|mapping):: (.+)$", "\n".join(pages), re.MULTILINE
    )
    areas = {re.split("[-.]", entry_id)[0] for entry_id in ids}
    # The subject of convention is a class or a convention
    subjects = {i.split(".")[1] for i in ids if not i.startswith("convention.")}

    assert ids
    labels = {"term", "mapping", "draft", "decided", "number"}
    labels |= {"MUST", "MUST NOT", "SHOULD", "SHOULD NOT", "MAY"}
    assert (labels | areas | subjects) - explained == set()

    aspects = Counter(aspect for i in ids for aspect in i.split(".")[2:])
    shared = {f".{aspect}" for aspect, number in aspects.items() if number > 1}
    assert {label for label in explained if label.startswith(".")} == shared


def test_technical_words_have_a_meaning() -> None:
    pages = "".join(path.read_text() for path in SPEC_DIR.rglob("*.rst"))
    defined = ", ".join(re.findall(r"^   :words: (.+)$", pages, re.MULTILINE)).split(
        ", "
    )
    explained = re.findall(r":word:`([\w ]+)", pages)
    basic_words = pages.split(".. _Specification-BasicWords:")[1].split("\n.. _")[0]
    basic = re.findall(r'"([^"]+)"', basic_words)

    # Add each technical word that a statement uses
    technical = {"array", "category", "class", "contains", "data type", "dimensions"}
    technical |= {"directly", "elements", "extends", "file format", "name", "part"}
    technical |= {"NeXus name", "NeXus target", "pattern", "regular expression"}
    technical |= {
        "release",
        "rule",
        "scalar",
        "shape",
        "string",
        "location",
        "missing item",
        "text",
        "type",
        "units",
        "value",
    }
    assert basic
    assert set(basic) & {*defined, *explained} == set()
    assert technical - {*defined, *explained, *basic} == set()


def test_names_as_in_nxdl_xsd() -> None:
    xsd = (SPEC_DIR.parents[2] / "nxdl.xsd").read_text()
    pages = (SPEC_DIR / "statements").glob("*.rst")
    statements = "".join(page.read_text() for page in pages)

    def in_xsd(type_name: str, facet: str) -> str:
        text = xsd[xsd.index(f'name="{type_name}"') :]
        return re.search(rf'<xs:{facet} value="([^"]*)"', text).group(1)

    def in_statement(statement_id: str, pattern: str) -> str:
        text = statements[statements.index(f":: {statement_id}\n") :]
        return re.search(pattern, text).group(1)

    regex = r"``\^(\S*)\$``"
    item_name = in_xsd("validItemName", "pattern")
    assert in_statement("data.item.name-pattern", regex) == item_name
    assert in_statement("language.item.name-pattern", regex) == item_name
    class_name = in_xsd("validNXClassName", "pattern")
    assert in_statement("language.class.name-pattern", regex) == class_name

    length = in_xsd("validItemName", "maxLength")
    for statement_id in ("data.item.name-length", "language.name.length"):
        assert in_statement(statement_id, r"at\s+most\s+(\d+)") == length


def test_code_citations() -> None:
    pages = "".join(path.read_text() for path in SPEC_DIR.rglob("*.rst"))
    code = Path(nxdl_utils.__file__).read_text()
    cited = re.findall(r"See the statement ([\w.-]+\w)", code)

    assert cited
    assert [name for name in cited if f":: {name}\n" not in pages] == []
