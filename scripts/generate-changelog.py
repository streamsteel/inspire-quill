#!/usr/bin/env python3
"""Generate a changelog for one release from git commits.

Usage:
    python3 scripts/generate-changelog.py --version v0.1.0 [--prev-tag v0.0.1]

- Commits are taken from ``<prev-tag>..HEAD`` (or all commits on the first release).
- Messages are grouped by conventional-commit prefix:
  feat -> Added, fix -> Fixed, docs -> Documentation,
  perf -> Performance, refactor/chore/build/ci/test -> Changed,
  anything else -> Other changes.
- Writes release-notes.md (the GitHub Release body) and inserts the new
  section into CHANGELOG.md right after the ``## [Unreleased]`` heading.
"""
import argparse
import re
import subprocess
import sys
from datetime import date

GROUPS = [
    ("feat", "Added"),
    ("fix", "Fixed"),
    ("docs", "Documentation"),
    ("perf", "Performance"),
    ("refactor", "Changed"),
    ("chore", "Changed"),
    ("build", "Changed"),
    ("ci", "Changed"),
    ("test", "Changed"),
]

PREFIX_RE = re.compile(r"^([a-z]+)(?:\([^)]+\))?:\s*(.+)$")


def git_log(prev_tag):
    rev = f"{prev_tag}..HEAD" if prev_tag else "HEAD"
    out = subprocess.check_output(
        ["git", "log", rev, "--pretty=format:%s%x1f%h%x1f%ad", "--date=short"],
        text=True,
    ).strip()
    if not out:
        return []
    commits = []
    for line in out.splitlines():
        parts = line.split("\x1f")
        if len(parts) == 3:
            commits.append((parts[0].strip(), parts[1].strip(), parts[2].strip()))
    return commits


def group_commits(commits):
    grouped = {}
    for subject, sha, when in commits:
        m = PREFIX_RE.match(subject)
        if m and any(m.group(1) == p for p, _ in GROUPS):
            prefix, rest = m.group(1), m.group(2)
            title = dict(GROUPS)[prefix]
            text = rest
        else:
            title, text = "Other changes", subject
        grouped.setdefault(title, []).append(f"- {text} ({sha}, {when})")
    # Keep a stable section order.
    order = ["Added", "Fixed", "Performance", "Changed", "Documentation", "Other changes"]
    return [(t, grouped[t]) for t in order if t in grouped]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True, help="e.g. v0.1.0")
    ap.add_argument("--prev-tag", default="")
    ap.add_argument("--date", default=date.today().isoformat())
    args = ap.parse_args()

    version = args.version
    if not re.match(r"^v\d+\.\d+\.\d+$", version):
        print(f"bad version: {version} (expected v<major>.<minor>.<patch>)", file=sys.stderr)
        return 2

    commits = git_log(args.prev_tag or None)
    grouped = group_commits(commits)

    lines = [f"# {version} ({args.date})", ""]
    if not grouped:
        lines.append("No changes in this release.")
    else:
        for title, items in grouped:
            lines.append(f"## {title}")
            lines.append("")
            lines.extend(items)
            lines.append("")
    notes = "\n".join(lines).strip() + "\n"
    with open("release-notes.md", "w", encoding="utf-8") as f:
        f.write(notes)

    # Insert into CHANGELOG.md after the [Unreleased] heading.
    with open("CHANGELOG.md", encoding="utf-8") as f:
        changelog = f.read()
    if f"## [{version[1:]}]" in changelog:
        print(f"{version} already in CHANGELOG.md", file=sys.stderr)
        return 2
    section = f"## [{version[1:]}] - {args.date}\n\n"
    for title, items in grouped:
        section += f"### {title}\n\n" + "\n".join(items) + "\n\n"
    if not grouped:
        section += "### Changed\n\n- No changes in this release.\n\n"
    marker = "## [Unreleased]\n"
    if marker not in changelog:
        print("CHANGELOG.md has no ## [Unreleased] section", file=sys.stderr)
        return 2
    # Insert after the Unreleased heading and its following blank line(s).
    idx = changelog.index(marker) + len(marker)
    while idx < len(changelog) and changelog[idx] == "\n":
        idx += 1
    changelog = changelog[:idx] + "\n" + section + changelog[idx:]
    with open("CHANGELOG.md", "w", encoding="utf-8") as f:
        f.write(changelog)

    print(f"changelog for {version}: {len(commits)} commit(s), prev tag: {args.prev_tag or '(none)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
