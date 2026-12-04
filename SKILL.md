---
name: poster-design-architect
description: Design and build print-quality posters as zero-dependency HTML/CSS/SVG in one of ten measured style families — Mono Brutalist, Risograph/Overprint, Swiss Grid, Vibrant Graphic, Halftone Type Lab, Chromatic Experimental, Grunge Collage, Neo-Swiss Geometric, System Microtype, Flat Illustration. Use for exhibition, concert, film, architecture, product-launch and editorial posters where the result must render identically in any browser with no build step, no packages and no image generation.
---

# Poster Design Architect

Build a finished poster as a **single self-contained HTML file**. No npm, no
frameworks, no image generation, no external fonts, no build step. The output is
art-directed markup that renders the same everywhere — from a browser on a laptop
to a headless screenshot in CI.

Ten style families, derived from a 1000-poster corpus by CLIP embedding +
k-means clustering, each described by measured numbers rather than adjectives.
Full machine-readable tokens live in `styles/<slug>.json`.

---

## When to use this

Use it when the user wants a **poster**: exhibition, gig, film festival,
architecture lecture, conference, album art, product launch, book cover-style
sheet, call-for-papers, editorial essay sheet.

Do **not** use it for multi-page documents, decks, websites, or anything that must
be edited by a non-technical user afterwards.

---

## Step 1 — Route to a style *and* a recipe

Two independent decisions. The **style** supplies colour, type and texture rules.
The **recipe** supplies the composition and picks the hero technique. Read
`references/recipes.md` for the seven recipes.

| Recipe | Hero technique | Pairs with |
| --- | --- | --- |
| **A · Display Board** | dot-matrix wordmark on a slab | system-microtype, halftone-type-lab, neo-swiss |
| **B · Blur Giant** | canvas halftone bleeding off an edge | halftone-type-lab, grunge-collage |
| **C · Wall of Caps** | 3–4 blocks of uppercase copy | mono-brutalist, system-microtype, swiss-grid |
| **D · Riso Misprint** | two or three overprinted plates | risograph-overprint |
| **E · Signal Lost** | glitch type or ASCII field | chromatic-experimental, grunge-collage |
| **F · Outline Wall** | stroked marquee, one row filled | vibrant-graphic, neo-swiss |
| **G · Slab** | one blurred colour field, huge void | neo-swiss, flat-illustration |

Mixing a style and a recipe is expected. **Two heroes is not a mix, it is a mess.**

Read the user's intent, then pick **one** style. Do not blend styles unless asked.

| If the brief is… | Style | Why |
| --- | --- | --- |
| culture/arts programme, manifesto, one big statement, no photos | `mono-brutalist` | two inks, type as architecture |
| club/festival line-up, record launch, zine, lots of facts | `risograph-overprint` | dense multi-column, 3 multiplied inks |
| museum, institution, symposium, architecture practice | `swiss-grid` | one grid, one accent, clear hierarchy |
| streetwear, youth launch, sport, must win a feed | `vibrant-graphic` | loud flat colour, one huge graphic |
| experimental music, type exhibition, research conference | `halftone-type-lab` | monochrome type pushed into texture |
| album art, gaming, nightlife, something with a 3D motif | `chromatic-experimental` | centred, symmetric, lit from inside |
| punk, noise, underground film, activism, zine fair | `grunge-collage` | damaged surfaces, torn edges |
| gallery, publishing, cultural festival, needs air | `neo-swiss-geometric` | flat geometry on warm stock |
| academic, data, policy, opinion piece, "system" content | `system-microtype` | everything small but one enormous word |
| books, food, theatre, dance, a drawn subject | `flat-illustration` | drawn form + small type block |

Confirm the choice in one sentence and move on. If the user names a style, use it.

### Style cards (use these if the JSON is unavailable)

All sizes are in **`cqw`** — percent of the sheet's own width. Ground/ink/accent
are hex. `disp` = display type size, `lead` = line-height multiplier.

