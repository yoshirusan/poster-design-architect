# Matrix type

The single highest-leverage technique in this skill. Instead of setting a word in
a system font, **draw it as cells**. This is how the corpus's riso, halftone and
neo-Swiss clusters make their wordmarks, and it is the difference between a poster
that looks typeset and one that looks designed.

Two things make it work:

1. a **5×7 bitmap font**, so the letterforms are genuinely constructed
2. **per-cell material variation**, so the marks look printed, not vector

---

## 1 · The font table

Seven rows per glyph, five columns, `1` = mark.

```js
const GL = {
  A:['01110','10001','10001','11111','10001','10001','10001'],
  B:['11110','10001','10001','11110','10001','10001','11110'],
  C:['01110','10001','10000','10000','10000','10001','01110'],
  D:['11110','10001','10001','10001','10001','10001','11110'],
  E:['11111','10000','10000','11110','10000','10000','11111'],
  F:['11111','10000','10000','11110','10000','10000','10000'],
  G:['01110','10001','10000','10111','10001','10001','01111'],
  H:['10001','10001','10001','11111','10001','10001','10001'],
  I:['01110','00100','00100','00100','00100','00100','01110'],
  J:['00111','00010','00010','00010','00010','10010','01100'],
  K:['10001','10010','10100','11000','10100','10010','10001'],
  L:['10000','10000','10000','10000','10000','10000','11111'],
  M:['10001','11011','10101','10101','10001','10001','10001'],
  N:['10001','11001','10101','10011','10001','10001','10001'],
  O:['01110','10001','10001','10001','10001','10001','01110'],
  P:['11110','10001','10001','11110','10000','10000','10000'],
  Q:['01110','10001','10001','10001','10101','10010','01101'],
  R:['11110','10001','10001','11110','10100','10010','10001'],
  S:['01111','10000','10000','01110','00001','00001','11110'],
  T:['11111','00100','00100','00100','00100','00100','00100'],
  U:['10001','10001','10001','10001','10001','10001','01110'],
  V:['10001','10001','10001','10001','10001','01010','00100'],
  W:['10001','10001','10001','10101','10101','11011','10001'],
  X:['10001','01010','00100','00100','00100','01010','10001'],
  Y:['10001','01010','00100','00100','00100','00100','00100'],
  Z:['11111','00001','00010','00100','01000','10000','11111'],
  0:['01110','10001','10011','10101','11001','10001','01110'],
  1:['00100','01100','00100','00100','00100','00100','01110'],
  2:['01110','10001','00001','00110','01000','10000','11111'],
  3:['11111','00010','00100','00010','00001','10001','01110'],
  4:['00010','00110','01010','10010','11111','00010','00010'],
  5:['11111','10000','11110','00001','00001','10001','01110'],
  6:['00110','01000','10000','11110','10001','10001','01110'],
  7:['11111','00001','00010','00100','01000','01000','01000'],
  8:['01110','10001','10001','01110','10001','10001','01110'],
  9:['01110','10001','10001','01111','00001','00010','01100'],
  ' ':['00000','00000','00000','00000','00000','00000','00000'],
  '.':['00000','00000','00000','00000','00000','01100','01100'],
  '-':['00000','00000','00000','11111','00000','00000','00000'],
};
```

## 2 · The render

One `<div>` per cell inside a CSS Grid. The grid must have exactly as many
columns as the word has cells, so the mark is always flush.

```js
function matrix(word, { ink, paper, accent, seed = 7 }) {
  // flatten to a boolean row-major array, with 1 blank column between letters
  const on = [];
  for (let r = 0; r < 7; r++) {
    for (let i = 0; i < word.length; i++) {
      const row = (GL[word[i]] || GL[' '])[r];
      for (let c = 0; c < 5; c++) on.push(row[c] === '1');
      if (i < word.length - 1) on.push(false);
    }
  }
  const hash = n => {
    let h = Math.imul(n + 1, 2654435761) >>> 0;
    h ^= h >>> 15; h = Math.imul(h, 2246822519) >>> 0; h ^= h >>> 13;
    return h >>> 0;
  };
  const COL = on.length / 7;
  const cells = on.map((v, k) => {
    if (!v) return 'background:transparent';
    const h = hash(k + seed);
    if (h % 9 === 0)               // donut: ink ring, paper core
      return `background:radial-gradient(circle,${paper} 0 28%,${ink} 31%)`;
    if (h % 6 === 0) {             // half-lit: specular split
      const ang = 15 + (h >>> 8) % 150;
      return `background:linear-gradient(${ang}deg,${ink} 49%,#9a9a98 49%,#9a9a98 51%,${ink} 51%)`;
    }
    if (h % 23 === 0) return `background:${accent}`;   // one accent cell
    return `background:${ink}`;
  });
  return { cols: COL, cells };
}
```

```js
// mount
const { cols, cells } = matrix('AGENTIC', { ink:'#111113', paper:'#e7e6df', accent:'#35ff22' });
const el = document.getElementById('mx');
el.style.gridTemplateColumns = `repeat(${cols},1fr)`;
el.innerHTML = cells.map(s =>
  `<i style="aspect-ratio:1/1;border-radius:50%;margin:9%;display:block;${s}"></i>`).join('');
