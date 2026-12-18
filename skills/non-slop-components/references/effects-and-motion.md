# Effects and motion

The budget first, the library second: micro-animation only to confirm touch,
show a state change, or guide the eye; **120–320 ms**; ease-out by default,
spring only where named (sliding indicator, sheet, confirmation bounce);
respect `prefers-reduced-motion`; never block the next tap. The more a screen
is used, the less it moves — polish lives at first use and at the peak-end
moment.

## State feedback and origin awareness

- **Causal feedback across views:** briefly highlight the affected item or
  connection when an event changes it elsewhere. Keep the result readable
  in words; do not steal focus or move the viewport. With reduced motion,
  use the final static state or a stable outline, not a line frozen mid-draw.
- **Origin-aware overlays:** align a popover's transform origin with its
  actual attachment edge, including when collision handling flips it.
  A sheet enters from its own viewport edge. Neither change alters focus
  or dismissal behavior.
- Prefer the project ease-out. When no token exists,
  `cubic-bezier(0.23, 1, 0.32, 1)` is one option to evaluate. Press styling
  starts immediately; a 120 ms transition is a starting point if it fits
  the project budget.

## Touch has no hover

Every effect is chosen per input type, not per screen size alone:

- **Hover effects need a touch equivalent or they turn off.** Magnetic
  buttons, cursor trails, hover-reveal cards, image-follows-cursor: on
  touch they either map to press (scale, slide, roll — one detail, on the
  primary action) or they don't ship to that range. Information or actions
  available only on hover are bugs.
- **Parallax and cursor effects are desktop-only.** On mobile they cost
  battery, fight scroll, and the finger covers the effect anyway. Replace
  with a static composition or a gentle scroll-linked fade inside budget.
- **Respect `prefers-reduced-motion`, data, and battery.** Pause looping
  and offscreen animation; cut particle counts and blur radii on mobile;
  never autoplay heavy media on a metered connection without a poster and
  a choice.
- **Animation never delays the primary action.** Entrance choreography
  that makes the CTA wait — or moves it while the thumb is descending —
  fails the budget no matter how pretty it is. Content is tappable from
  the first frame.
- **Scroll-driven effects get tested in a short window**, not just a
  narrow one: keyboard open, small height, mid-scroll. Reveals that only
  trigger in a tall viewport strand content invisible on real phones.

