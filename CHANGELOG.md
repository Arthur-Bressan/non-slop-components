# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html), and the release
process is described in [RELEASE.md](RELEASE.md).

The project has not published a tagged release yet; the history so far lives
in the git log and pull requests, and the first tag will start at the version
declared in `.claude-plugin/plugin.json` (0.1.0 at the time of writing).

## [Unreleased]

### Added

- `SECURITY.md`: private vulnerability reporting via GitHub as the only
  channel, with the maintainer setup step flagged (the feature is currently
  disabled and must be enabled in repository settings).
- CI on every pull request and push to `main` (`validate.yml`): skill
  structure and `SKILL.md` frontmatter, JSON and YAML syntax, local Markdown
  links, the workflow files themselves (actionlint, checksum-pinned), and
  external links in a separate job that retries with backoff and fails only
  on confirmed dead links (404/410 after all retries).
- Release flow: `RELEASE.md`, a tag-triggered `release.yml` that publishes a
  release with notes extracted from this changelog, and
  `docs/tag-protection-ruleset.md` proposing a ruleset that makes release
  tags immutable (configuration to be applied by the maintainer — no remote
  rule is changed by this repository content).
- Issue templates (bug report, suggestion), a pull request template with
  scope/issue/evidence sections, and `CODEOWNERS`.
