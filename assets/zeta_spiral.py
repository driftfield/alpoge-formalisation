#!/usr/bin/env python3
"""Candidate C2 — the speared spiral: zeta(1/2 + it) as a 3D curve.

Design intent (see 3d-research.md §5): the image of the critical line
under zeta — Wikipedia's polar spiral plot of zeta(1/2 + it), extruded
along t. The curve winds around a straight glowing needle (the origin
of the value plane); a zero is the event of the curve spearing the
needle, and it happens at nine labelled heights. The camera makes one
full slow orbit, so the GIF loops seamlessly with no crossfade.

Data: zeta(1/2 + it) evaluated with mpmath at 10,001 points of
t in [0, 50], cached in ~/workspace/zeta3d-scratch (spiral_trace.npy).

Usage:
    python3 zeta_spiral.py stills    # test frames -> scratch/stills_spiral/
    python3 zeta_spiral.py frames    # all frames -> scratch/frames_spiral/
    python3 zeta_spiral.py assemble  # spiral-flyover.gif + spiral-3d.mp4
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.path.expanduser("~/workspace/zeta3d-scratch")
TRACE_CACHE = os.path.join(SCRATCH, "spiral_trace.npy")
T_CACHE = os.path.join(SCRATCH, "spiral_t.npy")
ZEROS_CACHE = os.path.join(SCRATCH, "zeta3d_zeros.npy")
FRAMES_DIR = os.path.join(SCRATCH, "frames_spiral")
STILLS_DIR = os.path.join(SCRATCH, "stills_spiral")

BG = "#010a12"
GOLD = "#e69f00"
YELLOW = "#f0e442"
SKY = "#56b4e9"
CAPTION = "#8fb4c9"

N_FRAMES = 192                  # one full orbit, 8 s at 24 fps
FPS_MP4 = 24
FRAME_W, FRAME_H = 1500, 750
GIF_W = 1200
ZSCALE = 0.34                   # scene height per unit of t (50 -> 17)


def load_data():
    if not os.path.exists(TRACE_CACHE):
        import mpmath as mp

        mp.mp.dps = 15
        tt = np.linspace(0.0, 50.0, 10001)
        tr = np.empty(len(tt), dtype=np.complex128)
        for i, t in enumerate(tt):
            tr[i] = complex(mp.zeta(mp.mpc(0.5, t)))
        np.save(TRACE_CACHE, tr)
        np.save(T_CACHE, tt)
    if not os.path.exists(ZEROS_CACHE):
        import mpmath as mp

        mp.mp.dps = 15
        np.save(ZEROS_CACHE,
                np.array([float(mp.im(mp.zetazero(n)))
                          for n in range(1, 10)]))
    return (np.load(TRACE_CACHE), np.load(T_CACHE),
            np.load(ZEROS_CACHE))


def draw_frame(fig, ax, data, fidx):
    import matplotlib.patheffects as pe

    tr, tt, zeros = data
    u = fidx / N_FRAMES              # orbit: frame N would equal frame 0
    azim = -58 + 360 * u
    elev = 15.0 + 3.0 * np.sin(2 * np.pi * u)

    ax.clear()
    ax.set_facecolor(BG)

    x, y, z = tr.real, tr.imag, tt * ZSCALE
    ztop = 50 * ZSCALE

    # faint base disc with two ghost rings (the value plane, z = 0)
    th = np.linspace(0, 2 * np.pi, 90)
    for r in (1.2, 2.2, 2.9):
        ax.plot(r * np.cos(th), r * np.sin(th), np.zeros_like(th),
                color="#9db8c6", lw=0.7, alpha=0.13, zorder=1)
    ax.plot([-2.9, 2.9], [0, 0], [0, 0], color="#9db8c6", lw=0.6,
            alpha=0.10, zorder=1)
    ax.plot([0, 0], [-2.9, 2.9], [0, 0], color="#9db8c6", lw=0.6,
            alpha=0.10, zorder=1)

    # the needle: the origin, drawn as one straight axis of light
    for lw, alpha in [(10, 0.05), (6, 0.10), (3.4, 0.22)]:
        ax.plot([0, 0], [0, 0], [-0.4, ztop + 0.5], color=GOLD, lw=lw,
                alpha=alpha, zorder=3)
    ax.plot([0, 0], [0, 0], [-0.4, ztop + 0.5], color=YELLOW, lw=1.5,
            alpha=0.95, zorder=4)

    # the spiral itself: layered glow passes, sky to white core
    for lw, alpha, col in [(8, 0.06, SKY), (5, 0.13, SKY),
                           (3, 0.30, SKY), (1.9, 0.65, "#bfe3f5")]:
        ax.plot(x, y, z, color=col, lw=lw, alpha=alpha, zorder=5)
    ax.plot(x, y, z, color="#ffffff", lw=0.8, alpha=0.85, zorder=6)

    # flares + rings + labels where the spiral spears the needle
    stroke = [pe.withStroke(linewidth=3.0, foreground="#02141f", alpha=0.9)]
    for tz in zeros:
        zk = tz * ZSCALE
        ring = np.linspace(0, 2 * np.pi, 60)
        ax.plot(0.46 * np.cos(ring), 0.46 * np.sin(ring),
                np.full_like(ring, zk), color=GOLD, lw=3.2,
                alpha=0.25, zorder=6)
        ax.plot(0.46 * np.cos(ring), 0.46 * np.sin(ring),
                np.full_like(ring, zk), color=YELLOW, lw=1.3,
                alpha=0.95, zorder=7)
        ax.scatter([0], [0], [zk], s=460, color=GOLD, alpha=0.22,
                   lw=0, zorder=6)
        ax.scatter([0], [0], [zk], s=120, color=YELLOW, alpha=0.85,
                   lw=0, zorder=7)
        ax.scatter([0], [0], [zk], s=26, color="#ffffff", alpha=1.0,
                   lw=0, zorder=8)
        ax.text(0.85, 0, zk, f"{tz:.2f}", color=YELLOW, fontsize=12,
                family="serif", zorder=8, path_effects=stroke)

    # (no in-scene "origin" tag: a data-space label would wander and
    # clip as the camera orbits, so the caption below carries it)

    ax.set_xlim(-3.1, 3.1)
    ax.set_ylim(-3.1, 3.1)
    ax.set_zlim(-0.6, ztop + 2.8)
    ax.set_box_aspect((6.2, 6.2, ztop + 3.4))
    ax.view_init(elev=elev, azim=azim)
    try:
        ax.set_proj_type("persp", focal_length=0.7)
    except Exception:
        pass
    ax.axis("off")
    ax.set_position([-0.30, -0.26, 1.60, 1.50])

    fig.text(0.022, 0.035,
             "ζ(½ + it) as a spiral — the gold needle is the origin, "
             "and every pass through it is a zero",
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


def stills(idxs=(0, 32, 64, 96, 144)):
    os.makedirs(STILLS_DIR, exist_ok=True)
    data = load_data()
    fig, ax = make_fig()
    for i in idxs:
        draw_frame(fig, ax, data, i)
        out = os.path.join(STILLS_DIR, f"frame_{i:03d}.png")
        fig.savefig(out, dpi=100, facecolor=BG)
        print("wrote", out)


def frames():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    data = load_data()
    fig, ax = make_fig()
    for i in range(N_FRAMES):
        out = os.path.join(FRAMES_DIR, f"frame_{i:03d}.png")
        if os.path.exists(out):
            continue  # deterministic render: safe to resume
        draw_frame(fig, ax, data, i)
        fig.savefig(out, dpi=100, facecolor=BG)
        if i % 24 == 0:
            print("frame", i, flush=True)
    print("done", N_FRAMES, "frames")


def assemble():
    import subprocess

    mp4 = os.path.join(HERE, "spiral-3d.mp4")
    gif = os.path.join(HERE, "spiral-flyover.gif")
    subprocess.run(
        ["ffmpeg", "-y", "-framerate", str(FPS_MP4), "-i",
         os.path.join(FRAMES_DIR, "frame_%03d.png"),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4, os.path.getsize(mp4), "bytes")

    # the orbit is periodic, so the GIF loops with no crossfade
    from PIL import Image

    idx = list(range(0, N_FRAMES, 2))
    imgs = []
    for i in idx:
        im = Image.open(os.path.join(FRAMES_DIR, f"frame_{i:03d}.png"))
        im = im.resize((GIF_W, int(GIF_W * FRAME_H / FRAME_W)),
                       Image.LANCZOS)
        imgs.append(im)
    tmp = os.path.join(SCRATCH, "spiral_gif_raw.gif")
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
