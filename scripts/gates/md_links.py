"""Gate: verify all local Markdown links and heading anchors resolve."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote

from .common import GateResult, GateViolation, list_repo_files, to_posix_rel

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "tel:", "file://", "conversation://")


def _slugify_gfm(heading: str) -> str:
    """Approximate GitHub Flavored Markdown heading anchor slug (ASCII + CJK)."""
    text = INLINE_CODE_RE.sub(lambda m: m.group(0)[1:-1], heading)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.strip().lower()
    out: list[str] = []
    for ch in text:
        if ch.isspace() or ch == "-":
            out.append("-")
            continue
        cat = unicodedata.category(ch)
        if cat[0] in ("L", "N") or ch == "_":
            out.append(ch)
    return "".join(out)


def _extract_anchors(path: Path) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in path.read_text(encoding="utf-8").splitlines():
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if not in_fence:
                in_fence, fence_char, fence_len = True, marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
            continue
        if in_fence:
            continue
        heading_match = HEADING_RE.match(line)
        if not heading_match:
            continue
        base = _slugify_gfm(heading_match.group(1))
        if not base:
            continue
        seen = counts.get(base, 0)
        slug = base if seen == 0 else f"{base}-{seen}"
        counts[base] = seen + 1
        anchors.add(slug)
    return anchors


def _iter_links(path: Path) -> list[tuple[int, str]]:
    links: list[tuple[int, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if not in_fence:
                in_fence, fence_char, fence_len = True, marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
            continue
        if in_fence:
            continue
        cleaned = INLINE_CODE_RE.sub("", line)
        for match in LINK_RE.finditer(cleaned):
            raw_target = match.group(1).strip()
            if raw_target.startswith("<") and raw_target.endswith(">"):
                raw_target = raw_target[1:-1].strip()
            else:
                raw_target = raw_target.split()[0]
            if raw_target:
                links.append((lineno, raw_target))
    return links


def run(root: Path) -> GateResult:
    root_resolved = root.resolve()
    md_files = [
        p
        for p in list_repo_files(root)
        if p.suffix.lower() == ".md" and p.name != "CLAUDE.md" and not p.is_symlink()
    ]
    anchor_cache: dict[Path, set[str]] = {}
    violations: list[GateViolation] = []
    link_count = 0

    for md_path in md_files:
        rel_src = to_posix_rel(md_path, root)
        for lineno, target in _iter_links(md_path):
            if target.startswith(EXTERNAL_PREFIXES):
                continue
            link_count += 1
            path_part, _, fragment = target.partition("#")
            decoded_path = unquote(path_part)
            decoded_frag = unquote(fragment).lower()

            if not decoded_path:
                dest = md_path.resolve()
            elif decoded_path.startswith("/"):
                dest = (root_resolved / decoded_path.lstrip("/")).resolve()
            else:
                dest = (md_path.parent / decoded_path).resolve()

            try:
                dest.relative_to(root_resolved)
            except ValueError:
                violations.append(
                    GateViolation(
                        path=f"{rel_src}:{lineno}",
                        message=f"Link target '{target}' escapes repository root.",
                        fix="Use a repository-relative path inside the project.",
                    )
                )
                continue

            if not dest.exists():
                violations.append(
                    GateViolation(
                        path=f"{rel_src}:{lineno}",
                        message=f"Broken link target '{target}' (file not found).",
                        fix="Fix the relative path or update references after moving/deleting files.",
                    )
                )
                continue

            if decoded_frag and dest.is_file() and dest.suffix.lower() == ".md":
                if dest not in anchor_cache:
                    anchor_cache[dest] = _extract_anchors(dest)
                if decoded_frag not in anchor_cache[dest]:
                    violations.append(
                        GateViolation(
                            path=f"{rel_src}:{lineno}",
                            message=f"Broken anchor '#{fragment}' in '{target}'.",
                            fix="Verify the target heading text and update the Markdown anchor.",
                        )
                    )

    return GateResult(
        name="md_links",
        passed=not violations,
        violations=violations,
        summary=f"Checked {len(md_files)} Markdown file(s) / {link_count} local link(s), {len(violations)} broken",
    )
