"""Textures for the Claude-made steel kit (ClaudeMade/SteelKit): seamless, UV 1 = 0.5 m, normal maps DirectX.
  Steel    painted steel, near-white so a Tint colours it. D alpha = paint mask (1 paint, 0 chipped to rust), so the
           master material tints the paint only. Rust grime comes from each mesh's vertex colour, not from this.
  Grating  galvanised bar grating: bearing bars along V every 31.25 mm (16 per 0.5 m), twisted cross bars along U every
           100 mm. D alpha = opacity mask (1 bar, 0 hole).
Run: blender --background --factory-startup --python steel_textures.py -- <out dir>"""
import bpy, sys, os, numpy as np

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(57)
S = 1024
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)


def fnoise(beta=2.0, aniso=(1.0, 1.0)):
    """Tileable noise 0..1. aniso (rows, cols): a larger factor smooths that axis."""
    f = np.fft.fft2(rng.standard_normal((S, S)))
    fy = np.fft.fftfreq(S)[:, None] * S * aniso[0]
    fx = np.fft.fftfreq(S)[None, :] * S * aniso[1]
    r = np.sqrt(fx * fx + fy * fy); r[0, 0] = 1
    n = np.real(np.fft.ifft2(f / r ** (beta / 2)))
    return (n - n.min()) / (n.max() - n.min())


def normal_from(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength
    n = np.dstack([-dx, -dy, np.ones_like(h)])
    return n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5


def save(name, rgb, alpha=None, linear=False):
    a = np.ones((S, S)) if alpha is None else alpha
    p = np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)]).astype(np.float32)[::-1]
    im = bpy.data.images.new(name, S, S, alpha=alpha is not None)
    if linear: im.colorspace_settings.name = 'Non-Color'
    im.pixels = p.ravel()
    im.filepath_raw = os.path.join(out, name + ".png"); im.file_format = 'PNG'
    im.save()


def family(name, D, A, H, strength, rough, metal, ao=None):
    save("T_CM_%s_D" % name, D, A)
    save("T_CM_%s_N" % name, normal_from(H, strength), linear=True)
    ao = np.ones((S, S)) if ao is None else ao
    save("T_CM_%s_ORM" % name, np.dstack([ao, np.clip(rough * np.ones((S, S)), 0, 1),
                                          np.clip(metal * np.ones((S, S)), 0, 1)]), linear=True)
    print("FAMILY", name)


def c(*v):
    return np.array(v, np.float32) / 255


big, mid, fine = fnoise(3.0), fnoise(2.0), fnoise(0.8)

# --- painted steel: chips down to rust, a little brush texture in the paint, paint thickness in the normal
chipn = fnoise(2.3) * 0.7 + fnoise(0.9) * 0.3
chip = np.clip((chipn - 0.70) * 14, 0, 1)                                  # about 8 % chipped
rim = np.clip((chipn - 0.66) * 14, 0, 1) - chip                            # thin worn edge round each chip
brush = fnoise(1.0, aniso=(1.0, 18.0))
paint = c(222, 220, 214) * (0.93 + 0.07 * big[..., None]) * (0.97 + 0.04 * brush[..., None])
paint = paint * (1 - np.clip((fnoise(3.0) - 0.6) * 1.5, 0, 1)[..., None] * 0.15)     # grubby patches
rust = c(112, 58, 30) * (0.7 + 0.5 * fine[..., None]) * (0.85 + 0.3 * mid[..., None])
D = paint * (1 - chip[..., None]) + rust * chip[..., None]
D = D * (1 - rim[..., None] * 0.25)
family("Steel", D, 1 - chip, (1 - chip) * 0.5 + brush * 0.05 + chip * fine * 0.3, 3.0,
       0.5 + 0.1 * mid + 0.35 * chip, 0.25 * chip)

# --- galvanised bar grating
P = S / 16.0                                                               # bearing bar pitch, px (31.25 mm)
Q = S / 5.0                                                                # cross bar pitch, px (100 mm)
bw, cw = 5.0, 4.0                                                          # half widths, px (5 mm bar, 4 mm cross bar)
du = np.abs(((xx + 0.5) % P) - P / 2)                                      # px from a bearing bar's centre
dv = np.abs(((yy + 0.5) % Q) - Q / 2)
bear = np.clip(bw + 0.5 - du, 0, 1)
cross = np.clip(cw + 0.5 - dv, 0, 1)
A = np.maximum(bear, cross)
hb = np.sqrt(np.clip(1 - (du / (bw + 0.5)) ** 2, 0, 1)) * 0.6             # bars slightly rounded on top
twist = 0.5 + 0.5 * np.sin(xx / S * 2 * np.pi * 64)                        # cross bars are twisted
hc = cross * (0.7 + 0.3 * twist)
H = np.maximum(hb * bear, hc)
spots = np.clip((fnoise(2.4) - 0.68) * 5, 0, 1) * (0.6 + 0.4 * fine)
galv = c(150, 152, 150) * (0.82 + 0.3 * fnoise(1.1)[..., None]) * (1 - np.clip((big - 0.6) * 1.2, 0, 1)[..., None] * 0.3)
D = galv * (1 - spots[..., None]) + c(110, 64, 34) * spots[..., None]
D = D * (0.8 + 0.2 * (H / max(H.max(), 1e-6))[..., None])
family("Grating", D, A, H, 6.0, 0.5 + 0.35 * spots + 0.1 * mid, 0.85 * (1 - spots))
print("DONE")
