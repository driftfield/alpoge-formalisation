#!/usr/bin/env python3
"""Terrain map of the proof, for the alpoge-formalisation README.

A schematic map in the banner's visual language (deep ink ground, Okabe-Ito
accents, a route of light). The seven regions and their glosses are the
fields the Alpoge formalisation crosses, in the order the argument crosses
them; formal verification is the base stratum under everything. Dashed
stretches of the route are the open inputs: 23 frontier items carried as
named hypotheses. The two "new ground (narrow)" markers are worded at the
strength the project's verification record supports, and nothing else.
Labels come from the project record only.
"""
import os

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "terrain-map.png")
FIELD_CACHE = "/tmp/banner_grid.npy"  # zeta field from banner.py, texture only

W, H = 160.0, 100.0  # axes units; figure is 16 x 10 in at 100 dpi

# name, gloss, centre, radii, Okabe-Ito colour, blob seed
REGIONS = [
    ("Analytic number theory", "zeros of Dirichlet L-functions;\nthe claim itself",
     (24, 66), (17.5, 11), "#56b4e9", 11),
    ("Automorphic forms", "the theta-lift chain",
     (60, 77), (16, 9.5), "#cc79a7", 23),
    ("Arithmetic geometry", "heights and divisors",
     (96, 73), (17, 11), "#009e73", 37),
    ("Galois representations", "residual representations\nand fitting ideals",
     (134, 81), (16.5, 10), "#e69f00", 41),
    ("Cohomology", "Tate–Shafarevich groups",
     (139, 51), (15, 10), "#d55e00", 53),
    ("Harmonic analysis", "operator norms and log-determinants;\nthe estimate layer",
     (99, 43), (20, 12), "#0072b2", 67),
    ("Combinatorics", "words and bitableaux;\nthe counting steps",
     (53, 39), (16, 10), "#f0e442", 71),
]

ROUTE = [(24, 66), (60, 77), (96, 73), (134, 81), (139, 51),
         (99, 43), (53, 39), (80, 21), (113, 11.5), (140, 6.5)]
# midpoints of the two stretches drawn as unfinished (dashed) bridges
BRIDGES = [(115, 77), (119, 47)]


def blob_points(centre, radii, seed):
    rng = np.random.default_rng(seed)
    p1, p2, p3 = rng.uniform(0, 2 * np.pi, 3)
    th = np.linspace(0, 2 * np.pi, 220)
    r = 1 + 0.14 * np.sin(3 * th + p1) + 0.09 * np.sin(5 * th + p2) + 0.05 * np.sin(8 * th + p3)
    return (centre[0] + radii[0] * r * np.cos(th),
            centre[1] + radii[1] * r * np.sin(th))


