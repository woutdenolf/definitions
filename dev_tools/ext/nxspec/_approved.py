"""The statements that the NIAC approved: the file ``approved.json``.

For each ID without a number, the file has the approved texts in the order of their
numbers. Only ``python3 -m dev_tools statements`` writes it.
"""

import json
from copy import deepcopy
from pathlib import Path
from typing import Any
from typing import Dict
from typing import Iterable
from typing import List
from typing import Optional
from typing import Set

Statements = Dict[str, Dict[str, Any]]
"""The statements on the pages, by their ID without a number."""

Approved = Dict[str, List[Dict[str, Any]]]
"""All approved statements, by their ID without a number."""

_DRAFT = "draft"


def read_approved(path: Path) -> Approved:
    return json.loads(path.read_text(encoding="utf-8"))


def write_approved(path: Path, approved: Approved) -> None:
    text = json.dumps(approved, indent=2, sort_keys=True, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8")


def without_number(full_id: str) -> str:
    return full_id.rpartition(".")[0]


def is_draft(full_id: str) -> bool:
    return full_id.endswith(f".{_DRAFT}")


def last_approved(approved: Approved, name: str) -> Optional[Dict[str, Any]]:
    """The approved statement that still applies."""
    texts = approved.get(name)
    return texts[-1] if texts and "replaced" not in texts[-1] else None


def full_ids(approved: Approved, statements: Statements) -> Dict[str, str]:
    """The IDs with a number, or with ``draft`` if the NIAC did not approve the meaning.

    The meaning also changes if a statement uses one with another meaning.
    """
    ids = {name: f"{name}.{_DRAFT}" for name in statements}
    for name, statement in statements.items():
        text = last_approved(approved, name)
        if text and _own_meaning(text) == _own_meaning(statement):
            ids[name] = _numbered(name, len(approved[name]))
    while True:
        changed = [
            name
            for name, statement in statements.items()
            if not is_draft(ids[name])
            and approved[name][-1]["uses"] != _full_uses(statement, ids)
        ]
        if not changed:
            return ids
        for name in changed:
            ids[name] = f"{name}.{_DRAFT}"


def changed_meanings(approved: Approved, statements: Statements) -> Set[str]:
    """The approved statements that need a new number."""
    ids = full_ids(approved, statements)
    return {i for i in ids if is_draft(ids[i]) and last_approved(approved, i)}


def has_other_text(approved: Approved, statements: Statements, name: str) -> bool:
    """If not, only a statement that it uses has another meaning."""
    return _own_meaning(approved[name][-1]) != _own_meaning(statements[name])


def removed_statements(approved: Approved, statements: Statements) -> Set[str]:
    return {
        name
        for name in approved.keys() - statements.keys()
        if last_approved(approved, name)
    }


def approve(
    approved: Approved,
    statements: Statements,
    drafts: Iterable[str],
    vote: Dict[str, str],
    release: str,
    replaced_by: Dict[str, List[str]],
) -> Approved:
    """Give a number to the drafts and a new number to each changed meaning.

    ``release`` is the last release. ``replaced_by`` is for the removed statements.
    """
    result = deepcopy(approved)
    ids = full_ids(approved, statements)
    for name in drafts:
        if not is_draft(ids.get(name, "")):
            raise ValueError(f"{name} is not a draft")
    changed = changed_meanings(approved, statements) | set(drafts)
    removed = removed_statements(approved, statements)
    for name in changed:
        ids[name] = _numbered(name, len(approved.get(name, [])) + 1)
    for name in sorted(changed):
        used_drafts = [i for i in _full_uses(statements[name], ids) if is_draft(i)]
        if used_drafts:
            raise ValueError(f"{name} uses {', '.join(used_drafts)}: also approve this")
    for name, others in replaced_by.items():
        if name not in removed:
            raise ValueError(f"{name} is not a removed statement")
        for other in others:
            if is_draft(ids.get(other, f".{_DRAFT}")):
                raise ValueError(f"{other} replaces {name}, but it is not approved")

    decision = {"vote": vote, "last-release": release}
    for name in changed:
        texts = result.setdefault(name, [])
        if last_approved(result, name):
            texts[-1]["replaced"] = {**decision, "by": [ids[name]]}
        statement = statements[name]
        texts.append(
            {
                "kind": statement["kind"],
                "statement": statement["statement"],
                "words": statement["words"],
                "uses": _full_uses(statement, ids),
                "results": statement["results"],
                "approved": decision,
            }
        )
    for name in removed:
        others = [ids[other] for other in replaced_by.get(name, [])]
        result[name][-1]["replaced"] = {**decision, "by": others}
    return result


def correct(approved: Approved, statements: Statements, name: str) -> Approved:
    """Change the approved text, but not the number: the meaning is the same."""
    text, statement = last_approved(approved, name), statements.get(name)
    if text is None or statement is None:
        raise ValueError(f"{name} is not an approved statement")
    if (text["kind"], text["words"]) != (statement["kind"], statement["words"]):
        raise ValueError(f"{name} has another kind or defines other words")
    if [without_number(i) for i in text["uses"]] != sorted(statement["uses"]):
        raise ValueError(f"{name} uses other statements")

    result = deepcopy(approved)
    result[name][-1]["statement"] = statement["statement"]
    other_results = changed_results(result, statements)
    if other_results:
        raise ValueError(f"an example has another result: {', '.join(other_results)}")
    return result


def changed_results(approved: Approved, statements: Statements) -> List[str]:
    """The approved statements with an example that has another result."""
    return sorted(
        name
        for name in statements
        if last_approved(approved, name)
        for example, result in approved[name][-1]["results"].items()
        if statements[name]["results"].get(example, result) != result
    )


def history_errors(old: Approved, new: Approved, release: str) -> List[str]:
    """The approved statements of the target branch that this branch changed."""
    errors = []
    for name, texts in old.items():
        for number, text in enumerate(texts, 1):
            changed = new[name][number - 1] if len(new.get(name, [])) >= number else {}
            fields = text.keys() - {"statement"} if "replaced" not in text else text
            if any(changed.get(field) != text[field] for field in fields):
                errors.append(
                    f"{_numbered(name, number)} is different on the target branch"
                )
    for name, texts in new.items():
        for number, text in enumerate(texts, 1):
            is_new = number > len(old.get(name, []))
            if is_new and text["approved"]["last-release"] != release:
                errors.append(f"{_numbered(name, number)} is not for the next release")
    return errors


def corrections(old: Approved, new: Approved) -> List[str]:
    """The approved statements with another text and the same number."""
    return [
        _numbered(name, number)
        for name, texts in sorted(old.items())
        for number, (text, other) in enumerate(zip(texts, new.get(name, [])), 1)
        if text["statement"] != other["statement"]
    ]


def replaced_statements(approved: Approved, ids: Iterable[str]) -> Statements:
    """The approved statements that are not on the pages, by their full ID."""
    on_pages = set(ids)
    return {
        _numbered(name, number): text
        for name, texts in sorted(approved.items())
        for number, text in enumerate(texts, 1)
        if _numbered(name, number) not in on_pages
    }


def last_release(text: Dict[str, Any]) -> Optional[str]:
    """The last release with this statement, if it is replaced and was in one."""
    release = text["replaced"]["last-release"]
    return release if release != text["approved"]["last-release"] else None


def _numbered(name: str, number: int) -> str:
    return f"{name}.{number}"


def _full_uses(statement: Dict[str, Any], ids: Dict[str, str]) -> List[str]:
    return [ids[used] for used in sorted(statement["uses"])]


def _own_meaning(statement: Dict[str, Any]) -> Any:
    text = " ".join(statement["statement"].split())
    return statement["kind"], text, statement["words"]
