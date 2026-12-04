#!/usr/bin/env python3
"""CLIP image embeddings for the poster corpus (style-semantic space)."""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

SRC = Path(r"C:\Users\yogaj\Downloads\posters")
HERE = Path(__file__).resolve().parent
MODEL = "openai/clip-vit-base-patch32"
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}

torch.set_num_threads(max(1, os.cpu_count() or 1))
print(f"threads={torch.get_num_threads()}")

files = sorted(p for p in SRC.iterdir() if p.suffix.lower() in EXTS)
print(f"found {len(files)} images")

model = CLIPModel.from_pretrained(MODEL).eval()
proc = CLIPProcessor.from_pretrained(MODEL)

embs, names, bad = [], [], []
BATCH = 32

with torch.no_grad():
    for i in range(0, len(files), BATCH):
        chunk = files[i : i + BATCH]
        imgs, keep = [], []
        for p in chunk:
            try:
                im = Image.open(p).convert("RGB")
                # pad to square so CLIP sees the whole poster, not a centre crop
                w, h = im.size
                s = max(w, h)
                canvas = Image.new("RGB", (s, s), (128, 128, 128))
                canvas.paste(im, ((s - w) // 2, (s - h) // 2))
                imgs.append(canvas)
                keep.append(p)
            except Exception as e:                     # noqa: BLE001
                bad.append((p.name, repr(e)))

        if not imgs:
            continue
        inputs = proc(images=imgs, return_tensors="pt")
        out = model.get_image_features(**inputs)
        if torch.is_tensor(out):
            feats = out
        elif getattr(out, "image_embeds", None) is not None:
            feats = out.image_embeds
        else:                       # transformers>=5 returns the vision output
            feats = out.pooler_output
        feats = feats / feats.norm(dim=-1, keepdim=True)
        embs.append(feats.numpy().astype(np.float32))
        names.extend(p.name for p in keep)
        if (i // BATCH) % 8 == 0:
            print(f"  {len(names)}/{len(files)}", flush=True)

E = np.vstack(embs)
np.save(HERE / "clip_embeddings.npy", E)
(HERE / "clip_files.txt").write_text("\n".join(names), encoding="utf-8")

print(f"\nembeddings {E.shape}  failed={len(bad)}")
for n, e in bad[:10]:
    print("  fail", n, e)
