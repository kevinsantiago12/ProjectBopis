"""Blender 4.0 (numpy only, no scene). Makes the motorcab's texture sets in Saved/AssetGen/import/motorcab/ from the
glb's textures (saved as PNG by name into Saved/AssetGen/import/motorcab_src/tex/):

- T_Motorcab_<Bike|Cab>_BC / _N / _ORM (RGB, alpha dropped: the glb's BLEND alpha is what made it render broken),
  T_Motorcab_Bike_E (emissive).
- T_Motorcab_Cab_BC_NoNumber / _N_NoNumber / _ORM_NoNumber: "0953" (roof, twice), "0953 Maasin City" (sidecar
  nose) and the big flower on the sidecar's roof painted out (user: "clear out that design as well", "on the roof").
  Each stencil is covered with paint from elsewhere on the same panel, the same source in all three maps, so colour,
  roughness and the embossed outline go together. Stencils go in order, and a later one may borrow from an earlier
  one's patch (the flower fills the middle of its panel, between the two numbers).
- No flowers anywhere, and no Substance Painter logo (2026-11-15, user: "remove the flower from whatever we have
  already", "and remove the substance logo"): the other three flowers (FLOWERS) go from both cab sets, the roof one
  from the Numbered set too, and the logo (an S in square brackets, LOGOS) from both of the bike's side covers. The
  Numbered set keeps its "0953 Maasin City".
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
# User, 2026-11-15: "remove the flower from whatever we have already", "and remove the substance logo". Painted out of
# every set, the Numbered one too. A flower's mask is its embossed outline in the normal map, filled (the side one is
# half under rust, and two lie on white paint); the logo's is its yellow plus its outline. Only shapes of a real size
# count, so the rivets beside the rear flowers stay. A patch comes only from its stencil's own UV island, never from
# an embossed spot, and for a flower it may be white paint.
FLOWERS = [
    ("side flower",        (240, 880, 560, 1200),    (40, 600, 780, 1700),     "flower"),
    ("rear flower top",    (3568, 50, 3752, 240),    (3500, 20, 3800, 960),    "flower"),
    ("rear flower bottom", (3540, 690, 3740, 885),   (3500, 20, 3800, 960),    "flower"),
]
ROOF_FLOWER_NUMBERED = ("roof flower",  (2330, 340, 2810, 785),   (2290, 60, 2880, 1000),   True)
# the Substance Painter logo (an S in square brackets) on the bike's two side covers
LOGOS = [
    ("logo left",  (2420, 800, 2612, 985),  (2300, 640, 3150, 1120), "yellow"),
    ("logo right", (2835, 785, 3027, 975),  (2300, 640, 3150, 1120), "yellow"),
]
# User, 2026-11-16: "can you reduce the peeled off paint". On a painted panel (the cab: a UV island at least PEEL_ISLAND
# paint; the bike, whose islands touch: mostly paint within PEEL_REACH px), the
# bare metal, primer and rust showing through take the panel's own paint again (colour and roughness, metallic off),
# except a band of PEEL_EDGE px along the panel's edges and PEEL_KEEP of the patches, kept in clumps. The rusted
# panels inside the sidecar aren't painted panels, so they stay.
PEEL_REACH = 40
PEEL_EDGE = 6
PEEL_KEEP = 0.2
PEEL_ISLAND = 0.35   # cab: an island at least this much paint is a painted panel (its pale worn edge band included)
# "and the motorcycle seat, it looks shiny instead of leather": matte, roughness at least SEAT_ROUGH, not metallic
BIKE_SEAT = (2330, 1740, 2975, 2680)
SEAT_ROUGH = 0.7
SEAT_BUMP = 0.25   # "remove the stain from the seat altogether and reduce the bumpiness": stains painted over, normal x0.25
NUMBER_BOXES = [s[1] for s in STENCILS[:3]]   # the Numbered set's "0953"s and town stay as they are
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


def yellow(rgb):
    h, s, v = hsv(rgb)
    return (np.abs(h - 55) < 15) & (s > 0.5) & (v > 0.5)


def decal(rgb):
    return white(rgb) | yellow(rgb)


def big_parts(m, min_px):
    """m without its connected parts smaller than min_px (rivets, specks)"""
    lab = np.zeros(m.shape, np.int32)
    keep = np.zeros(m.shape, bool)
    cur = 0
    H, W = m.shape
    for y, x in zip(*np.nonzero(m)):
        if lab[y, x]:
            continue
        cur += 1
        stack, part = [(y, x)], []
        lab[y, x] = cur
        while stack:
            cy, cx = stack.pop()
            part.append((cy, cx))
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = cur
                    stack.append((ny, nx))
        if len(part) >= min_px:
            ys, xs = zip(*part)
            keep[list(ys), list(xs)] = True
    return keep


def stencil_mask(mode, bc_box, n_box):
    """True/False: white letters (holes filled or not). "flower"/"yellow": that colour plus the embossed outline in
    the normal map, big parts only, holes filled."""
    if mode in (True, False):
        box = dilate(white(bc_box), GROW)
        return fill_holes(box) if mode else box
    nv = n_box * 2 - 1
    emboss = np.degrees(np.arccos(np.clip(nv[..., 2] / np.maximum(np.linalg.norm(nv, axis=2), 1e-5), -1, 1))) > 3
    # a flower's shape is its embossed outline (its white may sit on white paint, or under rust); the logo's is its
    # yellow and outline
    shape = emboss if mode == "flower" else (yellow(bc_box) | emboss)
    m = big_parts(dilate(shape, 2), 600)
    return fill_holes(dilate(m, GROW))


def own_island(alpha, x, y, f=4):
    """the UV island (alpha > 0.5, connected at 1/f size) holding texel (x, y)"""
    small = alpha[::f, ::f] > 0.5
    h, w = small.shape
    seen = np.zeros_like(small)
    stack = [(y // f, x // f)]
    seen[stack[0]] = True
    while stack:
        cy, cx = stack.pop()
        for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
            if 0 <= ny < h and 0 <= nx < w and small[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                stack.append((ny, nx))
    return np.repeat(np.repeat(seen, f, 0), f, 1) & (alpha > 0.5)


def paint_out(bc, n, orm, stencils, alpha):
    bc, n, orm = bc.copy(), n.copy(), orm.copy()
    H, W = bc.shape[:2]
    nv0 = n * 2 - 1
    embossed = dilate(nv0[..., 2] / np.maximum(np.linalg.norm(nv0, axis=2), 1e-5) < np.cos(np.radians(3)), 4)
    # every stencil's grown mask, so no stencil borrows from one still to be done
    masks = []
    for name, (x0, y0, x1, y1), panel, mode in stencils:
        m = np.zeros((H, W), bool)
        m[y0:y1, x0:x1] = stencil_mask(mode, bc[y0:y1, x0:x1], n[y0:y1, x0:x1])
        masks.append(m)
    offsets = [(int(round(r * np.cos(a))), int(round(r * np.sin(a))))
               for r in (120, 150, 180, 220, 260, 300, 350, 400, 450, 500)
               for a in np.linspace(0, 2 * np.pi, 32, endpoint=False)]
    for k, ((name, (x0, y0, x1, y1), (px0, py0, px1, py1), mode), m) in enumerate(zip(stencils, masks)):
        # from the textures as patched so far: sources stay clear of this and later stencils, and of every white or
        # yellow mark by its outline's width too (the flowers' emboss, rivets, the logo's other half)
        taken = dilate(np.logical_or.reduce(masks[k:]), FEATHER)
        marks = white(bc)
        if mode == "flower":   # white paint is a fair source only where the flower lies on white (the top rear one)
            ring0 = dilate(m, 14) & ~dilate(m, 4)
            if white(bc[ring0][None])[0].mean() > 0.5:
                marks = np.zeros((H, W), bool)
        usable = (bc.max(axis=2) > 0.06) & ~dilate(marks | yellow(bc), GROW + FEATHER) & ~taken
        if mode in ("flower", "yellow"):   # only from the stencil's own UV island, and nowhere embossed (rivets)
            cy, cx = [int(v.mean()) for v in np.nonzero(m)]
            usable &= own_island(alpha, cx, cy) & ~embossed
            ring1 = dilate(m, 14) & ~dilate(m, 4)
            on_white = white(bc[ring1][None])[0].mean() > 0.5
            if not on_white and (orm[ring1][:, 2] > 0.5).mean() < 0.5:   # nor from bare metal, unless it lies on it
                usable &= ~dilate(orm[..., 2] > 0.5, 3)
        # full cover over the grown stencil, fading out over FEATHER px beyond it
        fade = np.where(m, 1.0, blur(m.astype(np.float32), FEATHER))
        ys, xs = np.nonzero(fade > 0.01)
        filled = np.zeros(len(ys), bool)
        sy = np.zeros(len(ys), int)
        sx = np.zeros(len(ys), int)
        scored = []
        # a flower's patch should match what surrounds it (the bottom rear one is on blue, under a white field)
        ring = dilate(m, 14) & ~dilate(m, 4) & usable
        ring_c = bc[ring].mean(axis=0) if mode == "flower" and ring.any() else None
        for dx, dy in offsets:
            ty, tx = ys + dy, xs + dx
            inside = (ty >= py0) & (ty < py1) & (tx >= px0) & (tx < px1)
            ok = np.zeros(len(ys), bool)
            ok[inside] = usable[ty[inside], tx[inside]]
            score = ok.mean()
            if ring_c is not None and ok.any():
                score -= 2.0 * float(np.linalg.norm(bc[ty[ok], tx[ok]].mean(axis=0) - ring_c))
            scored.append((score, -abs(dy) - abs(dx), dx, dy, ok))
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


def paint_fields(bc, kind):
    """paint A and paint B coverage, 0..1, at full size"""
    h, s, v = hsv(bc)
    if kind == "Cab":
        # fades in from low saturation, so thin and worn paint over the primer takes the new colour too (else it
        # stays blue in the recolours); plain grey metal (S < 0.08) stays out
        a = hue_band(h, 220, 30, 50) * smooth(0.08, 0.40, s) * smooth(0.03, 0.10, v)
        b = cut(hue_band(h, 0, 9, 17) * smooth(0.4, 0.6, s) * smooth(0.08, 0.15, v), CAB_EXCLUDE_B)
    else:
        a = cut(hue_band(h, 0, 9, 17) * smooth(0.4, 0.6, s) * smooth(0.08, 0.15, v), BIKE_EXCLUDE_A)
        b = np.zeros_like(a)
    return a, b


def rects_mask(shape, rects):
    m = np.zeros(shape, bool)
    for x0, y0, x1, y1 in rects:
        m[y0:y1, x0:x1] = True
    return m


def lowfreq_noise(shape, cell, seed):
    g = np.random.default_rng(seed).standard_normal((shape[0] // cell + 2, shape[1] // cell + 2)).astype(np.float32)
    up = np.repeat(np.repeat(g, cell, 0), cell, 1)[:shape[0], :shape[1]]
    return blur(up, cell // 2)


def island_labels(alpha, f=4):
    """every UV island (alpha > 0.5, connected at 1/f size), labelled 1.. at full size"""
    small = alpha[::f, ::f] > 0.5
    h, w = small.shape
    lab = np.zeros((h, w), np.int32)
    cur = 0
    for y, x in zip(*np.nonzero(small)):
        if lab[y, x]:
            continue
        cur += 1
        stack = [(y, x)]
        lab[y, x] = cur
        while stack:
            cy, cx = stack.pop()
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < h and 0 <= nx < w and small[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = cur
                    stack.append((ny, nx))
    return np.repeat(np.repeat(lab, f, 0), f, 1) * (alpha > 0.5)


def repaint(bc, n, orm, kind, alpha, keep_rects=()):
    """Less peeled paint (PEEL_*): on painted panels, the bare metal, primer and rust showing through are painted over
    with the panel's own paint, except a thin band along each panel edge and PEEL_KEEP of the patches, in clumps."""
    bc, orm = bc.copy(), orm.copy()
    H, W = bc.shape[:2]
    a, b = paint_fields(bc, kind)
    h, s, v = hsv(bc)
    inside = alpha > 0.5
    metal = orm[..., 2] > 0.5
    worn = inside & (a < 0.5) & (b < 0.5) & (metal | ((np.abs(h - 28) < 22) & (s > 0.18)) | ((s < 0.15) & (v > 0.35)))
    worn &= ~rects_mask((H, W), keep_rects)
    edge = blur(inside.astype(np.float32), PEEL_EDGE) < 0.98
    fills, weights = [], []
    reach = np.zeros((H, W), bool)
    for f in (a, b):
        src = (f > 0.5) & inside & ~dilate(worn, 2)
        if not src.any():
            continue
        reach |= blur((f > 0.5).astype(np.float32), PEEL_REACH) > 0.45   # mostly paint around: a painted panel
        w1, w2 = blur(src.astype(np.float32), 24), blur(src.astype(np.float32), 80)
        col = []
        for img in [bc[..., c] for c in range(3)] + [orm[..., 1]]:
            c1 = blur(img * src, 24) / np.maximum(w1, 1e-4)
            c2 = blur(img * src, 80) / np.maximum(w2, 1e-4)
            col.append(np.where(w1 > 0.02, c1, c2))
        fills.append(np.stack(col, 2))
        weights.append(np.maximum(w1, w2 * 0.1))
    if not fills:
        return bc, orm
    k = np.argmax(np.stack(weights, 0), axis=0) if len(fills) > 1 else np.zeros((H, W), int)
    fill = np.where((k == 0)[..., None], fills[0], fills[-1])
    noise = lowfreq_noise((H, W), 48, 7 if kind == "Cab" else 11)
    if kind == "Cab":   # the cab's islands are apart: an island that's mostly paint is a painted panel, edge band too
        lab = island_labels(alpha)
        painted = (a > 0.5) | (b > 0.5)
        tot = np.bincount(lab.ravel())
        share = np.bincount(lab.ravel(), weights=painted.ravel().astype(np.float64)) / np.maximum(tot, 1)
        reach = (share[lab] > PEEL_ISLAND) & (lab > 0)
    wn = worn & reach
    clump = noise > np.quantile(noise[wn], 1 - PEEL_KEEP) if wn.any() else np.zeros((H, W), bool)
    on_a = k == 0   # the frame tubes (paint B) are thin: kept clumps and an edge band would cut them into stripes
    rep = wn & ~((edge | clump) & on_a)
    w = np.maximum(rep.astype(np.float32), blur(rep.astype(np.float32), 4) * wn)[..., None]   # feathered into what's kept
    grain = (1 + 0.03 * lowfreq_noise((H, W), 2, 3))[..., None]
    bc = bc * (1 - w) + fill[..., :3] * grain * w
    orm[..., 1] = orm[..., 1] * (1 - w[..., 0]) + fill[..., 3] * w[..., 0]
    orm[..., 2] = orm[..., 2] * (1 - w[..., 0])
    p("%s: peeled %.2f%% of texels, %.2f%% repainted" % (kind, 100 * wn.mean(), 100 * rep.mean()))
    return np.clip(bc, 0, 1), orm


