#!/usr/bin/env python3
"""Validate repository content.

Checks:
1. Skill structure and SKILL.md frontmatter (name, description, matching
   directory name, description length limit).
2. Every JSON file parses.
3. Every YAML file parses (workflows must define jobs; issue templates must
   define the keys GitHub's form schema requires).
4. Local links in every Markdown file resolve to a file or directory in this
   repository.

Only dependency: PyYAML. Exits non-zero if any check fails, printing every
failure with its file and line number.
"""

import json
import re
import sys
import urllib.parse
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {".git", "node_modules", ".mimosa"}
MD_EXT = {".md"}
JSON_EXT = {".json"}
YAML_EXT = {".yml", ".yaml"}

failures = []


def fail(message):
    failures.append(message)


def walk(exts):
    out = []
    for path in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in exts:
            out.append(path)
    return sorted(out)


FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
SKILL_NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def check_skills():
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if not skills:
        fail("skills/*/SKILL.md: no skill found")
        return
    for skill in skills:
        text = skill.read_text(encoding="utf-8")
        m = FRONTMATTER.match(text)
        if not m:
            fail(f"{rel(skill)}: missing or malformed frontmatter (must start with a --- block)")
            continue
        try:
            meta = yaml.safe_load(m.group(1))
        except yaml.YAMLError as e:
            fail(f"{rel(skill)}: frontmatter is not valid YAML: {e}")
            continue
        if not isinstance(meta, dict):
            fail(f"{rel(skill)}: frontmatter must be a mapping")
            continue

        name = meta.get("name")
        if not isinstance(name, str) or not SKILL_NAME.match(name):
            fail(f"{rel(skill)}: 'name' must be lowercase letters, digits and dashes (max 64), got {name!r}")
        elif name != skill.parent.name:
            fail(f"{rel(skill)}: 'name' ({name!r}) must match its directory ({skill.parent.name!r})")

        description = meta.get("description")
        if not isinstance(description, str) or not description.strip():
            fail(f"{rel(skill)}: 'description' must be a non-empty string")
        elif len(description) > 1024:
            fail(f"{rel(skill)}: 'description' is {len(description)} characters (limit 1024)")

        body = text[m.end():].strip()
        if not body:
            fail(f"{rel(skill)}: empty body after frontmatter")


def check_json():
    for path in walk(JSON_EXT):
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            fail(f"{rel(path)}: invalid JSON: {e}")


def check_yaml():
    for path in walk(YAML_EXT):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            fail(f"{rel(path)}: invalid YAML: {e}")
            continue
        # GitHub parses `on:` as the boolean key True (YAML 1.1).
        if path.parts[-3:-1] == (".github", "workflows"):
            jobs = (data or {}).get("jobs")
            if not isinstance(jobs, dict) or not jobs:
                fail(f"{rel(path)}: workflow must define a non-empty 'jobs' mapping")
        # GitHub issue forms require name, description and body
        # (https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms).
        # config.yml is a different schema (blank issues, contact links).
        if (
            path.parts[-3:-1] == (".github", "ISSUE_TEMPLATE")
            and path.suffix == ".yml"
            and path.stem != "config"
        ):
            data = data or {}
            for key in ("name", "description", "body"):
                if key not in data:
                    fail(f"{rel(path)}: issue form is missing required key '{key}'")


# Markdown link syntax, after fenced code blocks and inline code are removed.
INLINE_LINK = re.compile(r"\[[^\]]*\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+\"[^\"]*\")?\s*\)")
REF_LINK = re.compile(r"^\s*\[[^\]]+\]:\s+(\S+)\s*$", re.MULTILINE)
FENCE = re.compile(r"^(?:\s*)(```+|~~~+).*$")
URI_SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


def is_external_or_anchor(target):
    lowered = target.strip().lower()
    return (
        lowered.startswith(("http://", "https://", "mailto:", "#"))
        or URI_SCHEME.match(target) is not None
    )


def strip_code(text):
    """Remove fenced code blocks and inline code spans so their contents are
    never mistaken for links (CONTRIBUTING.md documents link syntax inside a
    fence, for example)."""
    lines, out, fence = text.splitlines(keepends=True), [], None
    for line in lines:
        m = FENCE.match(line)
        if fence:
            if m and line.strip().startswith(fence):
                fence = None
            continue
        if m:
            fence = m.group(1)
            continue
        out.append(re.sub(r"`[^`\n]*`", " ", line))
    return "".join(out)


def check_local_links():
    for path in walk(MD_EXT):
        text = strip_code(path.read_text(encoding="utf-8"))
        targets = []
        for m in INLINE_LINK.finditer(text):
            targets.append((text[: m.start()].count("\n") + 1, m.group(1).strip("<>")))
        for m in REF_LINK.finditer(text):
            targets.append((text[: m.start()].count("\n") + 1, m.group(1)))
        for line, target in targets:
            if is_external_or_anchor(target):
                continue  # absolute URL, URI scheme or page anchor — not a repo-local path
            clean = urllib.parse.unquote(urllib.parse.urlparse(target).path)
            if not clean or clean.startswith("/"):
                continue
            resolved = (path.parent / clean).resolve()
            if not resolved.exists():
                fail(f"{rel(path)}:{line}: local link target not found: {target}")


def rel(path):
    return path.relative_to(ROOT).as_posix()


def main():
    check_skills()
    check_json()
    check_yaml()
    check_local_links()
    if failures:
        print(f"FAIL: {len(failures)} problem(s)\n")
        for f in failures:
            print(f"  - {f}")
        return 1
    skills = len(sorted((ROOT / "skills").glob("*/SKILL.md")))
    print(
        f"OK: {skills} skill(s), "
        f"{len(walk(JSON_EXT))} JSON, {len(walk(YAML_EXT))} YAML, "
        f"{len(walk(MD_EXT))} Markdown checked (frontmatter, syntax, local links)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
