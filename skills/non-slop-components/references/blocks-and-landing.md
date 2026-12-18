# Blocks and landing

Marketing sections and landing patterns. The failure mode here is the generic
hero — headline, subline, two buttons, logo strip — assembled from blocks
that all look like the same template. Blocks are raw material: re-tokenize,
cut sections the offer doesn't need, and let one idea per page be the loud
one.

## Responsive rules for blocks

Blocks are usually demoed at desktop width; the mobile version is a design
decision, not a side effect:

- **Hero stacks.** Two-column hero becomes one column on mobile, media
  after the headline and primary CTA — or before it only if the image *is*
  the offer. The CTA never waits below a full-screen image.
- **Fluid type with `clamp()`** for display sizes, so headlines scale
  between ranges instead of jumping at breakpoints or overflowing at
  390 px. Body text stays ≥16 px on mobile (smaller triggers input zoom
  and squinting).
- **Card grids** become a single column, or a horizontal carousel with
  scroll-snap and a visible peek of the next card. Never a squeezed
  two-column grid with unreadable cards.
- **Sticky bottom CTA on mobile** for landing pages with one conversion
  goal, above the safe area, disappearing once the real CTA section is on
  screen. On desktop the header CTA is enough.
- **Media keeps its `aspect-ratio`** at every width, so images and embeds
  reserve space and the layout doesn't jump while loading.
- **Pricing stacks** with the highlighted plan first on mobile; comparison
  tables become per-plan feature lists instead of a crushed grid.
- **Logo strips** wrap or scroll; shrinking twelve logos into one 390 px
  row makes them texture, not proof.

- **[Tailark](https://tailark.com)** — shadcn marketing blocks with a quieter
  aesthetic than the animation galleries.
  Use: landing pages, portfolios, client sites that should look calm and
  competent.
  Avoid: expecting spectacle; quiet is the feature.
  <!-- retrieval {"v":1,"id":"tailark","surface":"site","stack":null,"aliases":["blocos discretos","marketing tranquilo","quiet blocks"],"direction":null} -->
- **[Velox Themes](https://veloxthemes.com/)** — site sections/components
  built for AI agents to consume (services with hover image tabs, booking
  button with photos, "us vs them" cards, pricing with 3D flip). Free tier
  is limited and most of the library is paid — check license/terms before
  client use.
  Use: landing sections and pricing pages.
  Avoid: the flip/pricing tricks where the audience needs to compare calmly.
  Responsive: hover image tabs need a tap or scroll equivalent on touch;
  a 3D flip on a phone is a tap target that hides the price.
  <!-- retrieval {"v":1,"id":"velox","surface":"site","stack":null,"aliases":["preço com giro","fotos de serviços","flip pricing"],"direction":null} -->
- **[Supahero](https://supahero.io/)** — a curated gallery of hero
  screenshots (500+ per community claims), now part of ScreensDesign. It is
  reference, not copy-paste.
  Use: choosing a hero structure before building one.
  Avoid: copying a hero's layout and copy shape wholesale; steal structure,
  hierarchy, and rhythm.
  <!-- retrieval {"v":1,"id":"hero","surface":"site","stack":null,"aliases":["galeria de heróis","hero screenshots"],"direction":null} -->
- **[landing.love](https://www.landing.love/) and [lapa.ninja](https://www.lapa.ninja)**
  — landing page galleries.
  Use: reference before designing; name the principle you are taking.
  Avoid: screenshot albums with no principle attached.
- **Three planes + giant subject** — giant typography behind, a huge cut-out
  subject in the middle over the title, buttons on top; skip the middle
  sizes (one enormous thing, the rest small); scene background with solid
  cards over it.
  Use: highlights, landing heroes, social posts.
  Avoid: lists and catalogs, where scanning speed is the design.
  <!-- retrieval {"v":1,"id":"planes","surface":"site","stack":null,"aliases":["recorte gigante","título atrás","cutout poster"],"direction":null} -->
- **One question per screen** — a 7-field form with a captcha becomes one
  question per screen, tappable options that advance on their own, contact
  details last, arriving formatted where the business actually reads them
  (e.g. WhatsApp). Conversion claims attached to this pattern are the
  creators', not measured here.
  Use: applications, briefings, lead capture on mobile.
  Avoid: expert tools where users expect to see and edit everything at once.
  <!-- retrieval {"v":1,"id":"question","surface":"site","stack":null,"aliases":["uma pergunta por tela","formulário progressivo","lead capture"],"direction":null} -->
- **Paywall that converts** — outcome message first, price anchoring, social
  proof, objection FAQ, one large repeated CTA. Percentages circulating with
  this pattern are creators' claims.
  Use: subscription and package pages.
  Avoid: dark patterns dressed as structure — pre-checked add-ons, hidden
  totals, countdowns that reset.
  <!-- retrieval {"v":1,"id":"paywall","surface":"site","stack":null,"aliases":["assinatura","objeções","subscription pricing"],"direction":null} -->

## Framer — only for sites built in Framer

Hard limit: Framer components and templates serve sites built in Framer
(landing, portfolio, client site). They do not enter a React app's codebase;
for that, use the libraries in `component-libraries.md`.

Responsive: a template's desktop frame says nothing about its phone frame.
Before adopting one, check every breakpoint it ships — especially tablet,
the range templates most often skip — and confirm text, tap targets, and
the primary CTA survive at 390 px without manual rescue on every page.

- **[Framer Marketplace — Components](https://www.framer.com/marketplace/components/)**
  — the official directory of free and paid Framer components; free ones
  copy-paste into the project, paid ones are bought at the creator's
  checkout (Framer does not process the payment or manage refunds for
  components, per its own help pages).
  Use: Framer sites that need one good component fast.
  Avoid: assuming a paid component comes with Framer-backed support.
- **[Framer Marketplace — Templates](https://www.framer.com/marketplace/templates/)**
  — complete Framer site templates, free and paid, duplicated into your
  workspace and edited visually; price and license are each creator's —
  check the listing before commercial/client use.
  Use: a fast portfolio or institutional site when Framer is the chosen
  tool.
  Avoid: shipping the template's structure unchanged; that is the slop this
  catalog exists to prevent.
