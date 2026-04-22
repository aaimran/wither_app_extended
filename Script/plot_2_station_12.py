#!/usr/bin/env python3
"""Generate plot_2 for station 12.000_0.000_9.000 and save into figure_2 with station suffix."""
from pathlib import Path
import shutil

SRC = Path(__file__).resolve().parent / 'plot_2.py'
if not SRC.exists():
    raise SystemExit('Missing plot_2.py')

# Read original script and make small replacements for DATA_DIR and output names
text = SRC.read_text()
text = text.replace('station_17.000_0.000_17.000', 'station_12.000_0.000_9.000')
# change output filenames to include station suffix _12_0_9
text = text.replace('plot_2_{tag}.pdf', 'plot_2_{tag}_12_0_9.pdf')
text = text.replace('plot_2_{tag}.png', 'plot_2_{tag}_12_0_9.png')

OUT = Path(__file__).resolve().parent / 'plot_2_station_12_generated.py'
OUT.write_text(text)
OUT.chmod(0o755)
print(f'Wrote: {OUT}')

# Run the generated script
import subprocess, sys
p = subprocess.run([sys.executable, str(OUT)], cwd=str(Path(__file__).resolve().parent))
if p.returncode != 0:
    raise SystemExit(f'Script failed with exit {p.returncode}')

print('\nGenerated station plots:')
for f in sorted((Path(__file__).resolve().parent / 'figure_2').glob('plot_2_*_12_0_9.*')):
    print(f)
