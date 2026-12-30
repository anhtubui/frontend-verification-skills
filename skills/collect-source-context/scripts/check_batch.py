#!/usr/bin/env python3
"""Check a source batch before you hand it off.

Pass the batch directory, and the repository its code locations point to:

    python3 check_batch.py BATCH_DIR --repo REPO_DIR

You get one line per problem. "FAIL" means the batch breaks the source
contract. "WARN" means you should look, but it might be fine.
The exit code is 1 if anything failed.

This script checks structure, times and line numbers. It can't tell whether a
quote, a design value or a cited rule is the right one. You still check those.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

REQUIRED = ("INDEX.md", "REPORT-BY-TASK.md", "source-discrepancies.md", "user-story/excerpts.md")
LOG = "raw/access-log.tsv"
BYTES_PER_TASK = 2500
CODE_REF = re.compile(r"([\w@./-]+\.(?:tsx?|jsx?|mjs|cjs|s?css|php|twig|py|go|json|ya?ml|md)):(\d+)(?:-(\d+))?")
ISSUE_START = re.compile(r"^(?:\|\s*|#+\s*)[`*]*(ISS-\w+)", re.M)


def read(path):
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def check_files(batch):
    for name in REQUIRED:
        if not (batch / name).is_file():
            yield "FAIL", f"{name} is missing"
    for path in sorted(batch.rglob("*")):
        if path.is_file() and path.stat().st_size == 0:
            yield "FAIL", f"{path.relative_to(batch)} is empty"


def check_times(batch):
    """Compare each inventory row with the times logged when the source was read."""
    logged = {}
    for line in read(batch / LOG).splitlines():
        match = re.match(r"(SRC-\w+)\t\d{4}-\d\d-\d\d (\d\d:\d\d)", line)
        if match:
            logged.setdefault(match[1], set()).add(match[2])
    if not logged:
        yield "FAIL", f"{LOG} is missing or has no valid line"
        return
    rows = re.findall(r"^\|\s*[`*]*(SRC-\w+)(.*)$", read(batch / "INDEX.md"), re.M)
    if not rows:
        yield "FAIL", "INDEX.md has no SRC row"
    for source, row in rows:
        if source not in logged:
            yield "FAIL", f"INDEX.md {source} has no line in {LOG}"
        elif not logged[source] & set(re.findall(r"\b\d\d:\d\d\b", row)):
            yield "FAIL", f"INDEX.md {source} does not show its logged time ({', '.join(sorted(logged[source]))})"


def check_report(batch):
    parts = re.split(r"^## ", read(batch / "REPORT-BY-TASK.md"), flags=re.M)
    preamble = [line for line in parts[0].splitlines() if line.strip() and not line.startswith("# ")]
    if preamble:
        yield "FAIL", "REPORT-BY-TASK.md has text before the first task"
    for part in parts[1:]:
        size = len(part.encode())
        if size > BYTES_PER_TASK:
            yield "WARN", f"REPORT-BY-TASK.md '{part.splitlines()[0][:50]}' is {size} bytes"


def check_issues(batch):
    text = read(batch / "source-discrepancies.md")
    starts = list(ISSUE_START.finditer(text))
    for start, end in zip(starts, starts[1:] + [None]):
        body = text[start.start():end.start() if end else len(text)]
        rule = re.search(r"Rule:[`*]*\s*(.*)", body)
        if not rule:
            yield "FAIL", f"{start[1]} has no 'Rule:' entry"
        elif not CODE_REF.search(rule[1]) and not re.match(r"none found \(searched .+\)", rule[1]):
            yield "FAIL", f"{start[1]} 'Rule:' needs path:line or 'none found (searched ...)'"


def check_code_refs(batch, repo):
    listing = subprocess.run(["git", "-C", str(repo), "ls-files"], capture_output=True, text=True)
    if listing.returncode:
        yield "FAIL", f"{repo} is not a git repository"
        return
    files = listing.stdout.splitlines()
    lengths = {}
    for name in ("REPORT-BY-TASK.md", "source-discrepancies.md"):
        for ref in sorted({m.groups() for m in CODE_REF.finditer(read(batch / name))}, key=str):
            path, first, last = ref
            line = int(last or first)
            # A report may shorten a path, so any tracked file with that ending counts.
            found = [f for f in files if f == path or f.endswith("/" + path)]
            if not found:
                yield "WARN", f"{name} {path}:{first} is not a tracked file"
                continue
            for f in found:
                if f not in lengths:
                    lengths[f] = len((repo / f).read_bytes().splitlines()) if (repo / f).is_file() else 0
            if all(line > lengths[f] for f in found):
                yield "FAIL", f"{name} {path}:{line} is past the end of the file"


def main():
    parser = argparse.ArgumentParser(description="Check a source batch before handoff.")
    parser.add_argument("batch", type=Path)
    parser.add_argument("--repo", type=Path)
    args = parser.parse_args()
    if not args.batch.is_dir():
        sys.exit(f"{args.batch} is not a directory")
    problems = [p for check in (check_files, check_times, check_report, check_issues) for p in check(args.batch)]
    if args.repo:
        problems += check_code_refs(args.batch, args.repo)
    else:
        problems.append(("WARN", "no --repo given, so code locations were not checked"))
    for level, message in problems:
        print(level, message)
    failed = sum(level == "FAIL" for level, _ in problems)
    print(f"{failed} failed, {len(problems) - failed} warnings")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
