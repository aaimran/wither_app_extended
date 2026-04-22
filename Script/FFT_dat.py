#!/usr/bin/env python3
# FFT_dat.py
#
# Compute Fourier amplitude spectrum from RTZ .dat files.
# Input format:  t  vR  vT  vZ
# Output format: f  aR  aT  aV
#
# - Saves one output .dat per input .dat with the SAME basename in --out-dir
# - Time column is used only to infer dt and N; it is not written to output.
# - Uses single-sided amplitude spectrum: (2/N)*|rfft(x)|
# - Optional preprocessing: --detrend (demean + linear detrend), --taper P (cosine taper fraction)

import argparse
import numpy as np
from pathlib import Path
from scipy.signal import detrend as sp_detrend


def load_rtz_dat(path: Path):
    data = np.loadtxt(path)
    if data.ndim != 2 or data.shape[1] < 4:
        raise ValueError(f"{path} does not look like t vR vT vZ (need >=4 columns).")
    t = data[:, 0]
    r = data[:, 1]
    tt = data[:, 2]
    z = data[:, 3]
    return t, r, tt, z


def cosine_taper(x: np.ndarray, frac: float) -> np.ndarray:
    if frac is None or frac <= 0:
        return x
    n = len(x)
    m = int(round(frac * n))
    if m <= 1:
        return x
    if 2 * m >= n:
        raise ValueError(f"taper too large: frac={frac}, n={n}")
    w = np.ones(n, dtype=float)
    ramp = 0.5 * (1.0 - np.cos(np.linspace(0, np.pi, m)))
    w[:m] = ramp
    w[-m:] = ramp[::-1]
    return x * w


def preprocess(x: np.ndarray, do_detrend: bool, taper_frac: float | None) -> np.ndarray:
    y = x.astype(float, copy=False)
    if do_detrend:
        y = y - np.mean(y)
        y = sp_detrend(y, type="linear")
    if taper_frac is not None and taper_frac > 0:
        y = cosine_taper(y, taper_frac)
    return y


def amp_spectrum(x: np.ndarray, dt: float):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, dt)
    a = (2.0 / n) * np.abs(X)  # single-sided amplitude
    return f, a


def save_fft_dat(path: Path, f, aR, aT, aV):
    out = np.column_stack((f, aR, aT, aV))
    np.savetxt(path, out, fmt="%.8e")


def main():
    p = argparse.ArgumentParser(description="Compute FFT amplitude spectra from RTZ .dat files")
    p.add_argument("--dir", default="data", help="input directory (default: data)")
    p.add_argument("--out-dir", default="data_fft", help="output directory (default: data_fft)")
    p.add_argument("--pattern", default="*.dat", help="glob pattern (default: *.dat)")
    p.add_argument("--detrend", action="store_true", help="demean + linear detrend before FFT")
    p.add_argument("--taper", type=float, default=0.0, help="cosine taper fraction before FFT (e.g. 0.05)")
    p.add_argument("--check-dt", type=float, default=None,
                   help="warn if dt non-uniform beyond tolerance (e.g. 1e-9). Off by default.")
    args = p.parse_args()

    indir = Path(args.dir)
    outdir = Path(args.out_dir)
    outdir.mkdir(parents=True, exist_ok=True)

    files = sorted(indir.glob(args.pattern))
    if not files:
        print(f"No files found in {indir} matching {args.pattern}")
        return

    taper_frac = args.taper if args.taper and args.taper > 0 else None

    for fpath in files:
        try:
            t, r, tt, z = load_rtz_dat(fpath)
            if len(t) < 3:
                raise ValueError("file too short")

            dt0 = float(t[1] - t[0])
            if dt0 <= 0:
                raise ValueError(f"bad dt={dt0}")

            if args.check_dt is not None:
                dts = np.diff(t)
                max_dev = float(np.max(np.abs(dts - dt0)))
                if max_dev > args.check_dt:
                    print(f"WARNING {fpath.name}: non-uniform dt, dt0={dt0:.12g}, max_dev={max_dev:.12g}")

            r = preprocess(r, do_detrend=args.detrend, taper_frac=taper_frac)
            tt = preprocess(tt, do_detrend=args.detrend, taper_frac=taper_frac)
            z = preprocess(z, do_detrend=args.detrend, taper_frac=taper_frac)

            faxis, aR = amp_spectrum(r, dt0)
            faxis2, aT = amp_spectrum(tt, dt0)
            faxis3, aV = amp_spectrum(z, dt0)

            # sanity: ensure same frequency axis
            if not (np.allclose(faxis, faxis2) and np.allclose(faxis, faxis3)):
                raise ValueError("frequency axes do not match (unexpected)")

            outpath = outdir / f"{fpath.stem}.dat"
            save_fft_dat(outpath, faxis, aR, aT, aV)

            print(f"{fpath.name} -> {outpath.name}")

        except Exception as e:
            print(f"ERROR processing {fpath.name}: {e}")

    print("Done.")


if __name__ == "__main__":
    main()