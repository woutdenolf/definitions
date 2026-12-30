"""Reports about the statements in ``nxspec.json`` and ``approved.json``."""

from typing import Any
from typing import Dict
from typing import Iterable
from typing import List
from typing import Set
from typing import Tuple

from ..ext.nxspec._approved import Approved
from ..ext.nxspec._approved import Statements
from ..ext.nxspec._approved import changed_meanings
from ..ext.nxspec._approved import changed_results
from ..ext.nxspec._approved import corrections
from ..ext.nxspec._approved import full_ids
from ..ext.nxspec._approved import has_other_text
from ..ext.nxspec._approved import history_errors
from ..ext.nxspec._approved import is_draft
from ..ext.nxspec._approved import removed_statements
from ..ext.nxspec._approved import without_number

_ExampleKey = Tuple[str, str, Tuple[str, ...]]


def exported_statements(exported: Dict[str, Any]) -> Statements:
    """The statements in ``nxspec.json``, by their ID without a number."""
    statements = {
        without_number(full_id): {
            **entry,
            "uses": [without_number(used) for used in entry["uses"]],
            "results": {},
        }
        for full_id, entry in exported["statements"].items()
    }
    for example in exported["examples"]:
        full_id = example["statement"]
        if full_id is None:
            continue
        own = statements[without_number(full_id)]
        text = "\n".join(line["text"] for line in example["file"])
        own["results"][text] = [
            full_id in line["breaks"] if own["kind"] == "rule" else line["coverage"]
            for line in example["file"]
        ]
    return statements


def vote_report(approved: Approved, statements: Statements) -> str:
    """What needs a vote of the NIAC. Empty if nothing does."""
    changed = changed_meanings(approved, statements)
    removed = removed_statements(approved, statements)
    if not changed and not removed:
        return ""
    ids = full_ids(approved, statements)
    own = {name for name in changed if has_other_text(approved, statements, name)}

    def new_number(name: str) -> str:
        number = len(approved[name])
        return f"`{name}.{number}` -> `{name}.{number + 1}`"

    def with_reason(name: str) -> str:
        used = [i for i in statements[name]["uses"] if i in changed or is_draft(ids[i])]
        return f"{new_number(name)}, uses {', '.join(f'`{i}`' for i in used)}"

    lines = ["These statements need a vote of the NIAC and a new number"]
    lines += _section("Other text", map(new_number, own))
    lines += _section(
        "They use a statement with another meaning", map(with_reason, changed - own)
    )
    lines += _section("Removed", [f"`{i}.{len(approved[i])}`" for i in removed])
    results = changed_results(approved, statements)
    lines += _section("Another result of an example", [f"`{i}`" for i in results])
    return "\n".join(lines)


def history_report(old: Approved, new: Approved, release: str) -> Tuple[str, bool]:
    """The corrections and the errors since the target branch, and if it is correct."""
    errors = history_errors(old, new, release)
    lines = _section("Corrections: is the meaning the same?", corrections(old, new))
    lines += _section("Run `statements approve` again on the target branch", errors)
    return "\n".join(lines), not errors


def code_report(names: Iterable[str], implementations: Dict[str, List[str]]) -> str:
    """The functions that implement these statements."""
    lines = [
        f"`{name}`: {', '.join(f'`{function}`' for function in implementations[name])}"
        for name in names
        if name in implementations
    ]
    return "\n".join(_section("Code to review", lines))


def statement_changes(old: Dict[str, Any], new: Dict[str, Any]) -> str:
    """Markdown text with the changes between two versions of ``nxspec.json``."""
    before, after = _by_name(old), _by_name(new)
    common = before.keys() & after.keys()
    other_text = {i for i in common if _meaning(before[i]) != _meaning(after[i])}
    same_id = {i for i in common if before[i]["id"] == after[i]["id"]}
    corrected = {i for i in same_id & other_text if not is_draft(after[i]["id"])}
    changed = (other_text | (common - same_id)) - corrected
    users = _users(after, changed) - changed

    lines = [f"Changes from {old['release']} to {new['release']}"]
    lines += _section("New", [f"`{after[i]['id']}`" for i in after.keys() - common])
    lines += _section(
        "Changed", [f"`{before[i]['id']}` -> `{after[i]['id']}`" for i in changed]
    )
    lines += _section("Corrected", [f"`{after[i]['id']}`" for i in corrected])
    lines += _section(
        "Removed", [f"`{before[i]['id']}`" for i in before.keys() - common]
    )
    lines += _section(
        "Statements that use the changed ones, directly or through other statements",
        [f"`{after[i]['id']}`" for i in users],
    )
    results = _changed_results(old["examples"], new["examples"])
    lines += _section("Examples with another result", results)
    others = _examples(old["examples"]).keys() ^ _examples(new["examples"]).keys()
    lines += ["", f"Examples that are not in both versions: {len(others)}"]
    return "\n".join(lines)


def _by_name(exported: Dict[str, Any]) -> Statements:
    return {
        without_number(full_id): {
            **entry,
            "id": full_id,
            "uses": [without_number(used) for used in entry["uses"]],
        }
        for full_id, entry in exported["statements"].items()
    }


def _meaning(statement: Dict[str, Any]) -> Tuple[Any, ...]:
    text = " ".join(statement["statement"].split())
    return statement["kind"], text, statement["words"]


def _users(statements: Statements, used: Set[str]) -> Set[str]:
    """The statements that use one of these, directly or through other statements."""
    users: Set[str] = set()
    todo = set(used)
    while todo:
        found = {i for i, entry in statements.items() if todo & set(entry["uses"])}
        todo = found - users
        users |= found
    return users


def _section(title: str, items: Iterable[str]) -> List[str]:
    items = sorted(items)
    if not items:
        return []
    return ["", f"{title}: {len(items)}", "", *(f"- {item}" for item in items)]


def _examples(examples: List[Dict[str, Any]]) -> Dict[_ExampleKey, Dict[str, Any]]:
    """The examples by their content: the line number in the page can change."""
    return {
        (
            without_number(example["statement"] or ""),
            example["format"] or "",
            tuple(line["text"] for line in example["file"]),
        ): example
        for example in examples
    }


def _changed_results(old: List[Dict[str, Any]], new: List[Dict[str, Any]]) -> List[str]:
    before, after = _examples(old), _examples(new)
    return [
        f"{after[key]['docname']}, example at line {after[key]['line']}: "
        f"`{line['text'].strip()}`: {_result(old_line)} -> {_result(line)}"
        for key in before
        if key in after
        for old_line, line in zip(before[key]["file"], after[key]["file"])
        if _result(old_line) != _result(line)
    ]


def _result(line: Dict[str, Any]) -> str:
    broken = [without_number(rule_id) for rule_id in line["breaks"]]
    return ", ".join([line["validity"] or line["coverage"] or "none", *broken])
