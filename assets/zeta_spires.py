#!/usr/bin/env python3
"""Candidate C3 — the colonnade: the zeros as spires in darkness.

Design intent (see 3d-research.md §5): the claim stated by subtraction.
No function values, no ground — darkness, three ruled lines (sigma = 0
and sigma = 1 faint in blue, sigma = 1/2 in gold between them), and
nine equal columns of light standing on the gold line at the heights
of the first nine nontrivial zeros (mpmath.zetazero). The rest of the
strip is empty: the eye scans for a tenth light off the line and finds
none. The camera dollies slowly along the row. (An earlier version had
a ground plane; it fought the light elements in matplotlib's depth
sort and, removed, the scene turned out stronger without it.)

Usage:
    python3 zeta_spires.py stills    # test frames -> scratch/stills_spires/
    python3 zeta_spires.py frames    # all frames -> scratch/frames_spires/
    python3 zeta_spires.py assemble  # spires-flyover.gif + spires-3d.mp4
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.path.expanduser("~/workspace/zeta3d-scratch")
FRAMES_DIR = os.path.join(SCRATCH, "frames_spires")
STILLS_DIR = os.path.join(SCRATCH, "stills_spires")

BG = "#010a12"
GOLD = "#e69f00"
YELLOW = "#f0e442"
EDGE = "#56b4e9"
CAPTION = "#8fb4c9"

N_FRAMES = 168                  # 7 s at 24 fps; GIF takes every 2nd frame
FPS_MP4 = 24
FRAME_W, FRAME_H = 1500, 750
GIF_W = 1200
SPIRE_H = 10.5
STRIP_HALF = 5.0                # strip edges at y = -5 (sigma=0), +5 (sigma=1)


def zeros():
    import mpmath as mp

    mp.mp.dps = 15
    return [float(mp.im(mp.zetazero(n))) for n in range(1, 10)]


def draw_frame(fig, ax, zs, fidx):
    import matplotlib.patheffects as pe

    u = fidx / (N_FRAMES - 1)
    ease = u * u * (3 - 2 * u)
    t_focus = 0.0 + ease * 46.0
    half_win = 9.5
    azim = -112 + 7 * np.sin(u * np.pi * 0.85)
    elev = 11.5 + 1.8 * np.sin(u * np.pi * 1.2 + 0.3)

    ax.clear()
    ax.set_facecolor(BG)

    stroke = [pe.withStroke(linewidth=3.0, foreground="#02141f", alpha=0.9)]
    xr = [-15.0, 58.0]  # the rules run long; xlim clips them
    t_lab = t_focus - half_win + 0.6

    # strip edges: two faint ruled lines, labels outside them
    for ye in (-STRIP_HALF, STRIP_HALF):
        ax.plot(xr, [ye, ye], [0.02, 0.02], color=EDGE, lw=1.1,
                alpha=0.38, zorder=3)
    ax.text(t_lab, -STRIP_HALF - 1.6, 0.0, "σ = 0", color=EDGE,
            fontsize=11.5, family="serif", alpha=0.9, zorder=6,
            path_effects=stroke)
    ax.text(t_lab, STRIP_HALF + 1.6, 0.0, "σ = 1", color=EDGE,
            fontsize=11.5, family="serif", alpha=0.9, zorder=6,
            path_effects=stroke)

    # the critical line: a rule of light
    for lw, alpha in [(11, 0.05), (7, 0.10), (4, 0.20)]:
        ax.plot(xr, [0, 0], [0.03, 0.03], color=GOLD, lw=lw,
                alpha=alpha, zorder=4)
    ax.plot(xr, [0, 0], [0.03, 0.03], color=YELLOW, lw=2.0,
            alpha=1.0, zorder=5)
    ax.plot(xr, [0, 0], [0.03, 0.03], color="#fff6c9", lw=0.9,
            alpha=0.9, zorder=5)
    # sigma = 1/2 tag floating over the line, clear of the edge labels
    ax.text(t_lab + 3.4, 0, 1.55, "σ = ½", color="#ffffff", fontsize=13.5,
            family="serif", fontweight="bold", zorder=6,
            path_effects=stroke)

    # the nine spires
    for tz in zs:
        if abs(tz - t_focus) > half_win + 4:
            continue
        prox = float(np.clip(1.2 - 0.7 * abs(tz - t_focus) / half_win,
                             0.5, 1.2))
        # light pool + anchor disc on the line
        ax.scatter([tz], [0], [0.04], s=1500 * prox, color=GOLD,
                   alpha=0.10, lw=0, zorder=5)
        ax.scatter([tz], [0], [0.04], s=420 * prox, color=YELLOW,
                   alpha=0.30, lw=0, zorder=5)
        ax.scatter([tz], [0], [0.05], s=90 * prox, color="#fff6c9",
                   alpha=0.85, lw=0, zorder=6)
        # the column: layered glow passes around a bright core
        for lw, alpha in [(13, 0.05), (8, 0.10), (4.5, 0.22), (2.6, 0.45)]:
            ax.plot([tz, tz], [0, 0], [0, SPIRE_H], color=GOLD, lw=lw,
                    alpha=alpha, zorder=7)
        ax.plot([tz, tz], [0, 0], [0, SPIRE_H], color="#fff6c9",
                lw=1.4, alpha=0.98, zorder=8)
        # cap
        ax.scatter([tz], [0], [SPIRE_H], s=190 * prox, color=GOLD,
                   alpha=0.35, lw=0, zorder=8)
        ax.scatter([tz], [0], [SPIRE_H], s=52 * prox, color="#ffffff",
                   alpha=1.0, lw=0, zorder=9)
        ax.text(tz, 0, SPIRE_H + 0.85, f"{tz:.2f}", color=YELLOW,
                fontsize=12.5, family="serif", ha="center", zorder=9,
                path_effects=stroke)

    ax.set_xlim(t_focus - half_win, t_focus + half_win)
    ax.set_ylim(-13, 13)
    ax.set_zlim(0, 12.8)
    ax.set_box_aspect((2 * half_win, 26, 12.8))
    ax.view_init(elev=elev, azim=azim)
    try:
        ax.set_proj_type("persp", focal_length=0.62)
    except Exception:
        pass
    ax.axis("off")
    ax.set_position([-0.26, -0.30, 1.52, 1.60])

    fig.text(0.022, 0.035,
             "the first nine zeros as spires — every one on σ = ½, "
             "none anywhere else",
             fontsize=12.5, family="serif", color=CAPTION)


def make_fig():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(FRAME_W / 100, FRAME_H / 100), dpi=100)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1], projection="3d")
    vig_ax = fig.add_axes([0, 0, 1, 1], zorder=20)
    vig_ax.set_axis_off()
    yy, xx = np.mgrid[0:150, 0:300]
    r2 = ((xx - 150) / 175.0) ** 2 + ((yy - 75) / 95.0) ** 2
    alpha = (np.clip(r2 - 0.62, 0, 1) * 0.30).astype(np.float32)
    rgba = np.zeros((150, 300, 4), dtype=np.float32)
    rgba[..., 3] = alpha
    vig_ax.imshow(rgba, extent=[0, 1, 0, 1], origin="lower",
                  aspect="auto", zorder=20)
    return fig, ax


def stills(idxs=(0, 42, 84, 126, 167)):
    os.makedirs(STILLS_DIR, exist_ok=True)
    zs = zeros()
    fig, ax = make_fig()
    for i in idxs:
        draw_frame(fig, ax, zs, i)
        out = os.path.join(STILLS_DIR, f"frame_{i:03d}.png")
        fig.savefig(out, dpi=100, facecolor=BG)
        print("wrote", out)


def frames():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    zs = zeros()
    fig, ax = make_fig()
    for i in range(N_FRAMES):
        out = os.path.join(FRAMES_DIR, f"frame_{i:03d}.png")
        if os.path.exists(out):
            continue  # deterministic render: safe to resume
        draw_frame(fig, ax, zs, i)
        fig.savefig(out, dpi=100, facecolor=BG)
        if i % 24 == 0:
            print("frame", i, flush=True)
    print("done", N_FRAMES, "frames")


def assemble():
    import subprocess

    mp4 = os.path.join(HERE, "spires-3d.mp4")
    gif = os.path.join(HERE, "spires-flyover.gif")
    subprocess.run(
        ["ffmpeg", "-y", "-framerate", str(FPS_MP4), "-i",
         os.path.join(FRAMES_DIR, "frame_%03d.png"),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4, os.path.getsize(mp4), "bytes")

    from PIL import Image

    idx = list(range(0, N_FRAMES, 2))
    imgs = []
    for i in idx:
        im = Image.open(os.path.join(FRAMES_DIR, f"frame_{i:03d}.png"))
        im = im.resize((GIF_W, int(GIF_W * FRAME_H / FRAME_W)),
                       Image.LANCZOS)
        imgs.append(im)
    n = len(imgs)
    fade = 8
    for k in range(fade):
        a = (k + 1) / (fade + 1)
        imgs[n - fade + k] = Image.blend(imgs[n - fade + k], imgs[k], a)
    tmp = os.path.join(SCRATCH, "spires_gif_raw.gif")
    imgs[0].save(tmp, save_all=True, append_images=imgs[1:],
                 duration=1000 // 12, loop=0)
    subprocess.run(
        ["ffmpeg", "-y", "-i", tmp, "-vf",
         "split[a][b];[a]palettegen=max_colors=224:stats_mode=diff[p];"
         "[b][p]paletteuse=dither=bayer:bayer_scale=4",
         gif], check=True)
    print("wrote", gif, os.path.getsize(gif), "bytes")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    {"stills": stills, "frames": frames, "assemble": assemble}[mode]()
