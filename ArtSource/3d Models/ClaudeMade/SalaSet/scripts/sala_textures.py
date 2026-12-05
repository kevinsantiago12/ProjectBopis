"""Procedural textures for the wooden sala set. Seamless (FFT noise, wrapped stamps). Normal maps DirectX.
  Wood    T_SalaWood_D/N/ORM    1024, varnished narra-style hardwood, grain along U. UV 1 = 1.0 m along U, 0.5 m across (V).
  Fabric  T_SalaFabric_D/N/ORM  1024, faded floral cushion cloth, UV 1 = 0.5 m. D alpha unused.
Run: blender --background --factory-startup --python sala_textures.py -- <out dir>"""
import bpy, sys, os, math, numpy as np

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(23)
S = 1024


def fnoise(h, w, beta=2.0, aniso=(1.0, 1.0)):
    # aniso (rows, cols): a larger factor smooths that axis, so (1, 14) gives streaks running along U
    f = np.fft.fft2(rng.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None] * h * aniso[0]
    fx = np.fft.fftfreq(w)[None, :] * w * aniso[1]
    r = np.sqrt(fx * fx + fy * fy); r[0, 0] = 1
    n = np.real(np.fft.ifft2(f / r ** (beta / 2)))
    return (n - n.min()) / (n.max() - n.min())


def blur(a, px):
    k = np.exp(-(np.fft.fftfreq(a.shape[0])[:, None] ** 2 + np.fft.fftfreq(a.shape[1])[None, :] ** 2) * (2 * np.pi * px) ** 2 / 2)
    return np.real(np.fft.ifft2(np.fft.fft2(a) * k))


