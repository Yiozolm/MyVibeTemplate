"""Gate: enforce line and character budgets on core Tier 0/Tier 1 documents."""

from __future__ import annotations

import json
from pathlib import Path

from .common import GateResult, GateViolation

BUDGET_FILE = "scripts/doc-budgets.json"


def run(root: Path) -> GateResult:
    budget_path = root / BUDGET_FILE
    if not budget_path.is_file():
        return GateResult(
            name="doc_budgets",
            passed=False,
            violations=[
                GateViolation(
                    path=BUDGET_FILE,
                    message="Missing document budget manifest.",
                    fix=f"Create {BUDGET_FILE} mapping core docs to max_lines/max_chars.",
                )
            ],
            summary="Missing budget manifest",
        )

    try:
        raw_manifest = json.loads(budget_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return GateResult(
            name="doc_budgets",
            passed=False,
            violations=[
                GateViolation(
                    path=BUDGET_FILE,
                    message=f"Invalid JSON in budget manifest: {exc}",
                    fix=f"Fix JSON syntax in {BUDGET_FILE}.",
                )
            ],
            summary="Invalid budget manifest JSON",
        )

    if not isinstance(raw_manifest, dict) or not raw_manifest:
        return GateResult(
            name="doc_budgets",
            passed=False,
            violations=[
                GateViolation(
                    path=BUDGET_FILE,
                    message="Budget manifest must be a non-empty JSON object.",
                    fix="Add at least one document budget entry.",
                )
            ],
            summary="Empty or invalid budget manifest",
        )

    violations: list[GateViolation] = []
    checked = 0
    for rel_path, limits in raw_manifest.items():
        if not isinstance(limits, dict):
            violations.append(
                GateViolation(
                    path=BUDGET_FILE,
                    message=f"Entry '{rel_path}' must be an object with max_lines/max_chars.",
                    fix=f"Set numeric max_lines and max_chars for '{rel_path}'.",
                )
            )
            continue

        max_lines = limits.get("max_lines")
        max_chars = limits.get("max_chars")
        if not isinstance(max_lines, int) or max_lines <= 0 or not isinstance(max_chars, int) or max_chars <= 0:
            violations.append(
                GateViolation(
                    path=BUDGET_FILE,
                    message=f"Entry '{rel_path}' requires positive integer max_lines and max_chars.",
                    fix=f"Correct the budget thresholds for '{rel_path}' in {BUDGET_FILE}.",
                )
            )
            continue

        target = root / rel_path
        if not target.is_file():
            violations.append(
                GateViolation(
                    path=rel_path,
                    message="Budgeted document does not exist.",
                    fix=f"Restore {rel_path} or remove its stale entry from {BUDGET_FILE}.",
                )
            )
            continue

        text = target.read_text(encoding="utf-8")
        line_count = len(text.splitlines())
        char_count = len(text)
        checked += 1

        if line_count > max_lines:
            violations.append(
                GateViolation(
                    path=rel_path,
                    message=f"Line count {line_count} exceeds budget {max_lines}.",
                    fix="Trim redundant prose or move situational details to docs/ or .agents/skills/.",
                )
            )
        if char_count > max_chars:
            violations.append(
                GateViolation(
                    path=rel_path,
                    message=f"Character count {char_count} exceeds budget {max_chars}.",
                    fix="Condense rules or enforce them via scripts/gates/ instead of expanding prose.",
                )
            )

    return GateResult(
        name="doc_budgets",
        passed=not violations,
        violations=violations,
        summary=f"Checked {checked} budgeted doc(s), {len(violations)} violation(s)",
    )
