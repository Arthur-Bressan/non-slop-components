# Contributing

Curation is the product. This catalog stays useful by being selective: every
entry is a real, named thing with a reason to exist next to the others. A pull
request that adds "another animated card gallery" will be declined with thanks,
not because it's bad, but because the catalog already answers that need.

## Adding a component, library, or pattern

One entry per pull request. Add it to the matching file in
`skills/non-slop-components/references/` and follow the existing format:

```markdown
- **[Name](https://official-site.example)** — one line on what it is.
  Use: when this is the right choice. Avoid: when it is not.
  Responsive: what it does at ~390 px versus desktop, and what the adopter
  must define themselves (hover equivalents, stacking, sheet/drawer
  transforms) — or "no responsive behavior of its own" if that's the truth.
  Caveat: license, paywall, foundation (Radix / Base UI / React Aria), or
  maintenance status, when any of those affect the decision.
```

Criteria for acceptance:

1. **Official link.** The project's own site or repository, verified by you.
   No guessed domains, no aggregator pages, no affiliate links.
2. **When to use / when to avoid.** Both, concretely. "For landing pages" is
   not enough; say which part of the landing and what it replaces.
3. **Caveats stated.** License (especially anything beyond MIT/Apache),
   paywall boundaries, which primitive foundation it sits on, and whether the
   project looks maintained. If you didn't check, say so in the PR.
4. **It earns its place.** Either it does something nothing in the catalog
   does, or it does a cataloged thing measurably better. Say which in the PR
   description.
5. **Responsive behavior stated.** Checked at mobile width, not assumed
   from the desktop demo. If you only saw the desktop version, say so.
6. **No copied marketing.** Describe it in your own words. Numbers from the
   project's own page ("150+ components") must be attributed as the project's
   claim, not stated as fact.

Fixing a dead link, a wrong license note, or an outdated caveat is just as
welcome and needs no justification beyond the correction.

## Code of conduct

Be direct and be kind. Critique entries and evidence, not people. No spam, no
self-promotion disguised as a catalog entry — if it's your own library, say
so in the PR; that doesn't disqualify it, hiding it does. Maintainers may
remove entries whose links die or whose licenses change, without ceremony.

## Project maintenance

- Security vulnerabilities are reported privately, never as public issues —
  see [SECURITY.md](SECURITY.md).
- User-visible changes go under `[Unreleased]` in [CHANGELOG.md](CHANGELOG.md).
- Maintainers release with SemVer tags; the process is in [RELEASE.md](RELEASE.md).
- CI validates the skill structure, frontmatter, JSON/YAML, local links and
  external links on every pull request, so broken links are caught before
  they reach the catalog.
