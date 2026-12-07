"""Shared, seamless material textures for the Claude-made props (ClaudeMade/Props). Every prop maps them at world scale,
UV 1 = 0.5 m. Normal maps DirectX. Soot and char are not in these: they come from each mesh's vertex colour (R = 1 clean,
0 sooted), applied by the master material.
  Plastic   near-white scuffed plastic, tinted per instance
  Clay      terracotta, mottled, sandy
  Alu       dull scratched aluminium
  Iron      seasoned black steel / cast iron
  Tin       galvanised tin sheet going to rust
  Wood      light raw wood / bamboo, grain along U
  Weave     woven bamboo strips (bilao)
  Banig     pandan mat twill with faded red and green bands
Run: blender --background --factory-startup --python cm_textures.py -- <out dir>"""
import bpy, sys, os, numpy as np

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(41)
S = 1024
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)


def fnoise(beta=2.0, aniso=(1.0, 1.0)):
    """Tileable noise 0..1. aniso (rows, cols): a larger factor smooths that axis (1, 12) = streaks along U."""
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


def save(name, rgb, linear=False):
    p = np.dstack([np.clip(rgb, 0, 1), np.ones((S, S))]).astype(np.float32)[::-1]
    im = bpy.data.images.new(name, S, S, alpha=False)
    if linear: im.colorspace_settings.name = 'Non-Color'
    im.pixels = p.ravel()
    im.filepath_raw = os.path.join(out, name + ".png"); im.file_format = 'PNG'; im.save()


def family(name, D, H, strength, rough, metal, ao=None):
    save("T_CM_%s_D" % name, D)
    save("T_CM_%s_N" % name, normal_from(H, strength), True)
    ao = np.ones((S, S)) if ao is None else ao
    save("T_CM_%s_ORM" % name, np.dstack([ao, np.clip(rough * np.ones((S, S)), 0, 1), np.clip(metal, 0, 1) * np.ones((S, S))]), True)
    print("FAMILY", name)


def c(*v):
    return np.array(v, np.float32) / 255


def scratches(n, length, width=1.0):
    """Thin straight scratches, wrapped. Returns 0..1."""
    m = np.zeros((S, S), np.float32)
    for _ in range(n):
        x, y = rng.uniform(0, S, 2); a = rng.uniform(0, np.pi); L = rng.uniform(0.3, 1.0) * length
        t = np.arange(0, L)
        px = ((x + np.cos(a) * t) % S).astype(int); py = ((y + np.sin(a) * t) % S).astype(int)
        m[py, px] = np.maximum(m[py, px], rng.uniform(0.3, 1.0))
    if width > 1:
        m = np.maximum(m, np.roll(m, 1, 1) * 0.6)
    return m


big, mid, fine = fnoise(3.0), fnoise(2.0), fnoise(0.8)

# plastic: white-ish so a tint colours it
scr = scratches(160, 90)
D = np.ones((S, S, 3)) * c(232, 230, 226) * (0.95 + 0.05 * big[..., None]) - scr[..., None] * 0.06
dirt = np.clip((fnoise(3.2) - 0.55) * 2, 0, 1)
D = D * (1 - dirt[..., None] * 0.18)
family("Plastic", D, mid * 0.2 + scr * -0.4, 2.0, 0.38 + 0.12 * mid + 0.2 * scr + 0.15 * dirt, 0.0)

# clay: terracotta, mottled, sand grains, faint hand-smoothing streaks
grain = (fnoise(0.3) > 0.7).astype(np.float32) * fine
smooth = fnoise(2.2, aniso=(1.0, 6.0))
D = c(176, 96, 60) * (0.82 + 0.3 * big[..., None]) * (0.92 + 0.12 * smooth[..., None])
D = D * (1 - grain[..., None] * 0.18) + c(205, 160, 120) * (np.clip((mid - 0.72) * 3, 0, 1)[..., None] * 0.35)
family("Clay", D, smooth * 0.4 + grain * 0.4 + fine * 0.15, 3.0, 0.82 + 0.1 * fine, 0.0)

# aluminium: dull, swirl-scratched, dents in the normal
scr = scratches(500, 60)
dents = fnoise(3.4)
D = np.ones((S, S, 3)) * c(176, 176, 172) * (0.9 + 0.12 * mid[..., None]) + scr[..., None] * 0.05
D = D * (1 - np.clip((big - 0.6) * 1.5, 0, 1)[..., None] * 0.25)          # dull grey patches
family("Alu", D, dents * 1.2 + scr * 0.2, 4.0, 0.42 + 0.15 * big - 0.1 * scr, 1.0)

# iron: seasoned black with brown patina
pat = np.clip((big - 0.5) * 2.5, 0, 1)
D = c(38, 35, 32) * (0.85 + 0.25 * fine[..., None]) * (1 - pat[..., None]) + c(72, 50, 34) * pat[..., None]
family("Iron", D, fine * 0.3 + mid * 0.3, 3.0, 0.38 + 0.25 * pat + 0.1 * fine, 0.55 - 0.3 * pat)

