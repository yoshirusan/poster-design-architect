# Technique library

Every snippet is self-contained and tested in Chromium. Parameters are given as
ranges with the visual effect of each end, because "adjust to taste" is not an
instruction.

**Rule of restraint.** A weak poster uses twelve techniques at medium volume. A
strong one uses **one hero at huge scale, two or three supporting, and very
precise micro-typography around it.** If you delete a technique and the poster
gets better, you should have deleted it.

---

## 0 · The two rules that decide whether it looks designed

### Scale contrast
- The largest element must be **≥ 40 % of poster height** or **≥ 90 % of width**.
- The smallest text is **9–11 px** at 1080 px canvas width (≈ 0.85–1.0 cqw).
- **Nothing in between.** 20–28 px body filler is what makes a poster look like a
  slide deck. You want a 12:1 ratio between the two ends, minimum.

### Accent budget
- Accent colour ≤ **20 %** of the sheet.
- Ink ≥ **25 %**.
- Paper (or ground) ≥ **25 %** — this is the void, and it is a design element.

Both are measurable. Do not eyeball them; the style JSON has the target range.

---

## 1 · Canvas halftone — the highest-value primitive

A true halftone has **variable dot size**, not a uniform dot grid. A uniform grid
reads as vector; a real screen reads as print. This is the difference between
"designed on a computer" and "came off a press".

```html
<canvas id="ht" width="1080" height="620"
        style="position:absolute;left:0;top:0"></canvas>
<script>
function halftone(canvas, drawSource, o = {}) {
  const { pitch = 12, ink = '#111113', angle = 45, maxR = 0.75, blur = 18 } = o;
  const w = canvas.width, h = canvas.height;

  // 1. draw the source BLACK ON WHITE into an offscreen canvas
  const src = document.createElement('canvas');
  src.width = w; src.height = h;
  const s = src.getContext('2d');
  s.fillStyle = '#fff'; s.fillRect(0, 0, w, h);
  s.filter = `blur(${blur}px)`;          // blur == the soft falloff of each dot
  drawSource(s, w, h);
  s.filter = 'none';
  const d = s.getImageData(0, 0, w, h).data;

  // 2. walk a rotated lattice, size each dot by local luminance
  const c = canvas.getContext('2d');
  c.clearRect(0, 0, w, h);
  c.fillStyle = ink;
  const a = angle * Math.PI / 180, cs = Math.cos(a), sn = Math.sin(a);
  const diag = Math.hypot(w, h);
  for (let u = -diag; u < diag; u += pitch) {
    for (let v = -diag; v < diag; v += pitch) {
      const x = w / 2 + u * cs - v * sn;
      const y = h / 2 + u * sn + v * cs;
      if (x < 0 || y < 0 || x >= w || y >= h) continue;
      const i = (Math.floor(y) * w + Math.floor(x)) * 4;
      const lum = (d[i] + d[i + 1] + d[i + 2]) / 765;
      const r = (1 - lum) * pitch * maxR;
      if (r > 0.4) { c.beginPath(); c.arc(x, y, r, 0, 6.2832); c.fill(); }
    }
  }
}

// use it once fonts are ready
document.fonts.ready.then(() => {
  halftone(document.getElementById('ht'), (s, w, h) => {
    s.fillStyle = '#000';
    s.font = '900 640px "Helvetica Neue", Arial Black, Arial, sans-serif';
    s.fillText('HALF', -40, 520);          // negative x = intentional bleed
  }, { pitch: 11, blur: 22 });
});
</script>
```

**Tuning table**

| parameter | value | effect |
| --- | --- | --- |
| `pitch` | 7–9 | fine print screen |
| `pitch` | 14–20 | chunky pop-art / Warhol |
| `blur` | 0 | hard binary dots |
| `blur` | 25+ | fuzzy smoke, near-gradient |
| `angle` | 45 | classic single-colour screen |
| `angle` | 15 / 75 | two overlapping plates = CMYK feel |
| `maxR` | 0.9+ | dots merge into solid tone |

Draw anything as the source: text, circles, bars (`s.fillRect`), a radial
gradient. Bars give the "vertical halftone strip" look. Always **black on white**.


## 1b · Multi-ink halftone separation (riso / CMYK)

Run the halftone **once per ink**, each at its own screen angle, composited with
`multiply` onto the same canvas. That is a real print separation: where two
plates overlap you get a third colour for free, and the moiré between angles is
the riso grain.

