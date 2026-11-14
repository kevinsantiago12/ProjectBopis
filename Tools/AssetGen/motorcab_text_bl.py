"""Blender 4.0. Renders the motorcab's nose-text atlas: Saved/AssetGen/import/motorcab/T_Motorcab_Text.png (1024,
white text on black, R = coverage) and motorcab_text.json (where everything sits in it, for motorcab_import_ue.py).

- Row 0: the digits 0-9, Arial Black with a stencil cut down the middle of each (not the 1), like the Fab texture's
  stencilled "0953". Each digit cell is its advance wide, with a gutter between cells so mips don't bleed.
- Below: the town lines from motorcab_towns.txt, Arial Bold, two slots a row, each name centred in its slot and
  squeezed sideways if it's too long for the nose.
M_Motorcab draws a cab's BodyNumber and Town from this (see motorcab_import_ue.py).
Run: blender --background --factory-startup --python Tools/AssetGen/motorcab_text_bl.py"""
import json
import os

import bpy
import mathutils
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Saved", "AssetGen", "import", "motorcab")
TOWNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "motorcab_towns.txt")
FONT_NUMBER = r"C:\Windows\Fonts\ariblk.ttf"
FONT_TOWN = r"C:\Windows\Fonts\arialbd.ttf"

SIZE = 1024          # atlas, px
SS = 2               # rendered at SS x and averaged down
DIGIT_CAP = 96       # digit cap height, px
DIGIT_CELL_H = 144   # digit row height; cap centred in it
DIGIT_X0 = 12
DIGIT_GUTTER = 10
STENCIL_GAP = 0.075  # stencil cut width, share of the cap height
TOWN_Y0 = 160
TOWN_ROW_H = 64
TOWN_CAP = 34
TOWN_CAP_C = 30      # cap centre within its row (room below for descenders, above for accents)
SLOT_W = SIZE // 2   # two names a row
TOWN_MAX_W = 470     # wider names are squeezed to this


def p(*a):
    print("[MOTORCAB]", *a, flush=True)


def towns():
    with open(TOWNS, encoding="utf-8") as f:
        names = [ln.strip() for ln in f if ln.strip() and not ln.lstrip().startswith("#")]
    cap = 2 * ((SIZE - TOWN_Y0) // TOWN_ROW_H)
    if len(names) > cap:
        p("only the first %d of %d names fit" % (cap, len(names)))
    return names[:cap]


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def text(body, font, size, x, y, align="LEFT"):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = body
    cu.font = font
    cu.size = size
    cu.align_x = align
    ob = bpy.data.objects.new("t", cu)
    scene.collection.objects.link(ob)
    ob.location = (x, y, 0)
    return ob


def ink(ob):
    """World-space ink box: (x0, x1, y0, y1), y up."""
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ mathutils.Vector(c) for c in ob.bound_box]
    return min(v.x for v in pts), max(v.x for v in pts), min(v.y for v in pts), max(v.y for v in pts)


def drop(ob):
    bpy.data.objects.remove(ob, do_unlink=True)


fn = bpy.data.fonts.load(FONT_NUMBER)
ft = bpy.data.fonts.load(FONT_TOWN)

# font metrics at size 1: cap height from "H", digit advance from "00" vs "0" (digits are tabular)
probe = text("H", fn, 1, 0, 0)
cap_n = ink(probe)[3]
drop(probe)
one, two = text("0", fn, 1, 0, 0), text("00", fn, 1, 0, 0)
adv_n = ink(two)[1] - ink(one)[1]
drop(one)
drop(two)
probe = text("H", ft, 1, 0, 0)
cap_t = ink(probe)[3]
drop(probe)

# Scene units are atlas px: x right, y = -row.
size_n = DIGIT_CAP / cap_n
adv = adv_n * size_n
pitch = adv + DIGIT_GUTTER
assert DIGIT_X0 + 10 * pitch <= SIZE, "digits don't fit"
cap_c = DIGIT_CELL_H / 2.0
digit_ink = []
for d in range(10):
    ob = text(str(d), fn, size_n, DIGIT_X0 + d * pitch, -(cap_c + DIGIT_CAP / 2.0))
    digit_ink.append(ink(ob))

