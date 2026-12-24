"""The directives that show tables of statements and words."""

import re
from typing import Any
from typing import Dict
from typing import List
from typing import Optional

from docutils import nodes
from docutils.parsers.rst import directives
from docutils.statemachine import StringList
from sphinx import addnodes
from sphinx.transforms.post_transforms import SphinxPostTransform
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective
from sphinx.util.nodes import make_refnode

from ._approved import last_release
from ._approved import replaced_statements
from ._approved import without_number
from ._layout import link_nodes
from ._statements import ID_FORMAT
from ._statements import KEYWORD
from ._statements import can_be_broken
from ._statements import defined_words
from ._statements import without_plurals
from ._store import get_approved
from ._store import get_entries
from ._store import get_full_ids
from ._store import get_labels

# The text or the target of a reference
_REFERENCE = re.compile(r":\w+:`(?:([^`<]+?)\s*<[^`]*>|([^`]*))`")
_logger = logging.getLogger(__name__)


class ListDirective(SphinxDirective):
    """A table of all statements of one kind. The ID of a statement is the anchor of its row."""

    required_arguments = 1

    def run(self) -> List[nodes.Node]:
        kind = directives.choice(self.arguments[0], ("rule", "term", "mapping"))
        self.env.note_reread()
        self.env.domaindata["std"]["nxspec-list"] = self.env.docname
        return [ListNode(kind=kind)]


class ReplacedDirective(SphinxDirective):
    """A table of the approved statements that do not apply now, with their old text."""

    def run(self) -> List[nodes.Node]:
        self.env.note_reread()
        table = ReplacedNode()
        for full_id, text in replaced_statements(get_approved(self.env), []).items():
            cell = nodes.container(classes=["nx-replaced"], nxreplaced=full_id)
            lines = StringList(_old_text(text).split("\n"), source=full_id)
            self.state.nested_parse(lines, 0, cell)
            table += cell
        return [table]


class RulesDirective(SphinxDirective):
    """A table of the rules that a file can break."""

    def run(self) -> List[nodes.Node]:
        return [QuoteNode(location=self.get_location())]


class QuoteDirective(SphinxDirective):
    """A table of the statements with the given IDs."""

    required_arguments = 1
    final_argument_whitespace = True

    def run(self) -> List[nodes.Node]:
        ids = self.arguments[0].split()
        return [QuoteNode(quoted=ids, location=self.get_location())]


class IdFormatDirective(SphinxDirective):
    """The regular expression of an ID."""

    def run(self) -> List[nodes.Node]:
        return [nodes.literal_block(ID_FORMAT, ID_FORMAT, language="none")]


class WordsDirective(SphinxDirective):
    """A table of the words that a term or the guide defines."""

    def run(self) -> List[nodes.Node]:
        self.env.note_reread()
        return [WordsNode()]


class ListNode(nodes.General, nodes.Element):
    """The place of a table of all statements of one kind, until all pages are read."""


class ReplacedNode(nodes.General, nodes.Element):
    """The texts of all approved statements, until all pages are read."""


class QuoteNode(nodes.General, nodes.Element):
    """The place of a table of some statements, until all pages are read."""


class WordsNode(nodes.General, nodes.Element):
    """The place of the table of all words, until all pages are read."""