def leather_seat(bc, n, orm, alpha):
    """the bike's seat as plain leather: no stains, matte, gentler bumps (user, 2026-11-16: "it looks shiny instead of
    leather", "remove the stain from the seat altogether and reduce the bumpiness")"""
    bc, n, orm = bc.copy(), n.copy(), orm.copy()
    x0, y0, x1, y1 = BIKE_SEAT
    m = np.zeros(bc.shape[:2], bool)
    m[y0:y1, x0:x1] = alpha[y0:y1, x0:x1] > 0.5   # by coverage: the strap across it is near black
    h, s, v = hsv(bc)
    # stains: the pale scuffs on the leather and the yellow smear on the strap. What's left is the leather and the strap.
    lv = np.median(v[m & (s > 0.4) & (v > 0.1)])
    stain = m & (((v > lv * 1.1) & (s < 0.62)) | ((np.abs(h - 50) < 20) & (s > 0.3) & (v > 0.12)))
    stain = dilate(stain, 2) & m
    clean = m & ~stain
    # the strap across the middle: the rows that are mostly near-black. Its stains take its own dark, flat colour;
    # the leather's take the clean leather around them.
    rows = np.nonzero(((v < 0.08) & m).sum(axis=1) > 0.4 * np.maximum(m.sum(axis=1), 1))[0]
    strap = np.zeros_like(m)
    if len(rows):
        strap[rows.min():rows.max() + 1] = True
        strap &= m
        bc[strap] = np.median(bc[strap & clean & (v < 0.08)], axis=0)   # a plain black strap: one colour across
    leather = clean & ~strap
    todo = stain & ~strap
    for r in (16, 48, 120):
        w = blur(leather.astype(np.float32), r)
        col = np.stack([blur(bc[..., c] * leather, r) for c in range(3)], 2) / np.maximum(w, 1e-4)[..., None]
        take = todo & (w > 0.05)
        bc[take] = col[take]
        todo &= ~take
    r = SEAT_ROUGH + 0.05 * lowfreq_noise(bc.shape[:2], 24, 5)
    orm[..., 1] = np.where(m, r, orm[..., 1])
    orm[..., 2] = np.where(m, 0, orm[..., 2])
    nv = n * 2 - 1
    nv[..., :2] *= np.where(m, SEAT_BUMP, 1.0)[..., None]
    nv /= np.maximum(np.linalg.norm(nv, axis=2, keepdims=True), 1e-5)
    n = nv * 0.5 + 0.5
    p("seat: %d texels, %.1f%% stained (painted over), roughness %.2f, bumps x%.2f" % (
        m.sum(), 100.0 * (m & ~clean).sum() / m.sum(), SEAT_ROUGH, SEAT_BUMP))
    return np.clip(bc, 0, 1), n, orm


