"""The file ``nxspec.json``."""

import json
from pathlib import Path
from typing import Optional

from sphinx.application import Sphinx

from ._store import get_encoded_by
from ._store import get_entries
from ._store import get_examples
from ._store import get_removed
from ._store import get_uses
from ._store import get_validity


def export(app: Sphinx, exception: Optional[Exception]) -> None:
    if exception is not None or app.builder.format != "html":
        return
    uses, encoded_by = get_uses(app.env), get_encoded_by(app.env)
    # Not in the order in which Sphinx reads the pages: that can change
    examples = sorted(
        get_examples(app.env), key=lambda example: (example["docname"], example["line"])
    )
    content = {
        "format-version": 1,
        "release": app.config.release,
        "statements": {
            entry_id: {
                **entry,
                "uses": uses[entry_id],
                "encoded-by": [
                    f"{filename}#{name}"
                    for name, filename in encoded_by.get(entry_id, [])
                ],
            }
            for entry_id, entry in get_entries(app.env).items()
        },
        "removed": get_removed(app.env),
        "examples": [
            {
                **example,
                "file": [
                    {**line, "validity": get_validity(app.env, line)}
                    for line in example["file"]
                ],
            }
            for example in examples
        ],
    }
    text = json.dumps(content, indent=2, sort_keys=True)
    Path(app.outdir, "nxspec.json").write_text(text + "\n")
