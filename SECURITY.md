# Security Policy

## Scope

This repository ships curated content: an agent skill, Markdown catalogs of
third-party components and libraries, and the CI configuration that keeps
them honest. A private security report is appropriate for:

- content that could harm someone who follows it — for example a hijacked or
  malicious recommendation, or a link that serves malware instead of the
  project it names;
- problems with this repository itself — workflows, CI scripts, the plugin
  packaging.

Problems inside a recommended third-party project belong to that project's
own security process. If you are unsure where it belongs, ask via the private
channel and the maintainer will help route it.

Dead links and stale caveats are content bugs, not security reports — use a
normal issue or pull request for those.

## Reporting a vulnerability

Use GitHub's **private vulnerability reporting** so details never reach a
public issue:

1. Open this repository's **Security** tab and click **Report a
   vulnerability**.
2. Describe what is wrong, where (file and entry), how to reproduce it, and
   the impact as you understand it. A small proof of concept helps.
3. Keep the details confidential until the maintainer agrees on disclosure
   with you.

There is deliberately **no published e-mail address and no promised response
time**: the GitHub channel above is the single supported way to report, and
it keeps reports private by default.

> **Maintainer setup note.** The **Report a vulnerability** button only exists
> when private vulnerability reporting is enabled. It is currently **disabled**
> for this repository — enable it under **Settings → Code security and
> analysis → Private vulnerability reporting** before relying on this policy.
> Until then, do not post vulnerability details anywhere public; open a
> normal public issue that only says the private channel should be enabled,
> with no technical details, and wait for the maintainer.

## Supported versions

There are no tagged releases yet, so the supported version is the latest
state of `main`. Fixes land on `main`; once tagged releases exist (see
[RELEASE.md](RELEASE.md)), this table will list supported tags.

| Version              | Supported |
| -------------------- | --------- |
| `main` (unreleased)  | yes       |
| older states         | no        |
