"""Shared models and repository helpers for harness quality gates."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from pathlib import Path

IGNORED_DIRS = frozenset(
    {
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        "node_modules",
        ".pytest_cache",
        ".ruff_cache",
        ".mypy_cache",
        "dist",
        "build",
    }
)


@dataclass(frozen=True)
class GateViolation:
    path: str
    message: str
    fix: str


@dataclass(frozen=True)
class GateResult:
    name: str
    passed: bool
    violations: list[GateViolation] = field(default_factory=list)
    summary: str = ""
    notes: list[str] = field(default_factory=list)


def to_posix_rel(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def list_repo_files(root: Path) -> list[Path]:
    """Return repository files (git-tracked + untracked non-ignored, or filesystem fallback)."""
    git_dir = root / ".git"
    if git_dir.exists():
        proc = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=root,
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0:
            files: list[Path] = []
            for raw in proc.stdout.split(b"\x00"):
                if not raw:
                    continue
                rel = raw.decode("utf-8", errors="surrogateescape")
                candidate = root / rel
                if candidate.is_file() or candidate.is_symlink():
                    files.append(candidate)
            return sorted(files)

    result: list[Path] = []
    for path in root.rglob("*"):
        if any(part in IGNORED_DIRS for part in path.relative_to(root).parts):
            continue
        if path.is_file() or path.is_symlink():
            result.append(path)
    return sorted(result)


def parse_frontmatter(text: str) -> dict[str, str]:
    """Parse simple key: value YAML frontmatter from the start of a Markdown document."""
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        return {}
    data: dict[str, str] = {}
    for line in lines[1:]:
        stripped = line.strip()
        if stripped == "---":
            return data
        if not stripped or stripped.startswith("#") or ":" not in line:
            continue
        key, raw_val = line.split(":", 1)
        val = raw_val.split("#", 1)[0].strip().strip("\"'")
        data[key.strip()] = val
    return {}
