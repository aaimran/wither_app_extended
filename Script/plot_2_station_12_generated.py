#!/usr/bin/env python3
"""Publication-ready time series plots for Upwind stencil: Elastic vs Anelastic responses.

Title: Elastic vs Anelastic response (Upwind Stencil)
       Constant (Q=50) Frequency-Independent Attenuation

Generates three plots (Radial, Transverse, Vertical) with x-range 3s-6s.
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
OUT_DIR  = Path(__file__).resolve().parent / "figure_2"

TITLE = "Elastic vs Anelastic response (Upwind Stencil)\nConstant (Q=50) Frequency-Independent Attenuation"
STATION = "(x, y, z) = (17, 0, 17) km"
T_MIN, T_MAX = 3.0, 6.0

FILES = {
    "elastic_ref": DATA_DIR / "withers_test-1ur_upwind_6_res-40m_elastic_pml-0km_17.000_0.000_17.000.dat",
    "anelastic_ref": DATA_DIR / "withers_test-2ur_upwind_6_res-40m_anelastic_pml-0km_17.000_0.000_17.000.dat",
    "anelastic_pml": DATA_DIR / "withers_test-2up_upwind_6_res-40m_anelastic_pml-2km_17.000_0.000_17.000.dat",
}

STYLES = {
    "elastic_ref":   dict(color="#00008B", linestyle="-", linewidth=1.5, label="Elastic (ref)"),
    "anelastic_ref": dict(color="#8B0000", linestyle="-", linewidth=1.5, label="Anelastic (ref)"),
    "anelastic_pml": dict(color="#90EE90", linestyle="--", linewidth=1.5, label="Anelastic (pml)"),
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

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------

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
    fig, ax = plt.subplots(figsize=(6.5, 3.8))

    for key, style in STYLES.items():
        t, vx, vy, vz = series[key]
        yvals = series[key][comp_map[col]]
        ax.plot(t, yvals, **style)

    ax.set_xlim(T_MIN, T_MAX)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel(ylabel)
    ax.set_title(TITLE, pad=8)

    ax.text(0.98, 0.97, STATION, transform=ax.transAxes,
            ha="right", va="top", fontsize=9, style="italic",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.7, edgecolor="none"))

    ax.legend(loc="upper left", handlelength=2.5)
    fig.tight_layout()

    out_path = OUT_DIR / f"plot_2_{tag}_12_0_9.pdf"
    fig.savefig(out_path, format="pdf", bbox_inches="tight")
    out_png = OUT_DIR / f"plot_2_{tag}_12_0_9.png"
    fig.savefig(out_png, format="png", bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {out_path}")
    print(f"Saved: {out_png}")

print("Done.")