def masks(bc, kind, alpha):
    a, b = paint_fields(bc, kind)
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


def preview(label, before, after, stencils):
    """before/after crops of each stencil, BC over N over ORM, for a look"""
    os.makedirs(PREVIEW, exist_ok=True)
    for name, (x0, y0, x1, y1), _, _ in stencils:
        pad = 40
        sl = (slice(max(y0 - pad, 0), y1 + pad), slice(max(x0 - pad, 0), x1 + pad))
        rows = [np.concatenate([before[k][sl], after[k][sl]], axis=1) for k in ("BC", "N", "ORM")]
        img = np.concatenate(rows, axis=0)
        h, w = img.shape[:2]
        im = bpy.data.images.new("pv", w, h, alpha=False)
        rgba = np.ones((h, w, 4), np.float32)
        rgba[..., :3] = np.clip(img, 0, 1)
        im.pixels.foreach_set(rgba[::-1].ravel())
        im.filepath_raw = os.path.join(PREVIEW, "%s_%s.png" % (label, name.replace(" ", "_")))
        im.file_format = "PNG"
        im.save()


os.makedirs(OUT, exist_ok=True)
bike_bc, bike_alpha = load("motorbike__PrincipledBSDF__BaseColor.png", alpha=True)
bike = {"BC": bike_bc, "N": load("motorbike__NormalMap__Color.png"), "ORM": load("motorbike__SeparateColor__Color.png")}
bike_out = dict(zip(("BC", "N", "ORM"), paint_out(bike["BC"], bike["N"], bike["ORM"], LOGOS, bike_alpha)))
bike_out["BC"], bike_out["ORM"] = repaint(bike_out["BC"], bike_out["N"], bike_out["ORM"], "Bike", bike_alpha)
bike_out["BC"], bike_out["N"], bike_out["ORM"] = leather_seat(bike_out["BC"], bike_out["N"], bike_out["ORM"], bike_alpha)
for k, v in bike_out.items():
    save(v, "T_Motorcab_Bike_" + k)
