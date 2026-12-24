"""The directives that show tables of statements and words."""

from typing import Any
from typing import Dict
from typing import List

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx import addnodes
from sphinx.transforms.post_transforms import SphinxPostTransform
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective
from sphinx.util.nodes import make_refnode

from ._statements import ID_FORMAT
from ._statements import KEYWORD
from ._statements import can_be_broken
from ._statements import defined_words
from ._statements import without_plurals
from ._store import get_entries
from ._store import get_labels

_logger = logging.getLogger(__name__)


class ListDirective(SphinxDirective):
    """A table of all statements of one kind. The ID of a statement is the anchor of its row."""

    required_arguments = 1

    def run(self) -> List[nodes.Node]:
        kind = directives.choice(self.arguments[0], ("rule", "term", "mapping"))
        self.env.note_reread()
        self.env.domaindata["std"]["nxspec-list"] = self.env.docname
        return [ListNode(kind=kind)]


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
                        self._link(entry_id, entry["docname"]),
                        bodies[entry_id],
                        nodes.inline("", entry["status"], classes=["nx-status"]),
                    ],
                    ids=[entry_id],
                )
                for entry_id, entry in sorted(get_entries(self.env).items())
                if entry["kind"] == node["kind"]
            ]
            node.replace_self(_table(_row(header), rows, widths=[28, 58, 14]))

        for node in list(self.document.findall(QuoteNode)):
            node.replace_self(self._quote(node))
        for node in list(self.document.findall(WordsNode)):
            node.replace_self(self._list_of_words())

    def _list_of_words(self) -> nodes.table:
        words = [
            (word, "defined word", entry_id, entry["docname"], entry_id)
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
            link = self._link(entry_id, entries[entry_id]["docname"])
            cells = [link, bodies[entry_id].deepcopy()]
            if with_status:
                status = entries[entry_id]["status"]
                cells.append(nodes.inline("", status, classes=["nx-status"]))
            rows.append(_row(cells))

        names = ["ID", "Statement"] + (["Status"] if with_status else [])
        widths = [30, 56, 14] if with_status else [32, 68]
        return _table(_row([nodes.Text(name) for name in names]), rows, widths)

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
