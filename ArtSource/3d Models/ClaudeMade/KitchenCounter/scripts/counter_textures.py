"""Procedural textures for the tiled concrete kitchen counter (lababo). All tile seamlessly (FFT noise), except the curtain's
V, which spans the curtain's whole height. Normal maps are DirectX convention (UE: flip_green_channel False).
  Tile     T_KitchenTile_D/N/ORM      1024, 8 x 8 tiles of 10 cm (UV 1 = 80 cm). D alpha = tile mask (tint), grout = 0.
  Concrete T_KitchenConcrete_D/N/ORM  1024, painted cement, UV 1 = 1 m.
  Steel    T_KitchenSteel_D/N/ORM     512, brushed stainless with water spots, UV 1 = 50 cm.
  Cloth    T_KitchenCloth_D/N/ORM     1024, faded gingham, U 1 = 50 cm, V 0..1 = curtain top..bottom (dirt at the hem).
Run: blender --background --factory-startup --python counter_textures.py -- <out dir>"""
import bpy, sys, os, numpy as np

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(11)


def fnoise(h, w, beta=2.0, aniso=(1.0, 1.0), lo=0.0):
    """Tileable noise, 0..1, from white noise shaped to 1/f^beta. aniso stretches frequencies per axis."""
    f = np.fft.fft2(rng.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None] * h * aniso[0]
    fx = np.fft.fftfreq(w)[None, :] * w * aniso[1]
    r = np.sqrt(fx * fx + fy * fy); r[0, 0] = 1
    amp = 1.0 / r ** (beta / 2)
    if lo: amp[r < lo] = 0
    n = np.real(np.fft.ifft2(f * amp))
    return (n - n.min()) / (n.max() - n.min())