```js
function sep(canvas, plates, o = {}) {
  const { paper = '#f3efe6', pitch = 11, blur = 18, maxR = .82 } = o;
  const w = canvas.width, h = canvas.height;
  const ctx = canvas.getContext('2d');
  ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = paper; ctx.fillRect(0, 0, w, h);
  ctx.globalCompositeOperation = 'multiply';   // every plate multiplies

  for (const { draw, ink, angle = 45 } of plates) {
    const src = document.createElement('canvas');
    src.width = w; src.height = h;
    const s = src.getContext('2d');
    s.fillStyle = '#fff'; s.fillRect(0, 0, w, h);
    s.filter = `blur(${blur}px)`;
    draw(s, w, h);                              // MUST be black on white
    s.filter = 'none';
    const d = s.getImageData(0, 0, w, h).data;

    ctx.fillStyle = ink;
    const a = angle * Math.PI / 180, cs = Math.cos(a), sn = Math.sin(a);
    const diag = Math.hypot(w, h);
    for (let u = -diag; u < diag; u += pitch) {
      for (let v = -diag; v < diag; v += pitch) {
        const x = w / 2 + u * cs - v * sn;
        const y = h / 2 + u * sn + v * cs;
        if (x < 0 || y < 0 || x >= w || y >= h) continue;
        const i = (Math.floor(y) * w + Math.floor(x)) * 4;
        const lum = (d[i] + d[i + 1] + d[i + 2]) / 765;
        const r = (1 - lum) * pitch * maxR;
        if (r > .4) { ctx.beginPath(); ctx.arc(x, y, r, 0, 6.2832); ctx.fill(); }
      }
    }
  }
}
```

```js
sep(document.getElementById('hero'), [
  { ink: '#ff2f92', angle: 15, draw: (s, w, h) => { s.fillStyle = '#000';
      s.font = '900 420px Inter Tight, Arial'; s.fillText('LOOP', 40, 430); } },
  { ink: '#2f3cff', angle: 45, draw: (s, w, h) => { s.fillStyle = '#000';
      s.font = '900 420px Inter Tight, Arial'; s.fillText('LOOP', 58, 442); } },
  { ink: '#15131a', angle: 75, draw: (s, w, h) => {
      const g = s.createRadialGradient(w/2, h/2, 40, w/2, h/2, h);
      g.addColorStop(0, '#000'); g.addColorStop(1, '#fff');
      s.fillStyle = g; s.fillRect(0, 0, w, h); } },
]);
```

**Angle discipline.** 15 / 45 / 75 is the classic three-plate set — far enough
apart that the moiré reads as texture, close enough that it does not alias. Never
give two plates the same angle; they will just sum into a flat tint.

**Plate design.** Do not feed the same source to every ink — that produces a
muddy single-colour image. Give each plate a *different* job: type, an offset
copy of the type, a radial wash, a shape. That is how a real separation works.

## 1c · Circular sticker / ring text

`textPath` plus `textLength` gives exact-fit ring text. Rotate the whole sticker
and it stops looking like a diagram.

```html
<svg style="position:absolute;left:68.7cqw;top:26.7cqw;transform:rotate(-14deg)"
     width="26.9cqw" height="26.9cqw" viewBox="0 0 290 290">
  <defs><path id="ring" d="M145,145 m-108,0 a108,108 0 1,1 216,0 a108,108 0 1,1 -216,0"/></defs>
  <circle cx="145" cy="145" r="140" fill="#15131a"/>
  <text font-family="Helvetica Neue,Arial" font-size="23" font-weight="800"
        fill="#ffe600" letter-spacing="2">
    <textPath href="#ring" textLength="670" lengthAdjust="spacing">
      NOBODY ASKED • IT DID IT ANYWAY • NOBODY ASKED • IT DID IT ANYWAY •
    </textPath>
  </text>
  <circle cx="145" cy="145" r="62" fill="#ff2f92"/>
  <text x="145" y="164" text-anchor="middle" font-size="62" font-weight="800"
        fill="#15131a" letter-spacing="-3">02</text>
</svg>
```

`textLength` must be ≈ `2 × π × radius` (here `2π × 108 ≈ 679`, set 670 so the
repeat closes). If the text overlaps at the seam, reduce `textLength`; if it
leaves a gap, increase it. `lengthAdjust="spacing"` only moves the spaces, so the
letterforms stay undistorted.

## 1d · Annotation overlay (instrument layer)

A reticle and a mono callout make the poster read like a readout rather than a
layout. Cheap, and it converts decoration into *measurement* — which makes the
rest of the sheet feel deliberate.

```html
<svg style="position:absolute;inset:0;pointer-events:none"
     viewBox="0 0 1080 1350" width="100%" height="100%">
  <g stroke="#15131a" stroke-width="1.2" fill="none">
    <circle cx="212" cy="262" r="34"/>
    <path d="M212 212V312M162 262H262"/>
  </g>
  <text x="256" y="236" font-family="ui-monospace,monospace" font-size="10"
        fill="#15131a">OBJ.01 / TARGET LOCKED</text>
</svg>
```