| slug | ground | ink | accent(s) | disp cqw | lead | whitespace | accent count |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mono-brutalist | `#F2F2EE` | `#0A0A0A` | `#A28F28` | 11–15 | 0.82–0.87 | 45–58 % | 0–1 |
| risograph-overprint | `#E6E4DF` | `#151515` | `#DB533E` `#4B637C` `#BEB482` | 6–9 | 0.90–0.96 | 30–40 % | 2–3 |
| swiss-grid | `#F0F0EF` | `#040506` | `#3F759C` `#C89CB4` `#EE8630` | 5–8 | 0.95–1.02 | 44–54 % | exactly 1 |
| vibrant-graphic | `#E8E8E7` | `#0A0A0B` | `#E05133` `#366BBC` `#CB999A` | 8–12 | 0.85–0.92 | 40–50 % | 2–3 |
| halftone-type-lab | `#ECECEC` | `#050606` | `#D54C34` | 14–22 | 0.78–0.86 | 46–58 % | exactly 1 |
| chromatic-experimental | `#08090A` | `#ECECEA` | `#D35338` `#E0BC65` `#2C716E` | 10–16 | 0.85–0.92 | 44–55 % | 2–3 |
| grunge-collage | `#EEEEED` | `#08080A` | `#D5876B` `#3C71C1` | 9–14 | 0.84–0.92 | 40–52 % | 1–2 |
| neo-swiss-geometric | `#E9E7E4` | `#151613` | `#EDC02F` `#D43123` `#667D9F` | 4–7 | 1.00–1.10 | 50–60 % | 1–2 |
| system-microtype | `#EEEEED` | `#090A0A` | `#DF4E2E` | 9–15 | 0.82–0.90 | 44–56 % | exactly 1 |
| flat-illustration | `#E9EAE5` | `#0A0B0C` | `#D6B68A` `#47696B` `#D5513A` | 3.5–6 | 1.00–1.10 | 47–56 % | 2–3 |

### Alternative palettes (use when the brief gives no brand colours)

These are interchange points — any style can take any palette, but check the
style's `colour.contrast_target` still holds.

| Name | ground | ink | accent(s) |
| --- | --- | --- | --- |
| Acid | `#E7E6DF` | `#111113` | `#35FF22` |
| Lemon | `#F1EFE6` | `#111113` | `#D4FF00` |
| Riso | `#F2EFE6` | `#1B1B1D` | `#FF48B0` `#00A6FF` `#FFE600` |
| Mono | `#9D9D9B` | `#16161A` | `#F2F2EE` |
| Terminal | `#0B0D0B` | `#D8FFD0` | `#35FF22` |
| Signal | `#ECECEA` | `#101010` | `#FF3B1F` |

Never `#000` or `#fff` — a poster is printed on something.

Load `styles/<slug>.json` for the full spec: grid, alignment, max characters per
line, texture recipes, layout variants, anti-patterns and the verification list.

---

## The two rules that decide whether it looks designed

### Scale contrast
- Largest element **≥ 40 % of sheet height** or **≥ 90 % of width**.
- Smallest text **0.85–1.0 cqw** (9–11 px at 1080).
- **Nothing in between.** 2–2.6 cqw body filler is what makes a poster look like
  a slide deck. Target a **12:1 ratio** between the two ends, minimum.

### Accent budget
- Accent ≤ **20 %** of the sheet. Ink ≥ **25 %**. Ground ≥ **25 %**.
- The ground remainder is the void, and the void is a design element.

Both are measurable. The style JSON carries the target range — do not eyeball it.

## Step 2 — Fix the sheet

Every poster starts from this shell. Do not deviate from it — the `cqw` unit is
what makes the design resolution-independent.

```html
<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>POSTER TITLE</title>
<style>
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{background:#101010;display:grid;place-items:center;min-height:100dvh}
  .sheet{
    position:relative;
    width:min(96vw,1080px);
    aspect-ratio:4/5;              /* 1/1 for swiss-grid, halftone, chromatic, system */
    container-type:inline-size;    /* enables cqw */
    overflow:hidden;
    background:var(--ground);
    color:var(--ink);
    font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;
    font-weight:700;
    -webkit-font-smoothing:antialiased;
    isolation:isolate;
  }
</style></head>
<body><main class="sheet"> … </main></body></html>
```

