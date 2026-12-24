"""Sphinx extension for the chapter "NeXus Specification".

Write a statement
-----------------

This is a term and a rule::

    .. term:: data.group.sample
       :words: sample group, sample groups

       A sample group is a group with the class ``NXsample``.

    .. rule:: data.group.sample-name
       :related-votes: 2020, names of groups <https://www.nexusformat.org/NIAC.html>

       Each sample group SHOULD have a name.

       .. explanation::

          Without a name, you cannot find the group.

       .. example::

          entry:NXentry
            water:NXsample

       .. example::

          entry:NXentry
            :NXsample  # undescribed, data.group.sample-name

Each statement becomes a box with its ID as heading:

- "sample group" is a link to the term in the whole chapter, at its first use in each
  statement and in each section. The text of the term is the tooltip.
- The text after ``  # `` is the expected result for the item on that line: its coverage,
  if it is not "described", and the rules that it breaks. So the titles are "Follows the
  rule" and "Breaks the rule".
- The items that break the rule are highlighted. The option ``:highlight: 1, 2`` of an
  ``example`` highlights lines 1 and 2 instead.
- The label is "draft" or "decided", and the ID gets ``.draft`` or its number at the end.
  These come from the approved statements in ``nxspec_approved``: see "Approve
  statements".

A ``mapping`` is written like a rule, but it has no key word such as SHOULD.

Explain a word in the guide
---------------------------

The paragraph or the table row around these roles becomes the tooltip::

    An :word:`area, areas` says which question a statement answers.

    - :label:`SHOULD`: it is recommended.

"area" and "areas" become links in the whole chapter. "SHOULD" becomes a link in the
statements. ``label`` is for key words and for the parts of an ID.

Show statements
---------------

Each of these becomes a table, except the last one, which is a regular expression::

    .. quote-statements:: data.group.sample data.group.sample-name

    .. list-of-statements:: rule

    .. list-of-replaced::

    .. list-of-rules::

    .. list-of-words::

    .. id-format::

``list-of-statements`` has all statements of one kind: ``rule``, ``term`` or
``mapping``. ``list-of-replaced`` has the approved statements that do not apply now.
``list-of-rules`` has only the rules that a data file can break.

Cite a statement in an XSD file
-------------------------------

The box of the statement then says "Encoded by"::

    <xs:appinfo><statement>data.group.sample-name.draft</statement></xs:appinfo>

``nxspec_xsd`` in ``conf.py`` lists the XSD files, relative to the root of the
repository.

Approve statements
------------------

``nxspec_approved`` in ``conf.py`` is the file with the approved statements, relative to
the root of the repository. Only ``python3 -m dev_tools statements`` writes it. If a
statement on a page, or one that it uses, has another meaning than in this file, it is a
draft again.

Result of the build
-------------------

The build writes all statements and examples to ``nxspec.json``. A mistake, such as a
rule without an example that breaks it, gives a warning. So ``sphinx-build -W`` fails.
"""

from typing import Any
from typing import Dict

from sphinx.application import Sphinx

from ._check import check_all
from ._export import export
from ._links import resolve
from ._show import FillList
from ._show import IdFormatDirective
from ._show import ListDirective
from ._show import ListNode
from ._show import QuoteDirective
from ._show import QuoteNode
from ._show import ReplacedDirective
from ._show import ReplacedNode
from ._show import RulesDirective
from ._show import WordsDirective
from ._show import WordsNode
from ._store import purge
from ._write import DetailsNode
from ._write import ExampleDirective
from ._write import ExplanationDirective
from ._write import LabelRole
from ._write import MappingDirective
from ._write import RuleDirective
from ._write import TermDirective
from ._write import WordRole
from ._write import depart_details
from ._write import remove_numbers
from ._write import visit_details


def setup(app: Sphinx) -> Dict[str, Any]:
    app.add_config_value("nxspec_xsd", [], "env")
    app.add_config_value("nxspec_approved", "", "env")
    app.add_directive("rule", RuleDirective)
    app.add_directive("term", TermDirective)
    app.add_directive("mapping", MappingDirective)
    app.add_directive("explanation", ExplanationDirective)
    app.add_directive("example", ExampleDirective)
    app.add_directive("list-of-statements", ListDirective)
    app.add_directive("list-of-replaced", ReplacedDirective)
    app.add_directive("list-of-rules", RulesDirective)
    app.add_directive("quote-statements", QuoteDirective)
    app.add_directive("id-format", IdFormatDirective)
    app.add_directive("list-of-words", WordsDirective)
    app.add_role("word", WordRole())
    app.add_role("label", LabelRole())
    app.add_node(ListNode)
    app.add_node(ReplacedNode)
    app.add_node(QuoteNode)
    app.add_node(WordsNode)
    details = (visit_details, depart_details)
    app.add_node(DetailsNode, html=details, latex=details, text=details)
    app.add_post_transform(FillList)
    app.connect("env-purge-doc", purge)
    app.connect("doctree-read", remove_numbers)
    app.connect("env-updated", check_all)
    app.connect("doctree-resolved", resolve)
    app.connect("build-finished", export)
    # Increase env_version when the nodes change: Sphinx then reads all pages again
    return {"parallel_read_safe": False, "env_version": 40}
