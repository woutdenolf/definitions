import json
import re
from pathlib import Path

from ..docs.statement_changes import code_report
from ..docs.statement_changes import exported_statements
from ..docs.statement_changes import history_report
from ..docs.statement_changes import statement_changes
from ..docs.statement_changes import vote_report
from ..ext.nxspec._approved import approve
from ..ext.nxspec._approved import changed_meanings
from ..ext.nxspec._approved import correct
from ..ext.nxspec._approved import full_ids
from ..ext.nxspec._approved import read_approved
from ..ext.nxspec._approved import removed_statements
from ..ext.nxspec._approved import write_approved
from ..globals.directories import get_source_root

_VOTE = re.compile(r"([^<>]+) <(https?://[^\s<>]+)>")
_CITATION = re.compile(r"(?<=<statement>)([^<]+)\.[^.<]+(?=</statement>)")


def statements_args(parser):
    commands = parser.add_subparsers(dest="action", required=True)

    check = commands.add_parser(
        "check", help="List what needs a vote of the NIAC. Fails if there is something"
    )
    check.add_argument("--target", type=Path, help="approved.json of the target branch")

    approval = commands.add_parser(
        "approve", help="After the vote: give new numbers to what changed"
    )
    approval.add_argument(
        "--vote", type=_vote, required=True, help='"2028, a few words <https://...>"'
    )
    approval.add_argument(
        "drafts", nargs="*", metavar="ID", help="A new statement, without .draft"
    )
    approval.add_argument(
        "--replaced-by",
        type=_replacement,
        action="append",
        default=[],
        metavar="ID=ID,ID",
        help="A removed statement, and the statements that replace it",
    )

    correction = commands.add_parser(
        "correct", help="Accept another text with the same meaning"
    )
    correction.add_argument("names", nargs="+", metavar="ID", help="Without the number")

    for command in (check, approval, correction):
        command.add_argument(
            "--exported",
            type=Path,
            default=Path("build", "manual", "build", "html", "nxspec.json"),
            help="The nxspec.json of the manual, built with the changes",
        )

    changes = commands.add_parser(
        "changes", help="Print the changes between two versions of nxspec.json"
    )
    changes.add_argument("old", type=Path, help="The nxspec.json of the last release")
    changes.add_argument("new", type=Path, help="The nxspec.json with the changes")


def statements_exec(args):
    if args.action == "changes":
        old, new = (json.loads(path.read_text()) for path in (args.old, args.new))
        print(statement_changes(old, new))
        return False

    path = get_source_root() / "manual" / "source" / "specification" / "approved.json"
    approved = read_approved(path)
    exported = json.loads(args.exported.read_text())
    statements = exported_statements(exported)
    if args.action == "check":
        return _check(args, approved, statements, exported["release"])

    try:
        if args.action == "correct":
            for name in args.names:
                approved = correct(approved, statements, name)
        else:
            replaced_by = dict(args.replaced_by)
            release = exported["release"]
            approved = approve(
                approved, statements, args.drafts, args.vote, release, replaced_by
            )
    except ValueError as error:
        print(error)
        return True
    write_approved(path, approved)
    _update_citations(full_ids(approved, statements))
    return False


def _check(args, approved, statements, release):
    # Only this command needs all implementations, which need h5py
    from ..nxspec.statements.areas import implementations

    report = vote_report(approved, statements)
    print(report or "No statement needs a vote of the NIAC")
    changed = changed_meanings(approved, statements)
    changed |= removed_statements(approved, statements)
    print(code_report(changed, implementations()))
    is_correct = True
    if args.target:
        target = read_approved(args.target)
        history, is_correct = history_report(target, approved, release)
        print(history)
    return bool(report) or not is_correct


def _update_citations(ids):
    for path in get_source_root().glob("*.xsd"):
        text = path.read_text(encoding="utf-8")
        new = _CITATION.sub(lambda match: ids.get(match[1], match[0]), text)
        if new != text:
            path.write_text(new, encoding="utf-8")


def _replacement(argument):
    name, others = argument.split("=")
    return name, others.split(",")


def _vote(argument):
    match = _VOTE.fullmatch(argument)
    if not match:
        raise ValueError
    return {"text": match[1], "url": match[2]}
