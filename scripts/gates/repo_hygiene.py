"""Gate: enforce repository hygiene, plan/decision status sync, and secret safety."""

from __future__ import annotations

import fnmatch
import re
from pathlib import Path

from .common import GateResult, GateViolation, list_repo_files, parse_frontmatter, to_posix_rel

ACTIVE_PLAN_STATUSES = frozenset({"active", "in-progress", "blocked"})
COMPLETED_PLAN_STATUSES = frozenset({"completed", "superseded", "cancelled"})
DECISION_DIRS = ("proposed", "accepted", "rejected")
FORBIDDEN_SECRET_PATTERNS = (
    ".env",
    ".env.*",
    "*.pem",
    "*.key",
    "*.p12",
    "*.pfx",
    "id_rsa",
    "id_ed25519",
)
ALLOWED_SECRET_EXCEPTIONS = frozenset({".env.example"})
TEXT_CHECK_EXTS = frozenset({".md", ".py", ".toml", ".yml", ".yaml", ".json"})
FIXME_COMMENT_RE = re.compile(r"#.*\bFIXME\b")


def _check_claude_link(root: Path, violations: list[GateViolation]) -> None:
    claude_path = root / "CLAUDE.md"
    agents_path = root / "AGENTS.md"
    if not agents_path.is_file():
        violations.append(
            GateViolation(
                path="AGENTS.md",
                message="Missing root AGENTS.md.",
                fix="Restore root AGENTS.md as the primary agent entry point.",
            )
        )
        return
    if not claude_path.exists() and not claude_path.is_symlink():
        violations.append(
            GateViolation(
                path="CLAUDE.md",
                message="Missing CLAUDE.md link to AGENTS.md.",
                fix="Create a symlink CLAUDE.md -> AGENTS.md so Claude Code reads the same rules.",
            )
        )
        return
    if claude_path.is_symlink():
        target = claude_path.readlink().as_posix()
        if target != "AGENTS.md":
            violations.append(
                GateViolation(
                    path="CLAUDE.md",
                    message=f"CLAUDE.md symlink points to '{target}' instead of 'AGENTS.md'.",
                    fix="Point CLAUDE.md symlink directly to AGENTS.md.",
                )
            )
        return
    # Windows checkout with core.symlinks=false materializes a git symlink as plain text "AGENTS.md"
    content = claude_path.read_text(encoding="utf-8").strip()
    if content != "AGENTS.md" and content != agents_path.read_text(encoding="utf-8").strip():
        violations.append(
            GateViolation(
                path="CLAUDE.md",
                message="CLAUDE.md has drifted from AGENTS.md.",
                fix="Restore CLAUDE.md as a symlink to AGENTS.md instead of maintaining a separate copy.",
            )
        )


def _check_plan_and_decision_status(rel: str, path: Path, violations: list[GateViolation]) -> None:
    if path.name.startswith("_") or path.suffix.lower() != ".md":
        return
    fm = parse_frontmatter(path.read_text(encoding="utf-8"))
    status = fm.get("status", "").lower()

    if rel.startswith("docs/exec-plans/active/"):
        if status not in ACTIVE_PLAN_STATUSES:
            fix = (
                "Move completed/cancelled plan to docs/exec-plans/completed/ and update links."
                if status in COMPLETED_PLAN_STATUSES
                else f"Add YAML frontmatter 'status:' in {sorted(ACTIVE_PLAN_STATUSES)}."
            )
            violations.append(
                GateViolation(
                    path=rel,
                    message=f"Active exec-plan has invalid status '{status or '<missing>'}'.",
                    fix=fix,
                )
            )
    elif rel.startswith("docs/exec-plans/completed/"):
        if status not in COMPLETED_PLAN_STATUSES:
            violations.append(
                GateViolation(
                    path=rel,
                    message=f"Completed exec-plan has invalid status '{status or '<missing>'}'.",
                    fix=f"Set YAML frontmatter 'status:' to one of {sorted(COMPLETED_PLAN_STATUSES)}.",
                )
            )
    elif rel.startswith("docs/decisions/"):
        parts = Path(rel).parts
        if len(parts) >= 4 and parts[2] in DECISION_DIRS:
            expected = parts[2]
            if status != expected:
                violations.append(
                    GateViolation(
                        path=rel,
                        message=f"Decision doc in '{expected}/' has status '{status or '<missing>'}'.",
                        fix=f"Set frontmatter 'status: {expected}' or move the file to docs/decisions/{status}/.",
                    )
                )


def run(root: Path) -> GateResult:
    violations: list[GateViolation] = []
    notes: list[str] = []
    _check_claude_link(root, violations)

    files = list_repo_files(root)
    fixme_hits: list[str] = []

    for path in files:
        if path.is_symlink() or not path.is_file():
            continue
        rel = to_posix_rel(path, root)
        name = path.name

        # Secret filename check
        if name not in ALLOWED_SECRET_EXCEPTIONS and any(
            fnmatch.fnmatch(name, pat) for pat in FORBIDDEN_SECRET_PATTERNS
        ):
            violations.append(
                GateViolation(
                    path=rel,
                    message="Potential secret or credential file present in repository.",
                    fix="Remove the file from git tracking, add it to .gitignore, and rotate credentials if committed.",
                )
            )
            continue

        _check_plan_and_decision_status(rel, path, violations)

        # Text hygiene check (skip CLAUDE.md raw symlink text & empty .gitkeep files)
        is_hook = rel.startswith(".githooks/")
        if name == "CLAUDE.md" or not (path.suffix.lower() in TEXT_CHECK_EXTS or is_hook):
            continue

        raw_bytes = path.read_bytes()
        if not raw_bytes:
            continue
        text = raw_bytes.decode("utf-8")

        if not text.endswith("\n"):
            violations.append(
                GateViolation(
                    path=rel,
                    message="File does not end with a trailing newline.",
                    fix="Add a single trailing newline at EOF.",
                )
            )
        for lineno, line in enumerate(text.splitlines(), start=1):
            if line.endswith((" ", "\t")):
                violations.append(
                    GateViolation(
                        path=f"{rel}:{lineno}",
                        message="Line contains trailing whitespace.",
                        fix="Strip trailing spaces/tabs.",
                    )
                )
            if path.suffix.lower() == ".py" and not rel.startswith("tests/") and FIXME_COMMENT_RE.search(line):
                fixme_hits.append(f"{rel}:{lineno}")

    if fixme_hits:
        notes.append(f"Found {len(fixme_hits)} FIXME marker(s) in Python source: {', '.join(fixme_hits[:5])}")

    return GateResult(
        name="repo_hygiene",
        passed=not violations,
        violations=violations,
        summary=f"Checked {len(files)} repo file(s), {len(violations)} violation(s)",
        notes=notes,
    )
