"""The links, the tooltips and the marks, when all pages are read."""

import posixpath
import re
from functools import lru_cache
from typing import Dict
from typing import Iterator
from typing import List
from typing import Optional
from typing import Set
from typing import Tuple
from xml.etree import ElementTree

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.builders import Builder
from sphinx.environment import BuildEnvironment
from sphinx.util.nodes import make_refnode

from ._approved import is_draft
from ._layout import ancestors
from ._layout import link_nodes
from ._layout import make_field
from ._statements import ID
from ._statements import KEYWORD
from ._statements import defined_words
from ._statements import word_owners
from ._statements import word_pattern
from ._store import NXDL_ROOT
from ._store import get_approved
from ._store import get_encoded_by
from ._store import get_entries
from ._store import get_full_ids
from ._store import get_labels
from ._store import get_uses
from ._store import get_validity
from ._store import in_chapter

_NXDL_DIRS = ("base_classes", "applications", "contributed_definitions")
# The name, the class and the rest. An item without a name starts with the colon.
_EXAMPLE_ITEM = re.compile(r"([^\s:]+|:)(:?)(NX\w+)?(.*)")
_NO_LINKS = (
    nodes.title,
    nodes.thead,
    nodes.reference,
    nodes.literal,
    nodes.literal_block,
    nodes.field_name,
    nodes.Invisible,
)


def resolve(app: Sphinx, doctree: nodes.document, docname: str) -> None:
    """Add the links, the marks, "Details", the tooltips and the class of the tables."""
    bodies = [
        node for node in doctree.findall(nodes.container) if "nxstatement" in node
    ]
    if not bodies and not in_chapter(app.env, docname):
        return

    for table in doctree.findall(nodes.table):
        table["classes"].append("nx-table")
    linker = _Linker(app, docname)
    _show_ids(linker, bodies)
    _link_words(linker, doctree)
    if app.builder.format == "html":
        _mark_examples(linker, doctree)
    _complete_statements(linker, bodies)
    _add_tooltips(app.env, doctree, docname)


class _Linker:
    """Makes the links on one page."""

    def __init__(self, app: Sphinx, docname: str) -> None:
        self.env: BuildEnvironment = app.env
        self.docname: str = docname
        self.is_html: bool = app.builder.format == "html"
        self._builder: Builder = app.builder

    def to_statement(self, entry_id: str, text: str) -> nodes.reference:
        page = get_entries(self.env)[entry_id]["docname"]
        full_id = get_full_ids(self.env)[entry_id]
        return self.to_anchor(page, full_id, nodes.inline(text, text))

    def to_label(self, name: str, text: str) -> nodes.Node:
        """The text without a link if the guide does not explain it."""
        label = get_labels(self.env).get(name)
        if label is None:
            return nodes.Text(text)
        content = nodes.inline(text, text)
        return self.to_anchor(label["docname"], label["anchor"], content)

    def to_class(self, name: str) -> nodes.Node:
        """The text without a link if there is no such NeXus class."""
        label = self.env.domaindata["std"]["labels"].get(name.lower())
        if label is None:
            return nodes.Text(name)
        return self.to_anchor(label[0], label[1], nodes.inline(name, name))

    def to_anchor(self, page: str, anchor: str, content: nodes.Node) -> nodes.reference:
        return make_refnode(self._builder, self.docname, page, anchor, content)


def _show_ids(linker: _Linker, bodies: List[nodes.container]) -> None:
    """Show the full ID and the status in the box of each statement."""
    for body in bodies:
        box, own_id = body.parent, body["nxstatement"]
        if not isinstance(box, nodes.section):
            continue
        full_id = get_full_ids(linker.env)[own_id]
        box["ids"] = [full_id]
        title = box.next_node(nodes.title)
        title.children = []
        title += nodes.Text(full_id)
        for label in box.next_node(nodes.paragraph).findall(nodes.inline):
            if "nx-status" in label["classes"]:
                label += nodes.Text(get_entries(linker.env)[own_id]["status"])


