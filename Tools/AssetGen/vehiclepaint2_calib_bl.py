"""Blender 4.0 (numpy only), read-only on the textures. VehicleVarietyPack Volume 2 paints the body as
diffuse x lerp(Flat Colour, Masked Colour, Colour Mask), so a paint colour C needs Masked Colour = C / (the diffuse
under the mask). This measures that diffuse, linear, from vehiclepaint2_export_ue.py's PNGs:

- vehiclepaint2.json (Saved/AssetGen/import/vehiclepaint2/): per painted material, the median and mean linear
  diffuse where the mask is over 0.9 (as the shader reads it), its spread, and the mask's coverage.
- mask_<material>.png (Saved/AssetGen/preview/vehiclepaint2/): the diffuse at 1024 with the mask tinted magenta.

Run: blender --background --factory-startup --python Tools/AssetGen/vehiclepaint2_calib_bl.py -- <export dir>"""
import json
import os
import sys

import bpy
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SRC = args[0] if args else os.path.join(ROOT, "Saved", "AssetGen", "export", "vehiclepack2")
OUT = os.path.join(ROOT, "Saved", "AssetGen", "import", "vehiclepaint2")
PREVIEW = os.path.join(ROOT, "Saved", "AssetGen", "preview", "vehiclepaint2")
# material: (diffuse, mask, mask sampled as sRGB?) as the pack's instances use them
PAINTED = {
    "Mi_Sedan_Body_01a": ("TX_Sedan_Body_DIF", "TX_Sedan_Body_MASK", False),
    "MI_SUV_Body_01a": ("TX_SUV_DIF_1", "TX_SUV_Body_MASK_01a", True),
    "MI_SUV_Pieces_01a": ("TX_SUV_DIF_", "TX_SUV_Details_MASK_01a", True),
}


def to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def load(name):
    img = bpy.data.images.load(os.path.join(SRC, name + ".png"))
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def save(arr, path):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.ascontiguousarray(arr, dtype=np.float32).ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()


os.makedirs(OUT, exist_ok=True)
os.makedirs(PREVIEW, exist_ok=True)
result = {}
for mat, (dif_name, mask_name, mask_srgb) in PAINTED.items():
    dif = load(dif_name)
    mask = load(mask_name)[..., 0]
    if mask.shape != dif.shape[:2]:   # same UVs; bring the mask to the diffuse's size
        ys = (np.arange(dif.shape[0]) * mask.shape[0] // dif.shape[0])
        xs = (np.arange(dif.shape[1]) * mask.shape[1] // dif.shape[1])
        mask = mask[ys][:, xs]
    m = to_linear(mask) if mask_srgb else mask
    lin = to_linear(dif[..., :3])
    sel = m > 0.9
    px = lin[sel]
    lum = px @ np.array([0.2126, 0.7152, 0.0722])
    result[mat] = {
        "diffuse": dif_name, "mask": mask_name, "mask_srgb": mask_srgb,
        "coverage": float(sel.mean()), "partial": float(((m > 0.1) & (m <= 0.9)).mean()),
        "median": [float(v) for v in np.median(px, axis=0)],
        "mean": [float(v) for v in px.mean(axis=0)],
        "lum_p10_p50_p90": [float(v) for v in np.percentile(lum, [10, 50, 90])],
        "outside_median": [float(v) for v in np.median(lin[m < 0.1], axis=0)],
    }
    print("[CALIB] %s: coverage %.1f%%, median %s, lum p10/50/90 %s" % (
        mat, 100 * result[mat]["coverage"], np.round(result[mat]["median"], 3),
        np.round(result[mat]["lum_p10_p50_p90"], 3)))
    # preview: the diffuse with the mask tinted magenta, 1024 (Blender's pixel rows run bottom-up, as loaded)
    step = max(1, dif.shape[0] // 1024)
    d = dif[::step, ::step, :3].copy()
    mm = np.clip(m[::step, ::step], 0, 1)[..., None]
    d = d * (1 - 0.6 * mm) + np.array([1.0, 0.0, 1.0]) * 0.6 * mm
    save(np.concatenate([d, np.ones(d.shape[:2] + (1,), np.float32)], axis=2), os.path.join(PREVIEW, "mask_%s.png" % mat))

with open(os.path.join(OUT, "vehiclepaint2.json"), "w") as f:
    json.dump(result, f, indent=1)
print("[CALIB] wrote", os.path.join(OUT, "vehiclepaint2.json"))