names = towns()
size_t = TOWN_CAP / cap_t
squeezed = {}
for i, name in enumerate(names):
    cx = (i % 2) * SLOT_W + SLOT_W / 2.0
    row_c = TOWN_Y0 + (i // 2) * TOWN_ROW_H + TOWN_CAP_C
    ob = text(name, ft, size_t, cx, -(row_c + TOWN_CAP / 2.0), "CENTER")
    x0, x1, _, _ = ink(ob)
    if x1 - x0 > TOWN_MAX_W:
        ob.scale.x = TOWN_MAX_W / (x1 - x0)
        squeezed[name] = round(ob.scale.x, 3)

cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = SIZE
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (SIZE / 2.0, -SIZE / 2.0, 10)
scene.camera = cam
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x = scene.render.resolution_y = SIZE * SS
scene.render.resolution_percentage = 100
scene.display.render_aa = "32"
sh = scene.display.shading
sh.light = "FLAT"
sh.color_type = "SINGLE"
sh.single_color = (1, 1, 1)
sh.show_object_outline = False
sh.show_specular_highlight = False
sh.show_shadows = False
sh.show_cavity = False
world = bpy.data.worlds.new("w")
world.color = (0, 0, 0)
scene.world = world
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
tmp = os.path.join(OUT, "_text_render.png")
scene.render.filepath = tmp
bpy.ops.render.render(write_still=True)

img = bpy.data.images.load(tmp)
img.colorspace_settings.name = "Non-Color"
w, h = img.size
a = np.empty(w * h * 4, np.float32)
img.pixels.foreach_get(a)
bpy.data.images.remove(img)
os.remove(tmp)
cov = a.reshape(h, w, 4)[::-1, :, 0].copy()   # row 0 = top

# stencil cut down the middle of each digit's ink (not the 1, whose stem is the middle), soft-edged
gap = STENCIL_GAP * DIGIT_CAP * SS
xs = np.arange(w, dtype=np.float32) + 0.5
for d in range(10):
    if d == 1:
        continue
    x0, x1, _, _ = digit_ink[d]
    xc = (x0 + x1) / 2.0 * SS
    keep = np.clip(np.abs(xs - xc) - gap / 2.0, 0, 1)
    c0 = int((DIGIT_X0 + d * pitch) * SS)
    c1 = int((DIGIT_X0 + d * pitch + adv) * SS) + 1
    cov[:int(DIGIT_CELL_H * SS), c0:c1] *= keep[c0:c1]

cov = cov.reshape(SIZE, SS, SIZE, SS).mean(axis=(1, 3))
rgba = np.ones((SIZE, SIZE, 4), np.float32)
rgba[..., 0] = rgba[..., 1] = rgba[..., 2] = cov
out = bpy.data.images.new("T_Motorcab_Text", SIZE, SIZE, alpha=False)
out.colorspace_settings.name = "Non-Color"
out.pixels.foreach_set(rgba[::-1].ravel())
out.filepath_raw = os.path.join(OUT, "T_Motorcab_Text.png")
out.file_format = "PNG"
out.save()

info = {
    "size": [SIZE, SIZE],
    "digits": {"x0": DIGIT_X0, "pitch": pitch, "adv": adv, "cap_c": cap_c, "half_h": DIGIT_CELL_H / 2.0,
               "cap": DIGIT_CAP},
    "towns": {"y0": TOWN_Y0, "row_h": TOWN_ROW_H, "cap_c": TOWN_CAP_C, "cap": TOWN_CAP, "slot_w": SLOT_W,
              "names": names, "squeezed": squeezed},
}
with open(os.path.join(OUT, "motorcab_text.json"), "w", encoding="utf-8") as f:
    json.dump(info, f, indent=1)
p("atlas: digit advance %.1f px, pitch %.1f, %d town names %s, squeezed %s" % (adv, pitch, len(names), names, squeezed))