- **[Motion Primitives](https://www.motion-primitives.com/docs)** —
  copy-paste animated components built with Motion + Tailwind.
  Caveat: the open source core is described as beta, with a paid Pro tier
  beside it — check the specific component before production.
  Use: micro-animations that already live inside the 120–320 ms budget.
  Avoid: importing a primitive for an effect CSS does in four lines.
  Responsive: check each primitive at 390 px and with touch — several
  gallery effects assume a cursor; keep the press equivalent, drop the
  hover dependency.
- **Named motion vocabulary** — rolling numbers, stagger (30–50 ms between
  items), exaggeration, shared element, origin awareness, morph, scroll snap,
  squash and stretch, rubber banding, labour illusion, Doherty threshold
  (<400 ms), anticipation, skeleton screens (never a lone spinner), change
  blindness (the item flies to the bag in an arc instead of a badge silently
  changing), interruptible motion, fling, slow in/slow out, follow-through,
  arcs, timing, secondary action, solid drawing, frequency of use.
  Use: ask the agent for motion by name; names carry the specification.
  Avoid: "make it smooth" — it means nothing and produces everything.
- **Premium micro-interactions** — progress connected by a line that fills,
  skeleton becoming content with no jump, real-time input feedback, elastic
  overscroll, drag-to-action with undo, hold-to-confirm for the irreversible,
  floating toolbar, multi-select stacking, animated empty state.
  Use: product UI where state changes constantly.
  Avoid: animated theme switching and confetti/particle explosions as
  confirmation; confirmation is a clear state change, in words.
- **Primary button with one detail, on press** — liquid arrow, bouncy, fast
  forward, side swap, arrow shift, pixel dissolve, arrow reveal, viewfinder,
  dock, rollover. On touch the detail happens when pressed (scale to 98% in
  120 ms, arrow slides, label rolls), one detail only, where the signal
  color lives.
  Use: the one primary action per screen.
  Avoid: hover-only detail on mobile, and details on secondary actions.
- **[Effect Atlas](https://effectatlas.com/)** — cursor/hover/menu/scroll
  effects with ready-to-paste code (53 effects per its site).
  Caveat: source-available, not open source — free use including client work
  per its own license, no standalone resale or substantial mirroring.
  Use: landing/desktop details, rationed.
  Avoid: cursor effects on touch-first audiences.
- **[Unicorn Studio](https://www.unicorn.studio)** — animated backgrounds
  (90+ per its site), editable via MCP.
  Use: one landing background.
  Avoid: animated backgrounds behind lists, prices, or body text.
- **Kawaii Text Animation** — text effects. No verified official link in this
  catalog; search for the official page before using, do not guess a domain.
  Use: artwork and posts.
  Avoid: product UI text.
- **[anime.js](https://animejs.com/)** — motion library for when plain CSS
  isn't enough (e.g. an item flying to the bag along an arc).
  Use: the one animation that needs a timeline or physics.
  Avoid: as the default for fades and slides CSS already does.
- **Topographic lines** — fine contour lines in a brand color over a light
  surface; reads as map/coastline.
  Use: highlights and landing sections, one texture per brand.
  Avoid: the rest of the generic-background shelf — thermal gradients,
  particle fields, refracted glass, water ripples, grass texture — in
  product screens. Blueprint grids belong to portfolio/dev contexts.
- **Less-flat backgrounds** — retro stripes, pinball machine, glacial ice,
  paper cutouts, brushed steel, sci-fi city, miniature world, satellite
  terrain, glazed porcelain, wireframe, cell membranes, lunar surface, thick
  brushstrokes, low poly peaks, photo vortex.
  Use: artwork and posts that need a named direction.
  Avoid: product surfaces; texture is not hierarchy.
- **20 named motion effects** — zoom through, pop-in, liquid transition,
  count-up, particles, mask transition, kinetic typography, shape morph,
  parallax, glitch, burst, shape transition, typewriter, motion trail, flip,
  liquid motion, line draw, overshoot, light sweep, impact shake.
  Use: vocabulary for landing/post briefs.
  Avoid: impact shake and glitch anywhere near a form or a price.
- **"EPIC" site effects** — action spiral, dynamic hand, infinite gallery,
  zero gravity, 3D environment, dust hologram.
  Use: portfolio pieces whose job is to be remembered.
  Avoid: anything a returning user must operate.
- **Animation repos worth knowing** — ShaderGradient (3D React gradients),
  liquid-logo (chrome metal), liquid-glass-js (real-time refraction),
  react-three-fiber (Three.js in React). No links recorded here; find the
  official repos before use.
  Use: landing/portfolio experiments.
  Avoid: shipping 3D where a static image passes the blur test.
- **Open source animation tooling** — reanimate, motion-design-skill,
  mg-styles-15, huashu-art-motion, anidoodle, Manim, blender-skills,
  three.quarks, react-postprocessing, Tweakpane, EffectCraft, cinetic,
  motionmaxxing, Remotion Skills, FFmpeg, Openverse, librosa, WhisperX.
  Caveat: community reports of hidden prompts/redirects in some agent-facing
  repos — audit any skill or repo before installing it, always.
  Use: video, generative, and experimental work.
  Avoid: installing agent instructions you have not read.
- **Editorial motion / scroll reveal / scroll storytelling** — detail zoom
  while scrolling; portfolio showcase as a digital book.
  Use: product pages and portfolios. Start with one section and test on a
  phone before stacking animation.
  Avoid: task flows; scrolling is not a progress bar for checkout.
- **Split Type** — animated typography, one moment at a time.
  Use: posts and hero headlines.
  Avoid: body copy and anything that must be read twice.
- **Dither Boy (Studio AAA)** — glitch/dithering/halftone/ASCII tooling.
  Use: experimental artwork inside a closed palette.
  Avoid: product screens and photography that must stay trustworthy.
