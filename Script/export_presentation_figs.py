#!/usr/bin/env python3
"""Resize existing figure PNGs to 1920x1080 @300 DPI and copy to presentation folder.

Searches `figure_1/`, `figure_2/`, `figure_3/` for PNGs named `plot_*` and
saves resized copies into the presentation `Final` folder.
"""
from pathlib import Path
from PIL import Image

SRC_DIR = Path(__file__).resolve().parent
FIG_DIRS = [SRC_DIR / "figure_1", SRC_DIR / "figure_2", SRC_DIR / "figure_3"]
DEST_DIR = Path("/scratch/aimran/FNO/Presentation/Final")
DEST_DIR.mkdir(parents=True, exist_ok=True)

TARGET_SIZE = (1920, 1080)
DPI = (300, 300)

files = []
for d in FIG_DIRS:
    if not d.exists():
        continue
    for p in sorted(d.glob("plot_*.png")):
        files.append(p)

if not files:
    print("No plot PNGs found in figure_1/figure_2/figure_3/")
    raise SystemExit(1)

for src in files:
    img = Image.open(src)
    # Convert to RGBA then to RGB to avoid mode issues
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGB")

    resized = img.resize(TARGET_SIZE, Image.LANCZOS)
    dest = DEST_DIR / src.name
    # Save with DPI metadata
    resized.save(dest, format="PNG", dpi=DPI)
    print(f"Saved: {dest}")

print("All presentation figures exported.")
