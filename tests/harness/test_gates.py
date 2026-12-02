"""Pass- and fail-path self-tests for harness quality gates (GSE 2026 Lect 8 & 12)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from gates import doc_budgets, md_links, repo_hygiene, testing_registry  # noqa: E402


def _write(root: Path, rel: str, content: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    return path


class DocBudgetsGateTests(unittest.TestCase):
    def test_passes_within_budget_and_blocks_bloat(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root,
                "scripts/doc-budgets.json",
                json.dumps({"AGENTS.md": {"max_lines": 5, "max_chars": 80}}) + "\n",
            )
            _write(root, "AGENTS.md", "# Title\n\nShort map.\n")
            ok = doc_budgets.run(root)
            self.assertTrue(ok.passed, ok.violations)

            # Fail path 1: line count overflow
            _write(root, "AGENTS.md", "a\nb\nc\nd\ne\nf\n")
            over_lines = doc_budgets.run(root)
            self.assertFalse(over_lines.passed)
            self.assertTrue(any("Line count" in v.message for v in over_lines.violations))

            # Fail path 2: character count overflow
            _write(root, "AGENTS.md", "x" * 100 + "\n")
            over_chars = doc_budgets.run(root)
            self.assertFalse(over_chars.passed)
            self.assertTrue(any("Character count" in v.message for v in over_chars.violations))


class MarkdownLinksGateTests(unittest.TestCase):
    def test_validates_files_cjk_anchors_and_blocks_broken_links(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write(
                root,
                "docs/target.md",
                "# Target Doc\n\n## 中文小节（一）\n\n## English Section\n",
            )
            _write(
                root,
                "README.md",
                (
                    "[ok-file](docs/target.md)\n"
                    "[ok-cjk](docs/target.md#中文小节一)\n"
                    "[ok-en](docs/target.md#english-section)\n"
                    "[external](https://jyywiki.cn/GSE/2026/)\n"
                    "```markdown\n[ignored](does/not/exist.md)\n```\n"
                ),
            )
            ok = md_links.run(root)
            self.assertTrue(ok.passed, ok.violations)

            # Fail path 1: missing target file
            _write(root, "README.md", "[broken](docs/missing.md)\n")
            bad_file = md_links.run(root)
            self.assertFalse(bad_file.passed)
            self.assertTrue(any("file not found" in v.message for v in bad_file.violations))

            # Fail path 2: broken heading anchor
            _write(root, "README.md", "[bad-anchor](docs/target.md#non-existent)\n")
            bad_anchor = md_links.run(root)
            self.assertFalse(bad_anchor.passed)
            self.assertTrue(any("Broken anchor" in v.message for v in bad_anchor.violations))


class TestingRegistryGateTests(unittest.TestCase):
    def _seed_registry(self, root: Path, extra_rows: str = "") -> None:
        table = (
            "# Testing\n\n"
            "<!-- test-registry:start -->\n"
            "| Scope | Level | Runner | Args | Metadata |\n"
            "| --- | --- | --- | --- | --- |\n"
            '| `tests/unit/**/test_*.py` | unit | `python` | `-m unittest discover -s tests/unit` | `fast,required` |\n'
            f"{extra_rows}"
            "<!-- test-registry:end -->\n"
        )
        _write(root, "docs/testing.md", table)

    def test_bidirectional_registry_verification(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_registry(root)
            _write(root, "tests/unit/test_sample.py", "import unittest\n")

            ok = testing_registry.run(root)
            self.assertTrue(ok.passed, ok.violations)

            # Fail path 1 (Repository -> Registry): unregistered test file
            _write(root, "tests/integration/test_unregistered.py", "import unittest\n")
            unregistered = testing_registry.run(root)
            self.assertFalse(unregistered.passed)
            self.assertTrue(
                any("test_unregistered.py" in v.path for v in unregistered.violations)
            )
            (root / "tests/integration/test_unregistered.py").unlink()

            # Fail path 2 (Registry -> Repository): stale non-optional scope matching 0 files
            self._seed_registry(
                root,
                extra_rows='| `tests/e2e/**/test_*.py` | e2e | `python` | `-m unittest` | `required` |\n',
            )
            stale = testing_registry.run(root)
            self.assertFalse(stale.passed)
            self.assertTrue(any("matches 0 repository files" in v.message for v in stale.violations))

            # Optional scope matching 0 files is explicitly permitted and reported skipped
            self._seed_registry(
                root,
                extra_rows='| `tests/e2e/**/test_*.py` | e2e | `python` | `-m unittest` | `optional` |\n',
            )
            opt_ok = testing_registry.run(root)
            self.assertTrue(opt_ok.passed, opt_ok.violations)


class RepoHygieneGateTests(unittest.TestCase):
    def _seed_clean_repo(self, root: Path) -> None:
        _write(root, "AGENTS.md", "# Agents\n")
        _write(root, "CLAUDE.md", "AGENTS.md\n")

    def test_enforces_plan_decision_secret_and_whitespace_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_clean_repo(root)
            _write(root, "docs/exec-plans/active/p1.md", "---\nstatus: active\n---\n\n# P1\n")
            _write(
                root,
                "docs/decisions/accepted/2026-01-01-x.md",
                "---\nstatus: accepted\n---\n\n# X\n",
            )
            ok = repo_hygiene.run(root)
            self.assertTrue(ok.passed, ok.violations)

            # Fail path 1: completed plan still in active/
            _write(root, "docs/exec-plans/active/p1.md", "---\nstatus: completed\n---\n\n# P1\n")
            bad_plan = repo_hygiene.run(root)
            self.assertFalse(bad_plan.passed)
            self.assertTrue(any("Active exec-plan" in v.message for v in bad_plan.violations))
            _write(root, "docs/exec-plans/active/p1.md", "---\nstatus: active\n---\n\n# P1\n")

            # Fail path 2: decision status mismatches folder
            _write(
                root,
                "docs/decisions/accepted/2026-01-01-x.md",
                "---\nstatus: proposed\n---\n\n# X\n",
            )
            bad_adr = repo_hygiene.run(root)
            self.assertFalse(bad_adr.passed)
            self.assertTrue(any("Decision doc" in v.message for v in bad_adr.violations))
            _write(
                root,
                "docs/decisions/accepted/2026-01-01-x.md",
                "---\nstatus: accepted\n---\n\n# X\n",
            )

            # Fail path 3: tracked secret file
            _write(root, ".env", "API_KEY=secret\n")
            bad_secret = repo_hygiene.run(root)
            self.assertFalse(bad_secret.passed)
            self.assertTrue(any("secret" in v.message.lower() for v in bad_secret.violations))
            (root / ".env").unlink()

            # Fail path 4: trailing whitespace and drifted CLAUDE.md
            _write(root, "AGENTS.md", "# Agents   \n")
            _write(root, "CLAUDE.md", "# Diverged copy\n")
            bad_ws = repo_hygiene.run(root)
            self.assertFalse(bad_ws.passed)
            self.assertTrue(any("trailing whitespace" in v.message for v in bad_ws.violations))
            self.assertTrue(any("drifted" in v.message for v in bad_ws.violations))

    def test_reports_fixme_in_comments_without_string_false_positives(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_clean_repo(root)
            _write(root, "src/app.py", 'MSG = "FIXME in literal"\n# FIXME: handle timeout\n')
            res = repo_hygiene.run(root)
            self.assertTrue(res.passed, res.violations)
            self.assertEqual(len(res.notes), 1)
            self.assertIn("src/app.py:2", res.notes[0])


class LiveRepositorySmokeTest(unittest.TestCase):
    def test_current_template_repository_passes_all_gates(self) -> None:
        for gate_mod in (doc_budgets, md_links, testing_registry, repo_hygiene):
            result = gate_mod.run(REPO_ROOT)
            self.assertTrue(result.passed, f"{result.name} failed: {result.violations}")


if __name__ == "__main__":
    unittest.main()
