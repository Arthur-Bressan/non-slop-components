# Navigation

Two different jobs. **App navigation** is thumb-first: destinations and
primary actions live at the bottom, patterns are boring on purpose, and
novelty is spent on micro-interaction. **Site navigation** may have character:
drawers and morphs are welcome on landing pages and portfolios, and forbidden
in a checkout or order flow. Pick from the right half.

Some site patterns below link to live examples. Sites change, so open the
menu to check how the interaction works today. These patterns draw on
Kopp (@kopp)’s collection "10 navigation ideas that are not AI-slop".

## Responsive behavior

Navigation is the component that changes most between ranges; decide the
transform, don't let it happen to you:

- **Bottom bar (mobile) → top nav or sidebar (desktop).** The same 3–5
  destinations, re-homed. On desktop the thumb argument disappears and a
  sidebar or header reads better; keeping a bottom bar on a 1440 px screen
  is a phone costume.
- **Drawers:** full-screen (or near it) on mobile, partial panel on desktop
  with the page still visible behind. A 320 px drawer on a 390 px screen
  that leaves a sliver of page is neither.
- **Expanding pill / morphing menu:** on narrow screens the expansion must
  fit the viewport width with margin and keep destinations tappable
  (≥44 px rows); if the expanded state needs scrolling to reach the last
  destination, the menu has too many destinations for the pattern.
- **Touch targets 44×44 px minimum** (the project's `DESIGN.md` may set a
  higher floor) on every destination and on the
  trigger that opens the menu, in every range where touch is possible
  (tablets included).
- **The menu never hides the primary action on mobile.** Order, confirm,
  add-to-bag stay visible and thumb-reachable with the menu closed; opening
  navigation is never a prerequisite for the screen's main job.
- Tablet (640–1023 px) is its own decision, not a stretched phone: a
  collapsed icon rail or top nav usually beats a bottom bar there.

## App navigation — the thumb decides

- **Bottom menu / tab bar** — main navigation at the bottom, never the top;
  3–5 destinations, 64 px plus safe area, targets ≥44×44 px, a pill sliding
  behind the active item (spring, ~320 ms).
  Use: any app with a small set of top-level destinations.
  Avoid: more than five destinations (group or use search), or desktop-first
  tools where a sidebar reads better.
  Responsive: mobile pattern. At desktop widths the same destinations move
  to a top nav or sidebar; labels that hide on mobile to save width come
  back on desktop.
  <!-- retrieval {"v":1,"id":"tabs","surface":"app","stack":null,"aliases":["barra de abas","abas inferiores","alternar telas do app","switch screens","bottom navigation","destinations"],"direction":null} -->
