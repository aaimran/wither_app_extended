#!/usr/bin/env python3
from pathlib import Path
import csv

CSV = Path(__file__).resolve().parent / 'figure_1' / 'domain_time_comparison.csv'
if not CSV.exists():
    raise SystemExit(f"Missing {CSV}")

map_names = {
    'test-1t': 'no-pml',
    'test-1tp': '2km-pml',
    'test-1tr': 'reference',
}

rows = []
with CSV.open() as f:
    r = csv.DictReader(f)
    keys = r.fieldnames
    for row in r:
        t = row.get('test')
        if t in map_names:
            row['test'] = map_names[t]
        rows.append(row)

with CSV.open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=keys)
    w.writeheader()
    for row in rows:
        w.writerow(row)

print(f"Updated CSV: {CSV}")
