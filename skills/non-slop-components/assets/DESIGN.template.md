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

- Visual direction: [two traits and one non-goal]
- Imagery and graphic language: [source, crop, shapes, icon treatment]
- Density and emphasis: [what gets attention, what stays quiet]
- Reference principles: [what to borrow as a principle, and what not to copy]

## 2. Tokens

### Color

| Token | Value | Job |
|---|---|---|
| `--signal` | [#hex] | Primary emphasis; document its role. |
| `--ink` | [#hex] | Primary text |
| `--surface` | [#hex] | Page/screen background |
| `--surface-raised` | [#hex] | Cards, sheets |
| `--muted` | [#hex] | Secondary text |
| `--line` | [#hex] | Borders, only where a boundary must be explicit |

Measured contrast pairs (check, don't assume — record the ratios):
- ink on surface: [x:1]
- text on signal: [x:1]
- Decorative-only pairs (never text): [list]

Rules: use signal color deliberately. State is not communicated by color
alone; document additional semantic colors when they serve the task. No new color without a human decision (see Governance).

### Typography

- Display: [family, weights, license]
- Body/UI: [family, weights, license]
- Line-height by role: body 1.5 · subtitle 1.25 · small title 1.0 ·
  display 0.9 [adjust and record]
- Type scale: [sizes]

### Shape and space

- Radius scale: [e.g. 8 / 12 / 16 / 24]. Nested radius `r = max(0, R − P)`,
  only where corners actually nest.
- Spacing scale: [e.g. 4 / 8 / 12 / 16 / 24 / 32]
- Shadow: [values and purpose, or none].
- Touch targets: minimum 44×44 px [raise the floor here if your product needs more].

## 3. Navigation

- App navigation: [choose by destinations, frequency, and input; record
  the primary action and search position].
- Site navigation: [pattern chosen to support priority tasks].
- Overlays: [which choices use a menu, dialog, sheet, or dedicated screen
  and why; add a grab handle only when dragging works].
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

## 5. Motion

- Starting budget: 120–320 ms. Ease-out default; spring for [sliding indicator,
  sheet, confirmation bounce — name yours].
- Motion only to confirm touch, show state change, or guide the eye.
- Respect `prefers-reduced-motion`. Everything interruptible; animation never
  blocks the next tap.
- Frequency of use is the brake: daily screens move least. Polish goes to
  first use and confirmation; document whether a new screen adds value.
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

Keep accessibility requirements separate from aesthetic defaults.
Requirements: readable contrast, keyboard operability, reduced motion,
and meaning that does not depend on color alone.

Project heuristics: [when to use borders, gradients, shadows, dark/light
surfaces, imagery, and dense layouts; record the reason for exceptions].
Avoid repetitive labels or decoration with no job, not whole styles.

## 8. Screen checklist (before delivery)

- [ ] Gray test: hierarchy reads without color.
- [ ] Blur test: first/second/third focal points are obvious blurred.
- [ ] Primary action thumb-reachable; not only at the end of a scroll.
- [ ] Tested at 390×844 and in a short window; per-range behavior matches
      section 4 (nothing essential hidden, clipped, or hover-only).
- [ ] Contrast pairs pass WCAG AA on their real backgrounds.
- [ ] Motion inside budget, reduced-motion respected.
- [ ] State written in words, not only color.
- [ ] Keyboard, page order: Tab and Shift+Tab follow reading order; focus
      visible on every stop; nothing trapped or unreachable.
- [ ] Keyboard, modal: verify forward and reverse Tab wrap at both
      boundaries and restoration by each supported close path. Record
      `untested` when not run and `not applicable` when no modal exists.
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
