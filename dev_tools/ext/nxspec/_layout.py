"""Functions for nodes, for more than one module."""

from typing import Dict
from typing import Iterator
from typing import List

from docutils import nodes


def ancestors(node: nodes.Node) -> Iterator[nodes.Element]:
    while node.parent is not None:
        node = node.parent
        yield node


def make_field(label: str, children: List[nodes.Node]) -> nodes.field:
    body = nodes.field_body("", nodes.paragraph("", "", *children))
    return nodes.field("", nodes.field_name(label, label), body)


def link_nodes(links: List[Dict[str, str]]) -> List[nodes.Node]:
    children: List[nodes.Node] = []
    for link in links:
        if children:
            children.append(nodes.Text("; "))
        children.append(nodes.reference(link["text"], link["text"], refuri=link["url"]))
    return children
