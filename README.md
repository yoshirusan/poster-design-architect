# Poster Design Architect

A portable design skill that turns a brief into a finished poster as **one
self-contained HTML file** — no npm, no build step, no image generation, no
external fonts. Works in Claude Code, Cursor, Pi, Gemini, Codex, or any agent
that can read files and write text.

Ten style families, **derived from a 1 000-poster corpus** rather than invented,
each specified with measurable numbers instead of adjectives.

**[Browse the gallery →](index.html)** · 30 reference posters, 10 styles.

---

## Why this exists

Two ways to build an AI design skill:

1. **Authority.** A designer writes down what looks good. Fast, and it carries
   taste. But it is one person's taste, and it drifts the moment the model
   generalises.
2. **Measurement.** Study a corpus, cluster it, measure each cluster, and let the
   numbers constrain the output.

This is (2), with (1) layered on top. The corpus gives the *constraints*; the
craft notes give the *composition*. Neither alone produces a reliable poster.

The alternative — generating posters as images — fails for a specific reason:
a poster is a **typesetting problem**. Twenty-five characters in a 96-unit
measure, leading tighter than the cap height, a disc that must land on a word
boundary. Diffusion models produce a plausible impression of that. They cannot
produce the deterministic version, because the correctness *is* the pixel
positions.

---

## Method

### 1 · Feature extraction — 1 000 images

Every poster measured without visual inspection:

| family | features |
| --- | --- |
| geometry | aspect ratio, orientation |
| colour | LAB k-means palette (k=6), effective colour count, WCAG contrast, saturation p90, luminance spread, 12-bin hue share weighted by chroma, mono flag |
| density | ink coverage vs negative space, ground polarity |
| texture | Canny edge density, Laplacian energy |
| structure | horizontal / vertical symmetry of the ink mask |
| mass | 5 × 7 ink-mass grid + row/column marginals |

Script: [`analysis/extract_features.py`](analysis/extract_features.py) — 30 s for 1 000 images.

### 2 · Two attempts at clustering (the first one failed)

Hand-crafted features alone gave **silhouette 0.085** — noise. The contact sheet
confirmed it: half the clusters were grab-bags.

Switching to a **CLIP ViT-B/32 embedding** (`openai/clip-vit-base-patch32`) moved
it to **0.23–0.26**. CLIP encodes *style semantics*, which is what was missing.
The hand-crafted metrics were not discarded — they became the **descriptors**.
CLIP groups; the measurements describe.

```
1000 images → 512-d CLIP → UMAP-10 → k-means (k swept 8…14)
                                   → HDBSCAN cross-check: 11 natural clusters, 50.5 % noise
```

k = 12 chosen. Scripts: [`analysis/embed_clip.py`](analysis/embed_clip.py),
[`analysis/cluster_clip.py`](analysis/cluster_clip.py).

**Honest caveat.** 50 % HDBSCAN noise and silhouette ≈ 0.25 mean this is a
continuum with soft boundaries, not 12 crisp boxes. That is the truth about
poster design. k = 12 is a useful discretisation, not a law.

### 3 · 12 clusters → 10 shipped styles

Two clusters were dropped: both were **photographic or object-collage
dependent** — their identity is carried by source imagery, which a
zero-dependency HTML skill cannot honestly substitute. They were also the two
least internally coherent.

| C | n | style | whitespace | colours | contrast | sat p90 | mono |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 00 | 56 | `mono-brutalist` | 51.9 % | 5 | **15.55** | **0.018** | 66 % |
| 01 | 63 | `risograph-overprint` | **34.8 %** | 6 | **2.57** | **0.800** | 3 % |
| 03 | 63 | `swiss-grid` | 48.4 % | 5 | 14.42 | 0.529 | 30 % |
| 04 | 130 | `vibrant-graphic` | 45.9 % | 5 | 5.17 | 0.665 | 15 % |
| 05 | 87 | `halftone-type-lab` | 52.8 % | 5 | 7.43 | 0.086 | 63 % |
| 06 | 94 | `chromatic-experimental` | 49.2 % | 5 | 6.74 | 0.404 | 35 % |
| 07 | 92 | `grunge-collage` | 47.1 % | 6 | 4.99 | 0.308 | 39 % |
| 08 | 121 | `neo-swiss-geometric` | **54.1 %** | 5 | 3.72 | 0.525 | 33 % |
| 09 | 74 | `system-microtype` | 49.5 % | 5 | 10.51 | 0.149 | 58 % |
| 11 | 75 | `flat-illustration` | 51.3 % | 5 | 3.95 | 0.604 | 15 % |

