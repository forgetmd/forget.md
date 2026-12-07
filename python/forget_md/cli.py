"""Command line: forget-md validate FILE... | forget-md merge FILE..."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__
from .core import load, merge


def _validate(paths: List[str], strict: bool) -> int:
    failed = False
    for path in paths:
        try:
            _, issues = load(path)
        except OSError as exc:
            print(f"{path}: cannot read: {exc}", file=sys.stderr)
            failed = True
            continue
        errors = [i for i in issues if i.level == "error"]
        warnings = [i for i in issues if i.level == "warning"]
        for issue in issues:
            print(f"{path}: {issue}")
        if errors or (strict and warnings):
            failed = True
            print(f"{path}: INVALID ({len(errors)} error(s), {len(warnings)} warning(s))")
        else:
            print(f"{path}: valid" + (f" ({len(warnings)} warning(s))" if warnings else ""))
    return 1 if failed else 0


def _merge(paths: List[str]) -> int:
    policies = []
    for path in paths:
        try:
            policy, issues = load(path)
        except OSError as exc:
            print(f"{path}: cannot read: {exc}", file=sys.stderr)
            return 1
        errors = [i for i in issues if i.level == "error"]
        if errors:
            for e in errors:
                print(f"{path}: {e}", file=sys.stderr)
            print(f"{path}: invalid files are treated as absent (spec 6.11); fix it first", file=sys.stderr)
            return 1
        policies.append(policy)
    print(json.dumps(merge(policies), indent=2))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="forget-md", description="FORGET.md reference tool (spec v0.1)")
    parser.add_argument("--version", action="version", version=f"forget-md {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    v = sub.add_parser("validate", help="check one or more FORGET.md files")
    v.add_argument("files", nargs="+")
    v.add_argument("--strict", action="store_true", help="treat warnings as failures")

    m = sub.add_parser("merge", help="combine files, least to most specific, and print the effective policy")
    m.add_argument("files", nargs="+")

    args = parser.parse_args(argv)
    if args.command == "validate":
        return _validate(args.files, args.strict)
    return _merge(args.files)


if __name__ == "__main__":
    sys.exit(main())