Rules: hairlines only (1–1.4), one reticle per poster, mono caption at 10 px,
never more than two callouts. A diagram full of reticles is a surveillance
manual, not a poster.

## 2 · CSS halftone (no JS) — for scales and small fields

Only valid when you *want* a uniform grid — a density scale, a tint block.

```css
.dots{
  background:radial-gradient(circle at 50% 50%,
              var(--ink) var(--r), transparent calc(var(--r) + .6px));
  background-size:.8cqw .8cqw;
}
```
Five steps with `--r: .7px / 1.4px / 2.1px / 2.8px / 3.4px` reads as a ramp.
**Make it mean something** — a level, a rank, a percentage. A ramp that encodes
nothing is wallpaper.

## 3 · Dot-matrix type

See `matrix-type.md` for the full 5×7 font and the generator. The one rule that
breaks it: **`grid-template-columns` must equal `letters * 6 − 1`.** Get that wrong
and the letterforms shear.

## 4 · Risograph misregistration

Two or three copies of the same mark, offset 6–14 px, `mix-blend-mode: multiply`.
The overlap colour is free — that *is* the style.

```css
.riso{position:absolute;font-weight:900;text-transform:uppercase;
      line-height:.8;letter-spacing:-.05em;mix-blend-mode:multiply}
```
```html
<div class="riso" style="left:0;top:0;font-size:20cqw;color:#DB533E">RISO</div>
<div class="riso" style="left:1.2cqw;top:.9cqw;font-size:20cqw;color:#4B637C">RISO</div>
```
Needs a light ground behind. Works on shapes and canvas halftones too. More than
three plates goes muddy.

## 5 · Relief / displacement (paper wobble, torn edge)

```html
<svg width="0" height="0" aria-hidden="true" style="position:absolute">
  <filter id="wobble"><feTurbulence type="fractalNoise" baseFrequency=".035"
    numOctaves="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n"
    scale="6" xChannelSelector="R" yChannelSelector="G"/></filter>
  <filter id="torn"><feTurbulence type="fractalNoise" baseFrequency=".012 .06"
    numOctaves="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n"
    scale="14"/></filter>
</svg>
```
`scale` 4–8 = paper wobble. 12–20 = torn. Above ~20 it destroys legibility.

## 6 · RGB-split glitch

```css
.glitch::before,.glitch::after{content:attr(data-t);position:absolute;left:0;top:0;width:100%}
.glitch::before{color:#00e5ff;transform:translate(-.5cqw,0);
  clip-path:inset(0 0 55% 0);mix-blend-mode:multiply}
.glitch::after {color:#ff2bd6;transform:translate(.5cqw,0);
  clip-path:inset(50% 0 0 0);mix-blend-mode:multiply}
```
On a dark ground swap `multiply` for `screen`. One axis only — offsetting
vertically too reads as a mistake.

## 7 · ASCII density field

```js
let out = '';
const cols = 70, rows = 14, ramp = ' .:-=+*#%@';
for (let y = 0; y < rows; y++) {
  for (let x = 0; x < cols; x++) {
    const v = (Math.sin(x * .21) + Math.cos(y * .5 + x * .07) + Math.sin((x + y) * .13)) / 3 * .5 + .5;
    out += ramp[Math.floor(v * (ramp.length - 1))];
  }
  out += '\n';
}
document.getElementById('asc').textContent = out;
```
Set in mono at 9 px / 9 px line-height. Use as a band, a "data" block, or at 12 %
opacity behind the headline. Change the frequencies for different textures.

## 8 · Moiré / scanlines

```css
.scan{position:absolute;inset:0;pointer-events:none;mix-blend-mode:multiply;
  background:repeating-linear-gradient(0deg,rgba(8,8,10,.12) 0 1px,transparent 1px .36cqw)}
.moire{position:absolute;inset:0;transform:rotate(4deg) scale(1.2);
  background:repeating-linear-gradient(0deg,#111 0 2px,transparent 2px 6px);
  mix-blend-mode:multiply}
```
Rotate the second layer 1–6°. Full-poster scanlines at `opacity:.08` only.

## 9 · Outline marquee

```css
.marquee{font-size:11cqw;line-height:.85;font-weight:900;text-transform:uppercase;
  white-space:nowrap;color:transparent;-webkit-text-stroke:2px var(--ink)}
```
Interrupt one row with a solid word or a colour block for rhythm. Shift alternate
rows by half a word.

## 10 · Stretched / squashed type

