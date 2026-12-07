"""Procedural textures for the 2002 office cubicle kit (2026-12-06, user: "generate a cubicle asset"). All tile seamlessly
(FFT noise). Normal maps are DirectX convention (UE: flip_green_channel False).
  Fabric    T_CubicleFabric_D/N/ORM     1024, panel fabric: a fine basket weave, near-white so the material tints it (D alpha 1),
                                        wear and hand grime low down, UV 1 = 50 cm.
  Laminate  T_CubicleLaminate_D/N/ORM   1024, grey speckled high-pressure laminate (the 1990s worksurface), light scuffs, UV 1 = 1 m.
  Painted   T_CubiclePainted_D/N/ORM    512, putty powder coat on steel and aluminium (frames, brackets, the pedestal), UV 1 = 50 cm.
Run: blender --background --factory-startup --python cubicle_textures.py -- <out dir>"""
import bpy, sys, os, numpy as np

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(23)


def fnoise(h, w, beta=2.0, aniso=(1.0, 1.0)):
    """Tileable noise, 0..1, from white noise shaped to 1/f^beta. aniso stretches frequencies per axis."""
    f = np.fft.fft2(rng.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None] * h * aniso[0]
    fx = np.fft.fftfreq(w)[None, :] * w * aniso[1]
    r = np.sqrt(fx * fx + fy * fy); r[0, 0] = 1
    n = np.real(np.fft.ifft2(f / r ** (beta / 2)))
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


# ---------------------------------------------------------------- fabric (tinted in the material)
S = 1024
yy, xx = np.mgrid[0:S, 0:S]
# a 2-over-2 basket weave: 128 thread pairs across 50 cm (about 2 mm a pair), warp and weft alternating in blocks
P = 8                                                             # px per thread pair
bx, by = (xx // P) % 2, (yy // P) % 2
warp = (bx == by).astype(np.float32)                              # where the warp is on top
tx = np.abs(((xx % P) + 0.5) / P - 0.5) * 2                       # 0 in the thread's middle, 1 at its edge
ty = np.abs(((yy % P) + 0.5) / P - 0.5) * 2
bump = warp * (1 - ty ** 2) + (1 - warp) * (1 - tx ** 2)          # rounded threads
slub = fnoise(S, S, 1.0, aniso=(1.0, 0.08)) * warp + fnoise(S, S, 1.0, aniso=(0.08, 1.0)) * (1 - warp)   # uneven yarn
mottle = fnoise(S, S, 2.6)
wear = fnoise(S, S, 3.2)
base = 0.86 + 0.06 * (bump - 0.5) + 0.05 * (slub - 0.5) + 0.04 * (mottle - 0.5)
grime = np.clip((wear - 0.62) * 2.5, 0, 1) * 0.12               # soft patches, hands and chair backs
D = np.repeat(base[..., None], 3, 2) * (1 - grime[..., None]) + srgb(90, 80, 66) * grime[..., None] * 0.6
save("T_CubicleFabric_D", D)
save("T_CubicleFabric_N", normal_from(bump * 0.7 + slub * 0.2, 3.0), linear=True)
rough = 0.92 + 0.05 * slub
save("T_CubicleFabric_ORM", np.dstack([0.88 + 0.12 * bump, rough, np.zeros_like(rough)]), linear=True)

# ---------------------------------------------------------------- grey speckled laminate
S = 1024
fine = fnoise(S, S, 0.6)
mid = fnoise(S, S, 2.0)
speck = rng.random((S, S))
dark = (speck > 0.985).astype(np.float32)
light = (speck < 0.012).astype(np.float32)
D = srgb(176, 176, 170)[None, None, :] + (fine[..., None] - 0.5) * 0.05 + (mid[..., None] - 0.5) * 0.025
D = D * (1 - dark[..., None] * 0.45) + light[..., None] * 0.08
# scuffs: thin bright arcs, a few hundred, under the keyboard and the elbows
scuff = np.zeros((S, S), np.float32)
for _ in range(240):
    x, y = rng.uniform(0, S, 2)
    a = rng.uniform(0, np.pi)
    ln = rng.uniform(8, 60)
    for t in np.linspace(0, ln, int(ln)):
        scuff[int(y + np.sin(a) * t) % S, int(x + np.cos(a) * t) % S] = rng.uniform(0.3, 1.0)
D = D + scuff[..., None] * 0.035
save("T_CubicleLaminate_D", D)
save("T_CubicleLaminate_N", normal_from(fine * 0.15 - scuff * 0.3, 2.0), linear=True)
rough = 0.42 + 0.08 * mid + scuff * 0.15
save("T_CubicleLaminate_ORM", np.dstack([np.ones_like(rough), rough, np.zeros_like(rough)]), linear=True)

# ---------------------------------------------------------------- putty powder coat
S = 512
orange = fnoise(S, S, 1.4)                                       # the orange-peel texture of powder coat
blot = fnoise(S, S, 3.0)
D = srgb(196, 192, 178)[None, None, :] + (orange[..., None] - 0.5) * 0.03 + (blot[..., None] - 0.5) * 0.04
chip = (fnoise(S, S, 1.8) > 0.93).astype(np.float32) * (blot > 0.6)
D = D * (1 - chip[..., None]) + srgb(120, 120, 118) * chip[..., None]
save("T_CubiclePainted_D", D)
save("T_CubiclePainted_N", normal_from(orange * 0.5 - chip * 0.5, 2.5), linear=True)
rough = 0.5 + 0.1 * orange + chip * 0.15
save("T_CubiclePainted_ORM", np.dstack([np.ones_like(rough), rough, chip * 0.8]), linear=True)
print("DONE")
