# DESIGN.md — [Project name] brand harness

> Copy this file to your repository root as `DESIGN.md`, fill in every
> bracket, and delete this note. Your coding agent reads it before touching
> any screen. Anything not decided yet stays marked **UNDECIDED** — the agent
> must ask, not invent.

## 1. Identity in one paragraph

[What this product is, who it serves, and the feeling a screen must produce.
One paragraph. Example shape: "A delivery app for small local stores. Warm,
close, plain-spoken. The customer should feel known, not processed."]

- Slogan: [text, or UNDECIDED]
- Display typeface: [name + license, or UNDECIDED]
- Symbol/logo: [file path; state whether it may be redrawn — default: never]

## 2. Tokens

### Color

| Token | Value | Job |
|---|---|---|
| `--signal` | [#hex] | Action and the one focal element. Nothing else. |
| `--ink` | [#hex] | Primary text |
| `--surface` | [#hex] | Page/screen background |
| `--surface-raised` | [#hex] | Cards, sheets |
| `--muted` | [#hex] | Secondary text |
| `--line` | [#hex] | Borders, only where a boundary must be explicit |

Measured contrast pairs (check, don't assume — record the ratios):
- ink on surface: [x:1]
- text on signal: [x:1]
- Decorative-only pairs (never text): [list]

Rules: signal color has one job per screen. State is written in words, never
color alone. No new color without a human decision (see Governance).

### Typography

- Display: [family, weights, license]
- Body/UI: [family, weights, license]
- Line-height by role: body 1.5 · subtitle 1.25 · small title 1.0 ·
  display 0.9 [adjust and record]
- Type scale: [sizes]
- Figures: [where tabular numerals keep live or comparable values aligned].
  Wrapping: [optional balance for short titles or pretty for body copy;
  validate with actual widths and translations].

### Shape and space

- Radius scale: [e.g. 8 / 12 / 16 / 24]. Nested radius `r = max(0, R − P)`,
  only where corners actually nest.
- Spacing scale: [e.g. 4 / 8 / 12 / 16 / 24 / 32]
- Shadow: tinted toward [brand color], never flat gray on color. [values]
- Touch targets: minimum 44×44 px [raise the floor here if your product needs more].

## 3. Navigation

- App: bottom menu/tab bar, [list up to five destinations. Two distinct
  tasks can use just two]. Primary action fixed above it.
  Search [at the bottom / in header — decide and record].
- Site/landing: [pattern chosen from the catalog, e.g. expanding pill].
- Density profile: [editorial / consumer / workspace / other]. Top chrome
  budget by range: [ceiling for persistent controls, or N/A]. Separate
  destinations: [distinct tasks that cannot share a view and filter].
- Use a bottom sheet with a grab handle for choices, an anchored popup
  for inline @mentions and a separate screen for long forms.
- Navigation never disappears inside a task flow (checkout, form, payment).
- How navigation transforms per range is declared in Responsive behavior
  below — not improvised per screen.

## 4. Responsive behavior

Breakpoints: mobile < [640] px · tablet [640–1023] px · desktop ≥ [1024] px
[adjust to the project's framework and record the values here].

| Decision | Mobile | Tablet | Desktop |
|---|---|---|---|
| Navigation | [bottom bar] | [icon rail / top nav] | [sidebar / top nav] |
| Primary action | [fixed above bottom bar] | […] | [header / toolbar] |
| Dialogs | [bottom sheet] | […] | [centered dialog] |
| Popovers/menus | [drawer/sheet] | […] | [anchored popover] |
| Tables/grids | [stacked cards / snap carousel] | […] | [full table / grid] |

- What collapses: [list]. What disappears: [list — nothing essential].
  What transforms: [dialog → sheet, sidebar → bottom bar, …].
- Touch targets: minimum [44×44] px on touch ranges. No action or
  information available only on hover.
- Type: fluid display sizes via `clamp()` [range]; body ≥16 px on mobile.
- Media: `aspect-ratio` reserved at every width; no layout jump on load.
- Minimum test before delivery: 390×844 and a short window (keyboard
  open), plus one desktop width. Resizing a desktop browser alone doesn't
  count.
- For dense or spatial workspaces: [tablet rail behavior, usable area
  after panel/sheet insets, overview/detail behavior, focused item visible].

## 5. Motion

- Budget: 120–320 ms. Ease-out default; spring only for [sliding indicator,
  sheet, confirmation bounce — name yours].
- Motion only to confirm touch, show state change, or guide the eye.
- Respect `prefers-reduced-motion`. Everything interruptible; animation never
  blocks the next tap.
- Frequency of use is the brake: daily screens move least. Polish goes to
  first use and the peak-end moment — completion gets its own screen, never a
  silent return home.
- Named vocabulary we use: [stagger 30–50 ms, origin awareness, shared
  element, skeleton instead of spinner — keep the ones you adopt].

## 6. Components

- Base library: [e.g. shadcn/ui]. Primitive foundation: [Radix / Base UI /
  React Aria — one only].
- Every copied component is re-tokenized (color, radius, type, spacing)
  before it ships. Pasted as-is = rejected in review.
- Reuse from the project before reaching for a new library. When adding
  one: check license, paywall boundary, foundation.
- Catalog for choosing: non-slop-components
  (`skills/non-slop-components/references/`).

## 7. Anti-slop rules

Prohibitions with alternatives. Add yours as corrections repeat.

- No eyebrow label repeating the headline. The eyebrow carries new
  information or it goes.
- No pulsing status dot. Write the state in words.
- No hairline borders on everything. Separate with spacing/surface first.
- No generic glow. One tinted shadow, or none.
- No purple/blue gradient as identity. Flat signal color with a job.
- No glass card as default surface. Solid tokens; glass only over imagery.
- No emoji as icon. One icon set, one stroke weight.
- No lone spinner. Skeleton matching the layout it replaces.
- No hover-only detail on touch. The detail happens on press, one detail, on
  the primary action.
- No urgency by color alone. Urgency in words with a real deadline, or none.
- [Project-specific rules: backgrounds allowed/forbidden, imagery rules,
  copy tone, words we never use.]

## 8. Screen checklist (before delivery)

- [ ] Gray test: hierarchy reads without color.
- [ ] Blur test: first/second/third focal points are obvious blurred.
- [ ] Primary action thumb-reachable; not only at the end of a scroll.
- [ ] Tested at 390×844 and in a short window; per-range behavior matches
      section 4 (nothing essential hidden, clipped, or hover-only).
- [ ] Contrast pairs pass WCAG AA on their real backgrounds.
- [ ] Motion inside budget, reduced-motion respected.
- [ ] State written in words, not only color. Where relevant, check empty
      and filtered no-results. Distinguish blocked/error from waiting
      with words and a non-color cue.
- [ ] Disable dependent actions for obvious missing prerequisites only
      (empty composer, no selection). Explain genuine blocks.
- [ ] Multi-field submit normally stays enabled. Invalid input stops
      submission with inline errors linked to fields and focus on the
      first invalid field. Server errors are visible and preserve input.
- [ ] For workspaces, verify the chrome budget and structural hierarchy
      at short heights and with overlays/canvas zoom where applicable.
- [ ] Copy checked: no invented numbers, prices, or claims.
- [ ] Every check above carries evidence — a screenshot or a measurement —
      or is marked `untested` if it was not executed, browser or not.
- [ ] Report written (below).

## 9. Report per screen

Every delivered screen comes with: components chosen and from where,
responsive behavior per range, widths tested, evidence for each check
(or `untested` for any check not executed), tokens applied, motion
added (what, duration, why), gray/blur test result, and open
decisions for a human. No report = incomplete delivery.

## 10. Governance

The agent decides alone, inside these rules: composition, hierarchy,
spacing, micro-animation, which catalog component fits a need.

A human decides: slogan, typeface, any new color, redrawing the symbol,
pricing/commission/payment copy shown to customers, publishing anything,
taking a prototype into production code.

When this file and the catalog disagree, this file wins. When a human
overrides both, update this file in the same change so the next screen
doesn't re-litigate it. A correction given twice becomes a written rule here.
