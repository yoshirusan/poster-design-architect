#!/usr/bin/env python3
"""
Phase 1c - cluster the corpus in CLIP style space and describe clusters
with the hand-crafted quantitative metrics.

Runs UMAP -> HDBSCAN (natural density structure) and a k-means sweep with
silhouette, then writes a report, contact sheets and assignments.
"""
from __future__ import annotations

import json
import os
import warnings
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import umap
from sklearn.cluster import HDBSCAN, KMeans
from sklearn.metrics import silhouette_score

warnings.filterwarnings("ignore")

HERE = Path(__file__).resolve().parent
SRC = Path(r"C:\Users\yogaj\Downloads\posters")
GRID_R, GRID_C = 5, 7
N_REPS = 10
K_RANGE = range(8, 15)
SEED = 42


# ----------------------------------------------------------------------
def montage(rows: list[list[Path]], cluster_ids: list[int], path: Path,
            cell=(132, 176), title: str = "") -> None:
    cw, ch = cell
    pad, label_w = 6, 46
    ncol = max(len(r) for r in rows)
    W = label_w + ncol * (cw + pad) + pad
    H = len(rows) * (ch + pad) + pad
    sheet = np.full((H, W, 3), 18, np.uint8)
    for r, rp in enumerate(rows):
        y = pad + r * (ch + pad)
        cv2.putText(sheet, f"C{cluster_ids[r]}", (5, y + ch // 2 + 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
        for c, fp in enumerate(rp):
            x = label_w + c * (cw + pad)
            im = cv2.imread(str(fp))
            if im is None:
                continue
            im = cv2.resize(im, (cw, ch), interpolation=cv2.INTER_AREA)
            sheet[y:y + ch, x:x + cw] = im
    cv2.imwrite(str(path), sheet)


def ascii_grid(grid: np.ndarray) -> list[str]:
    ramp = " .:-=+*#%@"
    out = []
    for r in range(GRID_R):
        out.append(" ".join(
            ramp[min(len(ramp) - 1, int(float(np.clip(grid[r, c], 0, 1)) * len(ramp)))]
            for c in range(GRID_C)
        ))
    return out


def main() -> int:
    E = np.load(HERE / "clip_embeddings.npy")
    names = (HERE / "clip_files.txt").read_text(encoding="utf-8").split("\n")
    feats = pd.read_csv(HERE / "corpus_features.csv")
    print(f"embeddings {E.shape}, features {feats.shape}, names {len(names)}")

    # align on filename
    feats = feats.set_index("file").loc[names].reset_index()
    assert (feats["file"].values == np.array(names)).all()

    print("umap -> 10d ...", flush=True)
    U10 = umap.UMAP(n_neighbors=18, min_dist=0.02, n_components=10,
                    metric="cosine", random_state=SEED).fit_transform(E)
    print("umap -> 2d ...", flush=True)
    U2 = umap.UMAP(n_neighbors=18, min_dist=0.08, n_components=2,
                   metric="cosine", random_state=SEED).fit_transform(E)
    np.save(HERE / "umap10.npy", U10)
    np.save(HERE / "umap2.npy", U2)

    # ---------------- HDBSCAN ----------------
    hdb = HDBSCAN(min_cluster_size=18, min_samples=5).fit(U10)
    lab_h = hdb.labels_
    n_noise = int((lab_h == -1).sum())
    n_h = len(set(lab_h)) - (1 if n_noise else 0)
    print(f"HDBSCAN: {n_h} clusters, {n_noise} noise ({100*n_noise/len(E):.1f}%)")

    # ---------------- k-means sweep ----------------
    print("\nk-means sweep (silhouette on UMAP-10 and on CLIP-512)")
    best = None
    sweep = {}
    for k in K_RANGE:
        km = KMeans(n_clusters=k, n_init=12, random_state=SEED).fit(U10)
        s_u = silhouette_score(U10, km.labels_)
        s_c = silhouette_score(E, km.labels_, sample_size=1000, random_state=0)
        sizes = np.bincount(km.labels_)
        sweep[k] = dict(sil_umap=float(s_u), sil_clip=float(s_c),
                        min_size=int(sizes.min()), max_size=int(sizes.max()))
        print(f"  k={k:2d}  sil(umap10)={s_u:.4f}  sil(clip512)={s_c:.4f}"
              f"  sizes {sizes.min()}..{sizes.max()}")
        # prefer higher CLIP-space silhouette, penalise degenerate clusters
        score = s_c + 0.02 * min(1.0, sizes.min() / 40)
        if best is None or score > best[1]:
            best = (k, score, km.labels_)

    k, _, labels = best
    _force = os.environ.get("FORCE_K")
    if _force:
        k = int(_force)
        labels = KMeans(n_clusters=k, n_init=12, random_state=SEED).fit_predict(U10)
    print(f"\nchosen k = {k}")

    # ---------------- describe ----------------
    rep_rows, rep_ids = [], []
    dists = np.zeros(len(E))
    for c in range(k):
        m = np.where(labels == c)[0]
        centroid = U10[m].mean(0)
        d = np.linalg.norm(U10[m] - centroid, axis=1)
        dists[m] = d
        order = m[np.argsort(d)]
        rep_rows.append([SRC / feats.loc[i, "file"] for i in order[:N_REPS]])
        rep_ids.append(c)

    rows = []
    for c in range(k):
        m = labels == c
        sub = feats[m]
        grid = np.array(sub[[f"g_{i}" for i in range(GRID_R * GRID_C)]]).mean(0)
        grid = grid.reshape(GRID_R, GRID_C)
        zone = {
            "top": grid[0:2, :].mean(), "mid": grid[2:3, :].mean(), "bot": grid[3:5, :].mean(),
            "left": grid[:, 0:3].mean(), "ctr": grid[:, 2:5].mean(), "right": grid[:, 4:7].mean(),
        }
        rows.append(dict(
            cluster=c, n=int(m.sum()),
            ws=round(100 * (1 - sub["ink_cov"].mean()), 1),
            colors=round(float(sub["n_colors"].median()), 1),
            contrast=round(float(sub["contrast"].median()), 2),
            sat=round(float(sub["sat_p90"].median()), 3),
            mono=round(100 * sub["is_mono"].mean()),
            light=round(100 * sub["light_ground"].mean()),
            edge=round(float(sub["edge_density"].mean()), 4),
            tex=round(float(sub["hf_texture"].mean()), 3),
            sym=round(float(((sub["sym_h"] + sub["sym_v"]) / 2).mean()), 3),
            aspect=round(float(sub["aspect"].median()), 2),
            zone=" > ".join(f"{a} {b:.2f}" for a, b in
                            sorted(zone.items(), key=lambda kv: -kv[1])[:3]),
            grid=grid,
        ))
    table = pd.DataFrame(rows)

    # ---------------- write ----------------
    feats_out = feats[["file", "aspect", "n_colors", "contrast", "sat_p90",
                       "ink_cov", "edge_density", "hf_texture", "sym_h", "sym_v",
                       "is_mono", "light_ground"]].copy()
    feats_out["cluster"] = labels
    feats_out["hdbscan"] = lab_h
    feats_out["centroid_dist"] = dists
    for i in range(GRID_R * GRID_C):
        feats_out[f"g_{i}"] = feats[f"g_{i}"].values
    feats_out.to_csv(HERE / "cluster_assignments.csv", index=False)

    (HERE / "representatives.json").write_text(
        json.dumps({f"C{c}": [p.name for p in r] for c, r in zip(rep_ids, rep_rows)},
                   indent=2), encoding="utf-8")

    L = ["# Phase 1 - corpus clustering report", "",
         f"Corpus **{len(E)}** images · embedding `openai/clip-vit-base-patch32` (512-d) · "
         f"UMAP-10 → k-means, k=**{k}**", "",
         "## k sweep", "",
         "| k | sil (UMAP-10) | sil (CLIP-512) | smallest | largest |",
         "| --- | --- | --- | --- | --- |"]
    for kk, v in sweep.items():
        mark = " **← chosen**" if kk == k else ""
        L.append(f"| {kk}{mark} | {v['sil_umap']:.4f} | {v['sil_clip']:.4f} "
                 f"| {v['min_size']} | {v['max_size']} |")
    L += ["", f"HDBSCAN cross-check: **{n_h}** natural density clusters, "
              f"{n_noise} noise ({100*n_noise/len(E):.1f}%).", "",
          "## Cluster summary", "",
          "| C | n | whitespace % | colours | contrast | sat p90 | mono % | light ground % "
          "| edge | texture | symmetry | aspect | dominant mass zones |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for _, r in table.iterrows():
        L.append(f"| **C{r.cluster}** | {r['n']} | {r['ws']} | {r['colors']} | {r['contrast']} "
                 f"| {r['sat']} | {r['mono']} | {r['light']} | {r['edge']} | {r['tex']} "
                 f"| {r['sym']} | {r['aspect']} | {r['zone']} |")
    L += ["", "## Ink-mass grids (5 × 7 — blank = empty, `@` = saturated)", ""]
    for _, r in table.iterrows():
        L += [f"**C{r.cluster}** (n={r['n']})", "```", *ascii_grid(r.grid), "```", ""]
    L += ["## Representatives", ""]
    for c, row in zip(rep_ids, rep_rows):
        L.append(f"**C{c}** — " + ", ".join(f"`{p.name}`" for p in row[:8]))
        L.append("")
    (HERE / "cluster_report.md").write_text("\n".join(L), encoding="utf-8")

    montage(rep_rows, rep_ids, HERE / (os.environ.get("SHEET_PREFIX","")+"contact_sheet.png"))
    # two half-sheets for closer reading
    half = (len(rep_rows) + 1) // 2
    montage(rep_rows[:half], rep_ids[:half], HERE / (os.environ.get("SHEET_PREFIX","")+"sheet_a.png"), cell=(200, 266))
    montage(rep_rows[half:], rep_ids[half:], HERE / (os.environ.get("SHEET_PREFIX","")+"sheet_b.png"), cell=(200, 266))

    # 2D projection
    W, H, pad = 1200, 950, 50
    canvas = np.full((H, W, 3), 18, np.uint8)
    lo, span = U2.min(0), np.ptp(U2, axis=0) + 1e-9
    rng = np.random.default_rng(3)
    pal = (rng.random((k, 3)) * 190 + 50).astype(np.uint8)
    for (x, y), l in zip(U2, labels):
        px = int(pad + (x - lo[0]) / span[0] * (W - 2 * pad))
        py = int(pad + (y - lo[1]) / span[1] * (H - 2 * pad))
        cv2.circle(canvas, (px, py), 3, pal[l].tolist(), -1, cv2.LINE_AA)
    for l in range(k):
        cx, cy = U2[labels == l].mean(0)
        px = int(pad + (cx - lo[0]) / span[0] * (W - 2 * pad))
        py = int(pad + (cy - lo[1]) / span[1] * (H - 2 * pad))
        cv2.putText(canvas, f"C{l}", (px + 7, py), cv2.FONT_HERSHEY_SIMPLEX,
                    0.75, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.imwrite(str(HERE / "projection.png"), canvas)

    print("\n" + "=" * 110)
    print(table.drop(columns=["grid"]).to_string(index=False))
    print("=" * 110)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
