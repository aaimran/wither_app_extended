#!/usr/bin/env python3
"""Publication-ready time series plots comparing memory variables (m4 vs m8).

Title: Effect of number of memory variables for anleastic response
       Mechanism 4 vs 8 (Upwind-DRP Order 6)

Generates three plots (Radial, Transverse, Vertical) for station 12 and
saves them to `figure_3/`.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
DATA_DIR = Path(__file__).resolve().parent / "station_12.000_0.000_9.000"
OUT_DIR  = Path(__file__).resolve().parent / "figure_3"

TITLE = "Effect of number of memory variables for anleastic response\nMechanism 4 vs 8 (Upwind-DRP Order 6)"
STATION = "(x, y, z) = (12, 0, 9) km"
T_MIN, T_MAX = 2.0, 6.0

FILES = {
    "m4_pml":  DATA_DIR / "withers_test-2udp_upwind-drp_6_res-40m_anelastic_pml-2km_12.000_0.000_9.000.dat",
    "m8_pml":  DATA_DIR / "withers_test-2udp8_upwind-drp_6_res-40m_anelastic_pml-2km_12.000_0.000_9.000.dat",
}

STYLES = {
    "m4_pml": dict(color="#1f77b4", linestyle="-", linewidth=1.5, label="m4 (pml)"),
    "m8_pml": dict(color="#ff7f0e", linestyle="--", linewidth=1.5, label="m8 (pml)"),
}

COMPONENTS = [
    ("vx", "Radial Velocity (cm/s)",     "radial"),
    ("vy", "Transverse Velocity (cm/s)", "transverse"),
    ("vz", "Vertical Velocity (cm/s)",   "vertical"),
]

# ---------------------------------------------------------------------------
# Matplotlib style settings (publication quality)
# ---------------------------------------------------------------------------
plt.rcParams.update({
    "font.family":       "serif",
    "font.serif":        ["Times New Roman", "DejaVu Serif"],
    "font.size":         11,
    "axes.titlesize":    12,
    "axes.labelsize":    11,
    "xtick.labelsize":   10,
    "ytick.labelsize":   10,
    "legend.fontsize":   10,
    "legend.framealpha": 0.9,
    "figure.dpi":        150,
    "savefig.dpi":       300,
    "axes.linewidth":    0.8,
    "xtick.direction":   "in",
    "ytick.direction":   "in",
    "xtick.minor.visible": True,
    "ytick.minor.visible": True,
    "xtick.top":         True,
    "ytick.right":       True,
    "axes.grid":         True,
    "grid.linestyle":    ":",
    "grid.linewidth":    0.5,
    "grid.alpha":        0.6,
})


def load_dat(path: Path):
    """Return t, vx, vy, vz arrays (velocities converted to cm/s)."""
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    data = np.loadtxt(path)
    t   = data[:, 0]
    vx  = data[:, 1] * 100.0   # m/s -> cm/s
    vy  = data[:, 2] * 100.0
    vz  = data[:, 3] * 100.0
    return t, vx, vy, vz


series = {}
for key, fpath in FILES.items():
    series[key] = load_dat(fpath)

# ---------------------------------------------------------------------------
# Plot each component and save
# ---------------------------------------------------------------------------
OUT_DIR.mkdir(parents=True, exist_ok=True)
comp_map = {"vx": 1, "vy": 2, "vz": 3}

for col, ylabel, tag in COMPONENTS:
    fig, ax = plt.subplots(figsize=(6.4, 3.6))

    for key, style in STYLES.items():
        yvals = series[key][comp_map[col]]
        t = series[key][0]
        ax.plot(t, yvals, **style)

    ax.set_xlim(T_MIN, T_MAX)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel(ylabel)
    ax.set_title(TITLE, pad=8)

    ax.text(0.98, 0.97, STATION, transform=ax.transAxes,
            ha="right", va="top", fontsize=9, style="italic",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.7, edgecolor="none"))

    ax.legend(loc="lower left", handlelength=2.5)
    fig.tight_layout()

    out_path = OUT_DIR / f"plot_3_{tag}_12_0_9.pdf"
    fig.savefig(out_path, format="pdf", bbox_inches="tight")
    out_png = OUT_DIR / f"plot_3_{tag}_12_0_9.png"
    fig.savefig(out_png, format="png", dpi=300)
    plt.close(fig)
    print(f"Saved: {out_path}")
    print(f"Saved: {out_png}")

print("Done.")
