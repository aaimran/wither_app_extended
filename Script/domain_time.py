#!/usr/bin/env python3
"""Parse WaveQLab3D input (.in) and output (.out) files to compare domain sizes and execution time.

Usage: python3 domain_time.py

Writes: figure_1/domain_time_comparison.csv and prints a summary table.
"""
from pathlib import Path
import re
import csv

ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output"
OUT_DIR = ROOT / "figure_1"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TESTS = ["test-1t", "test-1tp", "test-1tr"]

FLOAT_RE = re.compile(r"([+-]?[0-9]*\.?[0-9]+(?:[eEdD][+-]?\d+)?)")
BTP_AQRS_RE = re.compile(r"btp\(\d+\)%aqrs\s*=\s*(.*)", flags=re.IGNORECASE)
BTP_BQRS_RE = re.compile(r"btp\(\d+\)%bqrs\s*=\s*(.*)", flags=re.IGNORECASE)
TOTAL_MPI_RE = re.compile(r"Total\s+MPI\s+time\s+([0-9+.\-Ee]+)\s+s", flags=re.IGNORECASE)
NPROCS_RE = re.compile(r"number of processor:?\s*(\d+)", flags=re.IGNORECASE)


def parse_fortran_floats(s: str):
    # replace Fortran d/D exponent with e for python float parsing
    s2 = s.replace("d", "e").replace("D", "e")
    return [float(x.replace('D','e').replace('d','e')) for x in FLOAT_RE.findall(s2)]


def parse_input_domain(input_path: Path):
    # returns dict with min_xyz, max_xyz, domain_sizes, and raw blocks
    if not input_path.exists():
        return None
    aqrs_list = []
    bqrs_list = []
    with input_path.open() as f:
        for line in f:
            m1 = BTP_AQRS_RE.search(line)
            if m1:
                vals = parse_fortran_floats(m1.group(1))
                if len(vals) >= 3:
                    aqrs_list.append(vals[:3])
            m2 = BTP_BQRS_RE.search(line)
            if m2:
                vals = parse_fortran_floats(m2.group(1))
                if len(vals) >= 3:
                    bqrs_list.append(vals[:3])
    if not aqrs_list or not bqrs_list:
        return None
    import math
    min_xyz = [min(a[i] for a in aqrs_list) for i in range(3)]
    max_xyz = [max(b[i] for b in bqrs_list) for i in range(3)]
    sizes = [max_xyz[i] - min_xyz[i] for i in range(3)]
    volume = math.prod(sizes)
    return {
        'min_xyz': min_xyz,
        'max_xyz': max_xyz,
        'sizes': sizes,
        'volume': volume,
        'blocks': len(aqrs_list),
    }


def parse_output_time(output_path: Path):
    if not output_path.exists():
        return None
    total_mpi = None
    nprocs = None
    with output_path.open(errors='ignore') as f:
        for line in f:
            if total_mpi is None:
                m = TOTAL_MPI_RE.search(line)
                if m:
                    try:
                        total_mpi = float(m.group(1))
                    except Exception:
                        pass
            if nprocs is None:
                m2 = NPROCS_RE.search(line)
                if m2:
                    try:
                        nprocs = int(m2.group(1))
                    except Exception:
                        pass
            if total_mpi is not None and nprocs is not None:
                break
    return {'total_mpi_s': total_mpi, 'nprocs': nprocs}


def main():
    rows = []
    for t in TESTS:
        inp = INPUT_DIR / f"{t}.in"
        out = OUTPUT_DIR / f"{t}.out"
        domain = parse_input_domain(inp)
        timing = parse_output_time(out)
        row = {
            'test': t,
            'input': str(inp) if inp.exists() else '',
            'output': str(out) if out.exists() else '',
            'nblocks': domain['blocks'] if domain else '',
            'min_x': domain['min_xyz'][0] if domain else '',
            'min_y': domain['min_xyz'][1] if domain else '',
            'min_z': domain['min_xyz'][2] if domain else '',
            'max_x': domain['max_xyz'][0] if domain else '',
            'max_y': domain['max_xyz'][1] if domain else '',
            'max_z': domain['max_xyz'][2] if domain else '',
            'size_x': domain['sizes'][0] if domain else '',
            'size_y': domain['sizes'][1] if domain else '',
            'size_z': domain['sizes'][2] if domain else '',
            'volume': domain['volume'] if domain else '',
            'nprocs': timing['nprocs'] if timing else '',
            'total_mpi_s': timing['total_mpi_s'] if timing else '',
        }
        rows.append(row)

    csv_path = OUT_DIR / 'domain_time_comparison.csv'
    keys = [
        'test','input','output','nblocks',
        'min_x','min_y','min_z','max_x','max_y','max_z',
        'size_x','size_y','size_z','volume','nprocs','total_mpi_s'
    ]
    with csv_path.open('w', newline='') as cf:
        writer = csv.DictWriter(cf, fieldnames=keys)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    # Print concise summary
    print(f"Wrote: {csv_path}\n")
    print(f"{'Test':12} {'Size (x,y,z)':30} {'Vol':12} {'Procs':6} {'Total MPI (s)':12}")
    for r in rows:
        sx = r['size_x']
        sy = r['size_y']
        sz = r['size_z']
        vol = r['volume']
        proc = r['nprocs']
        ttime = r['total_mpi_s']
        size_str = f"{sx:.3f}, {sy:.3f}, {sz:.3f}" if sx != '' else 'N/A'
        vol_str = f"{vol:.3f}" if vol != '' else 'N/A'
        proc_str = str(proc) if proc else 'N/A'
        t_str = f"{ttime:.3f}" if ttime else 'N/A'
        print(f"{r['test']:12} {size_str:30} {vol_str:12} {proc_str:6} {t_str:12}")

if __name__ == '__main__':
    main()
