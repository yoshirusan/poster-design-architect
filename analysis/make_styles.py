#!/usr/bin/env python3
"""
Phase 3 - emit styles/<slug>.json design-token files.

Every number is either
  (a) taken from analysis/styles_measured.json (corpus-derived), or
  (b) a construction rule derived from that measurement, stated in cqw so a
      poster rescales by changing nothing but its own width.

All sizes are expressed in `cqw` = 1% of the sheet's inline size. A poster
authored in cqw is resolution-independent: 1080 px or 400 mm, same design.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "styles"
MEASURED = json.loads((HERE / "styles_measured.json").read_text(encoding="utf-8"))

HELV = '"Helvetica Neue", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, "SF Mono", Menlo, Consolas, monospace'
SERIF = 'Georgia, "Times New Roman", serif'

# ---------------------------------------------------------------------------
STYLES = [
  # ---------------------------------------------------------------- 1
  dict(
    slug="mono-brutalist", cluster=0,
    one_liner="Two inks, one axis, type as architecture. Nothing decorative survives.",
    use_when=["culture and arts programming", "manifestos and statements",
              "single-message campaigns", "gigs where the name is the design"],
    avoid_when=["readable multi-column copy", "product photography",
                "anything that needs warmth or softness"],
    geometry=dict(aspect="4:5", margin_cqw=[3.5, 5.5], grid=dict(cols=6, rows=9),
                  align="flush left, ragged right, never centred"),
    colour=dict(ground="#F2F2EE", ink="#0A0A0A",
                accent=["#A28F28"],
                accent_policy="zero accent, or exactly one. Never on body type.",
                max_colours=2, contrast_target=">= 14:1 ink-on-ground",
                forbidden=["gradient", "box-shadow", "rounded corner", "opacity < 1"]),
    type=dict(
      display=dict(stack=HELV, case="upper", weight=700,
                   size_cqw=[11, 15], leading=[0.82, 0.87], tracking=[-0.028, -0.018]),
      micro=dict(stack=HELV, case="upper", weight=700,
                 size_cqw=[0.95, 1.25], leading=[1.05, 1.18], tracking=[0, 0.01]),
      scale_ratio=13,
      max_chars=dict(display=38, micro=42),
      hierarchy="one voice at three sizes; no italics, no second family"),
    texture=dict(grain=dict(opacity=0.30, base_frequency=1.15, blend="multiply"),
                 halftone=None),
    mass=dict(whitespace_pct=[45, 58], centre_bias="high",
              rule="mass may total 45-58% of the sheet but must be split into 2-3 "
                   "blocks separated by a full line-height of void"),
    layouts=[
      dict(id="01", name="Stacked statement", note="3 blocks, ascending size, void at foot"),
      dict(id="02", name="Occlusion", note="solid discs eat the tail of long lines"),
      dict(id="03", name="Cropped word", note="one word oversized and cropped by the trim"),
    ],
    anti_patterns=["centred type", "any illustration", "two accents",
                   "curves other than a perfect circle", "decorative rules"],
    verification=["ink coverage 42-55%", "exactly 2 ink values",
                  "no element smaller than 0.9cqw except hairline rules",
                  "display leading < 0.88em"],
  ),
  # ---------------------------------------------------------------- 2
  dict(
    slug="risograph-overprint", cluster=1,
    one_liner="Three flat inks multiplied on cheap stock. Density over air, colour over contrast.",
    use_when=["club and festival line-ups", "record and book launches",
              "small-press and zine culture", "anything with lots of facts to carry"],
    avoid_when=["luxury or clinical brands", "dark or photographic imagery",
                "a single clear message"],
    geometry=dict(aspect="4:5", margin_cqw=[3, 4.5], grid=dict(cols=12, rows=14),
                  align="multi-column, everything on the 12-grid"),
    colour=dict(ground="#E6E4DF", ink="#151515",
                accent=["#DB533E", "#4B637C", "#BEB482"],
                accent_policy="2-3 accents, always via mix-blend-mode: multiply; "
                              "overlaps must produce a fourth colour",
                max_colours=4, contrast_target="2.2:1 - 3.2:1 (deliberately low)",
                forbidden=["gradient", "drop shadow", "photographic realism",
                           "a palette that only has one ink"]),
    type=dict(
      display=dict(stack=HELV, case="upper", weight=700,
                   size_cqw=[6, 9], leading=[0.9, 0.96], tracking=[-0.015, 0]),
      micro=dict(stack=HELV, case="upper", weight=700,
                 size_cqw=[1.0, 1.35], leading=[1.1, 1.25], tracking=[0, 0.02]),
      scale_ratio=7,
      max_chars=dict(display=28, micro=34),
      hierarchy="no more than 2x between biggest and next; density is the point"),
    texture=dict(grain=dict(opacity=0.45, base_frequency=0.95, blend="multiply"),
                 misregistration_cqw=0.18,
                 overprint="screen + multiply plates offset by 0.15-0.25cqw"),
    mass=dict(whitespace_pct=[30, 40], centre_bias="flat",
              rule="the densest style in the corpus - cover 60-70% of the sheet"),
    layouts=[
      dict(id="01", name="Column grid + colour fields", note="3-4 columns, tinted blocks behind"),
      dict(id="02", name="Poster in poster", note="a second framed sheet on top of the first"),
      dict(id="03", name="Dense block + one form", note="a wall of type, one flat shape over it"),
    ],
    anti_patterns=["centred single message", "pure white ground",
                   "fewer than 2 inks", "thin weights below 600"],
    verification=["at least 2 overlapping multiply plates",
                  "no area of flat untouched ground > 30%",
                  "letterforms do not collide", "grain visible at 100%"],
  ),
  # ---------------------------------------------------------------- 3
  dict(
    slug="swiss-grid", cluster=3,
    one_liner="One grid, one accent, one hierarchy. Information as the ornament.",
    use_when=["exhibitions and museums", "lectures and symposia",
              "architecture and design studios", "institutional reports"],
    avoid_when=["playful consumer launches", "anything needing texture or mood",
                "posters with fewer than 8 words"],
    geometry=dict(aspect="1:1", margin_cqw=[5, 7], grid=dict(cols=12, rows=12),
                  align="flush left, rag right; baseline-locked"),
    colour=dict(ground="#F0F0EF", ink="#040506",
                accent=["#3F759C", "#C89CB4", "#EE8630"],
                accent_policy="pick exactly one; use it on <= 8% of the sheet",
                max_colours=3, contrast_target=">= 12:1 ink-on-ground",
                forbidden=["gradient", "texture", "more than one accent", "centred text"]),
    type=dict(
      display=dict(stack=HELV, case="sentence", weight=700,
                   size_cqw=[5, 8], leading=[0.95, 1.02], tracking=[-0.02, -0.008]),
      micro=dict(stack=HELV, case="sentence", weight=400,
                 size_cqw=[0.85, 1.1], leading=[1.25, 1.45], tracking=[0, 0.01]),
      scale_ratio=8,
      max_chars=dict(display=34, micro=48),
      hierarchy="heading / subhead / caption / folio - four steps, always all four"),
    texture=dict(grain=dict(opacity=0.14, base_frequency=1.2, blend="multiply"), halftone=None),
    mass=dict(whitespace_pct=[44, 54], centre_bias="centre",
              rule="one dominant field, everything else subordinate; "
                   "the accent must never sit on the optical centre"),
    layouts=[
      dict(id="01", name="Colour field + type block", note="one full-bleed block, type on the grid"),
      dict(id="02", name="Rule-line hierarchy", note="hairlines separate four type sizes"),
      dict(id="03", name="Asymmetric split", note="6/6 column split with a hard vertical edge"),
    ],
    anti_patterns=["centred composition", "decorative type", "two accents",
                   "rotated text", "drop caps"],
    verification=["every element snaps to a column",
                  "exactly 4 type sizes", "accent area <= 8%",
                  "no line wider than 48 characters"],
  ),
  # ---------------------------------------------------------------- 4
  dict(
    slug="vibrant-graphic", cluster=4,
    one_liner="Loud flat colour, one oversized graphic, type doing the shouting.",
    use_when=["music and club nights", "youth product launches",
              "streetwear and sport", "anything that must win a feed"],
    avoid_when=["institutional or legal content", "dense copy", "quiet luxury"],
    geometry=dict(aspect="4:5", margin_cqw=[3, 5], grid=dict(cols=8, rows=10),
                  align="mixed - hard blocks, one optical centre"),
    colour=dict(ground="#E8E8E7", ink="#0A0A0B",
                accent=["#E05133", "#366BBC", "#CB999A"],
                accent_policy="2-3 accents at full saturation, used as area not as type colour",
                max_colours=4, contrast_target="4:1 - 6:1",
                forbidden=["muted palette", "grey mid-tones as a main colour"]),
    type=dict(
      display=dict(stack=HELV, case="upper", weight=700,
                   size_cqw=[8, 12], leading=[0.85, 0.92], tracking=[-0.03, -0.018]),
      micro=dict(stack=HELV, case="upper", weight=700,
                 size_cqw=[1.0, 1.4], leading=[1.1, 1.25], tracking=[0, 0.015]),
      scale_ratio=9,
      max_chars=dict(display=26, micro=32),
      hierarchy="one hero graphic, one hero word, a caption band"),
    texture=dict(grain=dict(opacity=0.22, base_frequency=1.1, blend="multiply"),
                 halftone=dict(enabled=False)),
    mass=dict(whitespace_pct=[40, 50], centre_bias="centre",
              rule="one graphic must occupy >= 35% of the sheet as a single mass"),
    layouts=[
      dict(id="01", name="Modular blocks", note="4-up colour blocks, type straddling seams"),
      dict(id="02", name="Repeat motif", note="a shape tiled edge to edge at one scale"),
      dict(id="03", name="Hero form", note="one huge shape, type wrapped around it"),
    ],
    anti_patterns=["centred small type over a photo", "more than 3 accents",
                   "thin strokes", "large empty voids"],
    verification=["largest graphic >= 35% of sheet",
                  "no accent used for body copy", "type never overlaps another type run"],
  ),
  # ---------------------------------------------------------------- 5
  dict(
    slug="halftone-type-lab", cluster=5,
    one_liner="Monochrome type pushed through a screen until it becomes texture.",
    use_when=["experimental music and sound art", "type and typography exhibitions",
              "tech and research conferences", "design studio self-promotion"],
    avoid_when=["consumer retail", "multi-message campaigns", "anything photographic"],
    geometry=dict(aspect="1:1", margin_cqw=[4, 6], grid=dict(cols=6, rows=6),
                  align="centred or symmetric - the only style where this is allowed"),
    colour=dict(ground="#ECECEC", ink="#050606",
                accent=["#D54C34"],
                accent_policy="one accent, < 4% of the sheet, usually a single glyph or rule",
                max_colours=2, contrast_target=">= 7:1",
                forbidden=["more than 2 hues", "flat fills larger than 10%"]),
    type=dict(
      display=dict(stack=HELV, case="upper", weight=700,
                   size_cqw=[14, 22], leading=[0.78, 0.86], tracking=[-0.04, -0.025]),
      micro=dict(stack=MONO, case="upper", weight=400,
                 size_cqw=[0.8, 1.05], leading=[1.1, 1.3], tracking=[0.02, 0.06]),
      scale_ratio=18,
      max_chars=dict(display=12, micro=40),
      hierarchy="one enormous + one tiny; nothing in between"),
    texture=dict(
      grain=dict(opacity=0.35, base_frequency=1.2, blend="multiply"),
      halftone=dict(enabled=True,
                    recipe="repeating-radial-gradient dot grid at 0.55cqw pitch, "
                           "dot radius 0.16-0.30cqw, dot colour = ink"),
      distortion="feTurbulence + feDisplacementMap, scale 0.4-1.2cqw"),
    mass=dict(whitespace_pct=[46, 58], centre_bias="centre",
              rule="the display mass IS the texture; keep micro type to < 12% of area"),
    layouts=[
      dict(id="01", name="Warped word", note="one word, displaced, micro caps at the foot"),
      dict(id="02", name="Halftone ramp", note="type dissolving into a dot gradient"),
      dict(id="03", name="Fragmented grid", note="letterforms cut into a matrix of cells"),
    ],
    anti_patterns=["full-colour imagery", "clean vector illustration",
                   "more than one accent hue", "body copy below 0.8cqw"],
    verification=["display word >= 14cqw", "dot pitch uniform across the sheet",
                  "monochrome except one accent", "no anti-aliased soft edges"],
  ),
  # ---------------------------------------------------------------- 6
  dict(
    slug="chromatic-experimental", cluster=6,
    one_liner="Centred, symmetrical, and lit from inside. Colour as material.",
    use_when=["album and EP art", "tech and gaming launches",
              "nightlife and immersive events", "anything with a 3D or liquid motif"],
    avoid_when=["documentation and wayfinding", "print-only budgets",
                "audiences that need fast legibility"],
    geometry=dict(aspect="1:1", margin_cqw=[4, 6], grid=dict(cols=4, rows=4),
                  align="centred, symmetrical - symmetry is a hard rule"),
    colour=dict(ground="#08090A", ink="#ECECEA",
                accent=["#D35338", "#E0BC65", "#2C716E", "#7A4FA8"],
                accent_policy="2-3 chromatic stops in a gradient; black is the ground",
                max_colours=5, contrast_target=">= 6:1 for any type",
                forbidden=["paper ground", "flat single-colour fills only",
                           "warm cream stock"]),
    type=dict(
      display=dict(stack=HELV, case="upper", weight=700,
                   size_cqw=[10, 16], leading=[0.85, 0.92], tracking=[-0.03, -0.015]),
      micro=dict(stack=MONO, case="upper", weight=400,
                 size_cqw=[0.8, 1.0], leading=[1.15, 1.3], tracking=[0.02, 0.05]),
      scale_ratio=12,
      max_chars=dict(display=14, micro=38),
      hierarchy="a single centred mark, a strapline, a machine-like caption block"),
    texture=dict(
      grain=dict(opacity=0.28, base_frequency=1.3, blend="overlay"),
      gradient="conic + radial, 2-3 stops, no more",
      aberration="text-shadow ±0.12cqw in two chromatic hues",
      specular="one linear highlight at 105-125deg, white at 0.10-0.18 alpha"),
    mass=dict(whitespace_pct=[44, 55], centre_bias="very high (centre 0.72)",
              rule="mass must be radially centred; edges stay dark and empty"),
    layouts=[
      dict(id="01", name="Centred mark", note="chrome wordmark, radial glow, caption band"),
      dict(id="02", name="Aperture", note="concentric rings, type cut through them"),
      dict(id="03", name="Glitch bands", note="horizontal slices offset by a few cqw"),
    ],
    anti_patterns=["paper or cream ground", "off-centre composition",
                   "four or more gradient stops", "serif type"],
    verification=["composition is mirror-symmetric within 2cqw",
                  "background value <= 12%", "exactly one highlight direction"],
  ),
  # ---------------------------------------------------------------- 7
  dict(
    slug="grunge-collage", cluster=7,
    one_liner="Damaged surfaces, torn edges, ink that has been photocopied too often.",
    use_when=["punk, hardcore and noise", "underground film",
              "protest and activism", "zine and print-fair promotion"],
    avoid_when=["corporate or medical", "clean product photography",
                "audiences needing high legibility"],
    geometry=dict(aspect="4:5", margin_cqw=[2, 5], grid=dict(cols=6, rows=8),
                  align="deliberately off-grid; nothing may align perfectly"),
    colour=dict(ground="#EEEEED", ink="#08080A",
                accent=["#D5876B", "#3C71C1"],
                accent_policy="1-2 accents used as damaged patches, not as type colour",
                max_colours=3, contrast_target="3.5:1 - 5.5:1",
                forbidden=["gradient that looks digital", "crisp vector edges",
                           "more than 3 colours"]),
    type=dict(
      display=dict(stack=HELV, case="upper", weight=700,
                   size_cqw=[9, 14], leading=[0.84, 0.92], tracking=[-0.03, -0.01]),
      micro=dict(stack=MONO, case="upper", weight=400,
                 size_cqw=[0.9, 1.2], leading=[1.05, 1.2], tracking=[0.01, 0.04]),
      scale_ratio=10,
      max_chars=dict(display=22, micro=30),
      hierarchy="one heavy word, one long thin line, one caption"),
    texture=dict(
      grain=dict(opacity=0.55, base_frequency=0.75, blend="multiply"),
      distress="feTurbulence displacement + a second coarse turbulence as a mask",
      scanlines="repeating-linear-gradient 1px ink at 8-14% alpha, 0.35cqw pitch",
      halftone=dict(enabled=True, pitch_cqw=0.5, radius_cqw=0.2)),
    mass=dict(whitespace_pct=[40, 52], centre_bias="flat",
              rule="damage must read as texture, never as a gradient"),
    layouts=[
      dict(id="01", name="Duotone block + torn type", note="one distressed field, type overlapping"),
      dict(id="02", name="Scan column", note="a vertical strip of degraded copy"),
      dict(id="03", name="Diagonal collage", note="three patches rotated off-axis"),
    ],
    anti_patterns=["perfect alignment", "pastel palettes", "clean white ground",
                   "a single undamaged element"],
    verification=["every field carries visible texture",
                  "at least one element breaks the grid",
                  "no pure #FFFFFF anywhere"],
  ),
  # ---------------------------------------------------------------- 8
  dict(
    slug="neo-swiss-geometric", cluster=8,
    one_liner="Flat geometry on warm stock. The airiest style in the corpus.",
    use_when=["architectural practice", "gallery and museum programming",
              "editorial and publishing", "cultural festivals"],
    avoid_when=["high-energy consumer launches", "photographic products",
                "posters that must shout in a feed"],
    geometry=dict(aspect="4:5", margin_cqw=[6, 9], grid=dict(cols=6, rows=6),
                  align="flush left or optically centred; generous margins"),
    colour=dict(ground="#E9E7E4", ink="#151613",
                accent=["#EDC02F", "#D43123", "#667D9F"],
                accent_policy="1-2 accents as pure flat area; often just one",
                max_colours=3, contrast_target="3.4:1 - 4.5:1",
                forbidden=["texture", "gradient", "distressed edges"]),
    type=dict(
      display=dict(stack=HELV, case="upper", weight=700,
                   size_cqw=[4, 7], leading=[1.0, 1.1], tracking=[-0.01, 0.02]),
      micro=dict(stack=HELV, case="upper", weight=400,
                 size_cqw=[0.7, 0.95], leading=[1.3, 1.55], tracking=[0.02, 0.08]),
      scale_ratio=6,
      max_chars=dict(display=30, micro=44),
      hierarchy="small display, generous leading, micro caps as ornament"),
    texture=dict(grain=dict(opacity=0.10, base_frequency=1.25, blend="multiply"), halftone=None),
    mass=dict(whitespace_pct=[50, 60], centre_bias="centre 0.55 (least biased)",
              rule="the airiest style - at least half the sheet is bare stock"),
    layouts=[
      dict(id="01", name="Geometry + micro caps", note="two flat forms, all type at 0.8cqw"),
      dict(id="02", name="Arc composition", note="circles and arcs, one cropped by the trim"),
      dict(id="03", name="Offset blocks", note="two rectangles refusing to align"),
    ],
    anti_patterns=["texture", "grain above 0.12", "loud display type",
                   "more than 2 accents"],
    verification=["bare ground >= 50%", "no element with visible noise",
                  "type never exceeds 7cqw", "accent count <= 2"],
  ),
  # ---------------------------------------------------------------- 9
  dict(
    slug="system-microtype", cluster=9,
    one_liner="Everything is small, except one thing that is enormous.",
    use_when=["research and academic posters", "design systems documentation",
              "opinion and essay posters", "data and policy communication"],
    avoid_when=["event promotion", "anything that must be read at distance"],
    geometry=dict(aspect="1:1", margin_cqw=[4, 6], grid=dict(cols=12, rows=12),
                  align="justified columns plus one flush-left hero"),
    colour=dict(ground="#EEEEED", ink="#090A0A",
                accent=["#DF4E2E"],
                accent_policy="a single accent, typically one word or one rule",
                max_colours=2, contrast_target=">= 10:1",
                forbidden=["imagery", "large colour fields", "centred composition"]),
    type=dict(
      display=dict(stack=HELV, case="upper", weight=700,
                   size_cqw=[9, 15], leading=[0.82, 0.9], tracking=[-0.035, -0.02]),
      micro=dict(stack=HELV, case="upper", weight=400,
                 size_cqw=[0.6, 0.85], leading=[1.15, 1.35], tracking=[0, 0.02]),
      scale_ratio=20,
      max_chars=dict(display=16, micro=38),
      hierarchy="one hero word plus 3-6 justified micro columns"),
    texture=dict(grain=dict(opacity=0.16, base_frequency=1.2, blend="multiply"), halftone=None),
    mass=dict(whitespace_pct=[44, 56], centre_bias="centre",
              rule="micro type must occupy a recognisable rectangular block, "
                   "never fill the sheet"),
    layouts=[
      dict(id="01", name="Hero word + columns", note="huge word, 3 justified micro columns"),
      dict(id="02", name="Rule table", note="hairlines, dates, a single statement"),
      dict(id="03", name="Corner spine", note="micro type hugging two edges, void elsewhere"),
    ],
    anti_patterns=["images", "colour fields", "centred type",
                   "any type above 16cqw", "rounded forms"],
    verification=["micro type runs justified with no orphan line",
                  "exactly one display size", "micro block width 18-30cqw",
                  "rules are 1px at any scale"],
  ),
  # ---------------------------------------------------------------- 10
  dict(
    slug="flat-illustration", cluster=11,
    one_liner="A drawn subject, held by a warm ground and a small block of type.",
    use_when=["books and publishing", "food, drink and hospitality",
              "theatre and dance", "gallery programming with a human subject"],
    avoid_when=["industrial or technical content", "data-heavy posters",
                "anything requiring speed of reading"],
    geometry=dict(aspect="4:5", margin_cqw=[6, 9], grid=dict(cols=6, rows=8),
                  align="optically centred subject, type anchored to one corner"),
    colour=dict(ground="#E9EAE5", ink="#0A0B0C",
                accent=["#D6B68A", "#47696B", "#D5513A"],
                accent_policy="2-3 accents inside the illustration only; type stays ink",
                max_colours=4, contrast_target="3.5:1 - 4.5:1",
                forbidden=["photographic realism", "gradient", "hard geometric type"]),
    type=dict(
      display=dict(stack=HELV, case="upper", weight=700,
                   size_cqw=[3.5, 6], leading=[1.0, 1.1], tracking=[-0.01, 0.01]),
      micro=dict(stack=HELV, case="upper", weight=400,
                 size_cqw=[0.75, 1.0], leading=[1.3, 1.5], tracking=[0.02, 0.06]),
      scale_ratio=5,
      max_chars=dict(display=24, micro=40),
      hierarchy="small display, illustration does the talking"),
    texture=dict(grain=dict(opacity=0.14, base_frequency=1.2, blend="multiply"),
                 halftone=dict(enabled=False),
                 edge="shapes are filled flat with a 0 crisp stroke; no shadows"),
    mass=dict(whitespace_pct=[47, 56], centre_bias="centre 0.64",
              rule="the illustration is a single mass of 30-45% of the sheet"),
    layouts=[
      dict(id="01", name="Centred subject", note="drawn form centred, type above and below"),
      dict(id="02", name="Full-bleed character", note="subject cropped by the trim, title plate"),
      dict(id="03", name="Botanical frame", note="foliage anchoring type to the edge"),
    ],
    anti_patterns=["gradients", "realistic shading", "hard-edged geometric type",
                   "photographic texture", "more than 3 illustration colours"],
    verification=["illustration occupies 30-45% of the sheet",
                  "no gradient anywhere", "type block sits in one corner only"],
  ),
]



# ---------------------------------------------------------------------------
# post-process: tighten micro leading (corpus micro type is set at 1.05-1.18,
# not 1.3+) and attach the matrix-type parameters where the style allows it.
MATRIX = {
  "mono-brutalist":        None,
  "risograph-overprint":   dict(enabled=True,  scale_cqw=[10, 16], cell_margin_pct=9,  shape="dot"),
  "swiss-grid":            None,
  "vibrant-graphic":       dict(enabled=True,  scale_cqw=[14, 20], cell_margin_pct=4,  shape="square"),
  "halftone-type-lab":     dict(enabled=True,  scale_cqw=[18, 26], cell_margin_pct=14, shape="dot"),
  "chromatic-experimental":dict(enabled=True,  scale_cqw=[10, 15], cell_margin_pct=7,  shape="dot"),
  "grunge-collage":        None,
  "neo-swiss-geometric":   dict(enabled=True,  scale_cqw=[3, 5],   cell_margin_pct=12, shape="dot"),
  "system-microtype":      dict(enabled=True,  scale_cqw=[9, 14],  cell_margin_pct=11, shape="dot"),
  "flat-illustration":     None,
}
MATERIAL = dict(
  on_cell="solid ink",
  variation=["%9 == 0 -> donut: radial-gradient(paper 0 28%, ink 31%)",
             "%6 == 0 -> specular split: linear-gradient(ang, ink 49%, #9a9a98 51%, ink)",
             "%23 == 0 -> single accent cell"],
  off_cell="rgba(ink,.22) at scale(.2)",
  rule="every cell is drawn; off-cells are ghosted, never omitted",
)


def postprocess(doc: dict) -> dict:
    doc["type"]["micro"]["leading"] = [1.05, 1.18]
    doc["type"]["micro"]["rule"] = ("uppercase micro type is set tight — 1.05-1.18 "
                                    "leading, never 1.3+. Loose micro leading is the "
                                    "single fastest way to make a poster look like a wireframe.")
    m = MATRIX.get(doc["slug"])
    doc["matrix_type"] = (dict(m, material=MATERIAL) if m
                          else {"enabled": False,
                                "reason": "this style is built on continuous letterforms; "
                                          "a bitmap mark would contradict it"})
    return doc

def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for spec in STYLES:
        m = MEASURED[spec["slug"]]
        doc = {
            "slug": spec["slug"],
            "name": m["name"],
            "cluster": spec["cluster"],
            "corpus_n": m["n"],
            "one_liner": spec["one_liner"],
            "use_when": spec["use_when"],
            "avoid_when": spec["avoid_when"],
            "measured": {
                "whitespace_pct": m["whitespace_pct"],
                "colours_median": m["colours_median"],
                "contrast_median": m["contrast_median"],
                "sat_p90_median": m["sat_p90_median"],
                "mono_pct": m["mono_pct"],
                "light_ground_pct": m["light_ground_pct"],
                "edge_density": m["edge_density"],
                "texture": m["texture"],
                "symmetry": {"h": m["sym_h"], "v": m["sym_v"]},
                "aspect": m["aspect"],
                "mass_zone": m["mass_zone"],
                "corpus_palette": m["palette"],
                "corpus_accents": m["accents"],
                "mass_grid_5x7": m["mass_grid"],
            },
            "geometry": spec["geometry"],
            "colour": spec["colour"],
            "type": spec["type"],
            "texture": spec["texture"],
            "mass": spec["mass"],
            "layouts": spec["layouts"],
            "anti_patterns": spec["anti_patterns"],
            "verification": spec["verification"],
            "provenance": m["provenance"][:8],
        }
        doc = postprocess(doc)
        (OUT / f"{spec['slug']}.json").write_text(
            json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"  styles/{spec['slug']}.json")
    (OUT / "index.json").write_text(json.dumps(
        {s["slug"]: MEASURED[s["slug"]]["name"] for s in STYLES}, indent=2), encoding="utf-8")
    print(f"\n{len(STYLES)} styles -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
