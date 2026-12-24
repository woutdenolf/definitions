"""What the build knows of all pages: the statements, the examples and the guide words."""

import posixpath
import re
from pathlib import Path
from typing import Any
from typing import Dict
from typing import Iterator
from typing import List
from typing import Optional
from typing import Tuple
from xml.etree import ElementTree

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment

from ._layout import ancestors
from ._statements import Entry
from ._statements import find_keyword
from ._statements import plain_text
from ._statements import word_owners
from ._statements import word_pattern

NXDL_ROOT = Path(__file__).parents[3]
_XS = "{http://www.w3.org/2001/XMLSchema}"


def get_entries(env: BuildEnvironment) -> Dict[str, Entry]:
    return env.domaindata["std"].setdefault("nxspec-statements", {})


def get_removed(env: BuildEnvironment) -> Dict[str, Dict[str, Any]]:
    return env.domaindata["std"].setdefault("nxspec-removed", {})


def get_examples(env: BuildEnvironment) -> List[Dict[str, Any]]:
    return env.domaindata["std"].setdefault("nxspec-examples", [])


def get_labels(env: BuildEnvironment) -> Dict[str, Dict[str, str]]:
    return env.domaindata["std"].setdefault("nxspec-labels", {})


def purge(app: Sphinx, env: BuildEnvironment, docname: str) -> None:
    entries = get_entries(env)
    for entry_id in [k for k, entry in entries.items() if entry["docname"] == docname]:
        del entries[entry_id]
    removed = get_removed(env)
    for entry_id in [k for k, entry in removed.items() if entry["docname"] == docname]:
        del removed[entry_id]
    labels = get_labels(env)
    for name in [k for k, label in labels.items() if label["docname"] == docname]:
        del labels[name]
    get_examples(env)[:] = [
        example for example in get_examples(env) if example["docname"] != docname
    ]


def add_label_texts(env: BuildEnvironment) -> None:
    """The text of a label is its paragraph, or the second cell of its table row."""
    for label in get_labels(env).values():
        for node in env.get_doctree(label["docname"]).findall(nodes.emphasis):
            if label["anchor"] not in node["ids"]:
                continue
            row = next((a for a in ancestors(node) if isinstance(a, nodes.row)), None)
            text = node.parent.astext()
            if row:
                header = row.parent.parent.next_node(nodes.row)
                text = f"{header[1].astext()}: {row[1].astext()}"
            label["text"] = " ".join(text.split())


def in_chapter(env: BuildEnvironment, docname: str) -> bool:
    """The chapter is the directory of the page with the list of all statements."""
    list_page = env.domaindata["std"].get("nxspec-list")
    return list_page is not None and docname.startswith(posixpath.dirname(list_page))


def get_uses(env: BuildEnvironment) -> Dict[str, List[str]]:
    """For each ID, the IDs of the terms and rules that its statement uses."""
    defined = word_owners(get_entries(env))
    pattern = word_pattern(defined)
    result = {}
    for entry_id, entry in get_entries(env).items():
        roles = re.findall(r":ref:`(?:[^`<]*<)?([^`>]+)>?`", entry["statement"])
        used = {role for role in roles if role in get_entries(env)}
        if pattern:
            words = pattern.findall(plain_text(entry["statement"]))
            used |= {defined[word] for word in words}
        result[entry_id] = sorted(used - {entry_id})
    return result


def get_encoded_by(env: BuildEnvironment) -> Dict[str, List[Tuple[str, str]]]:
    """For each ID, the names and the files of the XSD components that cite it."""
    result: Dict[str, List[Tuple[str, str]]] = {}
    for path in (NXDL_ROOT / name for name in env.config.nxspec_xsd):
        for name, entry_id in _citations(ElementTree.parse(path).getroot(), ""):
            result.setdefault(entry_id, []).append((name, path.name))
    return result


def get_validity(env: BuildEnvironment, line: Dict[str, Any]) -> Optional[str]:
    """The last part of the ID of the term, such as ``check.validity.invalid``."""
    if line["coverage"] in ("ignored", None):
        return None
    broken = [get_entries(env).get(rule_id) for rule_id in line["breaks"]]
    keywords = [find_keyword(entry) for entry in broken if entry]
    if "MUST" in keywords or "MUST NOT" in keywords:
        return "invalid"
    return "not-recommended" if keywords else "valid"


def _citations(component: ElementTree.Element, name: str) -> Iterator[Tuple[str, str]]:
    """The names, such as ``groupType/type``, and the IDs of the statements."""
    for statement in component.findall(f"{_XS}annotation/{_XS}appinfo/statement"):
        yield name, statement.text
    for child in component:
        names = [name, child.get("name")]
        yield from _citations(child, "/".join(filter(None, names)))
