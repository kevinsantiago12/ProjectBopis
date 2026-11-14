"""Blender 4.0 (numpy only). Paint masks for the VehicleVarietyPack bodies, from the textures
vehiclepaint_export_ue.py exported (Saved/AssetGen/export/vehiclepack/), into Saved/AssetGen/import/vehiclepaint/:

- T_<Body>_PaintMask.png, 2048, R = the body paint (soft edged), for M_VehiclePaint's recolour.
  - "hue" bodies (Hatchback light blue, Pickup orange, SUV green, SportsCar red): the paint's own hue (found from the
    texture), saturated enough, not too dark.
  - "white" bodies (BoxTruck cab and box): bright, unsaturated and not metallic. The bare metal (rails, chrome) is
    metallic in the ORM, and the bumpers, grille and frame are darker.
  - Never the lamps: whatever the emissive texture lights, grown a little, plus EXCLUDE rectangles where a lamp shares
    the paint's colour without being emissive.
- vehiclepaint.json: per body, the paint's reference brightness (median max(R,G,B), linear), which M_VehiclePaint
  divides by so the grime carries into the new colour, and its median colour.
- With "-- preview": Saved/AssetGen/preview/vehiclepaint/mask_<Body>.png, the texture with the mask tinted magenta,
  next to the body repainted navy as M_VehiclePaint would.
Run: blender --background --factory-startup --python Tools/AssetGen/vehiclepaint_masks_bl.py [-- preview]"""
import json
import os
import sys

import bpy
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "Saved", "AssetGen", "export", "vehiclepack")
OUT = os.path.join(ROOT, "Saved", "AssetGen", "import", "vehiclepaint")
PREVIEW = os.path.join(ROOT, "Saved", "AssetGen", "preview", "vehiclepaint")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# body: (diffuse, ORM, emissive or None), mode, lamp rectangles to leave out ((x0, y0, x1, y1), 4096 px, top-left)
BODIES = {
    "Hatchback": (("TX_Hatchback_Diffuse_0", "TX_Hatchback_ORM_0", "TX_Hatchback_EMM_0"), "hue", []),
    "Pickup": (("TX_Pickup_Diffuse", "TX_Pickup_ORM", "TX_Pickup_EMM"), "hue", []),
    "SUV": (("TX_SUV_Main_Diffuse", "TX_SUV_Main_ORM", "TX_SUV_Main_Emissive"), "hue", []),
    "SportsCar": (("TX_SportsCar_Exterior_Diffuse", "TX_SportsCar_Exterior_ORM", "TX_Sportscar_Exterior_Emissive"),
                  "hue", [(0, 3460, 470, 3650)]),   # the tail-light strip: red lenses on red paint
    "BoxTruckCab": (("TX_Truck_Exterior_Diffuse", "TX_Truck_Exterior_ORM", "TX_Truck_Exterior_EMM"), "white", []),
    "BoxTruckBox": (("TX_Truck_Box_Diffuse", "TX_Truck_Box_ORM", None), "white", []),
}
HUE_FULL, HUE_ZERO = 12.0, 26.0   # degrees from the paint's hue: full mask, none
LAMP_GROW = 8                     # px (4096) around what the emissive lights
GROW = 4                          # px (4096) the paint mask grows over panel edges and UV seams


def p(*a):
    print("[VEHPAINT]", *a, flush=True)


def load(name):
    img = bpy.data.images.load(os.path.join(SRC, name + ".png"))
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1, :, :3].copy()   # row 0 = top


