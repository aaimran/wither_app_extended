#!/usr/bin/env python3
"""Plot total MPI time vs domain volume and normalized time.

Reads: figure_1/domain_time_comparison.csv
Writes: figure_1/domain_time_vs_volume.png/pdf and figure_1/domain_time_normalized.png/pdf
"""
from pathlib import Path
import csv
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
CSV = ROOT / 'figure_1' / 'domain_time_comparison.csv'
OUT_DIR = ROOT / 'figure_1'
OUT_DIR.mkdir(parents=True, exist_ok=True)

if not CSV.exists():
    raise SystemExit(f"Missing CSV: {CSV}")

rows = []
with CSV.open() as f:
    reader = csv.DictReader(f)
    for r in reader:
        try:
            vol = float(r.get('volume') or 0)
        except Exception:
            vol = 0.0
        try:
            t = float(r.get('total_mpi_s') or 0)
        except Exception:
            t = 0.0
        rows.append({'test': r['test'], 'volume': vol, 'time': t})

# Filter valid
data = [r for r in rows if r['volume'] > 0 and r['time'] > 0]
if not data:
    raise SystemExit('No valid data rows found in CSV')

# Prepare plotting styles
styles = {
    'no-pml':  dict(color='#00008B', marker='o', label='no-pml'),
    '2km-pml': dict(color='#8B0000', marker='s', label='2km-pml'),
    'reference':dict(color='#32CD32', marker='^', label='reference'),
}

# Plot: Time vs Volume (log x for clarity)
fig, ax = plt.subplots(figsize=(6.5,4))
for d in data:
    tname = d['test']
    style = styles.get(tname, {})
    ax.scatter(d['volume'], d['time'], s=80, edgecolor='k', **style)
    ax.text(d['volume']*1.02, d['time']*1.01, tname, fontsize=9)

ax.set_xscale('log')
ax.set_xlabel('Domain Volume (units^3)')
ax.set_ylabel('Total MPI time (s)')
ax.set_title('Total MPI time vs Domain Volume')
ax.grid(True, which='both', linestyle=':')
ax.legend(framealpha=0.9)
fig.tight_layout()
out1 = OUT_DIR / 'domain_time_vs_volume.png'
out1_pdf = OUT_DIR / 'domain_time_vs_volume.pdf'
fig.savefig(out1, dpi=300)
fig.savefig(out1_pdf, dpi=300)
plt.close(fig)

# Plot: Normalized time (s per 1e3 volume)
fig, ax = plt.subplots(figsize=(6.5,4))
labels = []
vals = []
colors = []
for d in data:
    labels.append(d['test'])
    # s per 1000 volume units
    vals.append(d['time'] / (d['volume'] / 1000.0))
    colors.append(styles.get(d['test'], {}).get('color', '#333333'))

x = range(len(labels))
ax.bar(x, vals, color=colors, edgecolor='k')
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylabel('Total MPI time (s) per 1000 volume units')
ax.set_title('Normalized Total MPI time')
ax.grid(axis='y', linestyle=':')
fig.tight_layout()
out2 = OUT_DIR / 'domain_time_normalized.png'
out2_pdf = OUT_DIR / 'domain_time_normalized.pdf'
fig.savefig(out2, dpi=300)
fig.savefig(out2_pdf, dpi=300)
plt.close(fig)

print(f"Wrote: {out1}\nWrote: {out1_pdf}\nWrote: {out2}\nWrote: {out2_pdf}")

# Print table
print('\nSummary:')
print(f"{'Test':12} {'Volume':12} {'Time(s)':10} {'s per 1k vol':12}")
for d, v in zip(data, vals):
    print(f"{d['test']:12} {d['volume']:12.3f} {d['time']:10.3f} {v:12.3f}")
