#!/usr/bin/env python3
"""
Phase 1 - quantitative feature extraction for a poster corpus.

Extracts per-image style features WITHOUT any visual inspection:
  geometry   aspect ratio, orientation
  colour     LAB k-means palette, effective colour count, WCAG contrast,
             saturation spread, luminance spread, 12-bin hue share, mono flag
  density    ink coverage vs negative space, background polarity
  texture    edge density, high-frequency energy
  structure  horizontal / vertical symmetry of the ink mask
  mass       5x7 ink-mass grid + row/column marginals

Writes corpus_features.csv next to this file.
"""
from __future__ import annotations

import json
import os
import sys
import warnings
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

SRC = Path(r"C:\Users\yogaj\Downloads\posters")
OUT = Path(__file__).resolve().parent
ANALYSIS_EDGE = 420          # long-edge px used for all measurements
PALETTE_K = 6
GRID_R, GRID_C = 5, 7


# --------------------------------------------------------------------------
# colour helpers
# --------------------------------------------------------------------------
def wcag_luminance(rgb: np.ndarray) -> np.ndarray:
    """Relative luminance (WCAG 2.x) for an (N,3) array of sRGB 0..255."""
    c = rgb.astype(np.float64) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[:, 0] + 0.7152 * c[:, 1] + 0.0722 * c[:, 2]


def wcag_contrast(lum_a: float, lum_b: float) -> float:
    hi, lo = max(lum_a, lum_b), min(lum_a, lum_b)
    return (hi + 0.05) / (lo + 0.05)


def kmeans_palette(lab: np.ndarray, k: int, rng_seed: int = 0):
    """Return (centres_LAB, weight_share, centres_sRGB_approx) sorted by weight."""
    flat = lab.reshape(-1, 3).astype(np.float32)
    if len(flat) > 24000:
        idx = np.random.default_rng(rng_seed).choice(len(flat), 24000, replace=False)
        sample = flat[idx]
    else:
        sample = flat

    # cv2.kmeans needs unique-ish input; guard against tiny images
    k_eff = max(2, min(k, len(sample)))
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 24, 0.5)
    _, labels, centres = cv2.kmeans(
        sample, k_eff, None, crit, 3, cv2.KMEANS_PP_CENTERS
    )
    counts = np.bincount(labels.flatten(), minlength=k_eff).astype(np.float64)
    share = counts / counts.sum()
    order = np.argsort(-share)
    return centres[order], share[order]


def lab_to_rgb(lab_centres: np.ndarray) -> np.ndarray:
    lab8 = np.clip(lab_centres, 0, 255).astype(np.uint8).reshape(1, -1, 3)
    return cv2.cvtColor(lab8, cv2.COLOR_LAB2RGB).reshape(-1, 3)


