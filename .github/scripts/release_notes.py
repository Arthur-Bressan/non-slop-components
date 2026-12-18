#!/usr/bin/env python3
"""Print the CHANGELOG.md section for a release tag, to be used verbatim as
the GitHub Release notes.

Usage: release_notes.py vX.Y.Z

Rules enforced here (see RELEASE.md):
- The tag must be strict SemVer after the leading "v".
- The plugin manifest version must equal the tag without its leading v.
- The changelog must have a "## [X.Y.Z]" section (a trailing date is allowed).
- The section must be non-empty. Failures exit 1 with an actionable message
  so a release never ships with empty or invented notes.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NUMBER = r"(?:0|[1-9][0-9]*)"
IDENTIFIERS = r"[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*"
SEMVER = re.compile(
    rf"v{NUMBER}\.{NUMBER}\.{NUMBER}(?:-(?P<pre>{IDENTIFIERS}))?"
    rf"(?:\+{IDENTIFIERS})?"
)


def is_release_tag(tag):
    match = SEMVER.fullmatch(tag)
    if not match:
        return False
    parts = match["pre"].split(".") if match["pre"] else ()
    return all(not (part.isdigit() and len(part) > 1 and part[0] == "0") for part in parts)


def check_plugin_version(version):
    manifest = ROOT / ".claude-plugin" / "plugin.json"
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read .claude-plugin/plugin.json: {exc}", file=sys.stderr)
        return False
    actual = data.get("version") if isinstance(data, dict) else None
    if actual != version:
        print(
            f"ERROR: .claude-plugin/plugin.json version {actual!r} does not match tag v{version}.",
            file=sys.stderr,
        )
        return False
    return True



def main():
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} vX.Y.Z", file=sys.stderr)
        return 1
    tag = sys.argv[1]
    if not is_release_tag(tag):
        print(f"ERROR: tag '{tag}' is not strict SemVer (expected vX.Y.Z with optional -prerelease/+build).", file=sys.stderr)
        return 1
    version = tag[1:]
    if not check_plugin_version(version):
        return 1

    changelog = ROOT / "CHANGELOG.md"
    if not changelog.exists():
        print("ERROR: CHANGELOG.md not found at the repository root.", file=sys.stderr)
        return 1

    text = changelog.read_text(encoding="utf-8")
    lines = text.splitlines()
    header = re.compile(r"^##\s+\[" + re.escape(version) + r"\](\s|$)")

    start = None
    for i, line in enumerate(lines):
        if header.match(line):
            start = i + 1
            break
    if start is None:
        print(
            f"ERROR: CHANGELOG.md has no '## [{version}]' section. "
            f"Add one (moving the [Unreleased] entries) before tagging {tag}.",
            file=sys.stderr,
        )
        return 1

    body = []
    for line in lines[start:]:
        if re.match(r"^##\s+", line):
            break
        body.append(line)
    body = "\n".join(body).strip()
    if not body:
        print(f"ERROR: the '## [{version}]' section of CHANGELOG.md is empty.", file=sys.stderr)
        return 1

    print(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
