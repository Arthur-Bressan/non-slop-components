# Product detail — the recipe

First entry in the offline format: a recipe with a bundled, working
example instead of a link. Use the skill's workflow first — read the
project's `DESIGN.md`, reuse what the project already ships — and reach
for this only when a product detail page is the gap.

The example ([`../assets/product-detail.html`](../assets/product-detail.html))
is a single self-contained HTML file: no external requests, system fonts,
inline SVG. Copy it, re-tokenize it, replace every piece of copy, price,
photo and availability claim with the product's real ones. It is a
skeleton, not a design to paste.

## Decisions before code

1. **One primary action.** Add to cart, order on WhatsApp, book — pick
   the one the page exists for. Everything else is quieter.
2. **Price honesty.** Price visible without interaction at every width,
   inside the action on mobile. No invented anchors, no reset countdowns.
3. **Availability in words.** "In stock — ships Monday", with a real
   source. Color alone never carries it; a scarcity claim has a deadline
   or it doesn't appear.
4. **Variants as labeled controls.** 2–6 options: radio group (one tab
   stop per group), each option named in words. The selected state is
   fill + the name in the legend, not color alone.
5. **Gallery: one dominant visual.** On mobile it covers most of the
   first screen; thumbnails exist only for real photos or real views.
6. **Primary action per range.** Mobile: fixed bar at the bottom with
   price + action (safe-area padding; the inline button hidden). Desktop:
   the action sits in the buy column. The bar's DOM sits next to the
   inline button, so tab order follows reading order — the Corner Café
   pages failed exactly this (floating button reached last, after the
   footer).
7. **Motion budget.** Variant and gallery transitions 120–320 ms
   ease-out; `prefers-reduced-motion` keeps content and drops travel.

## Keyboard (skill step 6, both passes)

- **Page order:** walk Tab/Shift+Tab — reading order, focus visible on
  every stop, one tab stop per radio group, nothing unreachable.
- **Modal containment:** the confirmation dialog takes focus inside and
  keeps it. Then **each close path separately** — Esc, close button,
  backdrop click, explicit action — closes it and returns focus to the
  trigger that opened it.

## Sections and their jobs

| Section | Job |
|---|---|
| Skip link + header | Wordmark and cart; both labeled, 44 px targets |
| Gallery | One dominant visual; view switchers as pressed-state buttons |
| Buy column | Name, price, availability in words, variants, primary action |
| Details | Real copy — materials, what it's like to use; a `dl` for facts |
| Specs | Table with real rows; no filler specs |
| Action bar (mobile) | Price + action fixed above safe area; same handler as the inline button |

## Checks — run on the bundled example, 2026-12-16

Harness: puppeteer-core driving local Edge headless at 390×844 and
1280×800 (`assets/product-detail-checks.js`; needs `puppeteer-core` and a
local Chromium/Edge). Screenshots:
[`product-detail-390.png`](../assets/product-detail-390.png) ·
[`product-detail-1280.png`](../assets/product-detail-1280.png).

| # | Check | Expected | Observed | Evidence |
|---|---|---|---|---|
| 1 | Horizontal overflow | none at 390 and 1280 | none (390/390, 1280/1280) | script `overflow` |
| 2 | Primary action in first viewport | yes, both ranges | bar CTA y=786 h=48 @390 (fixed); inline y=478 h=48 @1280 | script `primary` |
| 3 | Touch targets ≥44 px | every control | CTAs 48; radio **labels** 44×86–136 (raw input 18 px inside the labeled 44 px label — the label is the target) | script `smallTargets` + `label-check` |
| 4 | Text contrast ≥4.5:1 | AA on real backgrounds | price/h1 13.3; availability/crumb 5.11 | script `contrast` |
| 5 | Availability in words | text, not color | "In stock — ships Monday from the Boise workshop." | script `availabilityText` |
| 6 | Page order walk | reading order, focus visible, nothing unlabeled/trapped | 9 stops in reading order; `:focus-visible` + outline on all; radios named via wrapping label; skip link present | script `walk` |
| 7 | Modal containment | contained on open; **each** close path closes + returns focus | contained on open ✓; Esc / close button / backdrop / Keep shopping: **4/4 closed, 4/4 focus returned**; Tab trap keeps focus inside | script `modal.paths` |
| 8 | Motion budget | 120–320 ms; reduced-motion honored | max 180 ms; with `prefers-reduced-motion` all sampled transitions are 0 | script `motion`, `reducedMotion` |
| 9 | Detail view switches content | pressed state + visible change | pressed state changes; content does not — skeleton limitation: wire real photo/view set | screenshots |
| 10 | "View cart" destination | real cart route | `#cart` stub — wire before launch | html |
| 11 | Real photography | real photos per the imagery floor | none — inline SVG only | `untested` (no photos in skeleton) |
| 12 | Short window / keyboard-open range | tested at small height | not run — only 390×844 and 1280×800 | `untested` |
| 13 | RTL | layout mirrors | not run | `untested` |

Known capture artifact: in the full-page screenshots the fixed action bar
paints once at its viewport position (mid-image) instead of at the bottom
of each stitched segment — that is the capture method, not the layout;
check 2 measures it live.

## Routing

Not yet wired into the skill's step-2 routing table — the format (recipe +
bundled example) is a pilot. If approved, `product-detail` gets its line
in `SKILL.md` and later recipes follow this shape.
