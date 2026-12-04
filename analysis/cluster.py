#!/usr/bin/env python3
"""
Phase 1b - cluster the corpus and describe each cluster quantitatively.

Reads corpus_features.csv, builds a group-balanced feature space, sweeps
k = 8..12 with k-means (multi-seed silhouette), cross-checks with HDBSCAN,
then writes:

    cluster_assignments.csv   file -> cluster (+ distance to centroid)
    cluster_report.md         human-readable summary table
    representatives.json      centroid-nearest file paths per cluster
    contact_sheet.png         montage, one row per cluster
    projection.png            PCA scatter coloured by cluster
"""
from __future__ import annotations

import json
import warnings
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from sklearn.cluster import HDBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

HERE = Path(__file__).resolve().parent
SRC = Path(r"C:\Users\yogaj\Downloads\posters")
GRID_R, GRID_C = 5, 7
N_REPS = 10
K_RANGE = range(8, 13)

# column groups -> each group is rescaled to unit total variance so that no
# single family of measurements dominates the distance metric.
GROUPS = {
    "geometry": ["log_aspect"],
    "colour": [
        "n_colors", "contrast", "contrast_p95", "sat_mean", "sat_p90",
        "val_mean", "val_std", "is_mono", "light_ground",
    ],
    "density": ["ink_cov"],
    "texture": ["edge_density", "hf_texture"],
    "symmetry": ["sym_h", "sym_v"],
    "mass": [f"g_{i}" for i in range(GRID_R * GRID_C)],
    "hue": [f"hue_{i}" for i in range(12)],
}
GROUP_WEIGHT = {          # relative importance, tuned so palette+layout dominate
    "geometry": 0.7,
    "colour": 1.3,
    "density": 0.8,
    "texture": 1.0,
    "symmetry": 0.6,
    "mass": 1.2,
    "hue": 1.1,
}


def build_matrix(df: pd.DataFrame):
    df = df.copy()
    df["log_aspect"] = np.log(df["aspect"].clip(0.2, 5.0))
    blocks, names = [], []
    for group, cols in GROUPS.items():
        if not cols:
            continue
        X = df[cols].to_numpy(dtype=np.float64)
        X = StandardScaler().fit_transform(X)
        # balance: every group contributes the same total variance,
        # scaled by its hand-set relative weight
        X /= np.sqrt(len(cols))
        X *= GROUP_WEIGHT[group]
        blocks.append(X)
        names += cols
    return np.hstack(blocks), names


def pick_k(X: np.ndarray):
    print("\nsilhouette sweep (k-means, 8 restarts each)")
    best = None
    scores = {}
    for k in K_RANGE:
        km = KMeans(n_clusters=k, n_init=8, random_state=42)
        labels = km.fit_predict(X)
        s = silhouette_score(X, labels, sample_size=min(1000, len(X)), random_state=0)
        scores[k] = s
        print(f"  k={k:2d}  silhouette={s:.4f}")
        if best is None or s > best[1]:
            best = (k, s, labels)
    return best[0], best[2], scores


