# non-slop-components

[![skills.sh](https://skills.sh/b/Arthur-Bressan/non-slop-components)](https://skills.sh/Arthur-Bressan/non-slop-components)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Make UI components fit your project, not the other way around.**
Give your coding agent a method for choosing components, adapting them to your brand, and deciding how they should work on mobile and desktop. Reuse what the project already has. Reach for the catalog only when there’s a gap.

```bash
npx skills add Arthur-Bressan/non-slop-components
```

Coding agents are good at building screens and bad at taste. Left alone, they reach for the same purple gradient, glass card, pulsing green dot, and generic hero every time. Most anti-slop tools fight this with a list of prohibitions. This project takes the other route: **curation plus method**. Eight guides cover components, libraries, navigation patterns, and design references. They explain when to use or avoid a pattern, how it adapts across screen sizes, and which license and foundation constraints to check.

Works with Claude Code, Codex, Cursor, and any agent that reads the `SKILL.md` format.

## Install

With the skills CLI:

```bash
npx skills add Arthur-Bressan/non-slop-components
```

In Claude Code, as a plugin:

```
/plugin marketplace add Arthur-Bressan/non-slop-components
/plugin install non-slop-components
```

Manually, for any agent:

```bash
git clone https://github.com/Arthur-Bressan/non-slop-components.git
cp -r non-slop-components/skills/non-slop-components ~/.claude/skills/   # Claude Code
cp -r non-slop-components/skills/non-slop-components ~/.agents/skills/    # Codex
```

Then ask your agent to build or review a screen. The skill triggers on UI work: choosing components, navigation, landing pages, dashboards, motion.

## What's inside

The catalog lives in [`skills/non-slop-components/references/`](skills/non-slop-components/references/), split by the decision you're making:

| File | What's in it |
|---|---|
| [navigation.md](skills/non-slop-components/references/navigation.md) | 17 patterns — thumb-first app navigation (bottom bar, expanding pill, bottom sheet) and site navigation with character (morphing menu, layered drawer, diagonal slide…); some include live examples to open |
| [component-libraries.md](skills/non-slop-components/references/component-libraries.md) | 23 libraries, galleries, and registries — shadcn/ui, coss ui, Arc, Magic UI, Cult UI, Kibo UI, ReUI, Intent UI and more — with foundation and license notes |
| [primitives.md](skills/non-slop-components/references/primitives.md) | Base UI, Dice UI, mapcn: the layer under the components |
| [blocks-and-landing.md](skills/non-slop-components/references/blocks-and-landing.md) | Marketing blocks, hero references, landing patterns, and a Framer section with its limits stated |
| [effects-and-motion.md](skills/non-slop-components/references/effects-and-motion.md) | Motion vocabulary with names, micro-interactions, effect libraries, backgrounds that aren't generic |
| [inspiration.md](skills/non-slop-components/references/inspiration.md) | Where to look before prompting: Mobbin, 60fps, Design Spells, type and color references |
| [mockups.md](skills/non-slop-components/references/mockups.md) | Presentation mockups, with the license check each one needs |
| [design-md-and-briefs.md](skills/non-slop-components/references/design-md-and-briefs.md) | DESIGN.md sources, taste skills, design MCPs |

Entries are not all the same kind, and the kind belongs to the entry, not the file: **installable code** you paste or install, **live references** — real sites showing a pattern; look, don't paste — and **paid tiers**, where the entry says where the free part ends. One file can mix kinds — Component Gallery sits in `component-libraries.md` and is a reference index, not code. A gallery is not a library, and a reference site is not a component.

Plus [the bundled `DESIGN.template.md`](skills/non-slop-components/assets/DESIGN.template.md): a blank brand harness you fill in once — tokens, navigation rules, responsive behavior per range, motion budget, anti-slop rules, and governance for what the agent may decide alone versus what needs a human. The skill reads it before touching a screen.

## The method

The catalog alone won't save a screen. The skill enforces six habits:

1. **Read the project's `DESIGN.md` first.** Tokens and rules beat the agent's defaults.
2. **Reuse from the project first; open the catalog only on a gap** — app navigation is not site navigation; a dashboard primitive is not a landing block.
3. **Define the responsive behavior before coding.** What changes between ~390 px and desktop, where the primary action sits per range, what becomes a bottom sheet or drawer — decided up front, tested at 390×844 and in a short window.
4. **Re-tokenize before use.** A copied component in your colors, radii, and type is a component. Pasted as-is, it's slop with a different name.
5. **Motion with a budget:** 120–320 ms, only to confirm touch, show state change, or guide the eye, always respecting `prefers-reduced-motion`. Hover has no touch equivalent by default — it gets one, or it turns off.
6. **Gray test and blur test before delivery.** If the hierarchy only works because a color is shouting, or you can't tell where to look first when the screen is blurred, it isn't done.

## Contributing

One component per pull request, with the official link, when to use it, when to avoid it, and any license or foundation caveat. Details in [CONTRIBUTING.md](CONTRIBUTING.md). Curation is the product: entries that are just "another animated card gallery" will be declined with thanks.

## License

MIT. See [LICENSE](LICENSE). The catalog links to third-party libraries and sites; each keeps its own license — check the caveat on the entry before commercial use.
