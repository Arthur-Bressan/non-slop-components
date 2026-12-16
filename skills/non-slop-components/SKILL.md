---
name: non-slop-components
description: Use when choosing, adapting, or reviewing UI components — picking a component or library, fitting it to the brand's tokens, or deciding responsive behavior per range (what transforms, collapses, or disappears between mobile and desktop) — so the result uses real, named components re-tokenized to the project instead of generic AI-looking UI. Triggers on requests to build a screen, page, or component, pick a UI library, add animation, or fix a design that "looks like AI made it".
---

# Non-slop components

Make interface choices that serve the user's task and the project's
identity. Use the project's design rules first, existing components next,
and catalog references only for gaps. A familiar pattern is fine; an
unexamined default is not.

## Workflow

### 1. Read the project's DESIGN.md first

If the project has a `DESIGN.md` (or brand harness, design system doc, token
file), read it before writing any UI code. It defines colors, type, radii,
navigation rules, motion budget, and what you may decide alone versus what
needs a human. If there is none, offer to start one from
`assets/DESIGN.template.md` bundled with this skill — and until it exists, state the
tokens you are assuming (signal color, surface, text, radius scale, type
roles) before building, so a human can correct them in one pass.

### Before choosing components: define the job and the reading order

For a **new screen or redesign**, write a short brief before selecting UI:
who uses it, in what situation, what they must accomplish, how they'll know
it worked, and what the page should make clear first, second, and third.
Use the request and project as evidence; label assumptions rather than
inventing audience research or metrics. Use
[product discovery](references/product-discovery.md) and
[visual composition](references/visual-composition.md) if those decisions
are not already clear. In a **local edit**, state the existing job and what
must stay unchanged; skip the brief and reference reads when obvious.

For new screens without an established visual direction, define one
[art direction](references/art-direction.md) tied to the product before
selecting UI. For an existing brand, preserve it rather than forcing a
house style.

### 2. Fill the need from the project first, the catalog on a gap

Look inside the project before opening any reference file: an existing
component in the repo, something the project's libraries already ship, a
screen already built that can carry a variant. Reuse and adapt that — it
already carries the project's tokens. Open the matching reference file
only when there is a real gap, a need nothing in the project answers,
and pick by need, not by novelty. Use the
[component decision guide](references/component-decisions.md) when two
patterns fit. A candidate that fails a requirement is out, even if it looks
better. Then prefer the lowest interaction and maintenance cost:


- Navigation, menus, tab bars, drawers → `references/navigation.md`
  (app navigation is thumb-first; site navigation may have character — do
  not mix the two).
- A component library or a specific control → `references/component-libraries.md`
- Unstyled primitives, tables, kanban, combobox → `references/primitives.md`
- Landing sections, hero, pricing, marketing blocks → `references/blocks-and-landing.md`
- Animation, micro-interactions, backgrounds → `references/effects-and-motion.md`
- Looking at real products before designing → `references/inspiration.md`
- Presentation mockups → `references/mockups.md`
- DESIGN.md sources, taste skills, design MCPs → `references/design-md-and-briefs.md`

