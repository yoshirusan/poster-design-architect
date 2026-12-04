#!/usr/bin/env python3
"""Render every example poster to out/<style>_<n>.png at 2x, auto-cropped."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"


def main() -> int:
    OUT.mkdir(exist_ok=True)
    files = sorted((ROOT / "examples").glob("*/*.html"))
    print(f"{len(files)} examples")
    bad = []
    for f in files:
        name = f"{f.parent.name}_{f.stem}"
        dst = OUT / f"{name}.png"
        url = "file:///" + str(f).replace("\\", "/")
        shot = str(dst).replace("\\", "/")
        r = subprocess.run(
            [CH, "--headless=new", "--disable-gpu", "--hide-scrollbars",
             "--no-first-run", "--disable-extensions",
             "--force-device-scale-factor=2", "--window-size=1150,1500",
             "--virtual-time-budget=4000", f"--screenshot={shot}", url],
            capture_output=True,
        )
        if not dst.exists():
            bad.append((name, r.stderr.decode(errors="replace")[-200:]))
            print("  FAIL", name)
            continue
        im = Image.open(dst).convert("RGB")
        a = np.asarray(im).mean(2)
        ys, xs = np.where(a > 20)
        if len(ys):
            im = im.crop((int(xs.min()), int(ys.min()),
                          int(xs.max()) + 1, int(ys.max()) + 1))
            im.save(dst)
        print(f"  {name:<34} {im.size[0]}x{im.size[1]}")
    if bad:
        print(f"\n{len(bad)} failed")
        for n, e in bad:
            print(" ", n, e)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