save(masks(bike_out["BC"], "Bike", bike_alpha), "T_Motorcab_Bike_Mask")
save(load("motorbike__PrincipledBSDF__EmissionColor.png"), "T_Motorcab_Bike_E")
if "preview" in args:
    preview("bike", bike, bike_out, LOGOS + [("peel tank", (1300, 400, 2100, 1400), None, None),
                                             ("seat", BIKE_SEAT, None, None)])
del bike, bike_out, bike_bc, bike_alpha

cab_bc, cab_alpha = load("CANOBI__PrincipledBSDF__BaseColor.png", alpha=True)
cab = {"BC": cab_bc, "N": load("CANOBI__NormalMap__Color.png"), "ORM": load("CANOBI__SeparateColor__Color.png")}
numbered = dict(zip(("BC", "N", "ORM"), paint_out(cab["BC"], cab["N"], cab["ORM"], [ROOF_FLOWER_NUMBERED] + FLOWERS, cab_alpha)))
numbered["BC"], numbered["ORM"] = repaint(numbered["BC"], numbered["N"], numbered["ORM"], "Cab", cab_alpha, NUMBER_BOXES)
for k, v in numbered.items():
    save(v, "T_Motorcab_Cab_" + k)
save(masks(numbered["BC"], "Cab", cab_alpha), "T_Motorcab_Cab_Mask")
plain = dict(zip(("BC", "N", "ORM"), paint_out(cab["BC"], cab["N"], cab["ORM"], STENCILS + FLOWERS, cab_alpha)))
plain["BC"], plain["ORM"] = repaint(plain["BC"], plain["N"], plain["ORM"], "Cab", cab_alpha)
for k, v in plain.items():
    save(v, "T_Motorcab_Cab_%s_NoNumber" % k)
save(masks(plain["BC"], "Cab", cab_alpha), "T_Motorcab_Cab_Mask_NoNumber")   # the stencils were opaque
if "preview" in args:
    preview("numbered", cab, numbered, [ROOF_FLOWER_NUMBERED] + FLOWERS)
    preview("nonumber", cab, plain, STENCILS + FLOWERS + [("peel roof", (2200, 0, 3000, 1100), None, None),
                                                          ("peel canopy", (850, 0, 2150, 1000), None, None),
                                                          ("peel side", (0, 0, 900, 2050), None, None)])
