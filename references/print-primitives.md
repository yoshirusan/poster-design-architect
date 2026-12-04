# Print primitives

Copy-paste recipes. Every one is zero-dependency: inline CSS or an inline SVG
data-URI. Nothing here makes a network request.

All sizes are `cqw` (1 % of the sheet's inline size) except hairlines, which are
`1px`.

---

## 1 · Grain / paper stock

The universal texture. Deterministic — same pixels every render.

```css
.grain{
  position:absolute; inset:0; z-index:50; pointer-events:none;
  mix-blend-mode:multiply;
  opacity:.32;                                  /* style's texture.grain.opacity */
  background-image:url("data:image/svg+xml;utf8,\
<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'>\
<filter id='n'>\
<feTurbulence type='fractalNoise' baseFrequency='1.15' numOctaves='3' stitchTiles='stitch'/>\
<feColorMatrix type='saturate' values='0'/>\
<feComponentTransfer><feFuncA type='linear' slope='0.30'/></feComponentTransfer>\
</filter>\
<rect width='220' height='220' filter='url(%23n)'/></svg>");
  background-size:220px 220px;
}
```

Tuning:

| `baseFrequency` | look |
| --- | --- |
| `0.7` | coarse, photocopier, dirty |
| `1.15` | fine paper grain — the default |
| `1.6` | very fine, almost invisible |

`.grain` goes **last** in the DOM with the highest `z-index`. Because it is
`multiply`, it can only darken — black stays black, so it never washes out type or
knockout marks.

---

## 2 · Risograph overprint

Two or three flat plates, each multiplied. The overlap colour comes free — that is
the entire style.

```html
<div class="plate a"></div>
<div class="plate b"></div>
<div class="plate c"></div>
```
```css
.plate{position:absolute; inset:0; mix-blend-mode:multiply}
.plate.a{background:#DB533E; clip-path:polygon(0 0,58% 0,44% 100%,0 100%)}
.plate.b{background:#4B637C; clip-path:circle(38% at 66% 44%)}
.plate.c{background:#BEB482; clip-path:polygon(52% 0,100% 0,100% 56%,70% 46%)}
```

Misregistration — nudge one plate so it does not sit perfectly:

```css
.plate.b{ transform:translate(0.22cqw, -0.14cqw); }
```

Every plate must be a **shape**, never a full rectangle over the whole sheet, or
the multiply produces one muddy colour.

---

## 3 · Halftone

A dot ramp. Build it from `repeating-radial-gradient`, not from a blur.

```css
.halftone{
  --pitch:0.55cqw;
  --r:0.20cqw;
  background:repeating-radial-gradient(circle at center,
    var(--ink) 0 var(--r), transparent var(--r) var(--pitch));
  background-size:var(--pitch) var(--pitch);
}
```

For a **gradient** of dots (a proper screen), layer two ramps and mask:

```css
.halftone-ramp{
  --pitch:0.6cqw;
  background:repeating-radial-gradient(circle at center,
    var(--ink) 0 0.30cqw, transparent 0.30cqw var(--pitch));
  background-size:var(--pitch) var(--pitch);
  -webkit-mask-image:linear-gradient(to bottom,#000,transparent);
          mask-image:linear-gradient(to bottom,#000,transparent);
}
```

To halftone **type**, put the ramp behind `background-clip:text`:

```css
.screened-type{
  color:transparent;
  background:repeating-radial-gradient(circle at center,
    var(--ink) 0 0.16cqw, transparent 0.16cqw 0.48cqw);
  background-size:0.48cqw 0.48cqw;
  -webkit-background-clip:text; background-clip:text;
}
```

Keep the pitch uniform across the whole sheet. Two different pitches read as a
mistake.

---

## 4 · Distress / displacement

Bend geometry without drawing it. The filter must be defined once, hidden.

```html
<svg width="0" height="0" aria-hidden="true" style="position:absolute">
  <filter id="rough">
    <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="6" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="torn">
    <feTurbulence type="fractalNoise" baseFrequency="0.02 0.09" numOctaves="4" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="14"/>
  </filter>
</svg>
```
```css
.rough { filter:url(#rough) }   /* scale 4-8  : paper wobble  */
.torn  { filter:url(#torn)  }   /* scale 12-20: torn edge      */
```

`scale` above ~20 destroys legibility. Apply it to **shapes**, and to display type
only — never to anything under 3cqw.

---

## 5 · Scan lines

```css
.scanlines{
  position:absolute; inset:0; pointer-events:none;
  background:repeating-linear-gradient(0deg,
    rgba(8,8,10,.12) 0 1px, transparent 1px 0.35cqw);
  mix-blend-mode:multiply;
}
```

---

## 6 · Duotone field (a photo substitute)

When a style wants a photographic mass but the environment has no images, build a
plausible field from gradients and shadow, not from a fake photo.

```css
.duotone{
  background:
    radial-gradient(60% 45% at 34% 28%, #6E7C8A 0%, transparent 62%),
    radial-gradient(50% 40% at 72% 68%, #2B3138 0%, transparent 66%),
    linear-gradient(160deg, #3E464E 0%, #171A1E 100%);
  filter:contrast(1.15) saturate(0.4);
}
.duotone::after{
  content:""; position:absolute; inset:0;
  background:repeating-radial-gradient(circle at center,
    rgba(0,0,0,.55) 0 0.18cqw, transparent 0.18cqw 0.5cqw);
  background-size:0.5cqw 0.5cqw;
  mix-blend-mode:multiply; opacity:.7;
}
```

Read as *material*, never as a photograph. No faces, no fake products.

---

## 7 · Chromatic aberration

```css
.aberrate{
  text-shadow:
    -0.13cqw 0 0 rgba(211,83,56,.85),
     0.13cqw 0 0 rgba(44,113,110,.85);
}
```

One direction only. Offsetting vertically as well reads as a mistake.

---

## 8 · Chrome / liquid metal type

```css
.chrome{
  background:linear-gradient(105deg,
    #F4F6F8 0%, #9AA6B2 18%, #FFFFFF 30%, #6E7B88 46%,
    #E8EDF2 58%, #8A97A4 72%, #FFFFFF 84%, #B9C4CE 100%);
  -webkit-background-clip:text; background-clip:text;
  color:transparent;
  filter:drop-shadow(0 0.25cqw 0.5cqw rgba(0,0,0,.55));
}
```

## 9 · Radial glow (dark grounds)

```css
.glow{
  position:absolute; inset:-20%;
  background:radial-gradient(48% 42% at 50% 46%,
    rgba(224,188,101,.55) 0%, rgba(211,83,56,.28) 38%, transparent 68%);
  filter:blur(3cqw);
}
```

---

## 10 · A perfect disc (occlusion mask)

Used by `mono-brutalist` and `system-microtype`: the disc is not decoration, it
**eats the type**. Place it after the type in the DOM.

```css
.disc{position:absolute; z-index:6; border-radius:50%; background:var(--ink)}
```
```html
<div class="disc" style="left:76cqw;top:2cqw;width:16cqw;height:16cqw"></div>
```

Knockout: paint the mark in the **ground** colour, not white. Where it crosses off
the disc onto the sheet it disappears and carves the silhouette.

```css
.mark{position:absolute; z-index:7; color:var(--ground); font:italic 700 10cqw/1 Georgia,serif}
```

This only works if the paper under it is uniform — so the grain layer must sit
above the mark (it does, at `z-index:50`).

---

## 11 · Rules and hairlines

```css
.rule{position:absolute; background:var(--ink); height:1px}
.rule-v{position:absolute; background:var(--ink); width:1px}
```

A `1px` rule is the only place `px` is correct: at any output size a print rule is
the thinnest mark the device can make.

---

## 12 · Optical alignment (worth the trouble)

Text boxes have side bearing; shapes do not. Nudge type left so it optically
aligns with a shape edge:

```css
.flush{ margin-left:-0.28cqw }     /* at display sizes */
.flush-sm{ margin-left:-0.06cqw }  /* at micro sizes */
```

At display size the correction is roughly `0.02 × font-size`. Without it, left
edges look broken even though they measure correct.
