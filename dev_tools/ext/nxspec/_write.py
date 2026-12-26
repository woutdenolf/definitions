"""The directives and the roles to write a statement, an example or a guide word."""

import re
from typing import Any
from typing import Dict
from typing import List
from typing import Tuple

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective
from sphinx.util.docutils import SphinxRole
from sphinx.util.docutils import SphinxTranslator

from ._layout import make_field
from ._statements import FORMATS
from ._statements import ID
from ._statements import KEYWORD
from ._statements import NOTATION
from ._statements import broken_rules
from ._statements import can_be_broken
from ._statements import defined_words
from ._statements import expected_result
from ._statements import plain_text
from ._statements import words_in_statement
from ._store import get_entries
from ._store import get_examples
from ._store import get_labels
from ._store import get_removed

_ADDITION = re.compile(r"\.\. (explanation|example)::")
_LINK_FIELDS = {"decision": "Decision", "related-votes": "Related votes"}
_LINK = re.compile(r"([^<>]+) <(https?://[^\s<>]+)>\s*")
_logger = logging.getLogger(__name__)


class _StatementDirective(SphinxDirective):
    """A statement with an ID."""

    required_arguments = 1
    has_content = True
    option_spec = {name: lambda arg: _parse_links(arg) for name in _LINK_FIELDS}

    def run(self) -> List[nodes.Node]:
        entry_id = self.arguments[0]
        additions = [i for i, line in enumerate(self.content) if _ADDITION.match(line)]
        end = additions[0] if additions else len(self.content)
        statement = " ".join(line.strip() for line in self.content[:end]).strip()
        if not ID.fullmatch(entry_id):
            self._warn(f"invalid ID {entry_id!r}")
        if entry_id in get_entries(self.env):
            self._warn(f"duplicate ID {entry_id!r}")
        self._check(entry_id, statement)

        status = "decided" if "decision" in self.options else "proposed"
        get_entries(self.env)[entry_id] = {
            **self.options,
            "kind": self.name,
            "status": status,
            "statement": statement,
            "docname": self.env.docname,
        }

        std = self.env.get_domain("std")
        std.anonlabels[entry_id] = (self.env.docname, entry_id)
        std.labels[entry_id] = (self.env.docname, entry_id, entry_id)

        kind = nodes.strong("", self.name.capitalize(), classes=["nx-kind"])
        classes = ["nx-statement", f"nx-{self.name}"]
        section = nodes.section(
            "", nodes.title(entry_id, entry_id), ids=[entry_id], classes=classes
        )
        body = nodes.container(nxstatement=entry_id)
        self.state.nested_parse(self.content[:end], self.content_offset, body)
        label = nodes.inline("", status, classes=["nx-status"])
        head = nodes.paragraph("", "", kind, nodes.Text(" "), label)
        words = words_in_statement(self.options, statement)
        for index, word in enumerate(words):
            head += nodes.Text(", " if index else " Defines: ")
            head += nodes.strong(word, word)
        if can_be_broken(entry_id, get_entries(self.env)[entry_id]):
            head += nodes.Text(" For: items that are not ignored")
        section += head
        section += body
        self.env.temp_data["nxstatement"] = entry_id
        offset = self.content_offset + end
        self.state.nested_parse(self.content[end:], offset, section)
        del self.env.temp_data["nxstatement"]
        section += DetailsNode("", self._field_list())
        return [section]

    def _check(self, entry_id: str, statement: str) -> None:
        raise NotImplementedError

    def _field_list(self) -> nodes.field_list:
        fields = nodes.field_list()
        for name, label in _LINK_FIELDS.items():
            if name in self.options:
                fields += make_field(label, _link_nodes(self.options[name]))
        return fields

    def _warn(self, message: str) -> None:
        _logger.warning(message, location=self.get_location())


class RuleDirective(_StatementDirective):
    """A statement that a data file or an NXDL file can break."""

    def _check(self, entry_id: str, statement: str) -> None:
        if len(KEYWORD.findall(plain_text(statement))) != 1:
            self._warn(f"{entry_id}: expected exactly one key word such as MUST")
        if entry_id.startswith("storage-"):
            self._warn(f"{entry_id}: a file format has no rules of its own")


