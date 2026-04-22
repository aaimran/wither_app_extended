#!/usr/bin/env python3
# bandpass_fourth-order_zero-phase.py
#
# Apply a 4th-order zero-phase (filtfilt) Butterworth bandpass to RTZ .dat files.
# Input format per file:  t  vR  vT  vZ
# Output format per file: t  vR_f  vT_f  vZ_f
#
# Output filenames: insert 'f' after the 'test-...' token, before the underscore.
# Example:
#   withers_test-1z_12_0_9.dat  ->  withers_test-1zf_12_0_9.dat
#
# Time column is NOT modified.
#
# Optional flags (recommended for FD):
#   --units m/s|cm/s        Convert input units to output units (default: m/s -> cm/s)
#   --detrend               Remove mean + linear trend before filtering
#   --taper P               Apply cosine taper fraction P (e.g. 0.05 for 5%) before filtering
#   --check-dt TOL          Warn if dt is not uniform within tolerance (default: 1e-9)

import argparse
import numpy as np
from pathlib import Path
from scipy.signal import butter, filtfilt, detrend as sp_detrend


def load_rtz_dat(path: Path):
    data = np.loadtxt(path)
    if data.ndim != 2 or data.shape[1] < 4:
        raise ValueError(f"{path} does not look like t vR vT vZ (need >=4 columns).")
    t = data[:, 0]
    r = data[:, 1]
    tt = data[:, 2]
    z = data[:, 3]
    return t, r, tt, z


def save_rtz_dat(path: Path, t, r, tt, z):
    out = np.column_stack((t, r, tt, z))
    np.savetxt(path, out, fmt="%.6f")


def cosine_taper(x: np.ndarray, frac: float) -> np.ndarray:
    """
    Simple symmetric cosine taper of length frac*N at each end.
    frac in [0, 0.5). Typical: 0.05
    """
    if frac is None or frac <= 0:
        return x
    n = len(x)
    m = int(round(frac * n))
    if m <= 1:
        return x
    if 2 * m >= n:
        raise ValueError(f"taper too large: frac={frac}, n={n}")

    w = np.ones(n, dtype=float)
    # half-cosine ramp from 0..1 (raised cosine)
    ramp = 0.5 * (1.0 - np.cos(np.linspace(0, np.pi, m)))
    w[:m] = ramp
    w[-m:] = ramp[::-1]
    return x * w


def preprocess_trace(x: np.ndarray, do_detrend: bool, taper_frac: float | None) -> np.ndarray:
    y = x.astype(float, copy=False)
    if do_detrend:
        # remove mean then linear trend
        y = y - np.mean(y)
        y = sp_detrend(y, type="linear")
    if taper_frac is not None and taper_frac > 0:
        y = cosine_taper(y, taper_frac)
    return y


def butter_bandpass_zerophase(x: np.ndarray, dt: float, fmin: float, fmax: float, order: int = 4) -> np.ndarray:
    if dt <= 0:
        raise ValueError(f"Non-positive dt={dt}")
    fs = 1.0 / dt
    nyq = 0.5 * fs
    if fmin <= 0 or fmax <= 0 or fmin >= fmax:
        raise ValueError(f"Bad band: fmin={fmin}, fmax={fmax}")
    if fmax >= nyq:
        raise ValueError(f"fmax={fmax} >= Nyquist={nyq}. Decrease fmax or increase sampling rate.")

    wn = [fmin / nyq, fmax / nyq]
    b, a = butter(order, wn, btype="band")
    return filtfilt(b, a, x)


def make_filtered_name(infile: Path) -> str:
    """
    Insert 'f' after the 'test-...' token, before the underscore.

    Examples:
      withers_test-1z_12_0_9.dat -> withers_test-1zf_12_0_9.dat
      withers_test-1x_...        -> withers_test-1xf_...
    """
    stem = infile.stem
    suf = infile.suffix

    i = stem.find("test-")
    if i == -1:
        return stem + "f" + suf

    j = stem.find("_", i)
    if j == -1:
        return stem + "f" + suf

    return stem[:j] + "f" + stem[j:] + suf


def check_dt_uniform(t: np.ndarray, tol: float) -> float:
    dt0 = float(t[1] - t[0])
    dts = np.diff(t)
    max_dev = float(np.max(np.abs(dts - dt0)))
    if max_dev > tol:
        print(f"WARNING: non-uniform dt detected: dt0={dt0:.12g}, max_dev={max_dev:.12g} (tol={tol})")
    return dt0