Dropped: C02 `editorial-photo`, C10 `art-collage`.

**One corpus-wide finding worth keeping:** every cluster puts its weight in the
**centre**. Centre mass 0.55–0.72 against 0.44–0.52 at the left and right edges.
Posters in this idiom are not edge-heavy compositions.

---

## What's in the box

```
SKILL.md                       the skill — routing, rules, build order, checklist
styles/<slug>.json             full token spec + the measured corpus statistics
references/techniques.md       17 techniques with tuning tables + 10 failure modes
references/recipes.md          7 composition recipes, layout zones, alignment
references/matrix-type.md      5×7 bitmap font + dot-matrix generator
references/print-primitives.md grain, halftone, overprint, distress, aliasing
examples/<slug>/01..03.html    30 posters, structurally distinct within each style
index.html                     visual gallery
analysis/                      methodology, clustering evidence, raw stats
tooling/                       headless render scripts
```

---

## Using it

### Any agent, any environment

Point the agent at this folder and say *"make me a poster for X"*. It reads
`SKILL.md`, picks a style and a recipe, builds the file, and runs the
self-verification checklist before answering.

`SKILL.md` is self-sufficient: it carries a compact style-card table so the agent
can work even if it only ever reads that one file. The JSON specs are the precise
version, not a requirement.

### As a Pi skill

```bash
cp -r poster-design-architect ~/.pi/skills/
```

Skills live at `.pi/skills/<name>/SKILL.md` (project) or `~/.pi/skills/<name>/`
(global). The frontmatter is already valid.

### As a Claude Code skill

```bash
cp -r poster-design-architect .claude/skills/
```

### As a Cursor rule

Copy `SKILL.md` into `.cursor/rules/poster-design.md`.

### As a plain reference

Every `examples/*/*.html` file opens directly in a browser. No server, no build.
Start from the one closest to your brief and edit the copy.

---

## The rules that do the work

**Scale contrast.** The largest element must be ≥ 40 % of sheet height or ≥ 90 %
of width. The smallest text is 0.85–1.0 cqw (9–11 px at 1080). *Nothing in
between* — 2–2.6 cqw body filler is what makes a poster look like a slide deck.

**Accent budget.** Accent ≤ 20 % of the sheet. Ink ≥ 25 %. Ground ≥ 25 %.

**One unit.** Everything is authored in `cqw` — percent of the sheet's own width —
with `container-type: inline-size` on the sheet. The poster is then
resolution-independent: 1080 px or 400 mm, identical design.

**Condensed type without a condensed font.** No webfont is guaranteed to exist,
so compress geometrically:

```css
.narrow{width:calc(100% / .87);transform:scaleX(.87);transform-origin:left top}
```

That is how you get Helvetica Condensed out of Helvetica.

**Texture above the ink.** Grain and mottle sit at `z-index:50` with
`mix-blend-mode:multiply`. Multiply cannot lighten black, so discs stay black,
the paper stays uneven, and knockout marks never ghost.

---

## Reproducing the analysis

```bash
pip install numpy pillow opencv-python scikit-learn hdbscan umap-learn \
            pandas transformers torch torchvision

python analysis/extract_features.py     # 1000 images -> corpus_features.csv   (~30 s)
python analysis/embed_clip.py           # -> clip_embeddings.npy  (512-d)       (~2 min CPU)
python analysis/cluster_clip.py         # -> cluster_report.md, contact sheets
python analysis/extract_style_stats.py  # -> styles_measured.json
python analysis/make_styles.py          # -> styles/*.json
```

The corpus itself is **not** included — it is third-party design work. Point the
scripts at your own folder of posters by editing `SRC` at the top of
`extract_features.py`.

## Rendering the examples

```bash
python tooling/render_all.py            # -> out/<style>_<n>.png at 2x
```

Needs Chrome or Chromium. Everything else is Python + Pillow.

---

## Credit

Corpus methodology inspired by the general practice of embedding-based visual
retrieval. Technique library informed by, and partly merged from, the
`experimental-poster-maker` skill — the canvas halftone, scale-contrast rule,
composition recipes and failure-mode list came from there and are clearly
better than the first draft of this skill.

All poster copy in `examples/` is original and fictional.

## Licence

MIT — see [LICENSE](LICENSE). No corpus images are redistributed.