def describe(df: pd.DataFrame, labels: np.ndarray) -> pd.DataFrame:
    out = []
    for c in sorted(set(labels)):
        m = labels == c
        sub = df[m]
        grid = np.array(sub[[f"g_{i}" for i in range(GRID_R * GRID_C)]]).mean(0)
        grid = grid.reshape(GRID_R, GRID_C)
        # where the mass sits: coarse 3x3 zone labels
        zone = {}
        for name, (r0, r1, c0, c1) in {
            "top": (0, 2, 0, GRID_C), "mid": (2, 3, 0, GRID_C), "bottom": (3, 5, 0, GRID_C),
            "left": (0, GRID_R, 0, 3), "center": (0, GRID_R, 2, 5), "right": (0, GRID_R, 4, GRID_C),
        }.items():
            zone[name] = grid[r0:r1, c0:c1].mean()
        dominant = sorted(zone.items(), key=lambda kv: -kv[1])[:3]

        out.append({
            "cluster": int(c),
            "count": int(m.sum()),
            "whitespace_%": round(100 * (1 - sub["ink_cov"].mean()), 1),
            "colors_med": float(sub["n_colors"].median()),
            "contrast_med": round(float(sub["contrast"].median()), 2),
            "sat_med": round(float(sub["sat_p90"].median()), 3),
            "mono_%": round(100 * sub["is_mono"].mean(), 0),
            "light_ground_%": round(100 * sub["light_ground"].mean(), 0),
            "edge_dens": round(float(sub["edge_density"].mean()), 4),
            "texture": round(float(sub["hf_texture"].mean()), 3),
            "symmetry": round(float(((sub["sym_h"] + sub["sym_v"]) / 2).mean()), 3),
            "aspect_med": round(float(sub["aspect"].median()), 2),
            "mass_zones": " > ".join(f"{n} {v:.2f}" for n, v in dominant),
            "grid": grid,
        })
    return pd.DataFrame(out)


def ascii_grid(grid: np.ndarray) -> list[str]:
    ramp = " .:-=+*#%@"
    rows = []
    for r in range(GRID_R):
        line = ""
        for c in range(GRID_C):
            v = float(np.clip(grid[r, c], 0, 1))
            line += ramp[min(len(ramp) - 1, int(v * len(ramp)))]
            line += " "
        rows.append(line.rstrip())
    return rows


