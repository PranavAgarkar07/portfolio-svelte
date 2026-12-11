# Portfolio Background Research — 2026 Trends & Best Options

*Research date: 2026-12-11 · Sources: 14+ · Confidence: Medium-High (design trend claims sourced; repo-specific recommendations are inference)*

## Executive summary

The current background — a 50px white line grid at 8% opacity over a dark base — is a
2021-era "AI dashboard" primitive. The 2026 trend is not "more grid": it is **texture
plus intent**. Grain is now the default finish on every gradient, halftone/risograph
print texture is ascendant, and geometric patterns are back — but used *partially and
deliberately*, not as a full-screen wallpaper.

The strongest fit for a brutalist, static SvelteKit portfolio is an **upgraded grid**:
a dot-matrix field that lights up under a moving spotlight, optionally framed by
technical blueprint marks. It keeps the site's engineering DNA, adds interaction and
craft, needs no dependencies, and cannot be mistaken for a generated template.

## Why the current grid reads as AI-generated

* The recognized AI tells are: purple/indigo gradients, glassmorphism + backdrop blur,
  rounded cards, soft shadows, and generic "modern" gradients. See
  [Why AI Websites All Look the Same](https://dev.to/gdg/why-ai-websites-all-look-the-same-and-how-to-build-something-different-1gan),
  [resetui](https://resetui.com/blogs/why-ai-generated-websites-look-the-same),
  [plainworkdigital](https://plainworkdigital.com/d20261013a2/why-ai-websites-look-the-same),
  [dixi.agency](https://www.dixi.agency/blog/why-ai-websites-look-the-same).
* A full-bleed uniform line grid is the visual equivalent of a default chart axis:
  it signals "template" rather than "chosen".
* The fix is not to remove the grid but to make it a **medium** (dot matrix, halftone,
  hatch, contour) and give it a **behavior** (spotlight, drift, registration marks).

## 2026 trend landscape (what is actually current)

Per [World of Gradients — 2026 trends](https://worldofgradients.com/guides/gradient-design-trends-2026):

1. Film grain on soft gradients (now the default texture language)
2. Liquid chrome / metallic sheen
3. Aurora light on near-black
4. Ribbed / fluted glass
5. Soft, moody mesh
6. **Halftone and risograph print**
7. Warm, earthy palettes
8. Slow, seamless motion

Per [Empire UI — Noise + Gradient in CSS](https://empire-ui.com/blog/noise-gradient-css):
noise at 6–8% with `soft-light`/`overlay`, inline SVG `feTurbulence`, tiles with
`stitchTiles="stitch"`; static noise is essentially free, animated noise costs 4–8ms/frame.

Per [Designmodo — Modern Patterned Backgrounds](https://designmodo.com/pattern-backgrounds):
geometric patterns are a revived trend, but "there is no need to use patterns everywhere";
partial, offbeat use beats wallpaper.

Per [Effect.Labs — Animated Backgrounds in Pure CSS](https://effect-labs.com/en/pages/blog/backgrounds-animes-css.html):
animate `transform`/`opacity` only, avoid animating `background-position` on large
surfaces, cap layers at 5–6, and always honor `prefers-reduced-motion`.

Per [We.Inc — CSS background set](https://we.inc/components/backgrounds/css-animated-backgrounds-gradient-mesh-dot-grid-spotlight-aurora-and-grain):
the dot-grid-spotlight technique lights only the dots via a CSS mask, animates transform
alone, is canvas/WebGL-free, and ships with a pause control + reduced-motion fallback.

## Ranked options for this portfolio

Scoring: distinctiveness (anti-AI-tell), brutalist fit, zero-dependency, effort (5 = easy).

| # | Background | Distinctive | Brutalist fit | Zero-dep | Effort | Verdict |
|---|------------|:-----------:|:-------------:|:--------:|:------:|---------|
| 1 | Dot-matrix + cursor/roaming spotlight | 5 | 5 | 5 (tiny JS optional) | 4 | **Best overall** |
| 2 | Halftone / risograph dot field + registration marks | 5 | 5 | 5 | 4 | **Best zero-JS** |
| 3 | Blueprint / CAD: crosshairs, ticks, coordinate labels | 4 | 5 | 5 | 5 | **Best accent layer** |
| 4 | Diagonal hatch / hazard stripes (sparse) | 4 | 5 | 5 | 5 | Strong, cheap |
| 5 | Flat duotone + 6–8% grain (no smooth gradient) | 3 | 4 | 5 | 5 | Fixes the "smooth gradient" tell |
| 6 | Topographic contour lines (SVG) | 5 | 4 | 5 | 3 | Rare and memorable |
| 7 | Isometric / axonometric diamond grid | 4 | 4 | 5 | 4 | Technical, pairs with CAD |
| 8 | ASCII / terminal scanlines + monospace coordinates | 3 | 3 | 5 | 5 | On-brand but cliché-prone |
| 9 | 1-bit pixel dither / checkerboard | 4 | 5 | 5 | 4 | Very anti-AI |
| 10 | Concentric rings / radar sweep | 4 | 3 | 5 | 4 | Distinctive, distracting |

## Do NOT use (even though they are "trending")

| Trend | Why skip here |
|-------|---------------|
| Aurora / mesh gradient / floating orbs | The single most recognizable AI-generated look; requires blur |
| Liquid chrome / fluted glass | Needs blur/gloss and soft shadows — violates the no-blur, hard-edge lock |
| Glassmorphism panels | Explicitly listed as an AI tell |
| Animated `background-position` mesh | Repaints every frame; worse on mobile than transform-only motion |
| Purple/indigo anything | The #1 AI tell |

## Top 3 with implementation

### 1. Dot-matrix + spotlight (recommended)

Keeps the grid idea, replaces the primitive, adds intent.

```css
/* src/styles.css */
:root {
  --field-dot: rgba(255, 255, 255, 0.13);
  --field-accent: rgba(255, 68, 0, 0.55);
  --field-gap: 26px;
}

.background-gradient {
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  background-color: var(--bg);
  background-image: radial-gradient(circle at center, var(--field-dot) 1px, transparent 1.6px);
  background-size: var(--field-gap) var(--field-gap);
}

/* Accent dots, visible only through a circular mask */
.background-spotlight {
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  overflow: hidden;
  -webkit-mask-image: radial-gradient(circle 240px at 50% 0%, #000 0%, transparent 72%);
          mask-image: radial-gradient(circle 240px at 50% 0%, #000 0%, transparent 72%);
}

.background-spotlight::before {
  content: "";
  position: absolute;
  inset: -100%;
  background-image: radial-gradient(circle at center, var(--field-accent) 1.2px, transparent 1.8px);
  background-size: var(--field-gap) var(--field-gap);
  animation: field-drift 20s ease-in-out infinite;
}

@keyframes field-drift {
  0%, 100% { transform: translate3d(0, 0, 0); }
  33%      { transform: translate3d(18%, 12%, 0); }
  66%      { transform: translate3d(-14%, 20%, 0); }
}

@media (prefers-reduced-motion: reduce) {
  .background-spotlight::before { animation: none; }
}
```

Cursor-follow variant: on `mousemove`, set `--mx`/`--my` on `document.documentElement`
and change the mask center to `var(--mx) var(--my)`. Throttle to `requestAnimationFrame`.
Never run a JS timer loop; only update on pointer events.

### 2. Halftone / risograph field (zero JS)

```css
.background-halftone {
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  background-color: var(--bg);
  background-image:
    radial-gradient(circle at center, rgba(255, 255, 255, 0.16) 1.4px, transparent 1.5px),
    radial-gradient(circle at center, rgba(255, 68, 0, 0.10) 2.4px, transparent 2.5px);
  background-size: 9px 9px, 9px 9px;
  background-position: 0 0, 4.5px 4.5px;
}
```

Add four corner registration crosses via a single SVG data URI with
`background-repeat: no-repeat` and four `background-position` values. That single
detail does most of the "print shop / studio" work.

### 3. Blueprint accent marks (layer on top of 1 or 2)

```css
.background-gradient::before {
  content: "";
  position: absolute;
  inset: 22px;
  border: 1px dashed rgba(255, 255, 255, 0.07);
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16'%3E%3Cpath d='M8 0v16M0 8h16' stroke='%23ffffff' stroke-opacity='.35' stroke-width='1'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: 0 0, 100% 0, 0 100%, 100% 100%;
  background-size: 16px 16px;
}
```

## Implementation notes for this repo

* Markup lives in `src/routes/+layout.svelte:320` — one decorative div. Adding a second
  layer (`.background-spotlight`) is the whole change.
* Base CSS lives in `src/styles.css:113-126`; light-mode override in `src/light-mode.css:252-262`.
  Keep both in sync or the light theme will show the old line grid.
* Keep `pointer-events: none` and `aria-hidden` semantics; the div already has no content.
* Add `@media (prefers-reduced-motion: reduce)` for every new keyframe — the project
  already enforces this pattern elsewhere.
* No blur, no rounded corners, no backdrop-filter: all options above are hard-edged.
* Perf budget: 2 background layers, transform-only animation, one 0.5–1 KB inline SVG tile.
* Delete the `--grid-line` line-grid rules once the new field ships, or keep them as the
  `@media (prefers-reduced-motion)` static fallback.

## What to avoid in this codebase specifically

* Full-screen `background-size: 50px 50px` line grids — the current tell.
* Smooth multi-stop gradients on cards (`--card-bg`) combined with glow shadows.
* Adding grain on top of a blur or on 30+ cards; use one shared parent layer instead.

## Sources

1. [World of Gradients — Gradient design trends for 2026](https://worldofgradients.com/guides/gradient-design-trends-2026)
2. [Empire UI — Noise + Gradient in CSS](https://empire-ui.com/blog/noise-gradient-css)
3. [Effect.Labs — Animated Backgrounds in Pure CSS](https://effect-labs.com/en/pages/blog/backgrounds-animes-css.html)
4. [We.Inc — CSS animated background set (dot grid spotlight)](https://we.inc/components/backgrounds/css-animated-backgrounds-gradient-mesh-dot-grid-spotlight-aurora-and-grain)
5. [Designmodo — Modern Patterned Backgrounds](https://designmodo.com/pattern-backgrounds)
6. [Tuan Huynh — CSS cursor spotlight on a dot grid with mask-image](https://tuanhuynh.com/blog/copying-stitchs-cursor-grid)
7. [Chrome — Interactive content reveal with CSS masks](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/interactive-content-reveal)
8. [Figma — Top web design trends for 2026](https://www.figma.com/resource-library/web-design-trends/)
9. [dev.to — Why AI websites all look the same](https://dev.to/gdg/why-ai-websites-all-look-the-same-and-how-to-build-something-different-1gan)
10. [ResetUI — Why AI-generated websites look the same](https://resetui.com/blogs/why-ai-generated-websites-look-the-same)
11. [plainworkdigital — Why AI-built websites look the same](https://plainworkdigital.com/d20261013a2/why-ai-websites-look-the-same)
12. [Dixi — Why AI websites all look the same (2026 data)](https://www.dixi.agency/blog/why-ai-websites-look-the-same)
13. [Designlab — Brutalism in web design](https://designlab.com/blog/examples-brutalism-in-web-design)
14. [Prismic — 40 CSS background effects](https://prismic.io/blog/css-background-effects)

## Methodology

Queried: trending portfolio backgrounds, 2026 gradient/texture trends, brutalist
patterns, halftone/dot grids, dot-grid spotlight, CSS mask techniques, topographic
patterns, and the "AI-generated sameness" critique. Deep-read 5 sources in full;
skimmed 12+ search results. Firecrawl/Exa MCPs were not available in this environment,
so web search + direct page fetches were used.

## Caveats

* Trend sources are design blogs/marketplaces, not peer-reviewed data; treat the
  "trend" claims as directional, not measured.
* The repo-specific ranking is a design judgment constrained by the existing
  brutalist/no-blur lock, not an empirical user test.
