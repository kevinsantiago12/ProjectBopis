"""Blender 4.0 (numpy only, no scene). Makes the motorcab's texture sets in Saved/AssetGen/import/motorcab/ from the
glb's textures (saved as PNG by name into Saved/AssetGen/import/motorcab_src/tex/):

- T_Motorcab_<Bike|Cab>_BC / _N / _ORM (RGB, alpha dropped: the glb's BLEND alpha is what made it render broken),
  T_Motorcab_Bike_E (emissive).
- T_Motorcab_Cab_BC_NoNumber / _N_NoNumber / _ORM_NoNumber: "0953" (roof, twice), "0953 Maasin City" (sidecar
  nose) and the big flower on the sidecar's roof painted out (user: "clear out that design as well", "on the roof";
  the other flowers stay). Each stencil is covered with paint from elsewhere on the same panel, the same source in
  all three maps, so colour, roughness and the embossed outline go together. Stencils go in order, and a later one
  may borrow from an earlier one's patch (the flower fills the middle of its panel, between the two numbers).
- T_Motorcab_<Bike|Cab>_Mask (+ Cab _Mask_NoNumber), 2048: R = paint A, G = paint B, for M_Motorcab's recolour.
  Cab: A = the blue body paint, B = the red frame tubes (not the red seat). Bike: A = the red tank and fenders
  (not the lamps or the seat). B = the base colour's alpha: the spoke wheels are flat discs cut out by it, which the
  Spokes instances (masked) use as their opacity mask.
Prints each paint's reference brightness (median max(R,G,B), linear), which M_Motorcab divides by.
Run: blender --background --factory-startup --python Tools/AssetGen/motorcab_textures_bl.py [-- preview]"""
import os
import sys

import bpy
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "Saved", "AssetGen", "import", "motorcab_src", "tex")
OUT = os.path.join(ROOT, "Saved", "AssetGen", "import", "motorcab")
PREVIEW = os.path.join(ROOT, "Saved", "AssetGen", "preview", "motorcab")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# Stencils to paint out: the box around it, the panel it may borrow paint from ((x0, y0, x1, y1), 4096 px, top-left
# origin), and whether to fill its holes (the flower's blue centre and stamens sit inside its white petals).
STENCILS = [
    ("roof 0953 top",    (2380, 185, 2805, 305),   (2290, 60, 2880, 1000),   False),
    ("roof 0953 bottom", (2365, 830, 2805, 945),   (2290, 60, 2880, 1000),   False),
    ("nose 0953 Maasin", (2190, 3130, 2385, 3550), (1960, 2910, 2490, 3760), False),
    ("roof flower",      (2330, 340, 2810, 785),   (2290, 60, 2880, 1000),   True),
]
GROW = 9      # px around the stencil: its embossed outline in the normal map sits just outside the letters
FEATHER = 3
CAB_EXCLUDE_B = [(1780, 2080, 2360, 2860)]                          # the red seat, which stays red
BIKE_EXCLUDE_A = [(2600, 3350, 4096, 4096), (2340, 1780, 2980, 2700)]  # lamps and dials; the seat


def p(*a):
    print("[MOTORCAB]", *a, flush=True)


def load(name, alpha=False):
    img = bpy.data.images.load(os.path.join(SRC, name))
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    a = a.reshape(h, w, 4)[::-1]   # row 0 = top
    return (a[:, :, :3].copy(), a[:, :, 3].copy()) if alpha else a[:, :, :3].copy()


def save(arr, name):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    rgba = np.ones((h, w, 4), np.float32)
    rgba[:, :, :3] = np.clip(arr, 0, 1)
    img.pixels.foreach_set(rgba[::-1].ravel())
    img.filepath_raw = os.path.join(OUT, name + ".png")
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    p("wrote", name, w, h)