def _link_words(linker: _Linker, doctree: nodes.document) -> None:
    """Link the defined words, the guide words and the key words to their meaning."""
    entries = get_entries(linker.env)
    owners = {**word_owners(get_labels(linker.env)), **word_owners(entries)}
    pattern = word_pattern(owners)
    if pattern is None:
        return
    linked: Set[Tuple[int, str]] = set()

    def is_linked(text: nodes.Text, owner: str) -> bool:
        # These are not running text
        if {"nx-kind", "nx-status", "nx-coverage"} & set(
            text.parent.get("classes", [])
        ):
            return True
        use = (id(_scope(text)), owner)
        if use in linked:
            return False
        linked.add(use)
        return True

    def link_keywords(text: str) -> Iterator[nodes.Node]:
        for part in re.split(f"({KEYWORD.pattern})", text):
            if part:
                is_keyword = KEYWORD.fullmatch(part)
                yield linker.to_label(part, part) if is_keyword else nodes.Text(part)

    def split(text: nodes.Text) -> Iterator[nodes.Node]:
        # A line break in the source can be inside a defined word
        for part in pattern.split(text.astext().replace("\n", " ")):
            if part in owners and is_linked(text, owners[part]):
                owner = owners[part]
                link = linker.to_statement if owner in entries else linker.to_label
                yield link(owner, part)
            elif part:
                yield from link_keywords(part)

    for text in list(doctree.findall(nodes.Text)):
        if _can_have_links(text):
            text.parent.replace(text, list(split(text)))
        elif isinstance(text.parent, nodes.literal) and KEYWORD.fullmatch(text):
            text.parent.replace(text, linker.to_label(text.astext(), text.astext()))


def _mark_examples(linker: _Linker, doctree: nodes.document) -> None:
    """Show the validity of each item in the examples."""
    for item in list(doctree.findall(nodes.inline)):
        if item.get("nxline", {}).get("coverage"):
            _mark_item(linker, item)


def _mark_item(linker: _Linker, item: nodes.inline) -> None:
    """Link the name to the result and the class to its page, and add the mark."""
    validity = get_validity(linker.env, item["nxline"])
    term = f"check.validity.{validity}" if validity else "check.coverage.ignored"
    entry = get_entries(linker.env).get(term)
    if entry is None:
        return

    name, colon, class_name, rest = _EXAMPLE_ITEM.fullmatch(item.astext()).groups()
    name_link = linker.to_statement(term, name)
    name_link["reftitle"] = f"This item is {defined_words(entry)[0]}."
    item.children = []
    item += [name_link, nodes.Text(colon)]
    if class_name:
        item += linker.to_class(class_name)
    item += nodes.Text(rest)

    if validity and "nx-highlight" in item["classes"]:
        # The style sheet has the character, so it is not in a copied example
        mark = linker.to_statement(term, "")
        mark["classes"] += ["nx-mark", f"nx-{validity}"]
        item["classes"].append(f"nx-{validity}")
        item.parent.insert(item.parent.index(item), mark)


def _complete_statements(linker: _Linker, bodies: List[nodes.container]) -> None:
    """Link the parts of the ID in the title, and add the generated fields."""
    section_numbers = linker.env.toc_secnumbers.get(linker.docname, {})
    ids, uses = get_full_ids(linker.env), get_uses(linker.env)
    encoded_by = get_encoded_by(linker.env)
    used_by: Dict[str, List[str]] = {}
    for entry_id, used_ids in uses.items():
        for used in used_ids:
            used_by.setdefault(used, []).append(entry_id)

    for body in bodies:
        own_id = body["nxstatement"]
        if not isinstance(body.parent, nodes.section):
            continue
        # Without an empty number, the heading gets the section number of the page
        section_numbers[f"#{ids[own_id]}"] = ()
        if linker.is_html and ID.fullmatch(own_id):
            _link_title(linker, body.parent.next_node(nodes.title), ids[own_id])

        fields = body.parent.next_node(nodes.field_list, descend=True)
        related_votes = list(fields.children)
        fields.children = []
        fields += _approval_fields(linker, own_id)
        fields += related_votes
        components = [
            [nodes.literal(name, name), nodes.Text(" in "), nodes.literal(file, file)]
            for name, file in encoded_by.get(own_id, [])
        ]
        fields += _list_field("Encoded by", components)
        for label, relation in (("Uses", uses), ("Used by", used_by)):
            others = sorted(relation.get(own_id, []))
            links = [[linker.to_statement(other, ids[other])] for other in others]
            fields += _list_field(label, links)


