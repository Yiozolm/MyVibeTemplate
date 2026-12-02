#!/usr/bin/env python3
"""Unified entry point for harness quality gates and registered test execution.

Used identically by developers locally, .githooks/pre-push, and .github/workflows/ci.yml.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from pathlib import Path

from gates import doc_budgets, md_links, repo_hygiene, testing_registry
from gates.common import GateResult

GATES: dict[str, Callable[[Path], GateResult]] = {
    "doc_budgets": doc_budgets.run,
    "md_links": md_links.run,
    "testing_registry": testing_registry.run,
    "repo_hygiene": repo_hygiene.run,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run harness quality gates and (optionally) tests registered in docs/testing.md."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (defaults to parent of scripts/).",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available quality gates and exit.",
    )
    parser.add_argument(
        "--gate",
        action="append",
        choices=list(GATES.keys()),
        dest="selected_gates",
        help="Run only specified gate(s); repeatable. Defaults to all gates.",
    )
    parser.add_argument(
        "--run-tests",
        action="store_true",
        help="Execute test suites registered in docs/testing.md after gates pass.",
    )
    parser.add_argument(
        "--include-optional-tests",
        action="store_true",
        help="Also execute rows marked 'optional' in docs/testing.md (requires --run-tests).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.list:
        for name in GATES:
            print(name)
        return 0

    root = args.root.resolve()
    names = args.selected_gates or list(GATES.keys())
    failed = False

    print(f"=== Harness Gates ({root}) ===")
    for name in names:
        result = GATES[name](root)
        tag = "PASS" if result.passed else "FAIL"
        print(f"[{tag}] {result.name}: {result.summary}")
        for note in result.notes:
            print(f"  [INFO] {note}")
        for v in result.violations:
            print(f"  - {v.path}: {v.message}")
            print(f"    Fix: {v.fix}")
        if not result.passed:
            failed = True

    if failed:
        print("\nHarness gates failed. Fix the reported issues before pushing.")
        return 1

    if args.run_tests:
        print("\n=== Registered Tests (docs/testing.md) ===")
        tests_ok, logs = testing_registry.run_registered_tests(
            root, include_optional=args.include_optional_tests
        )
        for line in logs:
            print(line)
        if not tests_ok:
            print("\nRegistered test suite failed.")
            return 1

    print("\nAll requested checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