def units_scale(in_units: str, out_units: str) -> float:
    u_in = in_units.strip().lower()
    u_out = out_units.strip().lower()
    if u_in == u_out:
        return 1.0
    # support only m/s and cm/s explicitly
    if u_in in ("m/s", "mps") and u_out in ("cm/s", "cmps"):
        return 100.0
    if u_in in ("cm/s", "cmps") and u_out in ("m/s", "mps"):
        return 0.01
    raise ValueError(f"Unsupported units conversion: {in_units} -> {out_units}")


def process_one_file(
    infile: Path,
    outdir: Path,
    fmin: float,
    fmax: float,
    order: int,
    do_detrend: bool,
    taper_frac: float | None,
    dt_tol: float | None,
    scale: float,
):
    t, r, tt, z = load_rtz_dat(infile)

    if len(t) < 3:
        raise ValueError(f"{infile} too short to filter.")

    if dt_tol is not None:
        dt = check_dt_uniform(t, dt_tol)
    else:
        dt = float(t[1] - t[0])

    # Units conversion BEFORE filtering (linear scaling, safe either way)
    if scale != 1.0:
        r = r * scale
        tt = tt * scale
        z = z * scale

    # Optional preprocessing for FD stability
    r = preprocess_trace(r, do_detrend=do_detrend, taper_frac=taper_frac)
    tt = preprocess_trace(tt, do_detrend=do_detrend, taper_frac=taper_frac)
    z = preprocess_trace(z, do_detrend=do_detrend, taper_frac=taper_frac)

    # Filter
    r_f = butter_bandpass_zerophase(r, dt, fmin, fmax, order=order)
    t_f = butter_bandpass_zerophase(tt, dt, fmin, fmax, order=order)
    z_f = butter_bandpass_zerophase(z, dt, fmin, fmax, order=order)

    outname = make_filtered_name(infile)
    outfile = outdir / outname
    save_rtz_dat(outfile, t, r_f, t_f, z_f)
    return outfile


def main():
    p = argparse.ArgumentParser(
        description="Apply 4th-order zero-phase Butterworth bandpass to RTZ .dat files"
    )
    p.add_argument("fmin", type=float, help="lower corner frequency (Hz), e.g. 0.2")
    p.add_argument("fmax", type=float, help="upper corner frequency (Hz), e.g. 10")

    p.add_argument("--dir", default="data_rtz", help="input directory (default: data_rtz)")
    p.add_argument("--out-dir", default="data_rtz_filtered", help="output directory (default: data_rtz_filtered)")
    p.add_argument("--pattern", default="*.dat", help="glob pattern (default: *.dat)")
    p.add_argument("--order", type=int, default=4, help="Butterworth order (default: 4)")

    # Flags for FD
    p.add_argument("--detrend", action="store_true", help="demean + linear detrend before filtering")
    p.add_argument("--taper", type=float, default=0.0, help="cosine taper fraction before filtering (e.g. 0.05)")
    p.add_argument("--check-dt", type=float, default=None,
                   help="warn if dt is non-uniform beyond this tolerance (e.g. 1e-9). Off by default.")

    # Units conversion
    p.add_argument("--in-units", default="m/s", choices=["m/s", "cm/s", "mps", "cmps"],
                   help="input velocity units (default: m/s)")
    p.add_argument("--out-units", default="cm/s", choices=["m/s", "cm/s", "mps", "cmps"],
                   help="output velocity units (default: cm/s, matches Figure 3 label)")

    args = p.parse_args()

    indir = Path(args.dir)
    outdir = Path(args.out_dir)
    outdir.mkdir(parents=True, exist_ok=True)

    files = sorted(indir.glob(args.pattern))
    if not files:
        print(f"No files found in {indir} matching {args.pattern}")
        return

    taper_frac = args.taper if args.taper and args.taper > 0 else None
    scale = units_scale(args.in_units, args.out_units)

    for f in files:
        try:
            out = process_one_file(
                f, outdir,
                fmin=args.fmin, fmax=args.fmax, order=args.order,
                do_detrend=args.detrend,
                taper_frac=taper_frac,
                dt_tol=args.check_dt,
                scale=scale
            )
            print(f"{f.name} -> {out.name}")
        except Exception as e:
            print(f"ERROR processing {f.name}: {e}")

    print("Done.")


if __name__ == "__main__":
    main()