def contact_sheet(rows: list[list[Path]], path: Path, cell=(132, 176)) -> None:
    cw, ch = cell
    pad, label_w = 6, 54
    W = label_w + len(rows[0]) * (cw + pad) + pad
    H = len(rows) * (ch + pad) + pad
    sheet = np.full((H, W, 3), 18, np.uint8)
    for r, rp in enumerate(rows):
        y = pad + r * (ch + pad)
        cv2.putText(sheet, f"C{r}", (6, y + ch // 2 + 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 1, cv2.LINE_AA)
        for c, fp in enumerate(rp):
            x = label_w + c * (cw + pad)
            im = cv2.imread(str(fp))
            if im is None:
                continue
            im = cv2.resize(im, (cw, ch), interpolation=cv2.INTER_AREA)
            sheet[y:y + ch, x:x + cw] = im
    cv2.imwrite(str(path), sheet)


def projection(X: np.ndarray, labels: np.ndarray, path: Path) -> None:
    from sklearn.manifold import TSNE
    p2 = TSNE(n_components=2, random_state=0, perplexity=30,
              init="pca", learning_rate="auto").fit_transform(X)
    W, H, pad = 1100, 900, 40
    canvas = np.full((H, W, 3), 18, np.uint8)
    lo = p2.min(0)
    span = np.ptp(p2, axis=0) + 1e-9
    rng = np.random.default_rng(0)
    palette = (rng.random((labels.max() + 1, 3)) * 200 + 40).astype(np.uint8)
    for (x, y), l in zip(p2, labels):
        px = int(pad + (x - lo[0]) / span[0] * (W - 2 * pad))
        py = int(pad + (y - lo[1]) / span[1] * (H - 2 * pad))
        cv2.circle(canvas, (px, py), 3, palette[l].tolist(), -1, cv2.LINE_AA)
    for l in range(labels.max() + 1):
        sel = p2[labels == l]
        cx, cy = sel.mean(0)
        px = int(pad + (cx - lo[0]) / span[0] * (W - 2 * pad))
        py = int(pad + (cy - lo[1]) / span[1] * (H - 2 * pad))
        cv2.putText(canvas, f"C{l}", (px + 6, py), cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.imwrite(str(path), canvas)


def main() -> int:
    df = pd.read_csv(HERE / "corpus_features.csv")
    print(f"loaded {len(df)} rows")

    X, names = build_matrix(df)
    print(f"feature matrix: {X.shape[1]} dims in {len(GROUPS)} balanced groups")

    k, labels, scores = pick_k(X)

    # cross-check with density-based clustering
    hdb = HDBSCAN(min_cluster_size=25, min_samples=8).fit(X)
    n_noise = int((hdb.labels_ == -1).sum())
    n_hdb = len(set(hdb.labels_)) - (1 if n_noise else 0)
    print(f"\nHDBSCAN cross-check: {n_hdb} density clusters, {n_noise} noise points")

    # PCA for representative distance (denoises the metric)
    pca = PCA(n_components=12, random_state=0).fit_transform(X)

    rep_rows, dists = [], np.zeros(len(X))
    for c in range(k):
        m = np.where(labels == c)[0]
        centroid = pca[m].mean(0)
        d = np.linalg.norm(pca[m] - centroid, axis=1)
        dists[m] = d
        order = m[np.argsort(d)]
        rep_rows.append([SRC / df.loc[i, "file"] for i in order[:N_REPS]])

    df["cluster"] = labels
    df["centroid_dist"] = dists
    df[["file", "cluster", "centroid_dist", "aspect", "n_colors", "contrast",
        "ink_cov", "edge_density", "sym_h", "sym_v", "is_mono"]].to_csv(
        HERE / "cluster_assignments.csv", index=False)

    rep_json = {f"C{c}": [p.name for p in row] for c, row in enumerate(rep_rows)}
    (HERE / "representatives.json").write_text(json.dumps(rep_json, indent=2), encoding="utf-8")

    table = describe(df, labels)

    # ---- report -------------------------------------------------------
    lines = ["# Phase 1 - corpus clustering report", "",
             f"Corpus: **{len(df)} images**  ·  feature dims: **{X.shape[1]}** "
             f"({len(GROUPS)} balanced groups)", "",
             "## k selection", "", "| k | silhouette |", "| --- | --- |"]
    for kk, s in scores.items():
        mark = " **<- chosen**" if kk == k else ""
        lines.append(f"| {kk} | {s:.4f}{mark} |")
    lines += ["", f"HDBSCAN cross-check: **{n_hdb}** density clusters, "
                  f"{n_noise} noise points "
                  f"({100*n_noise/len(df):.0f}% unassigned -> corpus has soft boundaries).", "",
              "## Cluster summary", "",
              "| C | n | whitespace % | colors | contrast | sat p90 | mono % | light ground % "
              "| edge dens | texture | symmetry | aspect | dominant mass zones |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for _, r in table.iterrows():
        lines.append(
            f"| **C{r.cluster}** | {r['count']} | {r['whitespace_%']} | {r.colors_med:.0f} "
            f"| {r.contrast_med} | {r.sat_med} | {r['mono_%']:.0f} | {r['light_ground_%']:.0f} "
            f"| {r.edge_dens} | {r.texture} | {r.symmetry} | {r.aspect_med} | {r.mass_zones} |")
    lines += ["", "## Ink-mass grids (5 x 7, ` ` = empty, `@` = saturated)", ""]
    for _, r in table.iterrows():
        lines.append(f"**C{r.cluster}** (n={r['count']})")
        lines.append("```")
        lines.extend(ascii_grid(r.grid))
        lines.append("```")
        lines.append("")
    lines += ["## Representatives", ""]
    for c, row in enumerate(rep_rows):
        lines.append(f"**C{c}** — " + ", ".join(f"`{p.name}`" for p in row[:8]))
        lines.append("")

    (HERE / "cluster_report.md").write_text("\n".join(lines), encoding="utf-8")

    contact_sheet(rep_rows, HERE / "contact_sheet.png")
    projection(X, labels, HERE / "projection.png")

    print("\n" + "=" * 96)
    print(table.drop(columns=["grid"]).to_string(index=False))
    print("=" * 96)
    print(f"\nwrote cluster_report.md, cluster_assignments.csv, representatives.json,")
    print(f"      contact_sheet.png, projection.png  ->  {HERE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