def save(arr, path):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = np.clip(arr, 0, 1)
    img.pixels.foreach_set(rgba[::-1].ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def hsv(rgb):
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    d = mx - mn
    s = np.where(mx > 1e-5, d / np.maximum(mx, 1e-5), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    dd = np.maximum(d, 1e-5)
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60.0
    return np.where(d < 1e-5, 0, h), s, mx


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


def half(m):
    return (m[0::2, 0::2] + m[1::2, 0::2] + m[0::2, 1::2] + m[1::2, 1::2]) / 4


def paint_hue(h, s, v):
    """The paint's hue: the peak of the saturated texels' hue histogram, refined by a circular mean around it."""
    sel = (s > 0.3) & (v > 0.08)
    hist, edges = np.histogram(h[sel], bins=72, range=(0, 360))
    peak = (edges[hist.argmax()] + 2.5)
    d = (h[sel] - peak + 180) % 360 - 180
    near = np.abs(d) < 15
    return float((peak + np.degrees(np.arctan2(np.sin(np.radians(d[near])).mean(),
                                               np.cos(np.radians(d[near])).mean()))) % 360)


def mask(name, bc, orm, emm, mode, exclude):
    h, s, v = hsv(bc)
    info = {"mode": mode}
    if mode == "hue":
        hue = paint_hue(h, s, v)
        d = np.abs((h - hue + 180) % 360 - 180)
        m = (1 - smooth(HUE_FULL, HUE_ZERO, d)) * smooth(0.08, 0.25, s) * smooth(0.03, 0.08, v)
        info["hue"] = round(hue, 1)
    else:
        m = smooth(0.42, 0.58, v) * (1 - smooth(0.08, 0.18, s)) * (1 - smooth(0.25, 0.5, orm[..., 2]))
    core = m.copy()   # the paint itself, before growing: its reference brightness and colour
    # Grow by GROW px: the 2048 mask fades across the UV seams, so a panel's last texels of paint otherwise keep half
    # the pack's colour, a thin line along every edge on a dark repaint. Lamps are cut out after.
    for _ in range(GROW):
        g = m.copy()
        g[1:] = np.maximum(g[1:], m[:-1])
        g[:-1] = np.maximum(g[:-1], m[1:])
        g[:, 1:] = np.maximum(g[:, 1:], m[:, :-1])
        g[:, :-1] = np.maximum(g[:, :-1], m[:, 1:])
        m = g
    if emm is not None:
        lit = emm.max(axis=2) > 0.04
        k = bc.shape[0] // lit.shape[0]   # the truck's emissive is half size
        if k > 1:
            lit = lit.repeat(k, axis=0).repeat(k, axis=1)
        m = m * ~dilate(lit, LAMP_GROW)
    for x0, y0, x1, y1 in exclude:
        m[y0:y1, x0:x1] = 0
        core[y0:y1, x0:x1] = 0
    lin = to_linear(bc)
    sel = (core > 0.9) & (m > 0.9)
    info["ref"] = round(float(np.median(lin.max(axis=2)[sel])), 4)
    info["colour"] = [round(float(np.median(lin[..., c][sel])), 4) for c in range(3)]
    info["coverage"] = round(float(sel.mean()), 3)
    p("%s: %s, paint %.1f%% of texels, ref %.4f, colour %s%s" % (
        name, mode, 100 * info["coverage"], info["ref"], info["colour"],
        ", hue %.1f" % info["hue"] if "hue" in info else ""))
    return m, info


os.makedirs(OUT, exist_ok=True)
result = {}
for name, ((t_bc, t_orm, t_emm), mode, exclude) in BODIES.items():
    bc, orm = load(t_bc), load(t_orm)
    emm = load(t_emm) if t_emm else None
    m, info = mask(name, bc, orm, emm, mode, exclude)
    info["textures"] = [t_bc, t_orm, t_emm]
    result[name] = info
    small = half(m)
    save(np.stack([small, np.zeros_like(small), np.zeros_like(small)], axis=2),
         os.path.join(OUT, "T_%s_PaintMask.png" % name))
    if "preview" in args:
        os.makedirs(PREVIEW, exist_ok=True)
        k = bc.shape[0] // 1024
        sm = lambda a: a.reshape(1024, k, 1024, k, -1).mean(axis=(1, 3))   # noqa: E731
        b4, m4 = sm(bc), sm(m[..., None])
        tint = b4 * (1 - 0.6 * m4) + np.array([1.0, 0.0, 1.0]) * 0.6 * m4
        # navy, as M_VehiclePaint: PaintColor * clamp(max(RGB) / Ref, 0, 2.5), in linear, shown in sRGB
        lin = to_linear(b4)
        navy = np.array([0.01, 0.025, 0.12]) * np.clip(lin.max(axis=2, keepdims=True) / info["ref"], 0, 2.5)
        rec = lin * (1 - m4) + navy * m4
        rec = np.where(rec <= 0.0031308, rec * 12.92, 1.055 * np.power(np.maximum(rec, 0), 1 / 2.4) - 0.055)
        save(np.concatenate([tint, np.ones((1024, 8, 3)), rec], axis=1), os.path.join(PREVIEW, "mask_%s.png" % name))
with open(os.path.join(OUT, "vehiclepaint.json"), "w") as f:
    json.dump(result, f, indent=1)
p("wrote", OUT)
