"""Aged ceramic for SM_ToiletBowl, painted in its UV space (toilet_build.py: u = around, seam at the back, u = 0.5 the front;
image rows top-down = v from the foot (top) to the water (bottom); rings.json gives each ring's v).
Old off-white glaze, cement mortar round the foot where it is set into the floor, grime at the foot, a dirty underside to the
rim, rust-brown streaks run down the bowl from under the rim, a limescale ring at the waterline, and faint grey scuffs on the
rim top where people squat on it. Normal map DirectX. Run toilet_build.py first (it writes rings.json).
Run: blender --background --factory-startup --python toilet_textures.py -- <dir with rings.json>"""
import bpy, sys, os, json, numpy as np

out = sys.argv[sys.argv.index("--") + 1]
R = json.load(open(os.path.join(out, "rings.json")))
S = 1024
rng = np.random.default_rng(5)
PX = R["_length_m"] * 100 / S                    # cm per row


def fnoise(h, w, beta=2.0, aniso=(1.0, 1.0)):
    f = np.fft.fft2(rng.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None] * h * aniso[0]
    fx = np.fft.fftfreq(w)[None, :] * w * aniso[1]
    r = np.sqrt(fx * fx + fy * fy); r[0, 0] = 1
    n = np.real(np.fft.ifft2(f / r ** (beta / 2)))
    return (n - n.min()) / (n.max() - n.min())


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


def band(v0, v1, soft_px):
    """0..1 mask of the rows between ring v0 and v1, soft edges."""
    a, b = v0 * S, v1 * S
    return np.clip(np.minimum(rows - a, b - rows) / max(soft_px, 1e-3) + 0.5, 0, 1)


rows = np.arange(S, dtype=np.float32)[:, None] * np.ones((1, S), np.float32)
cols = np.ones((S, 1), np.float32) * np.arange(S, dtype=np.float32)[None, :]
big, mid, fine = fnoise(S, S, 3.0), fnoise(S, S, 2.0), fnoise(S, S, 1.0)
D = np.ones((S, S, 3), np.float32) * c(228, 226, 216) + (big[..., None] - 0.5) * 0.03
rough = 0.07 + 0.03 * mid
hgt = np.zeros((S, S), np.float32)


def lay(mask, col, r=None, h=None):
    global D, rough, hgt
    m = np.clip(mask, 0, 1)[..., None]
    D = D * (1 - m) + np.asarray(col, np.float32) * m
    if r is not None: rough = rough * (1 - m[..., 0]) + r * m[..., 0]
    if h is not None: hgt = hgt + h * m[..., 0]


inside = band(R["rim_lip"], 1.01, 2)
# general yellowing, stronger deeper in the bowl
deep = np.clip((rows / S - R["bowl_hi"]) / (R["water"] - R["bowl_hi"]), 0, 1) * inside
lay(deep * (0.25 + 0.35 * big), c(196, 178, 132), 0.15)
# dirty underside of the rim (where the pour hits and nobody scrubs)
lay(band(R["rim_lip"] - 0.002, R["rim_under"] + 0.012, 3) * (0.35 + 0.4 * mid), c(132, 118, 92), 0.35)
# rust-brown streaks running down the bowl from under the rim
streak = np.zeros((S, S), np.float32)
v_top = R["rim_under"] * S
v_bot = R["water"] * S
for _ in range(24):
    u0 = rng.uniform(0, S)
    length = rng.uniform(0.2, 1.0) * (v_bot - v_top)
    w = rng.uniform(4.0, 11.0)
    a = rng.uniform(0.10, 0.30)
    y = np.arange(int(v_top), int(min(v_top + length, S - 1)))
    x = u0 + np.cumsum(rng.normal(0, 0.15, len(y)))                      # a little wander
    for yy, xx in zip(y, x):
        fade = 1 - (yy - v_top) / length
        x0 = int(xx - w * 2); x1 = int(xx + w * 2) + 1
        xs = np.arange(x0, x1)
        streak[yy, xs % S] = np.maximum(streak[yy, xs % S], a * fade ** 0.7 * np.exp(-((xs - xx) / w) ** 2))
k = np.exp(-(np.fft.fftfreq(S)[:, None] ** 2 + np.fft.fftfreq(S)[None, :] ** 2) * (2 * np.pi * 3.0) ** 2 / 2)
streak = np.real(np.fft.ifft2(np.fft.fft2(streak) * k))                    # soften (gaussian, 3 px)
lay(streak * (0.6 + 0.6 * mid), c(158, 120, 72), 0.3)
# limescale and dirt ring at the waterline
wl = R["water"] * S - 1.2 / PX                                           # the ring sits just above the water
ring_m = np.clip(1 - np.abs(rows - wl + (mid - 0.5) * 8) / (1.0 / PX), 0, 1) * inside
lay(ring_m * 0.75, c(140, 116, 78), 0.45, 0.4)
# squat scuffs on the rim top, either side
rim = band(R["rim_round"], R["rim_in_top"], 2)
side = np.exp(-((np.minimum(np.abs(cols - S * 0.25), np.abs(cols - S * 0.75))) / (S * 0.06)) ** 2)
lay(rim * side * np.clip((big - 0.35) * 2.5, 0, 1) * 0.45, c(150, 148, 140), 0.25)
# outside: dust, a few faint drips down the front of the skirt, grime at the foot, mortar ring at the floor
lay(band(0, R["rim_out"], 2) * np.clip((mid - 0.55) * 2, 0, 1) * 0.25, c(190, 184, 168), 0.2)
drip = np.clip(1 - np.abs(((cols / S * 23.7 + fine * 0.6) % 1) - 0.5) * 14, 0, 1) * \
       band(R["shoulder"], R["rim_out"], 8) * np.clip((big - 0.5) * 3, 0, 1) * (np.abs(cols / S - 0.5) < 0.2)
lay(drip * 0.3, c(170, 150, 112), 0.25)
foot_g = np.clip(1 - (rows - R["plinth_in"] * S) / (6.0 / PX), 0, 1) * band(0, R["ped_hi"], 2)
lay(foot_g * (0.35 + 0.45 * mid), c(96, 88, 72), 0.6, 0.2)
mortar = band(0, R["plinth"] + 0.004, 2) * (0.75 + 0.25 * fine)
lay(mortar, c(148, 146, 138) + (fine[..., None] - 0.5) * 0.1, 0.92, 0.6 + fine * 0.5)
hgt += fine * 0.05 * (rough > 0.3)

save("T_ToiletBowl_D", D)
save("T_ToiletBowl_N", normal_from(hgt, 3.0), True)
save("T_ToiletBowl_ORM", np.dstack([np.ones_like(rough) - mortar * 0.15, np.clip(rough, 0, 1), np.zeros_like(rough)]), True)
print("DONE")