def _approval_fields(linker: _Linker, own_id: str) -> List[nodes.field]:
    """The ID, the IDs of the earlier texts and the vote."""
    full_id = get_full_ids(linker.env)[own_id]
    approved = get_approved(linker.env).get(own_id, [])
    numbered = [f"{own_id}.{number}" for number in range(1, len(approved) + 1)]
    fields = []
    list_page = linker.env.domaindata["std"].get("nxspec-list")
    if list_page is not None:
        earlier = [other for other in numbered if other != full_id]
        for label, others in (("ID", [full_id]), ("Earlier", earlier)):
            links = [
                [linker.to_anchor(list_page, other, nodes.literal(other, other))]
                for other in others
            ]
            fields += _list_field(label, links)
    if not is_draft(full_id):
        fields.append(
            make_field("Decision", link_nodes([approved[-1]["approved"]["vote"]]))
        )
    return fields


def _link_title(linker: _Linker, title: nodes.title, full_id: str) -> None:
    area, subject, *aspects, number = full_id.split(".")
    title.children = []
    title += linker.to_label(area.partition("-")[0], area)
    title += [nodes.Text("."), linker.to_label(subject, subject)]
    for aspect in aspects:
        title += [nodes.Text("."), linker.to_label(f".{aspect}", aspect)]
    title += [nodes.Text("."), linker.to_label("number", number)]


def _list_field(label: str, items: List[List[nodes.Node]]) -> List[nodes.field]:
    """No field if there are no items."""
    children: List[nodes.Node] = []
    for item in items:
        children += [nodes.Text(", "), *item] if children else item
    return [make_field(label, children)] if children else []


def _add_tooltips(env: BuildEnvironment, doctree: nodes.document, docname: str) -> None:
    """Add the meaning of a word, a statement or a class, or the title of a section."""
    label_texts = {label["anchor"]: label["text"] for label in get_labels(env).values()}
    entry_ids = {full_id: entry_id for entry_id, full_id in get_full_ids(env).items()}
    for reference in doctree.findall(nodes.reference):
        anchor = reference.get("refid") or reference.get("refuri", "").partition("#")[2]
        text = reference.astext()
        if "reftitle" in reference:
            pass  # The link to the result of an item in an example
        elif anchor in entry_ids:
            statement = get_entries(env)[entry_ids[anchor]]["statement"]
            reference["reftitle"] = _without_markup(" ".join(statement.split()))
        elif anchor in label_texts:
            reference["reftitle"] = label_texts[anchor]
        elif text.startswith("NX") and anchor == text.lower():
            reference["reftitle"] = _class_description(text)
        elif reference.get("internal"):
            title = _target_title(env, docname, reference)
            if title and title.lower() != text.lower():
                reference["reftitle"] = title
            continue
        if reference.get("internal") and anchor:
            reference["classes"].append("nx-term")


def _can_have_links(text: nodes.Text) -> bool:
    for node in ancestors(text):
        if "nx-coverage" in node.get("classes", []):
            return True
        if "nx-replaced" in node.get("classes", []):
            return False
        if isinstance(node, _NO_LINKS) or "nx-label" in node.get("classes", []):
            return False
    return True


def _scope(text: nodes.Text) -> nodes.Element:
    """The statement in a table, or the section: a statement has its own section."""
    for node in ancestors(text):
        in_table = (
            "nxstatement" in node and "nx-statement" not in node.parent["classes"]
        )
        if in_table or isinstance(node, (nodes.section, nodes.document)):
            return node
    raise ValueError("the text is not in a document")


@lru_cache(maxsize=None)
def _class_description(name: str) -> str:
    """The first sentence of the documentation of a class."""
    for directory in _NXDL_DIRS:
        for path in (NXDL_ROOT / directory).rglob(f"{name}.nxdl.xml"):
            doc = ElementTree.parse(path).getroot().find("{*}doc")
            text = " ".join(doc.text.strip().split("\n\n")[0].split())
            return re.split(r"(?<=[\w)]{2}\.) ", _without_markup(text))[0]
    return ""


def _without_markup(text: str) -> str:
    text = re.sub(r":\w+:`(?:([^`<]+) <[^`]*>|([^`]*))`", r"\1\2", text)
    return re.sub(r"``|\*\*", "", text)


def _target_title(
    env: BuildEnvironment, docname: str, reference: nodes.reference
) -> Optional[str]:
    """The title of the section or the page."""
    page, _, anchor = reference.get("refuri", "").partition("#")
    anchor = anchor or reference.get("refid")
    if anchor:
        labels = env.domaindata["std"]["labels"].values()
        return next((title for _, name, title in labels if name == anchor), None)
    if page:
        path = posixpath.join(posixpath.dirname(docname), page)
        docname = posixpath.splitext(posixpath.normpath(path))[0]
    title = env.titles.get(docname)
    return title.astext() if title else None
