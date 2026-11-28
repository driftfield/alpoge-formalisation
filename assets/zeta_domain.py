#!/usr/bin/env python3
"""Candidate C4 — midnight domain colouring: a still hero image.

Design intent (see 3d-research.md §5): domain colouring is the
mathematician's native portrait of a complex function (it is
Wikipedia's hero image for the zeta article). Hue carries arg zeta at
reduced saturation, brightness carries log|zeta|, graded dark so the
strip reads as a night sea. A zero is unmistakable in this idiom: a
pinwheel, every hue meeting at one point, with a black core where
log|zeta| dives. The claim lands in one glance: every pinwheel in the
frame is threaded on a single gold line, sigma = 1/2, drawn across the
middle; the only other singularity, the pole at s = 1, sits in the
top-left corner where it belongs.

Data: arg zeta and log|zeta| on a 608 x 1600 grid over
sigma in [0, 1], t in [0, 50], computed with mpmath (dps 12) by the
scratch helper compute_phase.py and cached in ~/workspace/zeta3d-
scratch (domain_phase.npy / domain_logabs.npy). Zero heights from
mpmath.zetazero, cached as zeta3d_zeros.npy.

Usage:
    python3 zeta_domain.py           # -> domain-hero.png (2400 x 912)
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.path.expanduser("~/workspace/zeta3d-scratch")
PHASE_CACHE = os.path.join(SCRATCH, "domain_phase.npy")
LOGABS_CACHE = os.path.join(SCRATCH, "domain_logabs.npy")
ZEROS_CACHE = os.path.join(SCRATCH, "zeta3d_zeros.npy")
OUT = os.path.join(HERE, "domain-hero.png")

BG = "#010a12"
GOLD = "#e69f00"
YELLOW = "#f0e442"
EDGE = "#56b4e9"
CAPTION = "#8fb4c9"

FIG_W, FIG_H, DPI = 15.0, 5.7, 160     # 2400 x 912 px


def grade(phase, logabs):
    """Phase -> muted hue wheel; log|zeta| -> night-sea brightness."""
    from matplotlib.colors import hsv_to_rgb

    hue = (phase + np.pi) / (2 * np.pi)          # arg in [0, 1)
    sat = np.full_like(hue, 0.70)
    x = np.clip(logabs, -3.4, 2.8)
    v = 0.04 + 0.84 * ((x + 3.4) / 6.2) ** 1.35  # night sea; zeros black
    # soften the clipped pole plateau so the corner does not glare
    v = np.where(logabs > 2.8, 0.85, v)
    hsv = np.stack([hue, sat, v], axis=-1)
    return hsv_to_rgb(hsv)


def render():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patheffects as pe

    phase = np.load(PHASE_CACHE)     # [sigma, t], sigma asc, t asc
    logabs = np.load(LOGABS_CACHE)
    zeros = np.load(ZEROS_CACHE)
    rgb = grade(phase, logabs)

    fig = plt.figure(figsize=(FIG_W, FIG_H), dpi=DPI)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.imshow(rgb, origin="lower", extent=[0, 50, 0, 1],
              interpolation="bilinear", aspect="auto")
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 1)

    stroke = [pe.withStroke(linewidth=3.0, foreground="#02141f",
                            alpha=0.9)]

    # the gold thread: sigma = 1/2 across the whole strip
    for lw, alpha in [(10, 0.05), (6, 0.10), (3.4, 0.22)]:
        ax.axhline(0.5, color=GOLD, lw=lw, alpha=alpha, zorder=4)
    ax.axhline(0.5, color=YELLOW, lw=1.6, alpha=0.95, zorder=5)
    ax.axhline(0.5, color="#fff6c9", lw=0.7, alpha=0.8, zorder=5)

    # a ring + height at every pinwheel on the thread
    for tz in zeros:
        ax.scatter([tz], [0.5], s=210, facecolors="none",
                   edgecolors=GOLD, linewidths=2.6, alpha=0.35,
                   zorder=6)
        ax.scatter([tz], [0.5], s=120, facecolors="none",
                   edgecolors=YELLOW, linewidths=1.4, alpha=0.95,
                   zorder=7)
        ax.scatter([tz], [0.5], s=10, color="#ffffff", zorder=7)
        ax.text(tz, 0.565, f"{tz:.2f}", color=YELLOW, fontsize=11,
                family="serif", ha="center", zorder=7,
                path_effects=stroke)

    # strip edges and their labels
    ax.text(0.35, 0.955, "σ = 1", color=EDGE, fontsize=12.5,
            family="serif", va="top", zorder=7, path_effects=stroke)
    ax.text(0.35, 0.085, "σ = 0", color=EDGE, fontsize=12.5,
            family="serif", va="bottom", zorder=7,
            path_effects=stroke)
    ax.text(0.35, 0.565, "σ = ½", color="#ffffff", fontsize=14,
            family="serif", fontweight="bold", zorder=7,
            path_effects=stroke)

    # vignette, same grade as the 3D candidates
    vig = fig.add_axes([0, 0, 1, 1], zorder=20)
    vig.set_axis_off()
    yy, xx = np.mgrid[0:114, 0:300]
    r2 = ((xx - 150) / 178.0) ** 2 + ((yy - 57) / 74.0) ** 2
    alpha = (np.clip(r2 - 0.60, 0, 1) * 0.30).astype(np.float32)
    rgba = np.zeros((114, 300, 4), dtype=np.float32)
    rgba[..., 3] = alpha
    vig.imshow(rgba, extent=[0, 1, 0, 1], origin="lower",
               aspect="auto", zorder=20)

    fig.text(0.012, 0.028,
             "arg ζ(σ + it) over the critical strip — every phase "
             "pinwheel sits on σ = ½",
             fontsize=13, family="serif", color=CAPTION)
    fig.savefig(OUT, dpi=DPI, facecolor=BG)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    render()
