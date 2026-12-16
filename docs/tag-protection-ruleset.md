# Proposed ruleset: "Protect release tags"

**Status: proposal only.** Nothing below has been applied. Changing
repository rules happens in GitHub settings (or via the REST API) and is the
maintainer's action, deliberately outside this repository's content.

## Goal

Make release tags (`v*`) immutable published points of the history:

- **deletion** blocked — nobody can silently erase a shipped version;
- **updates / force pushes** blocked — nobody can re-point a tag at
  different content;
- **creation** restricted — new release tags are made by the maintainer, as
  part of the process in [RELEASE.md](../RELEASE.md).

with the maintainer as an explicit, audited bypass for incident recovery.

## Verified prerequisites

- Rulesets are available and already active in this repository: a branch
  ruleset named "Protect main" exists (enforcement `active`), so this plan
  supports repository rulesets.
- That ruleset's bypass actor is `RepositoryRole` with `actor_id: 5` (the
  repository **admin** role, `bypass_mode: always`) — the maintainer's role.
- GitHub documents that "Restrict creations", "Restrict updates" and
  "Restrict deletions" apply to tags; "Block force pushes" is documented as
  covering "the targeted branches or tags"
  ([Available rules for rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)).

## Applying via the UI

1. Repository → **Settings → Rules → Rulesets → New ruleset**, choosing the
   ruleset type that targets **tags**.
2. Name it `Protect release tags`, set enforcement status to **Active**.
3. Target tags matching the pattern `v*` (include `refs/tags/v*`).
4. Enable the rules: **Restrict creations**, **Restrict updates**,
   **Restrict deletions**, and **Block force pushes** if the tag-ruleset form
   offers it. If the form offers fewer options than the goal above, enable
   what it offers for creations, updates and deletions.
5. Bypass list: add the **repository admin** role with bypass mode
   **Always** — the same role already used by "Protect main". This keeps
   tag creation and incident recovery (deleting a mistyped tag before
   anyone pulls it) in the maintainer's hands, with every bypass recorded
   in the audit log.
6. Save and confirm the ruleset shows up with enforcement **Active**.

Do not touch the existing "Protect main" branch ruleset while doing this.

## Applying via the REST API (equivalent)

With an admin token for the repository:

```
POST /repos/Arthur-Bressan/non-slop-components/rulesets
```

```json
{
  "name": "Protect release tags",
  "target": "tag",
  "enforcement": "active",
  "conditions": [
    { "ref_name": { "include": ["refs/tags/v*"], "exclude": [] } }
  ],
  "rules": [
    { "type": "creation" },
    { "type": "update" },
    { "type": "deletion" },
    { "type": "non_fast_forward" }
  ],
  "bypass_actors": [
    { "actor_type": "RepositoryRole", "actor_id": 5, "bypass_mode": "always" }
  ]
}
```

`non_fast_forward` is the API name of the "Block force pushes" rule;
`actor_id: 5` is the repository admin role, matching the value already in
use by this repository's "Protect main" ruleset.

## What this proposal deliberately does not do

- It does not protect tags other than `v*` (scratch tags stay unrestricted).
- It does not lock `main` further or alter the existing branch ruleset.
- It does not remove the maintainer's ability to recover from mistakes —
  bypass is intentional; the audit log keeps it accountable.
