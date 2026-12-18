# DESIGN.md, briefs, and taste tooling

The coding agent is not the UI designer. It needs a detailed brief,
references, rules, and a visual direction — then it executes well. A repeated
correction becomes a written rule; a screen delivered without a report is
incomplete. Third-party skills get audited before use, always.

## The brand harness

- **`DESIGN.md` in the repo root** — one file the agent reads before any
  screen: tokens, navigation rules, motion budget, anti-slop checklist,
  screen diagnosis, gray/blur tests, and governance (what the agent decides
  alone — composition, hierarchy, micro-animation inside the rules — versus
  what needs a human: slogan, typeface, new color, symbol changes, pricing
  copy, publishing). Undecided things are marked UNDECIDED in the file, not
  silently invented by the agent. A blank template ships with this
  skill at `assets/DESIGN.template.md`.
  Use: every project with more than one screen.
  Avoid: a harness nobody updates; stale rules produce confident slop.
  Responsive: the harness must declare breakpoints and per-range behavior
  — navigation per range, primary action per range, what collapses,
  disappears, or becomes a sheet/drawer, touch target minimum, and the
  test sizes (390×844 and a short window). Without that section the agent
  invents mobile behavior screen by screen. The shipped template
  (`assets/DESIGN.template.md`, bundled with this skill) has the fillable section.
- **Sites to take a DESIGN.md skeleton from** — shadcn.io/design,
  designmd.app, oh-my-design.kr, designmdpro.app, webdesignhot.com/design.md,
  designmd.co, opendesignmd.com, inspomcp.dev, freedesignmd.com (one
  creator's list; treat counts as their claim). No links recorded here —
  find the official pages.
  Use: a skeleton to adapt to your own rules.
  Avoid: downloading one and using it as-is; that returns the generic look
  with extra steps.
- **getdesign.md, Refero, awesome-design-md** — same family: design-system
  references in agent-readable form. No links recorded here.
  Use: comparing how real systems document tokens and rules.
  Avoid: importing another brand's tokens as your identity.

## Reference and taste tools

- **Outclass** — generates app screens from a sentence or screenshot and
  copies them to Figma with Auto Layout; visual reference, not final code.
  No link recorded here.
  Use: exploring a screen's structure quickly.
  Avoid: shipping generated layout without the gray/blur test.
- **Uizze** — design taste for agents: licensed real screens and journeys.
  No link recorded here.
  Use: grounding an agent in real product UI.
  Avoid: unlicensed reference sets; check what you're feeding the agent.
- **Taste Skill** — anti-slop discipline: one design system, real photos,
  discreet micro-interactions, checking in a real browser.
  Use: as a checklist beside this catalog.
  Avoid: stacking two taste skills that contradict each other.
- **UI Skills** — a registry of skills by category, via CLI/MCP. No link
  recorded here.
  Use: discovering a focused skill instead of a mega-pack.
  Avoid: installing from a registry without reading the skill.
- **Emil Design Engineering** — commands in the spirit of `animate`,
  `review-animations`, `remove-animations`, `choreograph`, `gestures`,
  `mobile-native`, `break-ui`, `learn-taste`; every correction becomes a
  rule in DESIGN.md.
  Use: animation review as a named step, not a vibe.
  Avoid: `animate` as a default; `remove-animations` exists for a reason.
- **frontend-design (Anthropic)** — Anthropic's own design skill; won a
  community comparison of five design skills on the strength of benefit-led
  headlines over generic copy, per the comparison's author.
  Use: a baseline before adding community skills.
  Avoid: assuming official means sufficient for your brand.
- **Hallmark** — design without the AI look, as a skill.
  Use: a second opinion on a screen.
  Avoid: prohibition-only review with no component to reach for instead —
  that gap is what this catalog fills.
- **Impeccable** — reviews web layout (spacing, layout) before publishing.
  Use: a pre-publish layout pass.
  Avoid: treating its output as approval; it checks, you decide.
- **Unslop** — audits slop signals (purple gradient, pulsing pill, emoji,
  exaggerated copy, shiny button) and redesigns cleaner. Text-family
  companions worth knowing: a kill-AI-slop checklist run as a step, and
  citation checking against invented numbers.
  Use: reviewing a screen or landing page for named tells.
  Avoid: running it instead of choosing real components up front.
- **Swiss design skill** — rigid rules against the generic purple landing;
  choose corners, color, and typography before generating; plain CSS, any
  stack.
  Use: any new screen that needs discipline more than decoration.
  Avoid: Swiss rules on a brand whose identity is deliberately loud.
- **Landing page skill** — personalized landing pages with automatic design
  and animation, per its promoters.
  Use: a first draft to react to.
  Avoid: publishing the draft; automatic design is the slop source.
- **Design Mobile Apps** — a mobile-design skill circulated in top-3 lists;
  only the name is recorded here, audit before use.
  Use: mobile-specific checks.
  Avoid: installing on a ranking's say-so.
- **Mascot skill** — square, simple, personified characters as logo/mascot
  (installs via the skills CLI; find the current package name before use).
  Use: when the brand already has a character waiting to be drawn.
  Avoid: inventing a mascot to fill a hero.
- **Design MCPs** — Mobbin (real references), Figma (read layout), Framer
  (build pages), Blender (3D assets), shadcn/ui (components), instead of
  asking the agent to draw everything from zero.
  Use: identify relevant design tools from public documentation.
  Avoid: registering, connecting to, or changing MCP servers in this workflow.
- **Juice-1 / tryjuice.ai** — a model pitched as focused on "design taste",
  per its promoters; community comments are skeptical.
  Use: prototyping inside a closed palette, then testing the result.
  Avoid: buying the promise; taste you can't inspect isn't taste.