def normal_from(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength
    n = np.dstack([-dx, -dy, np.ones_like(h)])
    return n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5


def save(name, rgb, linear=False):
    p = np.dstack([np.clip(rgb, 0, 1), np.ones(rgb.shape[:2])]).astype(np.float32)[::-1]
    im = bpy.data.images.new(name, S, S, alpha=False)
    if linear: im.colorspace_settings.name = 'Non-Color'
    im.pixels = p.ravel()
    im.filepath_raw = os.path.join(out, name + ".png"); im.file_format = 'PNG'; im.save()
    print("SAVED", name)


def c(*v):
    return np.array(v, np.float32) / 255


# ------------------------------------------------------------------ wood: grain lines run along U (image columns)
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
warp = fnoise(S, S, 3.6, aniso=(1.0, 14.0)) * 2.2 + fnoise(S, S, 2.2, aniso=(1.0, 6.0)) * 0.25
ph = yy / S * 18 + warp * 6                                              # growth rings, uneven spacing, wraps in V
fr = ph - np.floor(ph)
late = np.clip(1 - np.abs(fr - 0.8) / 0.12, 0, 1) ** 1.5                 # soft dark latewood line in each ring
pores = fnoise(S, S, 0.6, aniso=(1.0, 30.0))                            # fine streaks along the grain
fig = fnoise(S, S, 2.6, aniso=(1.0, 3.0))
board = fnoise(S, S, 3.0, aniso=(1.0, 10.0))                             # slow colour change across the board
base = c(104, 50, 30) * (0.85 + 0.3 * board[..., None])
dark = c(58, 26, 15)
D = base * (1 - late[..., None] * 0.45) + dark * late[..., None] * 0.45
D = D * (0.88 + 0.24 * pores[..., None]) * (0.92 + 0.16 * fig[..., None])
scr = (fnoise(S, S, 0.8, aniso=(1.0, 4.0)) > 0.86).astype(np.float32) * (fig > 0.5)   # a few worn scratches
D = D * (1 - scr[..., None] * 0.25) + c(150, 96, 60) * scr[..., None] * 0.25
save("T_SalaWood_D", D)
save("T_SalaWood_N", normal_from(late * 0.4 + pores * 0.3 - scr * 0.3, 2.5), True)
rough = 0.32 + 0.12 * fig + 0.15 * scr + 0.05 * late
save("T_SalaWood_ORM", np.dstack([np.ones_like(rough), rough, np.zeros_like(rough)]), True)

# ------------------------------------------------------------------ fabric: faded floral print on cream, tiling 0.5 m
PX = 50.0 / S                                                            # cm per px
ground = c(222, 208, 184)
D = np.ones((S, S, 3), np.float32) * ground
ink = np.zeros((S, S), np.float32)


def stamp(cx, cy, fn, rad):
    """Paint mask fn(dx, dy) (cm) into a wrapped window around (cx, cy) px; returns (ys, xs, mask)."""
    r = int(rad / PX) + 2
    ys = (np.arange(int(cy) - r, int(cy) + r + 1)) % S
    xs = (np.arange(int(cx) - r, int(cx) + r + 1)) % S
    dy = (np.arange(int(cy) - r, int(cy) + r + 1) - cy)[:, None] * PX
    dx = (np.arange(int(cx) - r, int(cx) + r + 1) - cx)[None, :] * PX
    return np.ix_(ys, xs), np.clip(fn(dx, dy), 0, 1)


def lay(idx, m, col):
    D[idx] = D[idx] * (1 - m[..., None]) + col * m[..., None]


petal_cols = [c(168, 62, 74), c(186, 92, 96), c(140, 52, 66), c(196, 120, 110)]
leaf_col, leaf_dark = c(112, 122, 74), c(84, 96, 58)
# positions: jittered grid (no fixed cycle), flowers of mixed sizes
cells = 7
for gy in range(cells):
    for gx in range(cells):
        cx = (gx + rng.uniform(0.15, 0.85)) * S / cells
        cy = (gy + rng.uniform(0.15, 0.85)) * S / cells
        R = rng.uniform(1.9, 3.0)                       # flower radius, cm
        rot = rng.uniform(0, 2 * np.pi)
        # leaves first, two or three, under the flower
        for k in range(rng.integers(2, 4)):
            a = rot + k * 2.3 + rng.uniform(-0.4, 0.4)
            L, Wd = R * rng.uniform(0.9, 1.25), R * 0.3
            lx, ly = cx + math.cos(a) * R * 1.1 / PX, cy + math.sin(a) * R * 1.1 / PX
            def leaf(dx, dy, a=a, L=L, Wd=Wd):
                u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a)
                return (1 - (u / L) ** 2 - (v / Wd) ** 2) * 6
            idx, m = stamp(lx, ly, leaf, L)
            lay(idx, m, leaf_col if k % 2 else leaf_dark)
        col = petal_cols[rng.integers(0, len(petal_cols))]
        npet = rng.integers(5, 7)
        def flower(dx, dy, R=R, rot=rot, npet=npet):
            r = np.sqrt(dx * dx + dy * dy); th = np.arctan2(dy, dx) - rot
            edge = R * (0.72 + 0.28 * np.abs(np.cos(th * npet / 2)))
            return (edge - r) * 4
        idx, m = stamp(cx, cy, flower, R)
        lay(idx, m, col)
        def vein(dx, dy, R=R, rot=rot, npet=npet):           # darker lines between petals
            r = np.sqrt(dx * dx + dy * dy); th = np.arctan2(dy, dx) - rot
            return (np.abs(np.cos(th * npet / 2)) < 0.12) * (r < R * 0.8) * 0.6
        idx, m = stamp(cx, cy, vein, R)
        lay(idx, m, col * 0.7)
        idx, m = stamp(cx, cy, lambda dx, dy, R=R: (R * 0.22 - np.sqrt(dx * dx + dy * dy)) * 8, R * 0.3)
        lay(idx, m, c(206, 164, 92))
# small scattered buds between
for _ in range(70):
    cx, cy = rng.uniform(0, S, 2); R = rng.uniform(0.5, 0.9)
    idx, m = stamp(cx, cy, lambda dx, dy, R=R: (R - np.sqrt(dx * dx + dy * dy)) * 6, R)
    lay(idx, m, petal_cols[rng.integers(0, 4)] * 0.95)
weave = ((np.mgrid[0:S, 0:S][0] % 3) < 1) * 0.5 + ((np.mgrid[0:S, 0:S][1] % 3) < 1) * 0.5
grain = fnoise(S, S, 0.5)
fade = fnoise(S, S, 3.0)
D = D * 0.7 + ground * 0.3                                           # sun-faded print
D = D * (0.93 + 0.07 * grain[..., None]) * (0.92 + 0.08 * fade[..., None])
grime = np.clip((fnoise(S, S, 3.2) - 0.6) * 2, 0, 1)                    # a few soft stains
D = D * (1 - grime[..., None] * 0.18)
save("T_SalaFabric_D", D)
save("T_SalaFabric_N", normal_from(weave * 0.35 + grain * 0.25, 2.0), True)
rough = 0.88 + 0.06 * grain
save("T_SalaFabric_ORM", np.dstack([np.ones_like(rough) - weave * 0.05, rough, np.zeros_like(rough)]), True)
print("DONE")
