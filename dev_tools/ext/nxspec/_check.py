"""The warnings for a mistake in the statements."""

from typing import Dict
from typing import List
from typing import Optional
from typing import Set

from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment
from sphinx.util import logging

from ._statements import NOTATION
from ._statements import NOTATION_NAME
from ._statements import broken_rules
from ._statements import can_be_broken
from ._statements import plain_text
from ._statements import word_owners
from ._statements import word_pattern
from ._store import add_label_texts
from ._store import get_encoded_by
from ._store import get_entries
from ._store import get_examples
from ._store import get_labels
from ._store import get_removed
from ._store import get_uses
from ._store import in_chapter

_logger = logging.getLogger(__name__)


def check_all(app: Sphinx, env: BuildEnvironment) -> List[str]:
    entries, examples, uses = get_entries(env), get_examples(env), get_uses(env)
    add_label_texts(env)

    for entry_id in entries.keys() & get_removed(env).keys():
        _logger.warning(f"{entry_id} exists, but it is in the list of removed ones")
    in_guide, in_terms = word_owners(get_labels(env)), word_owners(entries)
    for word in sorted(in_guide.keys() & in_terms.keys()):
        if word[0].islower():
            _logger.warning(f"{in_terms[word]} and the guide both define {word!r}")
    guide_pattern = word_pattern(in_guide)
    for entry_id, entry in entries.items() if guide_pattern else []:
        for word in guide_pattern.findall(plain_text(entry["statement"])):
            _logger.warning(f"{entry_id} uses {word!r}, which only the guide explains")
    circle = _find_circle(uses)
    if circle:
        _logger.warning("these statements use each other: " + " -> ".join(circle))
    for entry_id, used_ids in uses.items():
        for used in used_ids:
            if entries[entry_id]["status"] == "decided" != entries[used]["status"]:
                _logger.warning(f"{entry_id} is decided, but it uses {used}")

    for entry_id, entry in entries.items():
        if NOTATION.match(entry_id):
            continue
        names = NOTATION_NAME.findall(entry["statement"])
        for used in list(filter(NOTATION.match, uses[entry_id])) + names:
            _logger.warning(f"{entry_id} depends on how a file is written: {used}")

    for entry_id, components in get_encoded_by(env).items():
        if entry_id not in entries:
            name, filename = components[0]
            _logger.warning(f"{name} in {filename} cites {entry_id!r}: no such ID")

    broken = {rule_id for example in examples for rule_id in broken_rules(example)}
    for rule_id in sorted(broken):
        if rule_id not in entries or not can_be_broken(rule_id, entries[rule_id]):
            _logger.warning(
                f"an example breaks {rule_id!r}: not a rule that can be broken"
            )
    for example in examples:
        for line in example["file"]:
            if line["breaks"] and line["coverage"] in ("ignored", None):
                text = line["text"].strip()
                _logger.warning(
                    f"an example breaks a rule at {text!r}: it is not judged"
                )
    for rule_id, entry in entries.items():
        if not can_be_broken(rule_id, entry):
            continue
        own_examples = [
            example for example in examples if example["statement"] == rule_id
        ]
        wrong = [rule_id in broken_rules(example) for example in own_examples]
        if True not in wrong:
            _logger.warning(f"{rule_id}: no example that breaks it")
        if False not in wrong:
            _logger.warning(f"{rule_id}: no example that follows it")

    # A change on one page can change the links on all pages
    pages = {entry["docname"] for entry in entries.values()}
    return sorted(pages | {name for name in env.found_docs if in_chapter(env, name)})


def _find_circle(uses: Dict[str, List[str]]) -> Optional[List[str]]:
    done: Set[str] = set()

    def visit(entry_id: str, path: List[str]) -> Optional[List[str]]:
        if entry_id in path:
            return path[path.index(entry_id) :] + [entry_id]
        if entry_id in done:
            return None
        for used in uses[entry_id]:
            circle = visit(used, path + [entry_id])
            if circle:
                return circle
        done.add(entry_id)
        return None

    for entry_id in uses:
        circle = visit(entry_id, [])
        if circle:
            return circle
    return None