class FillList(SphinxPostTransform):
    """Replaces the place of a table by the table."""

    default_priority = 5  # before Sphinx resolves the references in the statements

    def run(self, **_: Any) -> None:
        for node in list(self.document.findall(ListNode)):
            header = [nodes.Text(text) for text in ("ID", "Statement", "Status")]
            bodies = self._statement_bodies()
            rows = [
                _row(
                    [
                        self._link_statement(entry_id),
                        bodies[entry_id],
                        nodes.inline("", entry["status"], classes=["nx-status"]),
                    ],
                    ids=[get_full_ids(self.env)[entry_id]],
                )
                for entry_id, entry in sorted(get_entries(self.env).items())
                if entry["kind"] == node["kind"]
            ]
            node.replace_self(_table(_row(header), rows, widths=[28, 58, 14]))

        for node in list(self.document.findall(ReplacedNode)):
            node.replace_self(self._list_of_replaced(node))
        for node in list(self.document.findall(QuoteNode)):
            node.replace_self(self._quote(node))
        for node in list(self.document.findall(WordsNode)):
            node.replace_self(self._list_of_words())

    def _list_of_replaced(self, node: ReplacedNode) -> nodes.Element:
        approved = get_approved(self.env)
        ids = get_full_ids(self.env).values()
        cells = {cell["nxreplaced"]: cell for cell in node.children}
        rows = []
        for full_id, text in replaced_statements(approved, ids).items():
            if text["uses"]:
                uses = [nodes.Text("Uses: "), *_links_to_rows(text["uses"])]
                cells[full_id] += nodes.paragraph("", "", *uses)
            following = approved[without_number(full_id)][_number(full_id) :]
            history = _history(text, following[0] if following else None)
            row = [nodes.literal(full_id, full_id), cells[full_id], *history]
            rows.append(_row(row, ids=[full_id]))
        if not rows:
            return nodes.paragraph("", "None.")
        names = ("ID", "Statement", "Approved", "Replaced")
        header = _row([nodes.Text(name) for name in names])
        return _table(header, rows, widths=[24, 40, 14, 22])

    def _list_of_words(self) -> nodes.table:
        ids = get_full_ids(self.env)
        words = [
            (word, "defined word", ids[entry_id], entry["docname"], ids[entry_id])
            for entry_id, entry in get_entries(self.env).items()
            for word in without_plurals(defined_words(entry))
        ]
        for name, label in get_labels(self.env).items():
            title = self.env.titles[label["docname"]].astext()
            place = (label["anchor"], label["docname"], title)
            if KEYWORD.fullmatch(name):
                words.append((name, "key word", *place))
            for word in without_plurals(defined_words(label)):
                words.append((word, "guide word", *place))

        rows = [
            _row(
                [
                    self._link(anchor, docname, word),
                    nodes.Text(kind),
                    self._link(anchor, docname, title),
                ]
            )
            for word, kind, anchor, docname, title in sorted(
                words, key=lambda row: row[0].lower()
            )
        ]
        header = _row([nodes.Text(text) for text in ("Word", "Kind", "Defined in")])
        return _table(header, rows, widths=[40, 20, 40])

    def _quote(self, node: QuoteNode) -> nodes.table:
        entries = get_entries(self.env)
        quoted = node.get("quoted")
        with_status = quoted is None
        if quoted is None:
            quoted = [
                k for k, entry in sorted(entries.items()) if can_be_broken(k, entry)
            ]

        bodies = self._statement_bodies()
        rows = []
        for entry_id in quoted:
            if entry_id not in entries:
                _logger.warning(f"no statement {entry_id!r}", location=node["location"])
                continue
            link = self._link_statement(entry_id)
            cells = [link, bodies[entry_id].deepcopy()]
            if with_status:
                status = entries[entry_id]["status"]
                cells.append(nodes.inline("", status, classes=["nx-status"]))
            rows.append(_row(cells))

        names = ["ID", "Statement"] + (["Status"] if with_status else [])
        widths = [30, 56, 14] if with_status else [32, 68]
        return _table(_row([nodes.Text(name) for name in names]), rows, widths)

    def _link_statement(self, entry_id: str) -> nodes.reference:
        page = get_entries(self.env)[entry_id]["docname"]
        return self._link(get_full_ids(self.env)[entry_id], page)

    def _link(self, anchor: str, target: str, text: str = "") -> nodes.reference:
        content = nodes.inline("", text or anchor)
        return make_refnode(self.app.builder, self.env.docname, target, anchor, content)

    def _statement_bodies(self) -> Dict[str, nodes.container]:
        bodies = {}
        for docname in {entry["docname"] for entry in get_entries(self.env).values()}:
            for node in self.env.get_doctree(docname).findall(nodes.container):
                if "nxstatement" not in node:
                    continue
                body = node.deepcopy()
                for reference in body.findall(addnodes.pending_xref):
                    reference["refdoc"] = self.env.docname
                bodies[node["nxstatement"]] = body
        return bodies


def _history(
    text: Dict[str, Any], following: Optional[Dict[str, Any]]
) -> List[nodes.Node]:
    """The vote that approved the text, and why it does not apply now."""
    approved = nodes.inline("", "", *link_nodes([text["approved"]["vote"]]))
    if "replaced" not in text:
        return [approved, nodes.Text("Not replaced: the new text is a draft.")]
    replaced = nodes.inline("", "", *link_nodes([text["replaced"]["vote"]]))
    release = last_release(text)
    replaced += nodes.Text(
        f"; last release {release}" if release else "; never in a release"
    )
    if not text["replaced"]["by"]:
        replaced += nodes.Text("; removed")
        return [approved, replaced]
    replaced += [nodes.Text("; by "), *_links_to_rows(text["replaced"]["by"])]
    if following and following["statement"] == text["statement"]:
        others = [used for used in following["uses"] if used not in text["uses"]]
        replaced += [nodes.Text(", which uses "), *_links_to_rows(others)]
    return [approved, replaced]


def _links_to_rows(full_ids: List[str]) -> List[nodes.Node]:
    """Each ID with a number is a row of a table on the same page."""
    children: List[nodes.Node] = []
    for full_id in full_ids:
        if children:
            children.append(nodes.Text(", "))
        content = nodes.literal(full_id, full_id)
        children.append(nodes.reference("", "", content, refid=full_id, internal=True))
    return children


def _number(full_id: str) -> int:
    return int(full_id.rpartition(".")[2])


def _old_text(text: Dict[str, Any]) -> str:
    """The statement without references: their targets can change or disappear."""
    full_ids = {without_number(used): used for used in text["uses"]}

    def replace(match: "re.Match[str]") -> str:
        title, target = match.groups()
        return title or f"``{full_ids.get(target, target)}``"

    return _REFERENCE.sub(replace, text["statement"])


def _row(cells: List[nodes.Node], **attributes: Any) -> nodes.row:
    entries = [
        nodes.entry(
            "",
            (
                cell
                if isinstance(cell, nodes.container)
                else nodes.paragraph("", "", cell)
            ),
        )
        for cell in cells
    ]
    return nodes.row("", *entries, **attributes)


def _table(header: nodes.row, rows: List[nodes.row], widths: List[int]) -> nodes.table:
    columns = [nodes.colspec(colwidth=width) for width in widths]
    head, body = nodes.thead("", header), nodes.tbody("", *rows)
    group = nodes.tgroup("", *columns, head, body, cols=len(widths))
    return nodes.table("", group, classes=["colwidths-given"])
