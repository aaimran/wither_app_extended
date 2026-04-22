#!/usr/bin/env python3

# python3 plot_withers.py withers_test-2tp8_traditional_6_res-40m_anelastic_pml-2km_12.000_0.000_9.000 --ms --fft-ms --fft-dir fft --out fig4.png

import argparse
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path


def load_time_series(path, to_cm):

    data = np.loadtxt(path)

    t = data[:,0]
    r = data[:,1]
    tt = data[:,2]
    z = data[:,3]

    if to_cm:
        r *= 100
        tt *= 100
        z *= 100

    return t,r,tt,z


def load_fft_series(path):

    data = np.loadtxt(path)

    f = data[:,0]
    ar = data[:,1]
    at = data[:,2]
    av = data[:,3]

    return f,ar,at,av


def resolve_fft_file(time_file, fft_dir):

    fft_path = Path(fft_dir)/time_file.name

    if not fft_path.exists():
        raise FileNotFoundError(f"{fft_path} not found")

    return fft_path


def style_axes(ax):

    for spine in ax.spines.values():
        spine.set_linewidth(0.8)

    ax.tick_params(direction="in", length=4, width=0.8)


def make_figure(t,r,tt,z,f,ar,at,av,out):

    fig,ax = plt.subplots(
        3,2,
        figsize=(12,5)  # equal columns
    )

    comps_time=[r,tt,z]
    comps_fft=[ar,at,av]

    labels=["Radial","Transverse","Vertical"]

    for i in range(3):
        for j in range(2):
            style_axes(ax[i,j])

    # ---------- TIME DOMAIN ----------
    xticks=[2,3,4,5,6]

    for i in range(3):

        a=ax[i,0]

        a.plot(t,comps_time[i],color="blue",lw=1)

        a.set_xlim(1,6)
        a.set_xticks(xticks)

        for x in xticks:
            a.axvline(x,ls=":",color="0.5",lw=0.8)

        # horizontal dotted zero line
        a.axhline(0,ls=":",color="0.5",lw=0.8)
        
        a.text(0.5,0.8,labels[i],transform=a.transAxes,ha="center")

        if i==0:
            a.set_ylim(-2,2)
            a.set_yticks([2,0,-2])

        elif i==1:
            a.set_ylim(-5,5)
            a.set_yticks([5,0,-5])

        else:
            a.set_ylim(-2,2)
            a.set_yticks([2,0,-2])

        if i==2:
            a.set_xlabel("Time (s)")

    # shared y label
    fig.text(
        0.04,
        0.5,
        "Velocity (cm/s)",
        rotation=90,
        va="center"
    )


    # ---------- FREQUENCY DOMAIN ----------

    for i in range(3):

        a=ax[i,1]

        a.plot(f,comps_fft[i],color="blue",lw=1)

        a.set_xscale("log")
        a.set_yscale("log")

        a.set_xlim(1e-1,1e1)

        a.set_xticks([1,10])

        a.axvline(1,ls=":",color="0.5",lw=0.8)

        a.text(0.5,0.8,labels[i],transform=a.transAxes,ha="center")

        if i==0:
            a.set_ylim(1e-5,1)

        elif i==1:
            a.set_ylim(1e-4,1)

        else:
            a.set_ylim(1e-5,1)

        if i==2:
            a.set_xlabel("Frequency (Hz)")

    # shared ylabel for column 2
    fig.text(
        0.52,
        0.5,
        "Fourier Amp.",
        rotation=90,
        va="center"
    )


    plt.subplots_adjust(
        left=0.10,
        right=0.98,
        bottom=0.15,
        top=0.95,
        wspace=0.25,
        hspace=0.30
    )

    plt.savefig(out,dpi=300)

    print("Saved:",out)



def main():

    parser=argparse.ArgumentParser()

    parser.add_argument("fname")

    parser.add_argument("--out",default="fig3.png")

    parser.add_argument("--fft-dir",default="fft")

    parser.add_argument("--ms",action="store_true")

    parser.add_argument("--fft-ms",action="store_true")

    args=parser.parse_args()

    time_file=Path(args.fname)

    fft_file=resolve_fft_file(time_file,args.fft_dir)

    t,r,tt,z=load_time_series(time_file,args.ms)

    f,ar,at,av=load_fft_series(fft_file)

    if args.fft_ms:
        ar*=100
        at*=100
        av*=100

    make_figure(t,r,tt,z,f,ar,at,av,args.out)


if __name__=="__main__":
    main()