def main():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patheffects as pe
    from matplotlib.colors import LinearSegmentedColormap
    from scipy.interpolate import make_interp_spline

    fig = plt.figure(figsize=(16, 10), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)

    # --- deep ink ground: soft vertical gradient + faint zeta contours ----
    grad = np.linspace(0, 1, 400).reshape(-1, 1)
    ax.imshow(grad, extent=[0, W, 0, H], origin="lower", aspect="auto",
              cmap=LinearSegmentedColormap.from_list(
                  "ground", ["#0a3552", "#051e30"]),
              zorder=0)
    if os.path.exists(FIELD_CACHE):
        field = np.load(FIELD_CACHE)
        ax.contour(np.linspace(0, W, field.shape[1]),
                   np.linspace(12, H, field.shape[0]), field,
                   levels=np.linspace(-2.4, 1.6, 11),
                   colors="white", alpha=0.045, linewidths=0.7, zorder=0)

    # --- base stratum: formal verification --------------------------------
    for y0, y1, c in [(0, 3.7, "#0a2a42"), (3.7, 7.4, "#0e334f"), (7.4, 11, "#123c5c")]:
        ax.add_patch(plt.Rectangle((0, y0), W, y1 - y0, facecolor=c, lw=0, zorder=1))
    ax.plot([0, W], [11, 11], color="#56b4e9", alpha=0.55, lw=1.3, zorder=2)
    ax.text(4, 7.6, "FORMAL VERIFICATION", fontsize=14.5, fontweight="bold",
            family="serif", color="#f5f9fc", va="center", zorder=6)
    ax.text(4, 3.9, "Lean 4 and Mathlib — the kernel checks every step",
            fontsize=11.5, family="serif", style="italic", color="#bfd9e8",
            va="center", zorder=6)

    # --- regions ------------------------------------------------------------
    shadow = [pe.withSimplePatchShadow(offset=(1.2, -1.2), alpha=0.5)]
    tops = []
    for i, (name, gloss, centre, radii, colour, seed) in enumerate(REGIONS, 1):
        xs, ys = blob_points(centre, radii, seed)
        tops.append((xs[np.argmax(ys)], ys.max()))
        ax.plot(xs, ys, color=colour, lw=7, alpha=0.10, zorder=2,
                solid_capstyle="round")
        ax.fill(xs, ys, color=colour, alpha=0.30, zorder=3)
        ax.plot(xs, ys, color=colour, lw=1.6, alpha=0.95, zorder=4)
        ax.text(centre[0], centre[1] + 2.6, name, fontsize=15.5, fontweight="bold",
                family="serif", color="white", ha="center", va="center",
                path_effects=shadow, zorder=6)
        ax.text(centre[0], centre[1] - 3.4, gloss, fontsize=12, family="serif",
                color="#e3eef6", ha="center", va="center", linespacing=1.35,
                path_effects=shadow, zorder=6)

    # --- the route of light -------------------------------------------------
    pts = np.array(ROUTE, dtype=float)
    t = np.linspace(0, 1, len(pts))
    spl = make_interp_spline(t, pts, k=3)
    tt = np.linspace(0, 1, 900)
    path = spl(tt)
    for lw, alpha in [(11, 0.07), (6.5, 0.13), (3.6, 0.22)]:
        ax.plot(path[:, 0], path[:, 1], color="#e69f00", lw=lw, alpha=alpha,
                solid_capstyle="round", zorder=4)
    ax.plot(path[:, 0], path[:, 1], color="#ffe98a", lw=1.9, alpha=0.97, zorder=5)

    # unfinished bridges: cut the light, redraw dashed
    for bx, by in BRIDGES:
        d = np.hypot(path[:, 0] - bx, path[:, 1] - by)
        i = int(np.argmin(d))
        lo, hi = max(0, i - 34), min(len(path), i + 34)
        seg = path[lo:hi]
        ax.plot(seg[:, 0], seg[:, 1], color="#062a42", lw=3.4, zorder=5,
                solid_capstyle="round")
        ax.plot(seg[:, 0], seg[:, 1], color="#ffe98a", lw=2.0, zorder=5,
                dashes=(5, 3.2), solid_capstyle="round")

    # numbered pins on each region's coast, in route order
    for i, (tx, ty) in enumerate(tops, 1):
        ax.scatter([tx], [ty + 0.4], s=330, facecolor="#0b3c5d",
                   edgecolor="white", lw=1.2, zorder=7)
        ax.text(tx, ty + 0.35, str(i), fontsize=10.5, fontweight="bold",
                color="white", ha="center", va="center", zorder=8)

    # start: the claim
    ax.scatter([24 - 17.5 * 0.92], [66], marker="*", s=620, color="white",
               edgecolor="#0b3c5d", lw=0.8, zorder=7)

    # end: kernel-checked, in the stratum
    ex, ey = ROUTE[-1]
    ax.scatter([ex], [ey], s=520, color="#e69f00", alpha=0.30, lw=0, zorder=5)
    ax.scatter([ex], [ey], s=150, color="#f0e442", alpha=0.9, lw=0, zorder=6)
    ax.scatter([ex], [ey], s=26, color="white", lw=0, zorder=7)
    ax.text(ex + 3.2, ey, "kernel-checked", fontsize=13, fontweight="bold",
            family="serif", color="#f0e442", va="center", zorder=7,
            path_effects=shadow)

    # --- new ground (narrow) --------------------------------------------------
    new_ground = [
        ((78, 61), "new ground (narrow):\na corrected height recursion\nalong Frobenius orbits"),
        ((120, 64.5), "new ground (narrow):\na fitting-ideal threshold\nfor residual collisions"),
    ]
    for (mx, my), label in new_ground:
        ax.scatter([mx], [my], marker="D", s=95, facecolor="#f0e442",
                   edgecolor="white", lw=0.9, zorder=7)
        ax.text(mx + 2.2, my, label, fontsize=11, family="serif", color="#ffe98a",
                va="center", linespacing=1.35, zorder=7,
                path_effects=[pe.withStroke(linewidth=2.6, foreground="#04263f", alpha=0.9)])

    # --- legend ---------------------------------------------------------------
    lx, ly = 4.0, 26.5
    ax.plot([lx, lx + 7], [ly, ly], color="#ffe98a", lw=2.0, zorder=7,
            solid_capstyle="round")
    ax.text(lx + 8.5, ly, "the argument's route", fontsize=11, family="serif",
            color="#cfe0ec", va="center", zorder=7)
    ax.plot([lx, lx + 7], [ly - 4.2, ly - 4.2], color="#ffe98a", lw=2.0,
            dashes=(5, 3.2), zorder=7)
    ax.text(lx + 8.5, ly - 4.2, "unfinished bridges — open inputs carried\nas named hypotheses (23)",
            fontsize=11, family="serif", color="#cfe0ec", va="center",
            linespacing=1.35, zorder=7)
    ax.scatter([lx + 3.5], [ly - 9.6], marker="D", s=80, facecolor="#f0e442",
               edgecolor="white", lw=0.9, zorder=7)
    ax.text(lx + 8.5, ly - 9.6, "new ground (narrow)", fontsize=11, family="serif",
            color="#cfe0ec", va="center", zorder=7)
    ax.scatter([lx + 3.5], [ly - 13.4], marker="*", s=300, color="white",
               edgecolor="#0b3c5d", lw=0.7, zorder=7)
    ax.text(lx + 8.5, ly - 13.4, "the claim", fontsize=11, family="serif",
            color="#cfe0ec", va="center", zorder=7)

    # --- title ------------------------------------------------------------------
    ax.text(3.5, 96.0, "The terrain of the proof", fontsize=29, fontweight="bold",
            family="serif", color="#f5f9fc", va="center", zorder=8,
            path_effects=shadow)
    ax.text(3.6, 91.2,
            "Fields the Alpöge formalisation crosses, in the order the argument crosses them",
            fontsize=13.5, family="serif", style="italic", color="#bfd9e8",
            va="center", zorder=8, path_effects=shadow)
    ax.text(W - 3.5, 96.0, "T", fontsize=13, family="serif", color="#7fa6bd",
            ha="right", va="center", zorder=8)

    fig.savefig(OUT, dpi=100)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
