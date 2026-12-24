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

from ._approved import Approved
from ._approved import Statements
from ._approved import full_ids
from ._approved import is_draft
from ._approved import read_approved
from ._approved import without_number
from ._layout import ancestors
from ._statements import Entry
from ._statements import defined_words
from ._statements import find_keyword
from ._statements import plain_text
from ._statements import word_owners
from ._statements import word_pattern

NXDL_ROOT = Path(__file__).parents[3]
_XS = "{http://www.w3.org/2001/XMLSchema}"


def get_entries(env: BuildEnvironment) -> Dict[str, Entry]:
    """The statements on the pages, by their ID without a number."""
    return env.domaindata["std"].setdefault("nxspec-statements", {})


def get_approved(env: BuildEnvironment) -> Approved:
    filename = env.config.nxspec_approved
    return read_approved(NXDL_ROOT / filename) if filename else {}


def get_full_ids(env: BuildEnvironment) -> Dict[str, str]:
    """The full ID of each ID without a number, when all pages are read."""
    return env.domaindata["std"]["nxspec-full-ids"]


def set_full_ids(env: BuildEnvironment) -> None:
    """Find the full IDs, and use them for the references and the tables of contents."""
    ids = full_ids(get_approved(env), get_statements(env))
    env.domaindata["std"]["nxspec-full-ids"] = ids
    std = env.get_domain("std")
    for entry_id, entry in get_entries(env).items():
        full_id = ids[entry_id]
        entry["status"] = "draft" if is_draft(full_id) else "decided"
        std.anonlabels[entry_id] = (entry["docname"], full_id)
        std.labels[entry_id] = (entry["docname"], full_id, full_id)
    for toc in env.tocs.values():
        for reference in toc.findall(nodes.reference):
            if reference.get("nxstatement") in ids:
                full_id = ids[reference["nxstatement"]]
                reference["anchorname"] = f"#{full_id}"
                reference.children = []
                reference += nodes.Text(full_id)


def get_statements(env: BuildEnvironment) -> Statements:
    """What the NIAC votes on, and the results of the own examples."""
    uses = get_uses(env)
    statements = {
        entry_id: {
            "kind": entry["kind"],
            "statement": entry["statement"],
            "words": defined_words(entry),
            "uses": uses[entry_id],
            "results": {},
        }
        for entry_id, entry in get_entries(env).items()
    }
    for example in get_examples(env):
        own_id = example["statement"]
        if own_id in statements:
            is_rule = statements[own_id]["kind"] == "rule"
            text = "\n".join(line["text"] for line in example["file"])
            statements[own_id]["results"][text] = [
                own_id in line["breaks"] if is_rule else line["coverage"]
                for line in example["file"]
            ]
    return statements


def get_examples(env: BuildEnvironment) -> List[Dict[str, Any]]:
    return env.domaindata["std"].setdefault("nxspec-examples", [])


def get_labels(env: BuildEnvironment) -> Dict[str, Dict[str, str]]:
    return env.domaindata["std"].setdefault("nxspec-labels", {})


def purge(app: Sphinx, env: BuildEnvironment, docname: str) -> None:
    entries = get_entries(env)
    for entry_id in [k for k, entry in entries.items() if entry["docname"] == docname]:
        del entries[entry_id]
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
        if entry["kind"] == "rule":
            roles.append("check.validity.key-word")
        used = {role for role in roles if role in get_entries(env)}
        if pattern:
            words = pattern.findall(plain_text(entry["statement"]))
            used |= {defined[word] for word in words}
        result[entry_id] = sorted(used - {entry_id})
    return result


def get_encoded_by(env: BuildEnvironment) -> Dict[str, List[Tuple[str, str]]]:
    """For each ID, the names and the files of the XSD components that cite it."""
    result: Dict[str, List[Tuple[str, str]]] = {}
    for full_id, name, filename in get_citations(env):
        result.setdefault(without_number(full_id), []).append((name, filename))
    return result


def get_citations(env: BuildEnvironment) -> List[Tuple[str, str, str]]:
    """The full IDs in the XSD files, with the name and the file of the component."""
    return [
        (full_id, name, path.name)
        for path in (NXDL_ROOT / filename for filename in env.config.nxspec_xsd)
        for name, full_id in _citations(ElementTree.parse(path).getroot(), "")
    ]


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