class TermDirective(_StatementDirective):
    """The meaning of one or more words."""

    option_spec = {
        "words": directives.unchanged_required,
        **_StatementDirective.option_spec,
    }

    def _check(self, entry_id: str, statement: str) -> None:
        if KEYWORD.search(plain_text(statement)):
            self._warn(f"{entry_id}: a term has no key word such as MUST")
        if not defined_words(self.options):
            self._warn(f"{entry_id}: a term defines a word: expected :words:")
        for word in defined_words(self.options):
            for other_id, other in get_entries(self.env).items():
                if word in defined_words(other):
                    self._warn(f"{entry_id}: {other_id} already defines {word!r}")


class MappingDirective(_StatementDirective):
    """How a file writes something that a term defines."""

    def _check(self, entry_id: str, statement: str) -> None:
        if KEYWORD.search(plain_text(statement)):
            self._warn(f"{entry_id}: a mapping has no key word such as MUST")
        if not NOTATION.match(entry_id):
            self._warn(f"{entry_id}: a mapping is about how a file is written")


class DetailsNode(nodes.General, nodes.Element):
    """The fields of a statement, collapsed in HTML."""


def visit_details(translator: SphinxTranslator, node: DetailsNode) -> None:
    if translator.builder.format == "html":
        translator.body.append("<details><summary>Details</summary>\n")


def depart_details(translator: SphinxTranslator, node: DetailsNode) -> None:
    if translator.builder.format == "html":
        translator.body.append("</details>\n")


class RemovedDirective(SphinxDirective):
    """The ID of a statement that an older release has."""

    required_arguments = 1
    option_spec = {
        "last-release": directives.unchanged_required,
        "decision": lambda arg: _parse_links(arg),
        "replaced-by": lambda arg: arg.split(),
    }

    def run(self) -> List[nodes.Node]:
        entry_id = self.arguments[0]
        if not {"last-release", "decision"} <= self.options.keys():
            raise self.error(f"{entry_id}: expected :last-release: and :decision:")
        replaced_by = self.options.get("replaced-by", [])
        get_removed(self.env)[entry_id] = {
            "last-release": self.options["last-release"],
            "decision": self.options["decision"],
            "replaced-by": replaced_by,
            "docname": self.env.docname,
        }
        text = nodes.paragraph(
            "", "", nodes.literal(entry_id, entry_id), ids=[entry_id]
        )
        text += nodes.Text(f": last release {self.options['last-release']}; vote: ")
        text += _link_nodes(self.options["decision"])
        if replaced_by:
            references = ", ".join(f":ref:`{other_id}`" for other_id in replaced_by)
            children, _ = self.state.inline_text(references, self.lineno)
            text += [nodes.Text("; replaced by: "), *children]
        return [text]


class ExplanationDirective(SphinxDirective):
    """Text that explains a statement. It is not a part of the statement."""

    has_content = True

    def run(self) -> List[nodes.Node]:
        text = nodes.container(classes=["nx-explanation"])
        text += nodes.paragraph("", "", nodes.strong("", "Explanation"))
        self.state.nested_parse(self.content, self.content_offset, text)
        return [text]