- **Bottom bar** — [flowty.co](https://flowty.co) — bottom navigation bar as
  the anti-slop default, shown live.
  Use: as the reference implementation for the pattern above.
  Avoid: copying its styling without re-tokenizing.
- **Shrinks on scroll** — the bottom menu shrinks while scrolling (icons only
  going down, labels return on scroll up or stop); it never disappears inside
  a task flow.
  Use: long lists where content needs the height.
  Avoid: checkout, forms, or any flow where losing navigation mid-task costs
  the user their place.
  <!-- retrieval {"v":1,"id":"shrink","surface":"app","stack":null,"aliases":["encolher ao rolar","lista longa","collapsing labels"],"direction":null} -->
- **Search at the bottom** — search fixed just above the bottom menu, within
  thumb reach while scrolling.
  Use: catalogs and lists people browse one-handed.
  Avoid: search as a rare action; then it belongs in the header.
  <!-- retrieval {"v":1,"id":"search","surface":"app","stack":null,"aliases":["busca inferior","pesquisa ao alcance do polegar","thumb search"],"direction":null} -->
- **Floating action bar** — the cart/bag is an action, not a tab: a floating
  bar above the bottom menu appears when it has items ("View bag · $64.80").
  Use: commerce and any flow with a running total.
  Avoid: making it a permanent tab that sits empty.
  <!-- retrieval {"v":1,"id":"bag","surface":"app","stack":null,"aliases":["sacola","carrinho flutuante","running total","cesta"],"direction":null} -->
- **Primary action fixed at the bottom** — Order / Confirm / Add pinned above
  the bottom menu, never only at the end of the scroll.
  Use: every screen whose job is one action (Fitts's law: the thumb is
  already there).
  Avoid: screens with several equal actions; then rank them first.
  <!-- retrieval {"v":1,"id":"pin","surface":"app","stack":null,"aliases":["confirmar pedido","ação fixa","botão preso","pinned cta"],"direction":null} -->
- **Draggable bottom sheet** — choices (address, payment, filters, item
  detail, confirmation) open in a sheet with a grab handle, background dimmed
  behind it.
  Use: focused choices that shouldn't lose the screen underneath.
  Avoid: long forms or multi-step flows; those deserve a screen.
  <!-- retrieval {"v":1,"id":"sheet","surface":"app","stack":null,"aliases":["painel arrastável","filtro no celular","filtros sem sair da lista","filtros","modal inferior","grab handle","filters"],"direction":null} -->
- **Expanding pill** — [fourmula.ai](https://fourmula.ai) — a pill that
  expands into the menu.
  Use: compact app or site headers; keep the morph inside 120–320 ms.
  Avoid: menus with many destinations; expansion becomes a wall of links.
  Responsive: the expanded pill must fit ~390 px with margin and 44 px
  rows; on desktop it may expand wider and reveal secondary links.
  <!-- retrieval {"v":1,"id":"pill","surface":"app","stack":null,"aliases":["pílula expansível","compact header"],"direction":null} -->
- **Named tab bar variations** — floating pill, grows into a menu (expands
  from its own button), swipe between tabs, animated icons, push-over drawer,
  hold for shortcuts, collapsing title, swipe back anywhere. Pattern names,
  not sites.
  Use: vocabulary for requesting a variation without redesigning from zero.
  Avoid: stacking two variations on one bar; pick one behavior.
  <!-- retrieval {"v":1,"id":"variants","surface":"app","stack":null,"aliases":["atalhos nas abas","swipe tabs","long press"],"direction":null} -->

## Site navigation — character allowed

- **Morphing menu** — [primeasialeather.com](https://www.primeasialeather.com/) —
  the menu transforms as it opens; images change on link hover.
  Use: portfolio and brand sites where the menu is part of the show.
  Avoid: content-heavy sites where people navigate to get somewhere fast.
  Responsive: hover-driven image changes need a tap/scroll equivalent on
  touch, or the images become decoration that never changes.
  <!-- retrieval {"v":1,"id":"morph","surface":"site","stack":null,"aliases":["imagens no hover","menu mutável","hover preview"],"direction":null} -->
- **Bouncy bar** — [sunday.ai](https://www.sunday.ai/) — the bar grows out of a
  pill with a bounce.
  Use: playful brands, product landing pages.
  Avoid: serious or regulated contexts; bounce reads as tone, not decoration.
  <!-- retrieval {"v":1,"id":"bounce","surface":"site","stack":null,"aliases":["barra elástica","salto lúdico","playful bounce"],"direction":null} -->
- **Layered drawer** — [jobyaviation.com](https://www.jobyaviation.com/) — the
  menu drops in colored layers.
  Use: brands with a strong color system the layers can show off.
  Avoid: palettes that can't carry three stacked surfaces.
  Responsive: full-screen on mobile, partial panel on desktop; keep the
  layer stagger inside the motion budget at both sizes.
  <!-- retrieval {"v":1,"id":"layers","surface":"site","stack":null,"aliases":["camadas coloridas","stacked colors"],"direction":null} -->
- **Serif drawer** — [brunellocucinelli.com](https://brunellocucinelli.com) —
  side drawer set in elegant serif type.
  Use: editorial, fashion, hospitality — where typography is the identity.
  Avoid: brands whose type system is geometric sans; the drawer would lie.
  <!-- retrieval {"v":1,"id":"serif","surface":"site","stack":null,"aliases":["gaveta serifada","moda editorial","fashion typography"],"direction":null} -->
- **Diagonal slide** — [exoape.com](https://www.exoape.com/) — the whole page
  moves diagonally to reveal the menu.
  Use: award-style portfolios and campaign pages.
  Avoid: anything with a conversion goal measured in seconds.
  Responsive: desktop-first pattern; on mobile the diagonal move eats the
  viewport — simplify to a straight slide or full-screen menu.
  <!-- retrieval {"v":1,"id":"diagonal","surface":"site","stack":null,"aliases":["deslize diagonal","movimento oblíquo"],"direction":"diagonal"} -->
- **Push-down drawer** — [cominvi.com.mx](https://www.cominvi.com.mx/) — the site
  pushes down to reveal the menu.
  Use: landing pages with few destinations and a strong hero to return to.
  Avoid: deep information architecture.
  <!-- retrieval {"v":1,"id":"down","surface":"site","stack":null,"aliases":["empurrar para baixo","deslocar hero"],"direction":"down"} -->
- **Anti-slop hero variations** — expanding hero reveal, shrinking hero,
  minimal hero reveal, bold typography reveal, abstract video hero, animated
  logo reveal, circular hero reveal. The counter-pattern is the generic hero:
  headline + subline + two buttons + logo strip.
  Use: landing pages that must not look templated; pick one reveal and commit.
  Avoid: combining reveals, or using one where the offer needs explaining
  first.
- **Anti-slop footer variations** — frosted glass, background reveal,
  stretching letters, parallax footer, blurred logo, staircase, hover image.
  Use: the footer as the last brand moment on marketing sites.
  Avoid: app shells and documentation, where the footer is utility.
