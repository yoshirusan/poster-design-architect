# Composition recipes

A **recipe** is a technique stack, not a style. Recipes compose with any style
family — the style supplies colour, type and texture rules; the recipe supplies
the composition and picks the hero.

Mix freely, but **two heroes is not a mix, it is a mess.**

---

## How to choose

| Brief | Recipe | Hero |
| --- | --- | --- |
| conference / tech talk / research | **A · Display Board** | dot-matrix wordmark |
| music, club, festival | **B · Blur Giant** or **D · Riso Misprint** | canvas halftone or overprint |
| gallery, exhibition, quiet culture | **C · Wall of Caps** or **G · Slab** | type block or colour field |
| film, sci-fi, gaming | **E · Signal Lost** | glitch / ASCII |
| product launch, retail | **F · Outline Wall** | stretched or outlined type |
| manifesto, quote, editorial | **C · Wall of Caps** | a paragraph at 40–60 px |

---

## A · Display Board
**Hero:** dot-matrix wordmark on a colour slab.
**Stack:** dot-matrix · slab · halftone scale · QR · micro captions.

1. Colour slab bleeding off both edges, 20–28 % of height, `blur(.5cqw)`.
2. Dot-matrix word on the slab in ink. `N = letters × 6 − 1`.
3. A second, smaller matrix below in the same geometry (not a second hero).
4. Halftone ramp of 5 steps as a **scale that means something**, captioned.
5. Micro header (3 columns) and micro footer (4 columns). QA block bottom-left.

Best fit: `system-microtype`, `halftone-type-lab`, `neo-swiss-geometric`.

## B · Blur Giant
**Hero:** canvas halftone letters bleeding off two edges.
**Stack:** canvas halftone · scribble · micro captions · registration marks.

1. Halftone source drawn in black on white at `pitch 8–11`, `blur 20+`.
2. Bleed it: `font-size` larger than the canvas, negative `x`.
3. Three micro text clusters only — never a paragraph.
4. One or two scribbles crossing the halftone, one in accent, 1.2 px.
5. Registration cluster near the largest text block.

Best fit: `halftone-type-lab`, `grunge-collage`, `mono-brutalist`.

## C · Wall of Caps
**Hero:** 3–4 blocks of uppercase copy at 34–64 px on a 1080 px canvas (3.2–6 cqw).
**Stack:** tight caps paragraph · overlap discs · micro captions.

1. Tight leading `.92–.96`, tracking `-.025em`. Real sentences.
2. Three blocks maximum, each 2–4 lines. Ragged right — do not justify.
3. Solid ink discs (9–16 cqw) covering part of the copy. Place **after** the type.
4. Micro captions in three columns at the foot.

Best fit: `mono-brutalist`, `system-microtype`, `swiss-grid`.

## D · Riso Misprint
**Hero:** two or three overprinted plates.
**Stack:** riso misregistration · halftone shadow · grain.

1. Ground is paper, never white.
2. Two plates, offset 0.9–1.6 cqw, both `multiply`.
3. A third plate only if it earns its colour.
4. Halftone shadow under one element to seat it.
5. Grain at `.45–.55`.

Best fit: `risograph-overprint`.

## E · Signal Lost
**Hero:** glitch type or an ASCII field.
**Stack:** RGB split · scanlines · ASCII · QR / barcode.

1. Dark ground, value ≤ 12 %.
2. ASCII field at 9/9 mono, either as a band or at 12 % behind the headline.
3. One glitched word — one axis only.
4. QR and barcode as decor, both captioned.

Best fit: `chromatic-experimental`, `grunge-collage`.

## F · Outline Wall
**Hero:** repeating stroked type, one row filled.
**Stack:** outline marquee · stretched type · accent block.

1. `-webkit-text-stroke:2px` at 10–12 cqw, 3–4 rows.
2. One row solid, one row offset by half a word.
3. One accent block interrupting two rows.

Best fit: `vibrant-graphic`, `neo-swiss-geometric`.

## G · Slab
**Hero:** a single blurred colour field.
**Stack:** neon slab · micro captions · grain.

1. Cream or warm ground.
2. One or two slabs with fading edges, bleeding past the trim.
3. Four micro clusters, one per corner. Huge void in between.
4. This recipe is 60 % empty. If you fill it, it stops working.

Best fit: `neo-swiss-geometric`, `flat-illustration`.

---

## Layout zones

Divide the sheet into 4–5 horizontal zones and never let one zone fight another.

```
┌───────────────────────────────┐
│ header — 3 micro columns      │  ~6 %
├───────────────────────────────┤
│ hero                          │  35-45 %
│                               │
├───────────────────────────────┤
│ statement / second mass       │  10-20 %
├───────────────────────────────┤
│ void                          │  10-25 %
├───────────────────────────────┤
│ footer — 3-4 micro columns    │  ~8 %
└───────────────────────────────┘
```

Two archetypes only:

- **Top-heavy** — big at the top, quiet foot. Confident, editorial.
- **Split** — two masses of *different* techniques, separated by a hard edge or a
  rule. Never two masses of the same technique.

## Alignment

- Pick **one** anchor: left margin or right margin. Almost nothing floats centre.
- Micro blocks share a baseline across columns.
- Edge-to-edge bleeds are allowed and encouraged — but only for the hero, and only
  on one axis.
- Exactly **one** element breaks the grid: a rotated type run, a scribble, or a
  diagonal patch. One.
