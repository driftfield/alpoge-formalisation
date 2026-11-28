#!/usr/bin/env python3
"""3D flyover of log|zeta(sigma + it)| over the critical strip.

Companion to banner.py (same data, same palette): the surface is real
data, log|zeta(sigma + it)| for sigma in [0, 1], t in [0, 50], evaluated
with mpmath on a 121 x 1001 grid; the glowing trace on the surface is a
fine 1-D evaluation along the critical line sigma = 1/2, and the beams
stand at the first nine nontrivial zeros, computed with mpmath.zetazero
(all on the critical line).

Design follows the survey in 3d-research.md: the critical line is traced
on the surface as a line of light (after the 3D animation in Wikipedia's
"Riemann hypothesis" article), and each zero carries a vertical light
beam so it stays visible at landscape scale (after the needles in
heyprof's interactive 3D). Height is log-compressed so the wells at the
zeros and the pole at s = 1 share one frame.

Camera: a low tracking shot that travels along the critical line. The
matplotlib 3D camera orbits a fixed centre, so the travel is done by
sliding the visible t-window along the strip while the azimuth and
elevation breathe slowly; the line and the next zero stay large in
frame throughout (a wide establishing view is what shrank the zeros to
specks in our first flat-vs-3D trial).

Usage:
    python3 zeta_3d.py stills    # a few test frames -> /tmp/zeta3d_stills/
    python3 zeta_3d.py frames    # all frames -> /tmp/zeta3d_frames/
    python3 zeta_3d.py assemble  # ffmpeg: assets/zeta-3d.mp4 + zeta-flyover.gif

The mpmath grid is cached in ~/workspace/zeta3d-scratch (this machine's
/tmp is a small tmpfs); delete the zeta3d_*.npy files there to recompute.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.path.expanduser("~/workspace/zeta3d-scratch")
GRID_CACHE = os.path.join(SCRATCH, "zeta3d_grid.npy")    # (1001, 121) log|zeta|
LINE_CACHE = os.path.join(SCRATCH, "zeta3d_line.npy")    # (5001,) log|zeta(1/2+it)|
ZEROS_CACHE = os.path.join(SCRATCH, "zeta3d_zeros.npy")  # (9,) zero heights
FRAMES_DIR = os.path.join(SCRATCH, "frames")
STILLS_DIR = os.path.join(SCRATCH, "stills")

SIGMA = (0.0, 1.0)
TMAX = 50.0
ZMIN, ZMAX = -3.0, 2.0          # clip for log|zeta|
SIGMA_SCALE = 7.0               # strip width in scene units (t runs 0..50)

# palette (repo discipline: deep ink + Okabe-Ito accents, as banner.py)
BG = "#010a12"
GOLD = "#e69f00"
YELLOW = "#f0e442"
CAPTION = "#8fb4c9"

N_FRAMES = 192                  # 8 s at 24 fps (MP4); GIF takes every 2nd
FPS_MP4 = 24
FRAME_W, FRAME_H = 1500, 750    # 2:1 cinematic
GIF_W = 1200


# ---------------------------------------------------------------- data
def compute_caches():
    import mpmath as mp
    from multiprocessing import Pool

    mp.mp.dps = 15
    n_s, n_t = 121, 1001
    sigmas = np.linspace(*SIGMA, n_s)
    ts = np.linspace(0.0, TMAX, n_t)

    def row(t):
        out = np.empty(n_s)
        for j, s in enumerate(sigmas):
            try:
                v = float(mp.log(abs(mp.zeta(mp.mpc(s, t)))))
            except Exception:  # the pole at s = 1, t = 0
                v = 4.0
            out[j] = min(v, 4.0)
        return out

    with Pool(4) as pool:
        field = np.array(pool.map(row, [float(t) for t in ts], chunksize=16))
    np.save(GRID_CACHE, field)

    tt = np.linspace(0.0, TMAX, 5001)
    line = np.empty(len(tt))
    for i, t in enumerate(tt):
        try:
            v = float(mp.log(abs(mp.zeta(mp.mpc(0.5, t)))))
        except Exception:
            v = -6.0
        line[i] = max(min(v, 4.0), -6.0)
    np.save(LINE_CACHE, line)

    zeros = [float(mp.im(mp.zetazero(n))) for n in range(1, 10)]
    np.save(ZEROS_CACHE, np.array(zeros))


def load_data():
    if not (os.path.exists(GRID_CACHE) and os.path.exists(LINE_CACHE)
            and os.path.exists(ZEROS_CACHE)):
        compute_caches()
    return np.load(GRID_CACHE), np.load(LINE_CACHE), np.load(ZEROS_CACHE)


# ------------------------------------------------------------ scene prep
def build_mesh(field):
    """Render mesh interpolated from the fine grid, with shaded colours.

    Returns X (t), Y (sigma * SIGMA_SCALE), Z (clipped log|zeta|) and the
    hillshaded RGB face colours, all ready to slice per frame.
    """
    from matplotlib.colors import LinearSegmentedColormap, LightSource
    from scipy.ndimage import gaussian_filter

    ink_cmap = LinearSegmentedColormap.from_list(
        "ink",
        [(0.00, "#010a12"), (0.25, "#06283d"), (0.45, "#0b3c5d"),
         (0.65, "#14507c"), (0.80, "#0072b2"), (0.92, "#56b4e9"),
         (1.00, "#a8d8f0")])

    sm = gaussian_filter(field, sigma=(2.0, 1.0), mode="nearest")
    # render mesh: t every 0.125, sigma every 1/60 (from the fine grid)
    ti = np.linspace(0, field.shape[0] - 1, 401)
    si = np.linspace(0, field.shape[1] - 1, 61)
    from scipy.ndimage import map_coordinates
    mesh = map_coordinates(sm, np.meshgrid(ti, si, indexing="ij"),
                           order=1)  # (501, 81), rows t, cols sigma
    z = np.clip(mesh, ZMIN, ZMAX)
    t = np.linspace(0.0, TMAX, 401)
    s = np.linspace(*SIGMA, 61) * SIGMA_SCALE
    X, Y = np.meshgrid(t, s, indexing="ij")

    norm = (z - ZMIN) / (ZMAX - ZMIN)
    rgb = ink_cmap(norm)[..., :3]
    ls = LightSource(azdeg=215, altdeg=26)
    shaded = ls.shade_rgb(rgb, z, blend_mode="soft", vert_exag=1.4)
    # plot_surface wants one colour per face: average the vertex colours
    faces = 0.25 * (shaded[:-1, :-1] + shaded[1:, :-1]
                    + shaded[:-1, 1:] + shaded[1:, 1:])
    # a channel of gold light baked into the surface along sigma = 1/2, so
    # the critical line's path reads even where the near slope occludes
    # the drawn trace
    s_faces = 0.5 * (s[:-1] + s[1:]) / SIGMA_SCALE
    glow = 0.55 * np.exp(-((s_faces - 0.5) / 0.055) ** 2)
    gold_rgb = np.array([0.95, 0.78, 0.25])
    faces = (faces * (1 - glow[None, :, None])
             + gold_rgb * glow[None, :, None])
    return X, Y, z, faces


# -------------------------------------------------------------- drawing
def draw_frame(fig, ax, vig_ax, data, mesh, fidx, caption=True):
    import matplotlib.patheffects as pe

    field, line, zeros = data
    X, Y, Z, shaded = mesh
    n = N_FRAMES
    u = fidx / (n - 1)                       # 0..1 along the shot
    ease = u * u * (3 - 2 * u)               # smoothstep
    t_focus = 7.0 + ease * 35.0              # travel: t = 7 -> 42
    half_win = 8.0
    azim = -70 + 6 * np.sin(u * np.pi * 0.9)   # three-quarter view, gentle sway
    elev = 24.0 + 2.0 * np.sin(u * np.pi * 1.3 + 0.4)

    # slice the mesh to the visible window (+ margin for the fog fade)
    t_all = X[:, 0]
    i0 = max(0, int(np.searchsorted(t_all, t_focus - half_win - 3)))
    i1 = min(len(t_all), int(np.searchsorted(t_all, t_focus + half_win + 3)))
    Xs, Ys, Zs = X[i0:i1], Y[i0:i1], Z[i0:i1]

    # distance fog: faces fade toward the background away from the focus
    fc = shaded[i0:i1 - 1].copy()
    t_face = 0.5 * (t_all[i0:i1 - 1] + t_all[i0 + 1:i1])
    d = np.abs(t_face - t_focus)
    fade = np.clip(1.0 - 0.52 * np.clip((d - 4) / (half_win + 3), 0, 1) ** 1.5,
                   0.35, 1.0)
    bg_rgb = np.array([1 / 255, 10 / 255, 18 / 255])
    fc = fc * fade[:, None, None] + bg_rgb * (1 - fade[:, None, None])

    ax.clear()
    ax.set_facecolor(BG)
    ax.plot_surface(Xs, Ys, Zs, facecolors=fc, rstride=1, cstride=1,
                    antialiased=True, shade=False, linewidth=0)

    # --- the critical line, as a line of light on the surface ----------
    tt = np.linspace(0.0, TMAX, 5001)
    m = (tt >= t_focus - half_win - 3) & (tt <= t_focus + half_win + 3)
    lz = np.clip(line[m], ZMIN, ZMAX) + 0.07
    for lw, alpha in [(9, 0.06), (5.5, 0.13), (3.2, 0.28)]:
        ax.plot(tt[m], np.full(m.sum(), 0.5 * SIGMA_SCALE), lz,
                color=GOLD, lw=lw, alpha=alpha, zorder=10)
    ax.plot(tt[m], np.full(m.sum(), 0.5 * SIGMA_SCALE), lz,
            color=YELLOW, lw=1.6, alpha=0.98, zorder=11)

    # --- beams + glowing cores at the nine zeros ------------------------
    stroke = [pe.withStroke(linewidth=3.0, foreground="#02141f", alpha=0.9)]
    for k, tz in enumerate(zeros):
        if abs(tz - t_focus) > half_win + 3.5:
            continue
        y = 0.5 * SIGMA_SCALE
        prox = float(np.clip(1.25 - 0.75 * abs(tz - t_focus) / half_win,
                             0.45, 1.25))
        for lw, alpha in [(7, 0.07), (4, 0.16), (2.2, 0.38)]:
            ax.plot([tz, tz], [y, y], [ZMIN + 0.05, 2.32],
                    color=GOLD, lw=lw, alpha=alpha, zorder=9)
        ax.plot([tz, tz], [y, y], [ZMIN + 0.05, 2.32],
                color=YELLOW, lw=1.1, alpha=0.95, zorder=10)
        ax.scatter([tz], [y], [ZMIN + 0.10], s=520 * prox, color=GOLD,
                   alpha=0.20, lw=0, zorder=9)
        ax.scatter([tz], [y], [ZMIN + 0.10], s=170 * prox, color=YELLOW,
                   alpha=0.75, lw=0, zorder=10)
        ax.scatter([tz], [y], [ZMIN + 0.10], s=30 * prox, color="#ffffff",
                   alpha=1.0, lw=0, zorder=11)
        ax.text(tz, y + 0.85, 2.46, f"{tz:.2f}", color=YELLOW,
                fontsize=12.5, family="serif", ha="center", zorder=12,
                path_effects=stroke)

    # sigma = 1/2 label: a tag floating over the near end of the line
    t_lab = max(1.2, t_focus - half_win + 2.2)
    ax.text(t_lab, 0.5 * SIGMA_SCALE, 2.52, "σ = ½", color="#ffffff",
            fontsize=15, family="serif", fontweight="bold", ha="center",
            zorder=12, path_effects=stroke)

    ax.set_xlim(t_focus - half_win, t_focus + half_win)
    ax.set_ylim(0, SIGMA_SCALE)
    ax.set_zlim(ZMIN, 2.65)
    ax.set_box_aspect((2 * half_win, SIGMA_SCALE, 2.65 - ZMIN))
    ax.view_init(elev=elev, azim=azim)
    try:
        ax.set_proj_type("persp", focal_length=0.6)
    except Exception:
        pass
    ax.axis("off")
    ax.set_position([-0.28, -0.30, 1.56, 1.60])  # zoom: crop into the box

    if caption:
        fig.text(0.022, 0.035,
                 "log |ζ(σ + it)| over the critical strip — the beams are "
                 "the first nine zeros, on σ = ½",
                 fontsize=12.5, family="serif", color=CAPTION)


def make_fig():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(FRAME_W / 100, FRAME_H / 100), dpi=100)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1], projection="3d")
    # static vignette overlay for depth (drawn above the 3D axes)
    vig_ax = fig.add_axes([0, 0, 1, 1], zorder=20)
    vig_ax.set_axis_off()
    yy, xx = np.mgrid[0:150, 0:300]
    r2 = ((xx - 150) / 175.0) ** 2 + ((yy - 75) / 95.0) ** 2
    alpha = (np.clip(r2 - 0.62, 0, 1) * 0.30).astype(np.float32)
    rgba = np.zeros((150, 300, 4), dtype=np.float32)
    rgba[..., 3] = alpha
    vig_ax.imshow(rgba, extent=[0, 1, 0, 1], origin="lower",
                  aspect="auto", zorder=20)
    return fig, ax, vig_ax


# ---------------------------------------------------------------- modes
def stills(idxs=(0, 48, 96, 144, 191)):
    os.makedirs(STILLS_DIR, exist_ok=True)
    data, mesh = load_data(), None
    mesh = build_mesh(data[0])
    fig, ax, vig = make_fig()
    for i in idxs:
        draw_frame(fig, ax, vig, data, mesh, i)
        out = os.path.join(STILLS_DIR, f"frame_{i:03d}.png")
        fig.savefig(out, dpi=100, facecolor=BG)
        print("wrote", out)


def frames():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    data = load_data()
    mesh = build_mesh(data[0])
    fig, ax, vig = make_fig()
    for i in range(N_FRAMES):
        out = os.path.join(FRAMES_DIR, f"frame_{i:03d}.png")
        if os.path.exists(out):
            continue  # deterministic render: safe to resume a partial run
        draw_frame(fig, ax, vig, data, mesh, i)
        fig.savefig(out, dpi=100, facecolor=BG)
        if i % 24 == 0:
            print("frame", i, flush=True)
    print("done", N_FRAMES, "frames")


def assemble():
    import subprocess

    mp4 = os.path.join(HERE, "zeta-3d.mp4")
    gif = os.path.join(HERE, "zeta-flyover.gif")
    subprocess.run(
        ["ffmpeg", "-y", "-framerate", str(FPS_MP4), "-i",
         os.path.join(FRAMES_DIR, "frame_%03d.png"),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4, os.path.getsize(mp4), "bytes")

    # GIF: every 2nd frame (12 fps), crossfade the tail into the head so
    # the loop is seamless, palette-optimised.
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
    tmp = "/tmp/zeta_gif_raw.gif"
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