def normal_from(h, strength):
    """Height (rows top-down, tileable) -> DirectX normal map 0..1."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength
    n = np.dstack([-dx, -dy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def save(name, rgb, alpha=None, linear=False):
    h, w = rgb.shape[:2]
    a = np.ones((h, w)) if alpha is None else alpha
    p = np.dstack([np.clip(rgb, 0, 1), a]).astype(np.float32)[::-1]      # Blender pixels are bottom-up
    im = bpy.data.images.new(name, w, h, alpha=True)
    if linear: im.colorspace_settings.name = 'Non-Color'
    im.pixels = p.ravel()
    im.filepath_raw = os.path.join(out, name + ".png"); im.file_format = 'PNG'
    im.save()
    print("SAVED", name, w, h)


def srgb(*c):
    return np.array(c, np.float32) / 255.0


# ---------------------------------------------------------------- tiles
S, N8 = 1024, 8
C = S // N8
yy, xx = np.mgrid[0:S, 0:S]
cx, cy = xx % C, yy % C
ix, iy = xx // C, yy // C
edge = np.minimum(np.minimum(cx, C - 1 - cx), np.minimum(cy, C - 1 - cy)).astype(np.float32)   # px to the cell edge
G = 1.6                                                       # grout half width, px (about 2.5 mm total)
tile = (edge >= G).astype(np.float32)
bevel = np.clip((edge - G) / 3.5, 0, 1)                       # rounded glaze edge
glaze = fnoise(S, S, 2.6)
fine = fnoise(S, S, 1.2)
base = srgb(216, 214, 204)
tvar = rng.normal(0, 0.014, (N8, N8, 1)) + rng.normal(0, 0.006, (N8, N8, 1)) * np.array([0.0, 0.3, 1.0])     # per tile, a touch warmer on some
tvar += rng.normal(0, 0.003, (N8, N8, 3))
col = base[None, None, :] + tvar[iy, ix] + (glaze[..., None] - 0.5) * 0.05
dirt = fnoise(S, S, 2.2)
grout = srgb(122, 112, 96)[None, None, :] * (0.75 + 0.5 * dirt[..., None]) + (fine[..., None] - 0.5) * 0.06
# chips on a few tile corners: exposed bisque, a dent in the height
chip = np.zeros((S, S), np.float32)
for _ in range(7):
    tx, ty = rng.integers(0, N8, 2)
    corner = rng.integers(0, 4)
    ox = tx * C + (G + 1 if corner in (0, 2) else C - 1 - G - 1)
    oy = ty * C + (G + 1 if corner in (0, 1) else C - 1 - G - 1)
    rad = rng.uniform(5, 11)
    d = np.sqrt((xx - ox) ** 2 + (yy - oy) ** 2) + (fine - 0.5) * 6
    chip = np.maximum(chip, (d < rad).astype(np.float32) * tile)
# hairline cracks on a couple of tiles
crack = np.zeros((S, S), np.float32)
for _ in range(3):
    tx, ty = rng.integers(0, N8, 2)
    x, y = tx * C + rng.uniform(10, C - 10), ty * C + G + 1
    ang = np.pi / 2 + rng.uniform(-0.6, 0.6)
    while ty * C + G < y < (ty + 1) * C - G and tx * C + G < x < (tx + 1) * C - G:
        crack[int(y), int(x)] = 1
        ang += rng.normal(0, 0.25); x += np.cos(ang); y += np.sin(ang)
crack = np.maximum(crack, np.roll(crack, 1, 1) * 0.5)
bisque = srgb(176, 164, 142)
D = col * tile[..., None] + grout * (1 - tile[..., None])
D = D * (1 - chip[..., None]) + bisque[None, None, :] * chip[..., None]
D = D * (1 - crack[..., None] * 0.3)
D *= 1 - (1 - bevel[..., None]) * 0.08 * tile[..., None]          # glaze edge a touch darker
mask = tile * (1 - chip)
save("T_KitchenTile_D", D, mask)
hgt = tile * (0.6 + 0.4 * bevel) - chip * 0.35 - crack * 0.15 + (glaze - 0.5) * 0.02 + (1 - tile) * fine * 0.08
save("T_KitchenTile_N", normal_from(hgt, 6.0), linear=True)
rough = tile * (0.16 + 0.08 * glaze) + (1 - tile) * (0.88 + 0.08 * dirt)
rough = rough * (1 - chip) + chip * 0.75
ao = 1 - (1 - tile) * 0.35 - (1 - bevel) * tile * 0.1
save("T_KitchenTile_ORM", np.dstack([ao, rough, np.zeros_like(ao)]), linear=True)

# ---------------------------------------------------------------- painted concrete
S = 1024
blot = fnoise(S, S, 3.0)
mid = fnoise(S, S, 2.2)
fine = fnoise(S, S, 1.0)
paint = srgb(206, 201, 188)
stain = srgb(150, 140, 120)
cement = srgb(146, 143, 135)
peel = ((mid + (fine - 0.5) * 0.25) > 0.78).astype(np.float32)               # bare cement where the paint is gone
st = np.clip((blot - 0.55) * 2.2, 0, 1)[..., None] * 0.6
D = paint * (1 - st) + stain * st + (fine[..., None] - 0.5) * 0.07
D = D * (1 - peel[..., None]) + (cement + (fine[..., None] - 0.5) * 0.12) * peel[..., None]
save("T_KitchenConcrete_D", D)
hgt = (1 - peel) * 0.25 + fine * 0.35 + mid * 0.1
save("T_KitchenConcrete_N", normal_from(hgt, 5.0), linear=True)
rough = 0.82 + 0.1 * fine + peel * 0.06
save("T_KitchenConcrete_ORM", np.dstack([np.ones_like(rough) - peel * 0.08, rough, np.zeros_like(rough)]), linear=True)

# ---------------------------------------------------------------- brushed stainless
S = 512
brush = fnoise(S, S, 1.6, aniso=(1.0, 0.04))                  # long streaks along U
spots = fnoise(S, S, 2.8)
fine = fnoise(S, S, 1.0)
wspot = np.clip((spots - 0.6) * 3.0, 0, 1)
D = np.repeat((0.70 + 0.06 * brush - wspot * 0.05)[..., None], 3, 2) * srgb(255, 255, 252)
save("T_KitchenSteel_D", D)
save("T_KitchenSteel_N", normal_from(brush * 0.6 + fine * 0.1, 3.0), linear=True)
rough = 0.30 + 0.12 * brush + wspot * 0.22
save("T_KitchenSteel_ORM", np.dstack([np.ones_like(rough), rough, np.ones_like(rough)]), linear=True)

# ---------------------------------------------------------------- gingham curtain
W, H = 1024, 1024
U_CM, V_CM = 50.0, 76.0                                         # what the texture covers
yy, xx = np.mgrid[0:H, 0:W]
ucm, vcm = xx * U_CM / W, yy * V_CM / H
P = U_CM / 16                                                   # 3.125 cm check, 16 across so U wraps
bu = ((ucm % P) < P / 2).astype(np.float32)
bv = ((vcm % P) < P / 2).astype(np.float32)
weave = fnoise(H, W, 0.6)
fade = fnoise(H, W, 3.0)
red = srgb(170, 72, 70) * 0.85 + srgb(200, 150, 140) * 0.15
white = srgb(226, 220, 204)
k = (bu + bv)[..., None] / 2                                   # 0 white, 0.5 single stripe, 1 crossing
D = white * (1 - k) + red * k + (weave[..., None] - 0.5) * 0.08
D = D * (0.9 + 0.1 * fade[..., None])
hem = ((vcm < 2.5) | (vcm > V_CM - 3.0)).astype(np.float32)   # doubled fabric at top and bottom
D *= (1 - hem[..., None] * 0.1)
grime = np.clip((vcm - (V_CM - 22)) / 22, 0, 1) ** 1.6 * (0.5 + 0.5 * fade)   # floor dirt up the bottom
D = D * (1 - grime[..., None] * 0.45) + srgb(90, 75, 55) * grime[..., None] * 0.2
save("T_KitchenCloth_D", D)
thread = ((xx % 4) < 2) * 0.5 + ((yy % 4) < 2) * 0.5
save("T_KitchenCloth_N", normal_from(thread * 0.3 + weave * 0.4 + hem * 0.5, 2.0), linear=True)
rough = 0.9 + 0.05 * weave
save("T_KitchenCloth_ORM", np.dstack([np.ones_like(rough) - hem * 0.1, rough, np.zeros_like(rough)]), linear=True)
print("DONE")
