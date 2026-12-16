#!/usr/bin/env python3
"""Check external http(s) links in every Markdown file.

Design rules (deliberate):
- A link is declared dead ONLY if, after 3 attempts with backoff, the server
  answers 404 or 410 — unambiguous signals the resource is gone. Everything
  ambiguous (timeouts, 429, 5xx, 403 bot-walls, DNS, TLS) becomes a WARNING
  annotation and does not fail the run: a transient outage is never mistaken
  for a dead link.
- SSRF guard: fetched URLs come from repository Markdown, so requests are
  restricted to http/https, DNS is resolved before connecting, and any
  private/loopback/link-local/reserved/multicast/unspecified address is
  blocked. Redirects are followed manually and re-validated on every hop.
  (DNS rebinding within that window is out of scope for a public-docs
  checker, but each hop is re-resolved and re-checked.)

Standard library only; no secrets; safe to run on fork pull requests.
"""

import concurrent.futures
import ipaddress
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {".git", "node_modules", ".mimosa"}

UA = "non-slop-components-link-checker (https://github.com/Arthur-Bressan/non-slop-components)"
HDRS = {"User-Agent": UA, "Accept": "HTML, XHTML, */*;q=0.8"}
ATTEMPTS = 3
TIMEOUT = 10
WORKERS = 8
MAX_REDIRECT_HOPS = 5
DEAD_CODES = {404, 410}
REDIRECT_CODES = {301, 302, 303, 307, 308}
FENCE = re.compile(r"^(?:\s*)(```+|~~~+).*$")
INLINE_LINK = re.compile(r"\[[^\]]*\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+\"[^\"]*\")?\s*\)")
REF_LINK = re.compile(r"^\s*\[[^\]]+\]:\s+(\S+)\s*$", re.MULTILINE)
ABS_URL = re.compile(r"^https?://", re.IGNORECASE)

# Documentation placeholders and obvious non-public hostnames.
SKIP_HOSTS = {"localhost", "127.0.0.1", "::1", "0.0.0.0"}
SKIP_HOST_NAMES = {"example.com", "example.org", "example.net"}
SKIP_SUFFIXES = (".example",)


def resolve_ok(host):
    """SSRF guard: resolve `host`; allow only if every resolved address is public."""
    host = (host or "").lower()
    if not host or host in SKIP_HOSTS or host in SKIP_HOST_NAMES:
        return False
    if host.endswith(SKIP_SUFFIXES):
        return False
    try:
        infos = socket.getaddrinfo(host, None)
    except OSError:
        return False
    for info in infos:
        try:
            ip = ipaddress.ip_address(info[4][0])
        except ValueError:
            return False
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
            or ip.is_unspecified
        ):
            return False
    return True


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # forces urllib to raise HTTPError so each hop is validated


OPENER = urllib.request.build_opener(NoRedirect)


def attempt(url, method):
    """One request with manual redirect following.

    Returns (status:int, None) for a definitive HTTP answer, or
    (None, reason:str) for anything else (network failure, unsafe scheme,
    host blocked by the SSRF guard).
    """
    current, hops = url, 0
    while True:
        parts = urllib.parse.urlparse(current)
        if parts.scheme not in ("http", "https"):
            return None, f"blocked-scheme:{parts.scheme or 'none'}"
        if not resolve_ok(parts.hostname or ""):
            return None, f"blocked-host:{parts.hostname or '?'}"
        try:
            req = urllib.request.Request(current, method=method, headers=HDRS)
            resp = OPENER.open(req, timeout=TIMEOUT)
            status = resp.status
            resp.close()
            return status, None
        except urllib.error.HTTPError as e:
            if e.code in REDIRECT_CODES and hops < MAX_REDIRECT_HOPS:
                location = e.headers.get("Location")
                if not location:
                    return e.code, None
                current = urllib.parse.urljoin(current, location)
                hops += 1
                continue
            return e.code, None
        except (OSError, ValueError):
            return None, "network"


def check(url):
    best = (None, "network")
    for attempt_no in range(ATTEMPTS):
        status, why = attempt(url, "HEAD")
        if status is not None and status < 400:
            return url, "ok", status
        if status is None:
            # Some servers mishandle HEAD; give GET one chance to be definitive.
            g_status, g_why = attempt(url, "GET")
            if g_status is not None:
                status, why = g_status, None
            elif why == "network" and g_why != "network":
                why = g_why
        if status is not None and status < 400:
            return url, "ok", status
        best = (status, why)
        if attempt_no < ATTEMPTS - 1:
            time.sleep(2**attempt_no)  # 1s, 2s
    status, why = best
    if status in DEAD_CODES:
        return url, "dead", f"HTTP {status}"
    if status is None:
        return url, "unverifiable", why
    return url, "unverifiable", f"HTTP {status} ({why})"


def strip_code(text):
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


def collect_links():
    found = {}  # url -> first (file, line) where it appears
    for path in sorted(ROOT.rglob("*.md")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        text = strip_code(path.read_text(encoding="utf-8"))
        hits = []
        for m in INLINE_LINK.finditer(text):
            hits.append((text[: m.start()].count("\n") + 1, m.group(1).strip("<>")))
        for m in REF_LINK.finditer(text):
            hits.append((text[: m.start()].count("\n") + 1, m.group(1)))
        for line, target in hits:
            if ABS_URL.match(target):
                found.setdefault(target, (path.relative_to(ROOT).as_posix(), line))
    return found


def step_summary_file():
    """Return GITHUB_STEP_SUMMARY only if it is a safe absolute path (no path
    traversal, confined to the runner's temp dir when that is known)."""
    raw = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    if not raw:
        return None
    p = Path(raw).resolve(strict=False)
    if ".." in p.parts or not p.is_absolute():
        return None
    runner_temp = os.environ.get("RUNNER_TEMP")
    if runner_temp and not p.is_relative_to(Path(runner_temp).resolve(strict=False)):
        return None
    return p


def main():
    links = collect_links()
    print(
        f"Checking {len(links)} unique external link(s): {ATTEMPTS} attempts, "
        f"{TIMEOUT}s timeout, redirects validated per hop.\n"
    )
    dead, warn = [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for url, verdict, detail in ex.map(check, links):
            where = links[url]
            if verdict == "dead":
                dead.append(url)
                print(f"::error file={where[0]},line={where[1]},title=Dead link ({detail})::{url}")
                print(f"  DEAD  {detail}  {url}  ({where[0]}:{where[1]})")
            elif verdict == "unverifiable":
                warn.append(url)
                print(f"::warning file={where[0]},line={where[1]},title=Link unreachable after retries::{url}")
                print(f"  WARN  {detail}  {url}  ({where[0]}:{where[1]})")

    summary = (
        "| verdict | links |\n| --- | --- |\n"
        f"| ok | {len(links) - len(dead) - len(warn)} |\n"
        f"| dead (fails the run) | {len(dead)} |\n"
        f"| unreachable after retries (warning only) | {len(warn)} |\n"
    )
    print("\n" + summary)
    summary_path = step_summary_file()
    if summary_path is not None:
        try:
            summary_path.open("a", encoding="utf-8").write("## External link check\n\n" + summary)
        except OSError:
            pass
    if dead:
        print(f"FAIL: {len(dead)} dead link(s).")
        return 1
    print("PASS: no dead links." + (f" {len(warn)} unreachable (treated as transient)." if warn else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
