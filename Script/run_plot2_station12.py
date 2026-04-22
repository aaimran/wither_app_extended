#!/usr/bin/env python3
"""Run plot_2 logic for station 12.000_0.000_9.000 and save into figure_2 with station suffix."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / 'station_12.000_0.000_9.000'
OUT_DIR = Path(__file__).resolve().parent / 'figure_2'
OUT_DIR.mkdir(parents=True, exist_ok=True)

TITLE = "Elastic vs Anelastic response (Upwind Stencil)\nConstant (Q=50) Frequency-Independent Attenuation"
STATION = "(x, y, z) = (12, 0, 9) km"
T_MIN, T_MAX = 2.0, 6.0

FILES = {
    'elastic_ref': DATA_DIR / 'withers_test-1ur_upwind_6_res-40m_elastic_pml-0km_12.000_0.000_9.000.dat',
    'anelastic_ref': DATA_DIR / 'withers_test-2ur_upwind_6_res-40m_anelastic_pml-0km_12.000_0.000_9.000.dat',
    'anelastic_pml': DATA_DIR / 'withers_test-2up_upwind_6_res-40m_anelastic_pml-2km_12.000_0.000_9.000.dat',
}

STYLES = {
    'elastic_ref':   dict(color='#00008B', linestyle='-', linewidth=1.5, label='Elastic (ref)'),
    'anelastic_ref': dict(color='#8B0000', linestyle='-', linewidth=1.5, label='Anelastic (ref)'),
    'anelastic_pml': dict(color='#90EE90', linestyle='--', linewidth=1.5, label='Anelastic (pml)'),
}

COMPONENTS = [
    ('vx', 'Radial Velocity (cm/s)', 'radial'),
    ('vy', 'Transverse Velocity (cm/s)', 'transverse'),
    ('vz', 'Vertical Velocity (cm/s)', 'vertical'),
]

plt.rcParams.update({
    'font.family': 'serif', 'font.size': 11, 'figure.dpi':150, 'savefig.dpi':300,
    'axes.grid': True, 'grid.linestyle': ':', 'xtick.direction':'in','ytick.direction':'in'
})

def load_dat(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    data = np.loadtxt(path)
    t = data[:,0]
    vx = data[:,1]*100.0
    vy = data[:,2]*100.0
    vz = data[:,3]*100.0
    return t, vx, vy, vz

series = {}
for k,p in FILES.items():
    series[k] = load_dat(p)

comp_map = {'vx':1,'vy':2,'vz':3}
for col,ylabel,tag in COMPONENTS:
    fig, ax = plt.subplots(figsize=(6.4,3.6))
    for key,style in STYLES.items():
        t, vx, vy, vz = series[key]
        yvals = series[key][comp_map[col]]
        ax.plot(t, yvals, **style)
    ax.set_xlim(T_MIN, T_MAX)
    ax.set_xlabel('Time (s)')
    ax.set_ylabel(ylabel)
    ax.set_title(TITLE)
    ax.text(0.98,0.97,STATION, transform=ax.transAxes, ha='right', va='top', fontsize=9, style='italic', bbox=dict(facecolor='white',alpha=0.7))
    ax.legend(loc='lower left')
    fig.tight_layout()
    out_pdf = OUT_DIR / f'plot_2_{tag}_12_0_9.pdf'
    out_png = OUT_DIR / f'plot_2_{tag}_12_0_9.png'
    fig.savefig(out_pdf, bbox_inches='tight')
    fig.savefig(out_png, dpi=300)
    plt.close(fig)
    print('Saved:', out_pdf)
    print('Saved:', out_png)

print('Done')
