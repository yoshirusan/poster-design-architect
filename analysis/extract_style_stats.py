#!/usr/bin/env python3
"""
Phase 2 - reduce each chosen cluster to a concrete, measured style spec:
representative palette, whitespace, contrast, saturation, ink-mass profile,
aspect distribution and a handful of provenance files.

Writes analysis/styles_measured.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

HERE = Path(__file__).resolve().parent
GRID_R, GRID_C = 5, 7

# cluster -> (slug, name) ; C2 and C10 deliberately excluded (photo/object
# dependent, weakest internal coherence)
CLUSTERS = {
    0:  ("mono-brutalist",        "Mono Brutalist"),
    1:  ("risograph-overprint",   "Risograph / Overprint"),
    3:  ("swiss-grid",            "Swiss / International Grid"),
    4:  ("vibrant-graphic",       "Vibrant Graphic / Pattern"),
    5:  ("halftone-type-lab",     "Halftone Type Lab"),
    6:  ("chromatic-experimental", "Chromatic Experimental"),
    7:  ("grunge-collage",        "Grunge Collage"),
    8:  ("neo-swiss-geometric",   "Neo-Swiss Geometric"),
    9:  ("system-microtype",      "System Microtype"),
    11: ("flat-illustration",     "Flat Illustration"),
}


def hex_of(rgb) -> str:
    r, g, b = (int(np.clip(v, 0, 255)) for v in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def sat_of(rgb) -> float:
    r, g, b = (v / 255.0 for v in rgb)
    mx, mn = max(r, g, b), min(r, g, b)
    return 0.0 if mx <= 0 else (mx - mn) / mx


def accent_palette(pals, shares, k=4, smin=0.18):
    """Only the chromatic colours, so accents survive the averaging."""
    pts, wts = [], []
    for pal, sh in zip(pals, shares):
        for c, w in zip(pal, sh):
            if w < 0.03 or sat_of(c) < smin:
                continue
            pts.append(c); wts.append(w)
    if len(pts) < 3:
        return []
    k_eff = min(k, len(pts))
    pts = np.asarray(pts, dtype=np.float64); wts = np.asarray(wts, dtype=np.float64)
    km = KMeans(n_clusters=k_eff, n_init=10, random_state=0).fit(pts, sample_weight=wts)
    order = np.argsort(-np.bincount(km.labels_, weights=wts, minlength=k_eff))
    return [hex_of(km.cluster_centers_[i]) for i in order]


def cluster_palette(pals: list[list[list[int]]], shares: list[list[float]], k: int = 6):
    """Weighted k-means over every member's palette colours -> corpus palette."""
    pts, wts = [], []
    for pal, sh in zip(pals, shares):
        for c, w in zip(pal, sh):
            if w < 0.02:
                continue
            pts.append(c)
            wts.append(w)
    if len(pts) < k:
        return [hex_of(p) for p in pts]
    pts = np.asarray(pts, dtype=np.float64)
    wts = np.asarray(wts, dtype=np.float64)
    km = KMeans(n_clusters=k, n_init=10, random_state=0).fit(pts, sample_weight=wts)
    order = np.argsort(-np.bincount(km.labels_, weights=wts, minlength=k))
    return [hex_of(km.cluster_centers_[i]) for i in order]


def main() -> int:
    df = pd.read_csv(HERE / "cluster_assignments.csv")
    pals = json.loads((HERE / "corpus_palettes.json").read_text(encoding="utf-8"))
    pal_by_file = {p["file"]: (p["palette"], p["share"]) for p in pals}

    out = {}
    for cid, (slug, name) in CLUSTERS.items():
        sub = df[df["cluster"] == cid]
        files = sub["file"].tolist()
        P = [pal_by_file[f][0] for f in files if f in pal_by_file]
        S = [pal_by_file[f][1] for f in files if f in pal_by_file]

        grid = np.array([sub[f"g_{i}"].values for i in range(GRID_R * GRID_C)]).T
        grid = grid.mean(0).reshape(GRID_R, GRID_C)

        m = dict(
            slug=slug,
            name=name,
            cluster=int(cid),
            n=int(len(sub)),
            palette=cluster_palette(P, S),
            accents=accent_palette(P, S),
            aspect=dict(
                median=round(float(sub["aspect"].median()), 3),
                portrait=round(float((sub["aspect"] < 0.92).mean()), 3),
                squareish=round(float(((sub["aspect"] >= 0.92) & (sub["aspect"] <= 1.08)).mean()), 3),
                landscape=round(float((sub["aspect"] > 1.08).mean()), 3),
            ),
            whitespace_pct=round(100 * (1 - float(sub["ink_cov"].mean())), 1),
            colours_median=float(sub["n_colors"].median()),
            contrast_median=round(float(sub["contrast"].median()), 2),
            sat_p90_median=round(float(sub["sat_p90"].median()), 3),
            mono_pct=round(100 * float(sub["is_mono"].mean()), 1),
            light_ground_pct=round(100 * float(sub["light_ground"].mean()), 1),
            edge_density=round(float(sub["edge_density"].mean()), 4),
            texture=round(float(sub["hf_texture"].mean()), 3),
            sym_h=round(float(sub["sym_h"].mean()), 3),
            sym_v=round(float(sub["sym_v"].mean()), 3),
            mass_grid=[[round(float(v), 3) for v in row] for row in grid],
            mass_zone={
                "top": round(float(grid[0:2].mean()), 3),
                "middle": round(float(grid[2:3].mean()), 3),
                "bottom": round(float(grid[3:5].mean()), 3),
                "left": round(float(grid[:, 0:3].mean()), 3),
                "centre": round(float(grid[:, 2:5].mean()), 3),
                "right": round(float(grid[:, 4:7].mean()), 3),
            },
            provenance=sorted(files)[:12],
        )
        out[slug] = m
        print(f"C{cid:<2} {slug:<22} n={m['n']:<4} acc={' '.join(m['accents'][:4]):<28} "
              f"ws={m['whitespace_pct']:>5}%  contrast={m['contrast_median']:>5}")

    (HERE / "styles_measured.json").write_text(
        json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nwrote {HERE/'styles_measured.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
