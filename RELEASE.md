# Releasing

How this repository ships a stable version. The repository itself is the
artifact — the skill and catalog are installed straight from git (`npx
skills add`, plugin marketplaces) — so a release is an immutable, labeled
snapshot of `main` plus notes, not a build with artifacts.

> Status note: this flow is reviewed code, not yet exercised. The first tag
> the maintainer pushes will be its first live run; CI validates everything
> it depends on on every pull request.

## Versioning

- Tags follow SemVer: `vMAJOR.MINOR.PATCH` (optional `-prerelease` is
  allowed by the workflow's check).
- `version` in `.claude-plugin/plugin.json` must match the tag without the
  leading `v`.
- MAJOR: breaking changes to the skill — removed or renamed reference files,
  rules that invalidate how consumers use the skill. MINOR: new catalog
  entries, new recipes or rules, other additive changes. PATCH: corrections
  (dead links, wrong caveats, doc fixes).

## Release checklist

1. Finish the work on `main` (PRs reviewed and merged as usual).
2. Update `CHANGELOG.md`: rename `[Unreleased]` to `## [X.Y.Z] - YYYY-MM-DD`
   and leave a fresh, empty `[Unreleased]` section above it.
3. Bump `version` in `.claude-plugin/plugin.json` to `X.Y.Z`.
4. Submit the version and changelog as a pull request. Merge after review and CI,
   then identify the exact release commit on `main`.
5. Create and push the tag:

   ```bash
   git tag -a vX.Y.Z -m "vX.Y.Z"
   git push origin vX.Y.Z
   ```

   With the tag ruleset from `docs/tag-protection-ruleset.md` applied, only
   the maintainer (repository admin, bypass actor) can do this.
6. The `Release` workflow runs on the tag push: it extracts the
   `## [X.Y.Z]` section of `CHANGELOG.md` and publishes a GitHub Release
   titled with the tag, using those notes verbatim. The tag commit must be on
   `main`; prerelease tags publish as prereleases.
7. Verify the release page: notes match the changelog section, tag points at
   the release commit, `plugin.json` version matches.

## Failure and rollback

- The workflow refuses to publish if the tag is not strict SemVer, the
  tag does not point to a commit on `main`, the plugin version does not
  match, or the changelog has no matching `## [X.Y.Z]` section, or the section is empty.
  Nothing partial is created: fix the changelog, delete the mistyped tag
  (possible only for the maintainer bypass while the tag ruleset is active),
  and repeat from step 2 with a corrected changelog.
- A published release's notes can be edited in the releases UI, but the tag
  itself must stay immutable once published — changes go out as a new patch
  release instead of rewriting history.

## What is intentionally not automated

- No artifacts are attached to releases; if a packaged asset (e.g. a plugin
  zip) is wanted later, extend `release.yml` then.
- Releases are never created manually from the UI with free-form notes —
  notes come from the changelog so the release page, the changelog and the
  tag always tell the same story.
