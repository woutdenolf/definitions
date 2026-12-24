"""A page with correct statements, and its build."""

import json
from pathlib import Path
from typing import Any
from typing import Dict
from typing import Optional
from typing import Sequence
from typing import Tuple

from sphinx.testing.util import SphinxTestApp

from ...ext.nxspec._approved import Approved
from ...ext.nxspec._approved import write_approved
from ...nxspec.content import Item
from ...nxspec.content import different_items

SPEC_DIR = Path(__file__).parents[3] / "manual" / "source" / "specification"

LISTS = ".. list-of-statements:: rule\n\n.. list-of-statements:: term\n"

TERM = """
.. term:: data.item
   :words: file item, file items

   A file item is a group or a field.
"""

RULE = """
.. rule:: data.group.class

   Each file
   item SHOULD have a class.
"""

EXAMPLE = """
   .. example::
      :highlight: 1

      entry:NXentry

   .. example::

      entry  # data.group.class
"""

VALID = TERM + RULE + EXAMPLE


def build_page(
    tmp_path: Path,
    text: str,
    xsd: Sequence[str] = (),
    approved: Optional[Approved] = None,
) -> Tuple[Dict[str, Any], str, str]:
    srcdir = tmp_path / "source"
    srcdir.mkdir(parents=True)
    (srcdir / "index.rst").write_text("Rules\n=====\n" + text)
    exported, warnings = build_statements(srcdir, xsd, approved)
    html = (srcdir / "_build" / "html" / "index.html").read_text()
    return exported, warnings, html


def build_statements(
    srcdir: Path, xsd: Sequence[str] = (), approved: Optional[Approved] = None
) -> Tuple[Dict[str, Any], str]:
    """Returns the exported rules and the warnings."""
    approved_path = srcdir / "approved.json"
    write_approved(approved_path, approved or {})
    conf = f'extensions = ["dev_tools.ext.nxspec"]\nnxspec_xsd = {list(xsd)}\n'
    conf += f'nxspec_approved = {str(approved_path)!r}\nrelease = "v2026.01"\n'
    (srcdir / "conf.py").write_text(conf)
    app = SphinxTestApp("html", srcdir=srcdir)
    try:
        app.build()
    finally:
        app.cleanup()
    exported = json.loads((app.outdir / "nxspec.json").read_text())
    return exported, app.warning.getvalue()


def describe(root: Item) -> Dict[str, Tuple[Any, ...]]:
    """The properties of each item, to see if two files have the same content.

    A value that is not a string is None, because the reader leaves it out. The last
    property is the first path to the same item: it shows the links.
    """
    first_paths = {id(i.content): path for path, i in different_items(root).items()}
    return {
        f"{path}/{child.step}": (
            child.kind,
            child.class_name,
            child.value if isinstance(child.value, str) else None,
            first_paths.get(id(child.content)),
        )
        for path, item in different_items(root).items()
        for child in item.content
    }