# tin: galvanised spangle going to rust
spangle = fnoise(1.2)
rust = np.clip((fnoise(2.6) * 0.7 + big * 0.3 - 0.55) * 3.5, 0, 1)
D = c(150, 152, 150) * (0.85 + 0.25 * spangle[..., None])
D = D * (1 - rust[..., None]) + (c(122, 62, 30) * (0.7 + 0.5 * fine[..., None])) * rust[..., None]
family("Tin", D, rust * 0.6 + fine * rust * 0.4 + spangle * 0.05, 4.0, 0.45 + 0.45 * rust, 1.0 - rust)

# wood: light raw wood, grain along U
warp = fnoise(3.6, aniso=(1.0, 14.0)) * 2.2
ph = yy / S * 26 + warp * 6
late = np.clip(1 - np.abs(ph - np.floor(ph) - 0.8) / 0.14, 0, 1)
pores = fnoise(0.6, aniso=(1.0, 30.0))
D = c(188, 146, 96) * (0.88 + 0.2 * pores[..., None]) * (1 - late[..., None] * 0.25) * (0.9 + 0.15 * big[..., None])
family("Wood", D, late * 0.4 + pores * 0.3, 2.5, 0.72 + 0.1 * pores, 0.0)

# weave: over-under bamboo strips, 1.6 cm wide (UV 1 = 0.5 m -> 32 strips)
N = 32
cw = S / N
iu, iv = (xx // cw).astype(int), (yy // cw).astype(int)
fu, fv = (xx % cw) / cw, (yy % cw) / cw
over = ((iu + iv) % 2 == 0)                                               # which strip is on top in this cell
tone = rng.uniform(0.82, 1.08, (N, N))
strip_u = np.sin(np.pi * fv)                                              # strip running along U, rounded across
strip_v = np.sin(np.pi * fu)
h = np.where(over, 0.6 + 0.4 * strip_u, 0.6 + 0.4 * strip_v)
h *= (0.75 + 0.25 * np.sin(np.pi * np.where(over, fu, fv)))               # dips where it passes under
fib = np.where(over, fnoise(0.6, aniso=(1.0, 20.0)), fnoise(0.6, aniso=(20.0, 1.0)))
D = c(196, 162, 108) * (tone[iv % N, iu % N][..., None]) * (0.75 + 0.25 * h[..., None]) * (0.9 + 0.15 * fib[..., None])
gap = np.clip(1 - np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) * cw / 1.2, 0, 1)
D = D * (1 - gap[..., None] * 0.5)
family("Weave", D, h - gap * 0.3 + fib * 0.1, 3.0, 0.75 + 0.1 * fib, 0.0, ao=1 - gap * 0.4)

# banig: pandan twill (diagonal), straw with faded coloured bands
N = 64
cw = S / N
a = ((xx + yy) // cw).astype(int); b = ((xx - yy) // cw).astype(int)
fa = ((xx + yy) % cw) / cw
twill = ((a // 2 + b) % 2 == 0)
h = np.where(twill, np.sin(np.pi * fa), 0.4)
bands = ((yy / S * 4) % 1)
band_col = np.where((bands > 0.1) & (bands < 0.2), 1, np.where((bands > 0.55) & (bands < 0.62), 2, 0))
straw = c(204, 178, 120)
D = np.ones((S, S, 3)) * straw
D = np.where((band_col == 1)[..., None], c(160, 74, 66), D)
D = np.where((band_col == 2)[..., None], c(96, 126, 82), D)
D = D * 0.8 + straw * 0.2
D = D * (0.8 + 0.25 * h[..., None]) * (0.9 + 0.15 * fnoise(0.7)[..., None])
family("Banig", D, h * 0.8, 2.5, 0.8, 0.0)

# basket: moulded plastic in a square basket-weave relief (the fronts and panels of the stacked plastic drawer cabinets).
# Near-white so a tint colours it. 16 cells per tile = 3.1 cm squares; each raised pad carries two strips, turning a
# quarter from cell to cell.
N = 16
cw = S / N
iu, iv = (xx // cw).astype(int), (yy // cw).astype(int)
fu, fv = (xx % cw) / cw, (yy % cw) / cw
edge = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv))
pad = np.clip((edge - 0.07) / 0.06, 0, 1)                                 # raised square, sloped sides, groove between
along = np.where((iu + iv) % 2 == 0, fv, fu)                              # strips run one way, then the other
strips = 1 - 0.35 * np.clip(1 - np.abs(along - 0.5) / 0.05, 0, 1)        # a groove splits each pad into two strips
h = pad * strips
scr = scratches(120, 70)
D = np.ones((S, S, 3)) * c(236, 236, 232) * (0.93 + 0.07 * h[..., None]) - scr[..., None] * 0.05
dirt = np.clip((fnoise(3.0) - 0.6) * 2, 0, 1) * (1 - pad)                # dust settles in the grooves
D = D * (1 - dirt[..., None] * 0.12)
family("Basket", D, h * 1.0 - scr * 0.2, 4.0, 0.3 + 0.15 * (1 - pad) + 0.15 * scr, 0.0, ao=0.75 + 0.25 * pad)
print("DONE")