def hsv(rgb):
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    d = mx - mn
    s = np.where(mx > 1e-5, d / np.maximum(mx, 1e-5), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    dd = np.maximum(d, 1e-5)
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60.0
    h = np.where(d < 1e-5, 0, h)
    return h, s, mx


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def dilate(m, r):
    out = m.copy()
    for _ in range(r):
        g = out.copy()
        g[1:] |= out[:-1]
        g[:-1] |= out[1:]
        g[:, 1:] |= out[:, :-1]
        g[:, :-1] |= out[:, 1:]
        out = g
    return out


def blur(a, r):
    k = 2 * r + 1
    pad = np.pad(a, r, mode="edge")
    c = np.cumsum(np.cumsum(pad, 0), 1)
    c = np.pad(c, ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def white(rgb):
    _, s, v = hsv(rgb)
    return (v > 0.5) & (s < 0.3)


def fill_holes(m):
    """m plus everything it encloses: background is what reaches the box's edge without crossing m."""
    bg = np.zeros_like(m)
    bg[0, :], bg[-1, :], bg[:, 0], bg[:, -1] = ~m[0, :], ~m[-1, :], ~m[:, 0], ~m[:, -1]
    while True:
        g = bg.copy()
        g[1:] |= bg[:-1]
        g[:-1] |= bg[1:]
        g[:, 1:] |= bg[:, :-1]
        g[:, :-1] |= bg[:, 1:]
        g &= ~m
        if (g == bg).all():
            return ~bg
        bg = g


def paint_out(bc, n, orm):
    bc, n, orm = bc.copy(), n.copy(), orm.copy()
    H, W = bc.shape[:2]
    whites0 = white(bc)
    # every stencil's grown mask, so no stencil borrows from one still to be done
    masks = []
    for name, (x0, y0, x1, y1), panel, holes in STENCILS:
        m = np.zeros((H, W), bool)
        box = dilate(whites0[y0:y1, x0:x1], GROW)
        m[y0:y1, x0:x1] = fill_holes(box) if holes else box
        masks.append(m)
    offsets = [(int(round(r * np.cos(a))), int(round(r * np.sin(a))))
               for r in (120, 150, 180, 220, 260, 300, 350, 400, 450, 500)
               for a in np.linspace(0, 2 * np.pi, 32, endpoint=False)]
    for k, ((name, _, (px0, py0, px1, py1), _), m) in enumerate(zip(STENCILS, masks)):
        # from the textures as patched so far: sources stay clear of this and later stencils, and of every white
        # mark by its outline's width too (the flowers' emboss, rivets)
        taken = dilate(np.logical_or.reduce(masks[k:]), FEATHER)
        usable = (bc.max(axis=2) > 0.06) & ~dilate(white(bc), GROW + FEATHER) & ~taken
        # full cover over the grown stencil, fading out over FEATHER px beyond it
        fade = np.where(m, 1.0, blur(m.astype(np.float32), FEATHER))
        ys, xs = np.nonzero(fade > 0.01)
        filled = np.zeros(len(ys), bool)
        sy = np.zeros(len(ys), int)
        sx = np.zeros(len(ys), int)
        scored = []
        for dx, dy in offsets:
            ty, tx = ys + dy, xs + dx
            inside = (ty >= py0) & (ty < py1) & (tx >= px0) & (tx < px1)
            ok = np.zeros(len(ys), bool)
            ok[inside] = usable[ty[inside], tx[inside]]
            scored.append((ok.mean(), -abs(dy) - abs(dx), dx, dy, ok))
        scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
        used = []
        for frac, _, dx, dy, ok in scored:
            take = ok & ~filled
            if take.any():
                sy[take], sx[take] = ys[take] + dy, xs[take] + dx
                filled |= take
                used.append((dx, dy, round(float(take.mean()), 3)))
            if filled.all():
                break
        p("%s: %d px, %d offsets, first %s, unfilled %d" % (name, len(ys), len(used), used[:4], int((~filled).sum())))
        ys, xs, sy, sx = ys[filled], xs[filled], sy[filled], sx[filled]
        w = fade[ys, xs][:, None]
        for img in (bc, n, orm):
            img[ys, xs] = img[ys, xs] * (1 - w) + img[sy, sx] * w
    nv = n * 2 - 1
    nv /= np.maximum(np.linalg.norm(nv, axis=2, keepdims=True), 1e-5)
    return bc, nv * 0.5 + 0.5, orm


def hue_band(h, centre, full, zero):
    d = np.abs((h - centre + 180) % 360 - 180)
    return 1 - smooth(full, zero, d)


def cut(m, rects):
    for x0, y0, x1, y1 in rects:
        m[y0:y1, x0:x1] = 0
    return m


def half(m):
    return (m[0::2, 0::2] + m[1::2, 0::2] + m[0::2, 1::2] + m[1::2, 1::2]) / 4


def masks(bc, kind, alpha):
    h, s, v = hsv(bc)
    if kind == "Cab":
        # fades in from low saturation, so thin and worn paint over the primer takes the new colour too (else it
        # stays blue in the recolours); plain grey metal (S < 0.08) stays out
        a = hue_band(h, 220, 30, 50) * smooth(0.08, 0.40, s) * smooth(0.03, 0.10, v)
        b = cut(hue_band(h, 0, 9, 17) * smooth(0.4, 0.6, s) * smooth(0.08, 0.15, v), CAB_EXCLUDE_B)
    else:
        a = cut(hue_band(h, 0, 9, 17) * smooth(0.4, 0.6, s) * smooth(0.08, 0.15, v), BIKE_EXCLUDE_A)
        b = np.zeros_like(a)
    lin = to_linear(bc).max(axis=2)
    for label, m in (("A", a), ("B", b)):
        sel = m > 0.9
        if sel.any():
            p("%s paint %s: %.1f%% of texels, reference max(RGB) linear %.4f, median colour linear %s" % (
                kind, label, 100.0 * sel.mean(), float(np.median(lin[sel])),
                [round(float(np.median(to_linear(bc[..., c])[sel])), 4) for c in range(3)]))
    out = np.zeros(bc.shape, np.float32)
    out[..., 0], out[..., 1], out[..., 2] = a, b, alpha
    return np.stack([half(out[..., c]) for c in range(3)], axis=2)


os.makedirs(OUT, exist_ok=True)
bike_bc, bike_alpha = load("motorbike__PrincipledBSDF__BaseColor.png", alpha=True)
bike = {"BC": bike_bc, "N": load("motorbike__NormalMap__Color.png"), "ORM": load("motorbike__SeparateColor__Color.png")}
for k, v in bike.items():
    save(v, "T_Motorcab_Bike_" + k)
save(masks(bike["BC"], "Bike", bike_alpha), "T_Motorcab_Bike_Mask")
save(load("motorbike__PrincipledBSDF__EmissionColor.png"), "T_Motorcab_Bike_E")
del bike, bike_bc, bike_alpha

cab_bc, cab_alpha = load("CANOBI__PrincipledBSDF__BaseColor.png", alpha=True)
cab = {"BC": cab_bc, "N": load("CANOBI__NormalMap__Color.png"), "ORM": load("CANOBI__SeparateColor__Color.png")}
for k, v in cab.items():
    save(v, "T_Motorcab_Cab_" + k)
save(masks(cab["BC"], "Cab", cab_alpha), "T_Motorcab_Cab_Mask")
plain = dict(zip(("BC", "N", "ORM"), paint_out(cab["BC"], cab["N"], cab["ORM"])))
for k, v in plain.items():
    save(v, "T_Motorcab_Cab_%s_NoNumber" % k)
save(masks(plain["BC"], "Cab", cab_alpha), "T_Motorcab_Cab_Mask_NoNumber")   # the stencils were opaque

if "preview" in args:  # before/after crops of each stencil, BC over N, for a look
    os.makedirs(PREVIEW, exist_ok=True)
    for name, (x0, y0, x1, y1), _, _ in STENCILS:
        pad = 40
        sl = (slice(max(y0 - pad, 0), y1 + pad), slice(max(x0 - pad, 0), x1 + pad))
        rows = [np.concatenate([cab[k][sl], plain[k][sl]], axis=1) for k in ("BC", "N", "ORM")]
        img = np.concatenate(rows, axis=0)
        h, w = img.shape[:2]
        im = bpy.data.images.new("pv", w, h, alpha=False)
        rgba = np.ones((h, w, 4), np.float32)
        rgba[..., :3] = img
        im.pixels.foreach_set(rgba[::-1].ravel())
        im.filepath_raw = os.path.join(PREVIEW, "nonumber_%s.png" % name.replace(" ", "_"))
        im.file_format = "PNG"
        im.save()
    for kind, src in (("Cab", "T_Motorcab_Cab_Mask_NoNumber"), ("Bike", "T_Motorcab_Bike_Mask")):
        p("mask preview", kind, os.path.join(OUT, src + ".png"))
