import json
from pathlib import Path

from ..docs.statement_changes import code_to_review
from ..docs.statement_changes import statement_changes
from ..docs.statement_changes import unlisted_removals


def statements_args(parser):
    parser.add_argument("old", type=Path, help="The nxspec.json of the last release")
    parser.add_argument("new", type=Path, help="The nxspec.json with the changes")


def statements_exec(args):
    # Only this command needs all implementations, which need h5py
    from ..nxspec.statements.areas import implementations

    old, new = (json.loads(path.read_text()) for path in (args.old, args.new))
    print(statement_changes(old, new))
    print(code_to_review(old, new, implementations()))
    unlisted = unlisted_removals(old, new)
    if unlisted:
        print("\nNot in the list of removed statements:", ", ".join(unlisted))
    return bool(unlisted)