```css
.tall{transform:scale(.6,2.4);transform-origin:left top}   /* ultra condensed */
.wide{transform:scale(2.5,.5);transform-origin:left top}   /* strip lettering  */
```
Decisive when the word is short (≤ 5 letters). Do not combine with negative
tracking — the scale already closes the gaps.

## 11 · Neon slab (ink spread)

```css
.slab{background:var(--accent);filter:blur(.5cqw)}          /* 5-9px at 1080 */
.slab-fade{background:linear-gradient(90deg,var(--accent) 0,var(--accent) 40%,
           transparent 100%);filter:blur(.9cqw)}
```
Bleed past the trim (`left:-3cqw; width:114cqw`) so the blur edge is not clipped.
**Blur fields, never type.** Text on top stays in ink.

## 12 · Scribble (hand-drawn trace)

```js
let seed = 7;
const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const pts = Array.from({ length: 9 }, () => [650 + rnd() * 380, 380 + rnd() * 260]);
let d = `M${pts[0]}`;
for (let i = 1; i < pts.length - 1; i++) {
  const mx = (pts[i][0] + pts[i+1][0]) / 2, my = (pts[i][1] + pts[i+1][1]) / 2;
  d += ` Q${pts[i][0]} ${pts[i][1]} ${mx} ${my}`;
}
```
2–3 paths, 1–2.5 px strokes, one in the accent crossing the hero. Seeded, so it
is reproducible. Scribbles are a whisper — thin strokes only.

## 13 · QR / barcode (decor, not scannable)

21×21 grid with real finder geometry. Always caption it ("scan to …", "no. 01") —
the caption is what makes it feel intentional rather than a placeholder.

```html
<div id="qr" style="display:grid;grid-template-columns:repeat(21,1fr);width:100%;height:100%"></div>
```

## 14 · Registration marks

Grey `#8d8d8a` 14×14 squares in tight **staggered clusters of 2–4**, plus crop
marks. Two clusters maximum, placed near a text block. Four corners reads as a
mock-up, not a print.

## 15 · Paper grain (always last, always top)

```css
.grain{position:absolute;inset:0;z-index:50;pointer-events:none;
  mix-blend-mode:multiply;opacity:.45;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' \
width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' \
baseFrequency='.85' numOctaves='4' stitchTiles='stitch'/><feColorMatrix type='saturate' \
values='0'/><feComponentTransfer><feFuncA type='linear' slope='.3'/></feComponentTransfer>\
</filter><rect width='200' height='200' filter='url(%23n)'/></svg>");
  background-size:200px 200px}
```
`baseFrequency` .7 = photocopier, 1.15 = paper, 1.6 = almost invisible.
Opacity .35–.7. Higher = more photocopied.

## 16 · Overlap discs

Solid ink circles placed so they **cover part of the headline**. Place them after
the type in the DOM. A knockout monogram inside the disc is painted in the
*ground* colour, not white — then it vanishes where it crosses onto paper and
carves the disc's silhouette.

## 17 · More one-liners

- **Target rings:** `repeating-radial-gradient(circle,#111 0 3px,transparent 3px 12px)`
- **Fold lines:** full-size 1px `linear-gradient(90deg,transparent 49.8%,rgba(0,0,0,.12) 50%,transparent 50.2%)`
- **Knockout on a busy field:** `mix-blend-mode:difference` with paper-coloured text
- **Giant crop:** `font-size:100cqw; left:-12cqw` so only ~70 % of the word shows
- **Grid of crosses:** two 1px linear-gradients at `background-size:2.4cqw 2.4cqw`
- **Pixelated block:** draw 24×30 random pixels to a canvas, scale up with `image-rendering:pixelated`

---

## Failure modes (these are the ones that actually happen)

1. **Everything medium.** Pick one thing and make it 5× bigger.
2. **Too many techniques.** Delete the weakest two.
3. **Dot-matrix sheared.** `grid-template-columns` ≠ `letters * 6 − 1`.
4. **Halftone invisible.** The source must be drawn **black on white**; check
   `pitch` and `blur` before anything else.
5. **Blend modes not showing.** Needs a light ground behind and siblings in the
   same stacking context. Add `isolation:isolate` to the sheet.
6. **Neon on neon.** Always ink on accent, never accent on accent.
7. **Fonts missing offline.** Always keep a system fallback in the stack.
8. **Centred and symmetrical = template.** Shift the hero off-axis and crop it at
   one edge.
9. **`cqw` with no container.** `container-type:inline-size` must be on the sheet,
   or every size collapses to 0.
10. **Grain under the type.** It goes last, `z-index:50`. Otherwise the texture
    stops reading as paper and starts reading as noise on the letters.
