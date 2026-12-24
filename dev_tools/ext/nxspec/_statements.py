"""What a statement is: its ID, its key word, its words and the results in its examples."""

import re
from typing import Any
from typing import Dict
from typing import Iterable
from typing import List
from typing import Optional
from typing import Pattern

Entry = Dict[str, Any]
FORMATS = {"hdf5": "HDF5", "hdf4": "HDF4", "xml": "XML", "zarr": "Zarr"}
_WORDS = "[a-z][a-z0-9]*(-[a-z0-9]+)*"
_ITEM = "item|group|field|attribute|link"
ID_FORMAT = rf"""
(
    (data|check|storage-({'|'.join(FORMATS)}))\.(file|root|{_ITEM})
  | language\.name
  | check\.(coverage|position|validity)
  | (language|nxdl)\.(class|{_ITEM})
  | nxdl\.file
)
(\.{_WORDS})?
| convention\.{_WORDS}\.{_WORDS}
""".strip()
ID = re.compile(ID_FORMAT, re.VERBOSE)
NOTATION = re.compile(r"^(nxdl\.|storage-)")
NOTATION_NAME = re.compile(rf"\b(NXDL|{'|'.join(FORMATS.values())})\b")
KEYWORD = re.compile(r"\b(?:MUST NOT|SHOULD NOT|MUST|SHOULD|MAY)\b")
_ABOUT_NEXUS = re.compile(r"^(language|nxdl)\.")
# In "HDF5 attribute", "attribute" is a word of the file format, not a defined word
_FORMAT_WORDS = (*FORMATS.values(), "user", "global")
_COVERAGE = ("ignored", "described", "undescribed")


def find_keyword(entry: Entry) -> Optional[str]:
    keyword = KEYWORD.search(plain_text(entry["statement"]))
    return keyword.group() if keyword else None


def can_be_broken(entry_id: str, entry: Entry) -> bool:
    """If an item in a data file can break it: not a rule about NeXus itself."""
    if entry["kind"] != "rule" or _ABOUT_NEXUS.match(entry_id):
        return False
    return find_keyword(entry) not in (None, "MAY")


def plain_text(statement: str) -> str:
    """The statement on one line, without references and literal text."""
    return re.sub(r":\w+:`[^`]*`|``.*?``", " ", " ".join(statement.split()))


def defined_words(entry: Entry) -> List[str]:
    return [word.strip() for word in entry.get("words", "").split(",") if word.strip()]


def words_in_statement(options: Entry, statement: str) -> List[str]:
    """The words that the statement defines, without the plural of another word."""
    text = plain_text(statement)
    words = [
        w
        for w in defined_words(options)
        if re.search(rf"\b{re.escape(w)}\b", text, re.I)
    ]
    return without_plurals(words)


def without_plurals(words: List[str]) -> List[str]:
    """The words without the plural of another word, or its form with "s"."""
    plurals = {word + end for word in words for end in ("s", "es")}
    plurals |= {word[:-1] + "ies" for word in words if word.endswith("y")}
    return [word for word in words if word not in plurals]


def word_owners(owners: Dict[str, Dict[str, Any]]) -> Dict[str, str]:
    """Map each word to the ID of its term, or to its label in the guide."""
    return {
        word: name
        for name, owner in owners.items()
        for text in defined_words(owner)
        for word in (text, text[0].upper() + text[1:])
    }


def word_pattern(words_to_find: Iterable[str]) -> Optional[Pattern[str]]:
    longest_first = sorted(words_to_find, key=len, reverse=True)
    if not longest_first:
        return None
    before = "".join(rf"(?<!\b{word}\s)" for word in _FORMAT_WORDS)
    words = "|".join(map(re.escape, longest_first))
    return re.compile(rf"(?<![\w-]){before}({words})(?![\w-])")


def expected_result(line: str) -> Dict[str, Any]:
    text, _, comment = line.partition("  # ")
    broken = [word.strip() for word in comment.split(",") if word.strip()]
    coverage = broken.pop(0) if broken and broken[0] in _COVERAGE else "described"
    # NX_class is a property of a group. On a field it is an item, with a comment.
    is_property = text.strip().startswith("@NX_class ") and not comment
    is_item = bool(text.strip()) and not is_property
    return {"text": text, "coverage": coverage if is_item else None, "breaks": broken}


def broken_rules(example: Dict[str, Any]) -> List[str]:
    """The IDs in the order of the file, each one once."""
    return list(dict.fromkeys(i for line in example["file"] for i in line["breaks"]))