```

```css
#mx{display:grid;width:92cqw;gap:0}
```

**Density control.** `margin:9%` gives separated dots (dot-matrix). `margin:2%`
gives a near-solid bitmap. `border-radius:50%` = dots; `0` = pixels; `2px` =
rounded pixels. Changing only these three values moves you between the riso,
halftone and neo-Swiss clusters.

## 3 · Off-cells matter as much as on-cells

Draw *every* cell; ghost the off ones. Without off-cells the word reads as loose
confetti rather than a constructed mark.

```js
: 'background:rgba(17,17,19,.22);transform:scale(.2)'   /* off cell */
```

Two alphabets of dot are what make the mark legible.

## 4 · No-JS fallback

If the target environment forbids scripts, precompute the markup once and paste
it. Or use the CSS-only variant for a single repeated glyph:

```css
.pixel-a{
  width:5em;height:7em;
  background:
    linear-gradient(#111 0 0) 0 0/1em 1em no-repeat,
    linear-gradient(#111 0 0) 2em 0/1em 1em no-repeat,
    linear-gradient(#111 0 0) 0 1em/1em 1em no-repeat,
    linear-gradient(#111 0 0) 4em 1em/1em 1em no-repeat,
    /* … one rule per on-cell … */
}
```

Ten-plus gradients per glyph is only practical for a monogram, not a word.

## 5 · Where it belongs

| Style | How to use the matrix |
| --- | --- |
| `risograph-overprint` | large dot matrix in ink, plates multiplied behind it |
| `halftone-type-lab` | the wordmark **is** the poster; vary dot radius for a screen |
| `neo-swiss-geometric` | small matrix (2–3cqw cells) as a quiet ornament |
| `system-microtype` | matrix hero word, everything else at 0.8cqw |
| `vibrant-graphic` | matrix in accent colour as the hero graphic |
| `mono-brutalist` | **no** — this style is built on continuous letterforms |
| `swiss-grid` | **no** — the grid and the type must stay classical |

## 6 · Why it beats a font here

A system font at 15cqw is one decision. A matrix wordmark is three: the
letterform, the dot geometry, and the per-cell material. That extra surface is
where the personality lives — and it is the only way to get the printed,
machined, misregistered quality the corpus is full of without shipping an image.

---

# Other primitives worth stealing

## Hand-drawn trace

One `<path>` per stroke, cubic `C`/`S` chains, `fill:none`. It exists to break the
grid — never more than 3 strokes.

```html
<svg width="100%" height="100%" viewBox="0 0 1080 1350" style="position:absolute;inset:0;pointer-events:none">
  <path d="M730 470C830 380 1010 430 962 530S690 650 790 566S1020 470 934 604"
        fill="none" stroke="#111" stroke-width="1.3"/>
  <path d="M70 790C300 700 520 840 700 770S1000 720 1040 830"
        fill="none" stroke="#35ff22" stroke-width="2.5"/>
  <circle cx="1040" cy="830" r="7" fill="#35ff22"/>
</svg>
```

Draw it in a fixed viewBox so it lands in the same place at every size.

## Ink spread

Risograph and newsprint ink bleeds. Blur the accent slabs and nothing else:

```css
.slab{background:var(--accent);filter:blur(0.5cqw)}      /* 5-9px at 1080 */
```

Blurring type is a mistake. Blurring a colour field is a print effect.

## Registration marks

Small squares, deliberately off the grid, at two or three corners only.

```html
<i style="position:absolute;left:4.4cqw;top:65cqw;width:1.3cqw;height:1.3cqw;background:#8d8d8a"></i>
```

Two greys and one ink is enough. All four corners looks like a mock-up.

## Halftone as meaning

Do not use a halftone ramp as pure texture. Make it encode something — a scale,
a level, a rank. A dot ramp that means nothing is wallpaper.

```css
/* five steps of "how much autonomy" — the ramp IS the data */
background:radial-gradient(circle at 50% 50%,#111 var(--r),transparent var(--r));
background-size:8px 8px;
```
