import re
import sys
from collections import Counter
from pathlib import Path
from textwrap import dedent
from textwrap import indent
from typing import Dict

from ..globals.directories import get_source_root
from ..nxspec.statements.check import is_valid_file
from ..nxspec.statements.check import validity
from ..nxspec.validate import validate_content

# The ID and the text of a rule, without its options and what is nested in it
_RULE = re.compile(
    r"^\.\. rule:: (\S+)\n(?: {3}:.*\n(?: {4,}.*\n)*)*((?:\n| {3}(?!\.\. ).*\n)+)", re.M
)
_ROLE = re.compile(r":\w+:`([^`<]*?)(?: <[^`]*>)?`")
_KEY_WORD = re.compile(r"\b(MUST|SHOULD|MAY)( NOT)?\b")
_STYLES = {
    "valid": "green",
    "invalid": "bold red",
    "not recommended": "yellow",
    "ignored": "bright_black",
}


def validate_args(parser):
    parser.add_argument("file", type=Path, help="An HDF5 file")
    parser.add_argument(
        "-v",
        "--verbose",
        action="count",
        default=0,
        help="-v: the text of each broken rule. -vv: also the items that break no rule. "
        "-vvv: also each other path to the same item",
    )


def validate_exec(args):
    # Only this command needs h5py and rich
    from rich.console import Console
    from rich.text import Text

    from ..ext.nxspec._approved import last_approved
    from ..ext.nxspec._approved import read_approved
    from ..nxspec.hdf5 import read_hdf5

    # A file can have names that the encoding of the output does not have
    sys.stdout.reconfigure(errors="backslashreplace")
    console = Console(soft_wrap=True)
    width = max(len(name) for name in _STYLES)
    rules = _read_rules()
    approved = read_approved(_specification() / "approved.json")
    ids = {
        name: f"{name}.{len(approved[name]) if last_approved(approved, name) else 'draft'}"
        for name in rules
    }
    numbers = Counter()
    all_broken = set()
    for result in validate_content(read_hdf5(args.file), all_paths=args.verbose >= 3):
        key_words = [_KEY_WORD.search(rules[rule_id])[0] for rule_id in result.broken]
        item_validity = validity(result.coverage, key_words)
        numbers[item_validity] += 1
        all_broken |= result.broken
        if result.broken or args.verbose >= 2:
            line = Text(item_validity.ljust(width), _STYLES[item_validity])
            line.append(f"  /{'/'.join(result.path)}", "default not bold")
            line.append(
                f"  {', '.join(sorted(ids[name] for name in result.broken))}",
                "not bold cyan",
            )
            line.rstrip()
            console.print(line)

    if args.verbose:
        for rule_id in sorted(all_broken):
            console.print(Text(f"\n{ids[rule_id]}", "cyan"))
            console.print(Text(indent(rules[rule_id], "  ")))
        console.print()

    summary = [
        Text(f"{numbers[name]} {name}", style)
        for name, style in _STYLES.items()
        if numbers[name]
    ]
    console.print(Text(", ").join(summary))
    console.print(
        Text('The NIAC has not approved the rules that end in ".draft".', "dim")
    )
    return not is_valid_file(numbers)


def _specification() -> Path:
    return get_source_root() / "manual" / "source" / "specification"


def _read_rules() -> Dict[str, str]:
    """The text of each rule, without RST markup."""
    return {
        rule_id: _ROLE.sub(r"\1", dedent(text)).replace("``", "").strip()
        for path in (_specification() / "statements").rglob("*.rst")
        for rule_id, text in _RULE.findall(path.read_text(encoding="utf-8"))
    }