Rules:

1. **One sheet, one `<main class="sheet">`.** Nothing outside it.
2. **Every dimension is `cqw`.** `font-size:12cqw`, `padding:4cqw`, `gap:0.8cqw`.
   Never `px`, never `rem`, never `vw`. Hairlines are the only exception: use
   `1px`.
3. **Layer with `z-index`, not with wrappers.** Background → texture → type →
   foreground marks. `isolation:isolate` on the sheet keeps blend modes contained.
4. **Position absolutely against the sheet** for anything that must land on an
   exact spot. Use CSS Grid only for genuine multi-column runs.
5. **No external requests.** Fonts are system stacks. Images are CSS or inline SVG.

### Font stacks (safe everywhere, no download)

```css
--sans: "Helvetica Neue", Helvetica, Arial, sans-serif;
--mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
--serif: Georgia, "Times New Roman", serif;
```

If a style needs a narrower or condensed grotesque, do **not** look for a
condensed font. Compress geometrically:

```css
.narrow { width:calc(100% / 0.87); transform:scaleX(0.87); transform-origin:left top; }
```

This is a real technique, not a hack: it is how you get Helvetica Condensed out
of Helvetica. Use `0.85–0.92` for body columns, `0.90–0.94` for display.

---

## Step 3 — Build in this order

Work top to bottom. Getting this order wrong is the single most common cause of a
bad poster.

1. **Colour.** Set `--ground`, `--ink`, `--accent`. Check the contrast target for
   the style. Most posters fail because the ground is a mid-tone.
2. **Mass.** Decide *where* the weight sits before writing any copy. Consult
   `mass.mass_grid_5x7` in the style JSON — the corpus has a strong centre bias
   (every cluster averages 0.55–0.72 centre mass vs 0.44–0.52 at the edges).
3. **Display.** The biggest line. Set its size and leading from the style JSON.
   Write **real copy**, never lorem ipsum. Count characters against
   `type.max_chars.display` and break lines manually with a deliberate measure.
4. **Hierarchy.** Add the remaining 2–3 levels. Every style defines exactly how
   many steps it allows. Do not add a fourth voice.
5. **Micro.** Captions, dates, credits, venue. This is what makes it read as a
   real poster rather than a design exercise. Always present.
6. **Texture.** Grain, halftone, misregistration, distress — from
   `references/print-primitives.md`. Texture goes on **top** of the ink.
7. **Void.** Delete anything that does not earn its place. The void is a design
   element with a target percentage in the style JSON.

### Copy rules

- Real names, real dates, real venues. `SAT 14.03` not `DATE HERE`.
- One language per poster. Match the style's `type.display.case`.
- Display copy ≤ `max_chars.display`; micro ≤ `max_chars.micro`.
- No exclamation marks unless the style allows it (only `vibrant-graphic`).
- Never fill the sheet with placeholder text to "look designed".

---

## Step 4 — Texture recipes

Full library — 17 techniques with tuning tables — in `references/techniques.md`.
The short version:

```css
/* grain — deterministic, inline, no image request */
background-image:url("data:image/svg+xml;utf8,\
<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'>\
<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='1.15' \
numOctaves='3' stitchTiles='stitch'/><feColorMatrix type='saturate' values='0'/>\
<feComponentTransfer><feFuncA type='linear' slope='0.3'/></feComponentTransfer></filter>\
<rect width='220' height='220' filter='url(%23n)'/></svg>");
mix-blend-mode:multiply;
```

```css
/* risograph overprint — one plate per ink, multiplied */
.plate-red  { background:#DB533E; mix-blend-mode:multiply; }
.plate-blue { background:#4B637C; mix-blend-mode:multiply; }
/* where they overlap you get a fourth colour for free — that IS the style */
```

