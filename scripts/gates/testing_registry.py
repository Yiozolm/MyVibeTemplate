"""Gate: bidirectional verification & execution of docs/testing.md registry."""

from __future__ import annotations

import fnmatch
import shlex
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from .common import GateResult, GateViolation, list_repo_files, to_posix_rel

REGISTRY_DOC = "docs/testing.md"
START_MARKER = "<!-- test-registry:start -->"
END_MARKER = "<!-- test-registry:end -->"
ALLOWED_LEVELS = frozenset({"unit", "module", "integration", "system", "e2e", "harness", "eval"})
TEST_FILE_PATTERNS = (
    "test_*.py",
    "*_test.py",
    "*.test.ts",
    "*.spec.ts",
    "*.test.js",
    "*.spec.js",
    "*_test.go",
    "*_test.rs",
)


@dataclass(frozen=True)
class RegistryEntry:
    scope: str
    level: str
    runner: str
    args: str
    metadata: frozenset[str]
    lineno: int


def _strip_code(cell: str) -> str:
    text = cell.strip()
    if len(text) >= 2 and text[0] == "`" and text[-1] == "`":
        return text[1:-1].strip()
    return text


def parse_registry(root: Path) -> tuple[list[RegistryEntry], list[GateViolation]]:
    doc_path = root / REGISTRY_DOC
    if not doc_path.is_file():
        return [], [
            GateViolation(
                path=REGISTRY_DOC,
                message="Missing test registry document.",
                fix=f"Create {REGISTRY_DOC} with a marked test-registry table.",
            )
        ]

    lines = doc_path.read_text(encoding="utf-8").splitlines()
    start_idx = next((i for i, ln in enumerate(lines) if ln.strip() == START_MARKER), None)
    end_idx = next((i for i, ln in enumerate(lines) if ln.strip() == END_MARKER), None)
    if start_idx is None or end_idx is None or end_idx <= start_idx:
        return [], [
            GateViolation(
                path=REGISTRY_DOC,
                message=f"Missing or malformed {START_MARKER} ... {END_MARKER} block.",
                fix=f"Wrap the registry table between {START_MARKER} and {END_MARKER}.",
            )
        ]

    table_rows = [
        (i + 1, ln.strip())
        for i, ln in enumerate(lines[start_idx + 1 : end_idx], start=start_idx + 1)
        if ln.strip().startswith("|")
    ]
    if len(table_rows) < 3:
        return [], [
            GateViolation(
                path=REGISTRY_DOC,
                message="Test registry table must contain header, separator, and at least one row.",
                fix="Add at least one registered test scope row in docs/testing.md.",
            )
        ]

    entries: list[RegistryEntry] = []
    violations: list[GateViolation] = []
    for lineno, row in table_rows[2:]:
        cells = [c.strip() for c in row.strip("|").split("|")]
        if len(cells) != 5:
            violations.append(
                GateViolation(
                    path=f"{REGISTRY_DOC}:{lineno}",
                    message=f"Expected 5 columns (Scope|Level|Runner|Args|Metadata), got {len(cells)}.",
                    fix="Fix the Markdown table columns in docs/testing.md.",
                )
            )
            continue

        scope = _strip_code(cells[0])
        level = _strip_code(cells[1]).lower()
        runner = _strip_code(cells[2])
        args = _strip_code(cells[3])
        meta_raw = _strip_code(cells[4])
        metadata = frozenset(m.strip().lower() for m in meta_raw.split(",") if m.strip())

        if not scope or not runner:
            violations.append(
                GateViolation(
                    path=f"{REGISTRY_DOC}:{lineno}",
                    message="Scope and Runner columns must be non-empty.",
                    fix="Provide a valid glob Scope and Runner executable.",
                )
            )
            continue
        if level not in ALLOWED_LEVELS:
            violations.append(
                GateViolation(
                    path=f"{REGISTRY_DOC}:{lineno}",
                    message=f"Invalid Level '{level}'. Allowed: {sorted(ALLOWED_LEVELS)}.",
                    fix="Update the Level column to one of the supported test levels.",
                )
            )
            continue

        entries.append(
            RegistryEntry(
                scope=scope,
                level=level,
                runner=runner,
                args=args,
                metadata=metadata,
                lineno=lineno,
            )
        )
    return entries, violations


def _matches_scope(rel_posix: str, scope: str) -> bool:
    if fnmatch.fnmatch(rel_posix, scope):
        return True
    if "/**/" in scope:
        collapsed = scope.replace("/**/", "/")
        if fnmatch.fnmatch(rel_posix, collapsed):
            return True
    return False


def _is_test_file(rel_posix: str) -> bool:
    if not rel_posix.startswith("tests/"):
        return False
    name = Path(rel_posix).name
    return any(fnmatch.fnmatch(name, pat) for pat in TEST_FILE_PATTERNS)


def run(root: Path) -> GateResult:
    entries, violations = parse_registry(root)
    if violations and not entries:
        return GateResult(
            name="testing_registry",
            passed=False,
            violations=violations,
            summary="Failed to parse test registry",
        )

    repo_rel_files = [to_posix_rel(p, root) for p in list_repo_files(root)]
    test_files = [rel for rel in repo_rel_files if _is_test_file(rel)]

    # Direction 1: Registry -> Repository
    matched_by_any: set[str] = set()
    for entry in entries:
        matches = [rel for rel in repo_rel_files if _matches_scope(rel, entry.scope)]
        matched_by_any.update(matches)
        if not matches and "optional" not in entry.metadata:
            violations.append(
                GateViolation(
                    path=f"{REGISTRY_DOC}:{entry.lineno}",
                    message=f"Registered scope '{entry.scope}' matches 0 repository files.",
                    fix="Add matching test files, mark row metadata 'optional', or remove stale row.",
                )
            )

    # Direction 2: Repository -> Registry
    for test_rel in test_files:
        if test_rel not in matched_by_any:
            violations.append(
                GateViolation(
                    path=test_rel,
                    message="Test file is not covered by any Scope in docs/testing.md.",
                    fix=f"Register a matching Scope row in {REGISTRY_DOC} so CI and run_gates.py run it.",
                )
            )

    return GateResult(
        name="testing_registry",
        passed=not violations,
        violations=violations,
        summary=(
            f"Verified {len(entries)} registry scope(s) against {len(test_files)} test file(s), "
            f"{len(violations)} violation(s)"
        ),
    )


def run_registered_tests(root: Path, include_optional: bool = False) -> tuple[bool, list[str]]:
    """Execute registered test entries from docs/testing.md using Single Source of Truth."""
    entries, violations = parse_registry(root)
    if violations:
        return False, [f"[FAIL] {v.path}: {v.message}" for v in violations]

    logs: list[str] = []
    all_passed = True
    for entry in entries:
        if "optional" in entry.metadata and not include_optional:
            logs.append(f"[SKIPPED] {entry.scope} ({entry.level}) — optional; pass --include-optional-tests to run")
            continue

        executable = sys.executable if entry.runner == "python" else entry.runner
        cmd = [executable, *shlex.split(entry.args)]
        proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True, check=False)
        if proc.returncode == 0:
            logs.append(f"[PASS] {entry.scope} ({entry.level}) via `{entry.runner} {entry.args}`")
        else:
            all_passed = False
            logs.append(f"[FAIL] {entry.scope} ({entry.level}) exited {proc.returncode}")
            if proc.stdout.strip():
                logs.append(proc.stdout.strip())
            if proc.stderr.strip():
                logs.append(proc.stderr.strip())

    return all_passed, logs