Name what you chose (or reused) and why in one line. The kind is a
property of the entry, not the file — an entry is installable code, a
live reference (look, don't paste), or free core with a paid tier — and
files mix kinds (`component-libraries.md` holds Component Gallery, which
is a reference index, not code). Judge by the entry's own text. Check
the entry's caveat before installing anything: license, paywall boundary,
and primitive foundation (Radix, Base UI, and React Aria do not mix in
one app without a deliberate decision). Never add a second library for
one component the existing stack can carry.

### 3. Define the responsive behavior before coding

Every component choice ships with its behavior per range, decided before
code, not discovered in QA. Reference ranges unless the project declares
its own: **mobile < 640 px, tablet 640–1023 px, desktop ≥ 1024 px** —
Tailwind's `sm`/`md`/`lg` are min-width 640/768/1024 px, so `lg` is where
desktop begins ([Tailwind responsive design](https://tailwindcss.com/docs/responsive-design)).
For each component, state:

- What changes between ~390 px and desktop: layout, density, which variant
  renders. A desktop layout shrunk to fit is not a mobile design.
- Where the primary action sits per range. Prefer a thumb-reachable
  position on mobile; use fixed positioning only when it doesn't obscure
  content, focus, or the on-screen keyboard.
- What collapses or transforms. A sheet, drawer, stacked rows, or sticky
  column is a candidate, not a rule. Keep a centered dialog when it better
  suits a short, deliberate confirmation. Nothing essential may vanish.
- Touch targets at least 44×44 px on touch ranges (the project's
  `DESIGN.md` may set a higher floor), and no information or action
  available only on hover — hover does not exist on touch.

The reference files carry the per-category version of this (navigation
transforms, block stacking, hover equivalents). If the project's
`DESIGN.md` declares breakpoints and per-range behavior, it wins over the
reference ranges above.

### 4. Re-tokenize before use

A copied component pasted as-is is slop with a different name. Before it
ships, apply the project's tokens: colors (reserve emphasis for actions and meaningful states), radii (nested radius `r = max(0, R − P)`, only where
corners actually nest), typography roles and line-height (body 1.5, subtitle
1.25, small title 1.0, display 0.9 as a starting scale), spacing, and shadow
when useful to establish hierarchy. Remove the demo's
copy, logos, and placeholder data. If the component cannot survive
re-tokenizing, it was decoration, not a component — pick another.

### 5. Motion with a budget

Micro-animation exists to confirm touch, show a state change, or guide the
eye. Nothing else.

- Start at **120–320 ms** for micro-interactions and ease-out by default.
  Vary timing only with a reason, without delaying the next action.
- Respect `prefers-reduced-motion`. Animation never blocks the next tap;
  everything is interruptible.
- The more a screen is used, the less it moves. Spend the polish on first
  use and on the peak-end moment (order confirmed, goal reached, task done) —
  confirm completion and show the next step without forcing a new screen.
- Ask for motion by name from `references/effects-and-motion.md` (stagger,
  origin awareness, shared element, skeleton instead of spinner) instead of
  inventing easing values.

### 6. Gray test and blur test before delivery

Two checks, every screen:

- **Gray test:** strip the color. Does the hierarchy still read — size,
  weight, spacing, position — or was the signal color doing all the work?
- **Blur test:** blur the screen. Can you tell where to look first, second,
  third? If everything shouts at the same volume, nothing is hierarchy.

Also verify, at real sizes — **390×844 and a short window** (small height,
keyboard open), not just a dragged browser corner: primary action reachable
by thumb on mobile and never only at the end of a scroll; touch targets at
least 44×44 px (or the project's `DESIGN.md` floor if higher); nothing essential hidden, clipped, or hover-only at mobile
width; the desktop range checked too, not assumed; text contrast passes
WCAG AA on the actual background (check the pair, don't assume); state is
written in words, not only in color.

Walk the keyboard too, in two passes:

- **Page order.** Tab and Shift+Tab through the screen in a meaningful
  order for the task. Check that focus is visible, all controls are
  reachable, and icon-only controls have accessible names.
- **Modal gate (required).** For every modal dialog or modal sheet, run
  [the focus check](references/modal-keyboard-check.md) in each responsive
  variant. With real key presses, verify entry into the modal, then **Tab
  from last → first** and **Shift+Tab from first → last**. Inspect focus
  after **each** key press; do not check only where a sequence ends.
  Fail if focus leaves the modal or is lost, even for one key press.
  Separately reopen and test each supported dismissal: the modal closes
  and focus returns to its trigger or a logical fallback if it vanished.
  A native `<dialog>`, an axe result, and a passing Esc check do not
  substitute for the two boundary checks. Non-modal overlays do not trap
  focus; verify their own keyboard pattern instead.
- **Do not report a modal as passing** if any check failed or was not run.
  Record viewport, exact keys, expected and observed focus, and the status
  (`pass`, `fail`, or `untested`). If there is no modal, report `not applicable`.

Every check here needs evidence in the report — a screenshot or a
measurement (a width, a contrast ratio, a computed size). Any check that
was not executed is marked `untested`, browser or not, instead of being
asserted; an untested claim presented as verified is the report's first
bug.

### 7. Report per screen

End UI work with a short report: user job and the decision it changed
(or purpose preserved for a local edit), component(s) chosen and from where,
responsive behavior per range (what transforms, collapses, or disappears,
and the widths tested — screenshot or measurement as evidence, `untested`
for any check not executed), tokens applied, motion added (what, how
long, why), gray/blur test result, and
anything left undecided for a human. A screen delivered without this report
is incomplete. A correction you receive twice becomes a written rule in the
project's `DESIGN.md` — propose the rule, don't just fix the instance.

## Named anti-slop rules

These are diagnostic heuristics, not aesthetic bans. A gradient with a
clear brand or information job, a large mark on an editorial hero, or
multiple semantic colors in charts can be appropriate. Preserve readability
and don't make meaning depend on color alone. When deviating, name the user
or brand problem the choice solves and check it in context.

- **Eyebrow repeating the headline** ("FEATURES" above "Our features").
  Alternative: the eyebrow carries information the headline doesn't, or it
  goes.
- **Pulsing green dot** for status. Alternative: write the state in words
  ("Open now", "Ships today"); color supports, never replaces, text.
- **Hairline borders on everything.** Alternative: separate with spacing and
  surface change first; border only where a boundary must be explicit.
- **Generic glow** behind cards and buttons. Alternative: one shadow, tinted
  toward the brand color, or none.
- **Purple/blue gradient** as the identity. Alternative: a flat signal color
  with a job (action, state, the one focal element) and neutrals doing the
  rest.
- **Glass card** (frosted blur panel) as default surface. Alternative: solid
  surface for reading; use glass only if it clarifies the hierarchy and
  the foreground remains readable in every state.
- **Emoji as icon or bullet.** Alternative: a real icon set, one stroke
  weight, or no icon.
- **Spinner alone** for loading. Alternative: skeleton that matches the
  layout it replaces, no jump when content lands.
- **Hover-only detail** on touch surfaces. Alternative: the detail happens on
  press (scale to 98% in 120 ms, arrow slides, label rolls) — one detail, on
  the primary action, where the signal color lives.
- **Giant isolated symbol** as decoration (a huge eye, logo, or mascot
  staring at the user). Alternative: the full mark at a sane size, or the
  pattern/texture derived from it.
- **Desktop layout shrunk to fit mobile** (same grid, smaller; sidebar
  squeezed into a hamburger nobody opens). Alternative: design the mobile
  range on its own terms — bottom navigation, bottom sheet, one column,
  primary action under the thumb — then let desktop expand it.
- **Urgency by color alone** (red text, red badge). Alternative: urgency in
  words with a real deadline, or not at all.

## Requirements, project constraints, and heuristics

- **Requirements:** keep important actions operable with the relevant input
  modes, provide readable contrast and non-color cues, honor reduced motion,
  and meet the modal keyboard gate where applicable. Verify in context;
  don't waive these for a visual preference.
- **Project constraints:** use the agreed tokens, component foundations,
  supported devices, and stricter project accessibility requirements.
- **Heuristics:** breakpoints, motion timing, CTA placement, and styling
  defaults guide decisions where the project is silent. State the reason for
  deviating; don't pretend a visual default is an accessibility requirement.

- Do not install a library, skill, or MCP server from the catalog without
  checking its license and, for skills, reading what it instructs. Third-party
  skills get audited before use, always.
- Do not copy a component whose license forbids your use case; the catalog
  flags the known ones, the responsibility is still yours.
- Do not present mockups or generated imagery as the real product.
- When the catalog and the project's `DESIGN.md` disagree, `DESIGN.md` wins.
  When the user and both disagree, the user wins — and you propose updating
  `DESIGN.md` so the next screen doesn't re-litigate it.
