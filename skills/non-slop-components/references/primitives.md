# Primitives and foundation

The layer under the components. Choosing here is an architecture decision,
not a component decision: it decides focus management, overlay behavior, and
keyboard handling for the whole app. Pick one foundation and write it down in
the project's `DESIGN.md`.

- **[Base UI](https://base-ui.com/)** — unstyled, accessible React primitives
  from the creators of Radix and MUI; the layer under coss ui.
  Use: building a design system from zero with full visual control, or
  alongside coss ui.
  Responsive: no layout opinions included — every breakpoint behavior
  above is your CSS to write and test.
  Avoid: expecting styled components; you bring all the CSS, which is the
  point and the cost.
- **[Dice UI](https://diceui.com)** — accessible, shadcn-compatible
  primitives beyond the standard set: kanban, tables, editors, combobox,
  tags, sortable.
  Use: admin panels and dashboards, where the standard set runs out.
  Avoid: storefronts and marketing pages; data chrome is not decoration.
  Responsive: dashboard primitives are desktop-shaped by default; decide
  the mobile table/kanban behavior (stacked cards, snap columns) before
  adopting, not after the first phone review.
- **[mapcn](https://www.mapcn.dev/)** — a map component in the shadcn style.
  Use: delivery areas, store locators, service coverage — anywhere a map is
  information, not backdrop.
  Responsive: fixed height per range (never 100vh of map on mobile), one-
  finger scroll must not get trapped by the map, and pins/labels stay
  tappable at 390 px.
  Avoid: decorative maps behind text; they fail the blur test and the
  contrast check at once.

## Responsive behavior is yours to define

Unstyled primitives ship behavior and accessibility — focus, keyboard,
dismissal — not layout. Nothing about them decides what happens at 390 px;
that decision is yours, per component, before coding:

- **Dialog → bottom sheet on mobile.** A centered modal with margins on a
  phone wastes the thumb zone and fights the keyboard. Sheet with a grab
  handle on mobile, centered dialog on desktop, same primitive underneath.
- **Popover / dropdown menu → drawer or sheet on mobile.** Anchored
  floating panels clip at viewport edges and their rows are usually under
  44 px. On mobile the same choices open as a sheet with full-width rows.
- **Combobox / select → full-screen on mobile** when the list is long or
  searchable; the keyboard plus a floating list leaves no room to see
  results.
- **Table → stacked cards or deliberate horizontal scroll** with a sticky
  first column on mobile. Crushing columns until text wraps per-word is
  not a responsive table.
- **Kanban / sortable → one column with horizontal snap scroll** on mobile,
  drag handles sized for fingers, and a non-drag way to move items (menu
  action) — drag alone excludes too many hands.

## Spatial, canvas, and graph views

- **Semantic zoom:** change the information, not just its scale. At detail,
  show actionable labels and metadata. At overview, remove secondary text
  before it becomes illegible. At wider overview show stable, labeled
  groups if they exist. Pick thresholds from legibility and density tests
  (scale factors like 0.65 and 0.4 are examples, not defaults).
- **Grid:** draw a repeating grid from the viewport and camera transform
  instead of scaling a large DOM plane.
- **Insets:** subtract panels, sheets, rails and safe areas from the viewport.
- **Fit and center:** center a single item in the remaining space or fit
  a selected region within it. Preserve selection across zoom levels.
- **Keyboard:** test navigation, fit and center without a pointer. Provide
  an accessible list or equivalent controls if the canvas cannot.

## Composer mentions and contextual commands

Inline @mentions are an exception to both mobile defaults above (dropdown
to sheet and full-screen combobox). Anchor a non-modal popup above the
composer. Limit its height to available space and scroll suggestions
inside it. Keep the draft readable with the keyboard open and give each
option a touch target of at least 44×44 px.

Reuse the project's editor and suggestion primitive. Provide a named
listbox and a touch-sized, labeled trigger such as an @ button. Keep
editing focus in the composer. Expose the active option through
`aria-activedescendant` only when the role and popup relationship support
it. Otherwise use the editor's accessible equivalent.

During IME composition, leave keystrokes to the editor. With suggestions
open, use Up/Down to navigate and Enter to accept an active option.
Escape dismisses without clearing the draft. Tab follows normal focus
order. Preserve ordinary editing, newline and send behavior otherwise.

Render mentions with a recognizable cue beyond color. Test keyboard and
touch selection, no results, dismissal and reopening, and a short viewport
with the software keyboard open.

## Tokens are part of the foundation

Whatever the library, the project owns its tokens and every copied component
is re-tokenized against them:

- **Signal color** with one job: action, state, or the single focal element.
  If everything is signal-colored, nothing is.
- **Measured contrast pairs**, checked, not assumed: text on signal color,
  text on surface, decorative-only pairs labeled as such. A pair around
  2.3:1 is decoration; body text needs WCAG AA on its real background.
- **Nested radius** `r = max(0, R − P)` (inner radius = outer radius −
  padding, floored at 0), only where corners actually nest.
- **Line-height by role** as a starting scale: body 1.5, subtitle 1.25,
  small title 1.0, display 0.9.
- **Shadow tinted** toward the brand/surface color, never flat gray on a
  colored surface.

Write these into the project's `DESIGN.md` (start from `assets/DESIGN.template.md` bundled with this skill) once; the skill
reads them before every screen.