class ExampleDirective(SphinxDirective):
    """An example file, with the expected result for each item."""

    has_content = True
    option_spec = {
        "format": lambda arg: directives.choice(arg, tuple(FORMATS)),
        "highlight": directives.positive_int_list,
    }

    def run(self) -> List[nodes.Node]:
        file_format = self.options.get("format")
        own_id = self.env.temp_data.get("nxstatement")
        example = {
            "statement": own_id,
            "format": file_format,
            "file": [expected_result(line) for line in self.content],
            "docname": self.env.docname,
            "line": self.lineno,
        }
        get_examples(self.env).append(example)
        title = "Example"
        if own_id and get_entries(self.env)[own_id]["kind"] == "rule":
            is_broken = own_id in broken_rules(example)
            title = "Breaks the rule" if is_broken else "Follows the rule"
        if file_format:
            title += f", in {FORMATS[file_format]}"
        return [
            nodes.paragraph("", "", nodes.strong("", title)),
            self._file_with_results(example["file"]),
        ]

    def _file_with_results(self, lines: List[Dict[str, Any]]) -> nodes.literal_block:
        """The file, with the result of each item in one column.

        Without the option ``highlight``, the items that break the rule are highlighted.
        Outside the box of a rule, these are the items that break any rule.
        """
        own_id = self.env.temp_data.get("nxstatement")
        is_rule = own_id and get_entries(self.env)[own_id]["kind"] == "rule"
        broken = [
            number
            for number, line in enumerate(lines, 1)
            if (own_id in line["breaks"] if is_rule else line["breaks"])
        ]
        highlighted = self.options.get("highlight", broken)
        items = [line["text"] for line in lines if line["coverage"]]
        width = max(map(len, items), default=0)
        # Sphinx keeps the links only if the raw text is different from the shown text
        raw_text = "\n".join(line["text"] for line in lines)
        block = nodes.literal_block(raw_text, classes=["nx-example"])
        for index, line in enumerate(lines):
            block += nodes.Text("\n" if index else "")
            text = line["text"].lstrip()
            block += nodes.Text(line["text"][: -len(text)] if text else "")
            classes = ["nx-highlight"] if index + 1 in highlighted else []
            block += nodes.inline("", text, classes=classes, nxline=line)
            if not line["coverage"]:
                continue
            block += nodes.Text(" " * (width - len(line["text"])) + "  # ")
            block += nodes.inline("", line["coverage"], classes=["nx-coverage"])
            for number, rule_id in enumerate(line["breaks"]):
                # One rule per line: the box is narrow
                separator = f",\n{' ' * width}  # " if number else ", "
                link, _ = self.state.inline_text(f":ref:`{rule_id}`", self.lineno)
                block += [nodes.Text(separator), *link]
        return block


class WordRole(SphinxRole):
    """A word of the guide and its other forms, where the guide explains it."""

    def run(self) -> Tuple[List[nodes.Node], List[nodes.system_message]]:
        name = self.text.partition(",")[0]
        node = _explained(self.env, name, name)
        get_labels(self.env)[name]["words"] = self.text
        return [node], []


class LabelRole(SphinxRole):
    """A key word or a part of an ID, where the guide explains it.

    The last part of an ID starts with a dot, which is not shown: it can be equal to
    another part.
    """

    def run(self) -> Tuple[List[nodes.Node], List[nodes.system_message]]:
        is_last = self.text.startswith(".")
        name = self.text if is_last else self.text.partition("-")[0]
        return [_explained(self.env, name, self.text.lstrip("."))], []


def remove_numbers(app: Sphinx, doctree: nodes.document) -> None:
    """No section number for a statement: its ID is the only way to cite it."""
    toc = app.env.tocs[app.env.docname]
    for reference in toc.findall(nodes.reference):
        if reference["anchorname"][1:] in get_entries(app.env):
            reference.parent["skip_section_number"] = True


def _explained(env: BuildEnvironment, name: str, text: str) -> nodes.emphasis:
    """The place where the guide explains the label."""
    anchor = "label-" + name.replace(" ", "-").replace(".", "name-")
    get_labels(env)[name] = {"docname": env.docname, "anchor": anchor}
    return nodes.emphasis(text, text, ids=[anchor], classes=["nx-label"])


def _parse_links(argument: str) -> List[Dict[str, str]]:
    """The links in ``text <address> text <address>``."""
    argument = " ".join(argument.split())
    links = _LINK.findall(argument)
    if not links or _LINK.sub("", argument):
        raise ValueError(f"expected 'text <address>', got {argument!r}")
    return [{"text": text, "url": url} for text, url in links]


def _link_nodes(links: List[Dict[str, str]]) -> List[nodes.Node]:
    children: List[nodes.Node] = []
    for link in links:
        if children:
            children.append(nodes.Text("; "))
        children.append(nodes.reference(link["text"], link["text"], refuri=link["url"]))
    return children
