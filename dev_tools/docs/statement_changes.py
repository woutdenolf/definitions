"""Changes between two versions of the exported statements (``nxspec.json``)."""

from typing import Any
from typing import Dict
from typing import Iterable
from typing import List
from typing import Set
from typing import Tuple

_Statements = Dict[str, Dict[str, Any]]
_ExampleKey = Tuple[str, str, Tuple[str, ...]]


def statement_changes(old: Dict[str, Any], new: Dict[str, Any]) -> str:
    """Markdown text with the changes, for a vote or for release notes."""
    before, after = old["statements"], new["statements"]
    restored = after.keys() & old["removed"].keys()
    added = after.keys() - before.keys() - restored
    removed = before.keys() - after.keys()
    common = before.keys() & after.keys()
    changed = {i for i in common if _meaning(before[i]) != _meaning(after[i])}
    status = {i for i in common if before[i]["status"] != after[i]["status"]}
    affected = added | restored | changed
    users = _users(after, affected) | _users(before, removed)
    users = (users & after.keys()) - affected

    lines = [f"Changes from {old['release']} to {new['release']}"]
    lines += _section("New statements", _with_status(after, added))
    lines += _section("Restored statements", _with_status(after, restored))
    lines += _section("Changed statements", _with_status(after, changed))
    lines += _section("Removed statements", _with_status(before, removed))
    lines += _section(
        "Another status",
        [f"`{i}`: {before[i]['status']} -> {after[i]['status']}" for i in status],
    )
    lines += _section(
        "Statements that use these, directly or through other statements",
        [f"`{i}`" for i in users],
    )
    results = _changed_results(old["examples"], new["examples"])
    lines += _section("Examples with another result", results)
    others = _examples(old["examples"]).keys() ^ _examples(new["examples"]).keys()
    lines += ["", f"Examples that are not in both versions: {len(others)}"]
    return "\n".join(lines)


def code_to_review(
    old: Dict[str, Any], new: Dict[str, Any], implementations: Dict[str, List[str]]
) -> str:
    """The functions that implement the changed and the removed statements."""
    before, after = old["statements"], new["statements"]
    lines = [
        f"`{i}`: {', '.join(f'`{name}`' for name in implementations[i])}"
        for i in before.keys() & implementations.keys()
        if i not in after or _meaning(before[i]) != _meaning(after[i])
    ]
    return "\n".join(_section("Code of changed and removed statements", lines))


def unlisted_removals(old: Dict[str, Any], new: Dict[str, Any]) -> List[str]:
    """The IDs that must be in the list of removed statements, but are not."""
    decided = {i for i, s in old["statements"].items() if s["status"] == "decided"}
    listed = decided | old["removed"].keys()
    return sorted(listed - new["statements"].keys() - new["removed"].keys())


def _meaning(statement: Dict[str, Any]) -> Tuple[Any, ...]:
    return statement["kind"], statement["statement"], statement.get("words")


def _users(statements: _Statements, used: Set[str]) -> Set[str]:
    """The statements that use one of these, directly or through other statements."""
    users: Set[str] = set()
    todo = set(used)
    while todo:
        found = {i for i, entry in statements.items() if todo & set(entry["uses"])}
        todo = found - users
        users |= found
    return users


def _with_status(statements: _Statements, ids: Iterable[str]) -> List[str]:
    return [f"`{i}` ({statements[i]['status']})" for i in ids]


def _section(title: str, items: List[str]) -> List[str]:
    if not items:
        return []
    return ["", f"{title}: {len(items)}", "", *(f"- {item}" for item in sorted(items))]


def _examples(examples: List[Dict[str, Any]]) -> Dict[_ExampleKey, Dict[str, Any]]:
    """The examples by their content: the line number in the page can change."""
    return {
        (
            example["statement"] or "",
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
    return ", ".join([line["validity"] or line["coverage"] or "none", *line["breaks"]])
