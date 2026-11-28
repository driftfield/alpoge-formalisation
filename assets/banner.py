#!/usr/bin/env python3
"""Hero banner for the alpoge-formalisation README.

The background field is real data: log|zeta(sigma + it)| over the critical
strip sigma in [0, 1], t in [0, 50], evaluated with mpmath; the marked
points are the first nine nontrivial zeros, computed with mpmath.zetazero
(all on the critical line sigma = 1/2). The grid is cached in /tmp so
re-renders for layout iteration are fast; delete the cache to recompute.
"""
import os

import numpy as np

CACHE = "/tmp/banner_grid.npy"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "banner.png")

SIGMA = (0.0, 1.0)
TMAX = 50.0
N_SIGMA, N_T = 141, 361


def compute_field():
    if os.path.exists(CACHE):
        return np.load(CACHE)
    import mpmath as mp

    mp.mp.dps = 15
    sigmas = np.linspace(*SIGMA, N_SIGMA)
    ts = np.linspace(0.0, TMAX, N_T)
    field = np.empty((N_T, N_SIGMA))
    for i, t in enumerate(ts):
        for j, s in enumerate(sigmas):
            try:
                field[i, j] = mp.log(abs(mp.zeta(mp.mpc(s, t))))
            except ValueError:  # the pole at s = 1, t = 0; vmax clip handles it
                field[i, j] = 3.0
    np.save(CACHE, field)
    return field


def zeros():
    import mpmath as mp

    mp.mp.dps = 15
    return [float(mp.im(mp.zetazero(n))) for n in range(1, 10)]


def main():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patheffects as pe
    from matplotlib.colors import LinearSegmentedColormap
    from scipy.ndimage import gaussian_filter

    field = gaussian_filter(compute_field(), sigma=(1.5, 1.0), mode="nearest")

    ink_cmap = LinearSegmentedColormap.from_list(
        "ink",
        [
            (0.00, "#010a12"),
            (0.25, "#06283d"),
            (0.45, "#0b3c5d"),
            (0.65, "#14507c"),
            (0.80, "#0072b2"),
            (0.92, "#56b4e9"),
            (1.00, "#a8d8f0"),
        ],
    )

    fig = plt.figure(figsize=(16, 5.2), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.set_xlim(*SIGMA)
    ax.set_ylim(0, TMAX)

    # --- background field -------------------------------------------------
    ax.imshow(
        field,
        extent=[*SIGMA, 0, TMAX],
        origin="lower",
        aspect="auto",
        cmap=ink_cmap,
        vmin=-2.6,
        vmax=1.8,
        interpolation="bilinear",
        zorder=1,
    )

    # faint contour lines over the field, to give it a topographic grain
    sigmas = np.linspace(*SIGMA, N_SIGMA)
    ts = np.linspace(0.0, TMAX, N_T)
    ax.contour(
        sigmas, ts, field,
        levels=np.linspace(-2.4, 1.6, 13),
        colors="white",
        alpha=0.085,
        linewidths=0.6,
        zorder=1,
    )

    # soft vignette, to give the field depth at the corners
    yy, xx = np.mgrid[0:260, 0:800]
    r2 = ((xx - 400) / 460.0) ** 2 + ((yy - 130) / 175.0) ** 2
    vig = np.clip(r2 - 0.55, 0, 1) * 0.20
    ax.imshow(
        vig,
        extent=[*SIGMA, 0, TMAX],
        origin="lower",
        aspect="auto",
        cmap=LinearSegmentedColormap.from_list("vig", ["#000000", "#000000"]),
        alpha=vig,
        zorder=2,
    )

    # --- dark gradient on the left, for text legibility -------------------
    grad = np.linspace(0.80, 0.0, 512).reshape(1, -1)
    ax.imshow(
        grad,
        extent=[0.0, 0.62, 0, TMAX],
        origin="lower",
        aspect="auto",
        cmap=LinearSegmentedColormap.from_list("shade", ["#000000", "#000000"]),
        alpha=grad,
        zorder=2,
    )

    # --- the critical line, as a line of light ----------------------------
    for lw, alpha in [(13, 0.07), (8, 0.12), (4.5, 0.22)]:
        ax.plot([0.5, 0.5], [0, TMAX], color="#e69f00", lw=lw, alpha=alpha,
                solid_capstyle="round", zorder=3)
    ax.plot([0.5, 0.5], [0, TMAX], color="#f0e442", lw=1.8, alpha=0.95, zorder=4)

    # --- the first nine zeros, glowing on the line ------------------------
    zs = zeros()
    for t in zs:
        ax.scatter([0.5], [t], s=760, color="#e69f00", alpha=0.30, lw=0, zorder=5)
        ax.scatter([0.5], [t], s=210, color="#f0e442", alpha=0.85, lw=0, zorder=6)
        ax.scatter([0.5], [t], s=34, color="#ffffff", alpha=1.0, lw=0, zorder=7)
        ax.annotate(
            f"{t:.2f}",
            (0.5, t),
            xytext=(10, -3.5),
            textcoords="offset points",
            fontsize=10,
            color="#f0e442",
            alpha=0.95,
            family="serif",
            path_effects=[pe.withStroke(linewidth=2.4, foreground="#03263f", alpha=0.9)],
            zorder=7,
        )

    # --- text ---------------------------------------------------------------
    shadow = [pe.withSimplePatchShadow(offset=(1.5, -1.5), alpha=0.55)]
    ax.text(
        0.035, 0.685,
        "A Reader's Route into the\nAlpöge Formalisation of the\nRiemann Hypothesis",
        transform=ax.transAxes,
        fontsize=23,
        fontweight="bold",
        family="serif",
        color="#f5f9fc",
        va="center",
        linespacing=1.25,
        path_effects=shadow,
        zorder=8,
    )
    ax.text(
        0.037, 0.435,
        "Documents by T  ·  Lean 4 formalisation, kernel-checked",
        transform=ax.transAxes,
        fontsize=12.5,
        family="serif",
        style="italic",
        color="#bfd9e8",
        va="center",
        path_effects=shadow,
        zorder=8,
    )
    ax.text(
        0.037, 0.055,
        "log |ζ(σ + it)| over the critical strip — the dots are the first nine zeros, on σ = ½",
        transform=ax.transAxes,
        fontsize=10.5,
        family="serif",
        color="#8fb4c9",
        va="center",
        zorder=8,
    )

    fig.savefig(OUT, dpi=100)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