# --------------------------------------------------------------------------
# per-image analysis
# --------------------------------------------------------------------------
def analyse(path: Path, rng_seed: int = 0) -> dict | None:
    raw = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if raw is None:
        return None
    h0, w0 = raw.shape[:2]
    if h0 < 32 or w0 < 32:
        return None

    scale = ANALYSIS_EDGE / max(h0, w0)
    img = cv2.resize(
        raw,
        (max(32, int(round(w0 * scale))), max(32, int(round(h0 * scale)))),
        interpolation=cv2.INTER_AREA,
    )
    H, W = img.shape[:2]

    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # ---------------- palette ----------------
    centres, share = kmeans_palette(lab, PALETTE_K, rng_seed)
    centres_rgb = lab_to_rgb(centres)
    lum = wcag_luminance(centres_rgb)

    eff = share >= 0.03
    n_colors = int(eff.sum())

    # contrast between the two heaviest colours, and global spread
    contrast = float(wcag_contrast(lum[0], lum[1]))
    contrast_p95 = float(wcag_contrast(np.percentile(lum, 95), np.percentile(lum, 5)))

    hsv_f = hsv.reshape(-1, 3).astype(np.float32)
    sat = hsv_f[:, 1] / 255.0
    val = hsv_f[:, 2] / 255.0
    hue = hsv_f[:, 0] * 2.0  # 0..360

    # 12-bin hue share, weighted by chroma (so greys don't vote)
    chroma = sat * val
    hue_bin = np.clip((hue / 30.0).astype(np.int32), 0, 11)
    hue_hist = np.bincount(hue_bin, weights=chroma, minlength=12).astype(np.float64)
    tot = hue_hist.sum()
    hue_share = hue_hist / tot if tot > 1e-6 else np.zeros(12)

    sat_mean = float(sat.mean())
    sat_p90 = float(np.percentile(sat, 90))
    is_mono = bool(sat_p90 < 0.16)

    # ---------------- background / ink ----------------
    bg_lab = centres[0]
    dist = np.linalg.norm(lab.reshape(-1, 3).astype(np.float32) - bg_lab, axis=1)
    ink = (dist > 20.0).reshape(H, W)
    ink_cov = float(ink.mean())
    negative = 1.0 - ink_cov

    bg_lum = float(lum[0])
    light_ground = bool(bg_lum > 0.5)

    # ---------------- texture ----------------
    grey = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    canny = cv2.Canny(grey, 60, 160)
    edge_density = float((canny > 0).mean())

    lap = cv2.Laplacian(grey, cv2.CV_64F)
    hf_texture = float(np.log1p(lap.var()) / 10.0)        # ~0..1.4

    # ---------------- symmetry of the ink mask ----------------
    m = ink.astype(np.float32)
    sym_h = 1.0 - float(np.abs(m - m[:, ::-1]).mean())
    sym_v = 1.0 - float(np.abs(m - m[::-1, :]).mean())

    # ---------------- 5x7 mass grid ----------------
    cells = []
    for r in range(GRID_R):
        y0 = int(round(r * H / GRID_R))
        y1 = int(round((r + 1) * H / GRID_R))
        for c in range(GRID_C):
            x0 = int(round(c * W / GRID_C))
            x1 = int(round((c + 1) * W / GRID_C))
            cell = ink[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)]
            cells.append(float(cell.mean()) if cell.size else 0.0)

    return dict(
        file=path.name,
        w=w0,
        h=h0,
        aspect=w0 / h0,
        long_px=max(w0, h0),
        n_colors=n_colors,
        contrast=contrast,
        contrast_p95=contrast_p95,
        sat_mean=sat_mean,
        sat_p90=sat_p90,
        val_mean=float(val.mean()),
        val_std=float(val.std()),
        is_mono=is_mono,
        light_ground=light_ground,
        ink_cov=ink_cov,
        negative=negative,
        edge_density=edge_density,
        hf_texture=hf_texture,
        sym_h=sym_h,
        sym_v=sym_v,
        hue_share=hue_share.tolist(),
        grid=cells,
        palette=[[int(v) for v in c] for c in centres_rgb],
        palette_share=[float(s) for s in share],
    )


def main() -> int:
    files = sorted(
        p for p in SRC.iterdir()
        if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
    )
    if not files:
        print(f"no images in {SRC}", file=sys.stderr)
        return 1

    print(f"corpus: {len(files)} files in {SRC}", flush=True)
    rows, failed = [], []
    for i, p in enumerate(files, 1):
        try:
            rec = analyse(p, rng_seed=i)
            if rec:
                rows.append(rec)
        except Exception as e:                                  # noqa: BLE001
            failed.append((p.name, repr(e)))
        if i % 100 == 0 or i == len(files):
            print(f"  {i}/{len(files)}  ok={len(rows)}  fail={len(failed)}", flush=True)

    if failed:
        print(f"failed: {len(failed)}", file=sys.stderr)
        for name, err in failed[:10]:
            print(f"   {name}: {err}", file=sys.stderr)

    df = pd.DataFrame(rows)
    # flatten the vector columns for a tidy CSV
    flat = pd.DataFrame(
        {
            **{f"hue_{i}": df["hue_share"].apply(lambda v: v[i]) for i in range(12)},
            **{f"g_{i}": df["grid"].apply(lambda v: v[i]) for i in range(GRID_R * GRID_C)},
        },
        index=df.index,
    )
    out = pd.concat([df.drop(columns=["hue_share", "grid"]), flat], axis=1)
    out.to_csv(OUT / "corpus_features.csv", index=False)

    with open(OUT / "corpus_palettes.json", "w", encoding="utf-8") as fh:
        json.dump(
            [
                {
                    "file": r["file"],
                    "aspect": round(r["aspect"], 4),
                    "palette": r["palette"],
                    "share": [round(s, 4) for s in r["palette_share"]],
                }
                for r in rows
            ],
            fh,
        )

    print(f"\nwrote {OUT/'corpus_features.csv'}  ({out.shape[0]} rows x {out.shape[1]} cols)")
    print(f"wrote {OUT/'corpus_palettes.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