```css
/* halftone — a dot ramp, not a blur */
background:repeating-radial-gradient(circle at center,
  var(--ink) 0 0.18cqw, transparent 0.18cqw 0.55cqw);
```

```html
<!-- distress / displacement -->
<svg width="0" height="0"><filter id="rough">
  <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="6"/>
</filter></svg>
```

---

## Step 5 — Verify before you output

Run this checklist on your own markup. Do not skip it; it is where most posters
fail.

**Structural**
- [ ] Exactly one `.sheet`, nothing outside it
- [ ] Every dimension is `cqw` (or a `1px` hairline). Zero stray `px` on type.
- [ ] `aspect-ratio` matches the style (`4/5` or `1/1`)
- [ ] `container-type:inline-size` on the sheet
- [ ] No external URL, no `@import`, no webfont

**Type**
- [ ] Display line count and character count are within `max_chars.display`
- [ ] Leading is inside the style's range — measure it, don't guess
- [ ] Exactly the number of hierarchy levels the style permits
- [ ] All copy is real and specific
- [ ] Nothing clips the trim unless intentional (and then it must be a clean crop)

**Colour**
- [ ] Ink-on-ground contrast meets the style's target
- [ ] Accent count is within the style's maximum
- [ ] Accents are used as **area**, not as body-type colour (except where the
      style says otherwise)

**Mass**
- [ ] Whitespace percentage is inside the style's range
- [ ] The sheet has one clear focal mass, not three equal ones
- [ ] There is a real void — not leftover space

**Style conformance**
- [ ] Every item in the style's `anti_patterns` list is absent
- [ ] Every item in the style's `verification` list passes

If a check fails, fix it. Do not report the poster as finished with a failing
check.

---

## Step 6 — Output

Emit **one** file: `poster.html`, self-contained. Then one sentence naming the
style and the key decisions (sheet ratio, display size, whitespace %).

If the environment can render HTML (a browser, headless Chrome, Playwright),
offer to screenshot it at `1080×1350` (or `1080×1080`) at 2×. If it cannot, do not
claim a visual result you have not produced — the markup *is* the deliverable.

---

## Blending two styles

Only when the user asks. Rules:

- Take **geometry + mass** from one style and **colour + texture** from the other.
  Never split type: one style owns the type system.
- The whitespace percentage must satisfy one of the two styles, not neither.
- Report which parent supplied which axis.

Record the blend in the output sentence, e.g.
*"geometry/mass from `neo-swiss-geometric`, colour/texture from `risograph-overprint`."*

---

## Failure modes

The ten that actually happen. Check these before you ship.

1. **Everything medium.** Pick one thing and make it 5× bigger.
2. **Too many techniques.** Delete the weakest two.
3. **Dot-matrix sheared.** `grid-template-columns` ≠ `letters × 6 − 1`.
4. **Halftone invisible.** The source must be drawn black on white. Check `pitch`
   and `blur` before anything else.
5. **Blend modes not showing.** Needs a light ground behind and siblings in the
   same stacking context. Put `isolation:isolate` on the sheet.
6. **Neon on neon.** Always ink on accent, never accent on accent.
7. **Fonts missing offline.** Keep a system fallback in every stack.
8. **Centred and symmetrical = template.** Shift the hero off-axis, crop it at
   one edge.
9. **`cqw` collapses to 0.** `container-type:inline-size` is missing from the sheet.
10. **Grain under the type.** It goes last at `z-index:50`, or the texture reads
    as noise on the letters instead of paper.

## Files in this skill

```
SKILL.md                        this file
styles/<slug>.json              full token spec + measured corpus stats
references/techniques.md        17 techniques + tuning tables + failure modes
references/recipes.md           7 composition recipes, layout zones
references/matrix-type.md       5x7 bitmap font + generator
references/print-primitives.md  copy-paste CSS/SVG for every texture
references/verification.md      the checklist, expanded with how to measure
index.html                      gallery of all 30 reference posters
examples/<slug>/0{1,2,3}.html   three structurally distinct posters per style
analysis/                       corpus methodology, clustering evidence, raw stats
```
