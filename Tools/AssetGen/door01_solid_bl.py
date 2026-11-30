"""Blender (4.0, background): a copy of Favela's SM_Door_01 without its window (2026-11-15; user: "SM_Door_01 has a window, can you use
blender to remove it and just make it flat, then fix the texture so that it fits the door", "make it a copy of the door").

From Saved/AssetGen/door01/ (door01_export_ue.py):
  - the mesh: the glass (its own slot) and the window's reveal (the faces lining the hole through the 5 cm slab) are deleted, and the
    hole is filled flat on both faces. The new faces take each face's own planar UV mapping (fitted from the slab's faces on that
    plane), so they land on the window's area of the texture. One slot, MI_Door_01's. The lightmap UV channel is dropped (Unreal
    makes a new one on import).
  - the textures (base colour, normal, ORM, copies): each face's window area is painted over with the door surface just below it,
    with a feathered edge, so the filled faces read as door.
Writes SM_Door_01_Solid.fbx and T_Door_01_Solid_{BC,N,ORM}.png next to the sources, plus a before/after preview of the base colour.

Run: blender -b --factory-startup -P Tools/AssetGen/door01_solid_bl.py"""
import os

import bmesh
import bpy
import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
D = os.path.join(ROOT, "Saved", "AssetGen", "door01")
HOLE = (-34.6, 33.5, 140.3, 206.0)     # x0, x1, z0, z1 (Blender, cm): the window opening, a little generous (glass is 141.2-202.9)
SLAB = (-2.25, 2.85)                    # y of the slab's two faces


def p(*a):
    print("[DOOR01]", *a)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(D, "SM_Door_01.fbx"))
obj = next(o for o in bpy.data.objects if o.type == "MESH")
me = obj.data
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
uv = bm.loops.layers.uv["UVmap_0"]


def in_hole(f, pad=0.3):
    # the window's bead sits proud of both faces (y -3.42 and 3.71) and lines the opening, so any depth counts
    return all(HOLE[0] - pad <= v.co.x <= HOLE[1] + pad and HOLE[2] - pad <= v.co.z <= HOLE[3] + pad and -4.5 <= v.co.y <= 5.0
               for v in f.verts)


glass = [f for f in bm.faces if f.material_index == 1]
reveal = [f for f in bm.faces if f.material_index == 0 and in_hole(f)]      # the reveal and the bead, front, back and sides
p("glass faces", len(glass), "reveal faces", len(reveal))

# each slab face's planar mapping (u, v) = A @ (x, z, 1), fitted on the faces of that plane
fits = {}
UREGION = {"front": (0.33, 0.661), "back": (0.0, 0.331)}      # each door face's own area of the texture (v 0-0.67 for both)
for name, y in (("front", SLAB[0]), ("back", SLAB[1])):
    rows, us = [], []
    ua, ub = UREGION[name]
    for f in bm.faces:
        # the slab's own faces only: others on the same plane (round the handle) map elsewhere on the texture
        if f.material_index == 0 and abs(f.normal.y) > 0.99 and f.calc_area() > 300.0 and all(abs(v.co.y - y) < 0.2 for v in f.verts) \
                and all(ua <= l[uv].uv[0] <= ub and l[uv].uv[1] <= 0.67 for l in f.loops):
            for l in f.loops:
                rows.append((l.vert.co.x, l.vert.co.z, 1.0))
                us.append(tuple(l[uv].uv))
    A, res, *_ = np.linalg.lstsq(np.array(rows), np.array(us), rcond=None)
    fits[name] = A
    err = np.abs(np.array(rows) @ A - np.array(us)).max()
    p(name, "plane y", y, "loops", len(rows), "worst fit error (uv)", round(float(err), 5))

bmesh.ops.delete(bm, geom=glass + reveal, context="FACES")
bm.edges.ensure_lookup_table()
def at_hole(v, pad=0.5):
    return HOLE[0] - pad <= v.co.x <= HOLE[1] + pad and HOLE[2] - pad <= v.co.z <= HOLE[3] + pad and \
        min(abs(v.co.y - SLAB[0]), abs(v.co.y - SLAB[1])) < 0.3


# only the opening's rims (the source mesh has other open edges, round the handles, which stay as they are)
boundary = [e for e in bm.edges if e.is_boundary and all(at_hole(v) for v in e.verts)]
p("boundary edges after the cut", len(boundary), "of", sum(1 for e in bm.edges if e.is_boundary))
new = bmesh.ops.holes_fill(bm, edges=boundary, sides=0)["faces"]
p("filled faces", len(new))
for f in new:
    yy = sum(v.co.y for v in f.verts) / len(f.verts)
    name = "front" if abs(yy - SLAB[0]) < abs(yy - SLAB[1]) else "back"
    want = -1.0 if name == "front" else 1.0                  # the slab's own faces: front normal -y, back +y
    f.normal_update()
    if f.normal.y * want < 0:
        f.normal_flip()
    f.material_index = 0
    A = fits[name]
    for l in f.loops:
        l[uv].uv = tuple(np.array((l.vert.co.x, l.vert.co.z, 1.0)) @ A)
    f.smooth = False
bmesh.ops.triangulate(bm, faces=new)
bm.to_mesh(me)
bm.free()
while len(me.materials) > 1:
    me.materials.pop(index=1)
for layer in [l for l in me.uv_layers if l.name != "UVmap_0"]:
    me.uv_layers.remove(layer)
p("faces now", len(me.polygons), "slots", [m.name for m in me.materials], "dims", tuple(round(d * 100, 1) for d in obj.dimensions))

# the window areas on the texture, one per face: the hole's corners through each face's mapping
rects = []
for name, A in fits.items():
    c = np.array([(x, z, 1.0) for x in HOLE[:2] for z in HOLE[2:]]) @ A
    rects.append((name, c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max()))
p("texture rects (u0,u1,v0,v1)", [(n, round(a, 4), round(b, 4), round(c, 4), round(d, 4)) for n, a, b, c, d in rects])


def blur(a, r, axis):
    """Box blur of radius r along one axis (edge-padded), applied three times by the caller for a near-Gaussian."""
    pad = [(0, 0)] * a.ndim
    pad[axis] = (r + 1, r)
    c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis)
    n = a.shape[axis]
    return (np.take(c, range(2 * r + 1, 2 * r + 1 + n), axis=axis) - np.take(c, range(0, n), axis=axis)) / (2 * r + 1)


def smooth(a, r, axes=(0, 1)):
    for _ in range(3):
        for ax in axes:
            a = blur(a, r, ax)
    return a


def paint(src, dst):
    """Each window area: the paint round it carried across (a Coons patch from its four edges, smoothed along them), plus only the
    fine grain of the door just below it (that patch minus its own blur), so the handle's smudge and the bottom grime don't come
    along and no edge shows."""
    img = bpy.data.images.load(os.path.join(D, src))
    img.colorspace_settings.name = "Non-Color"               # raw values in, raw values out
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)   # row 0 = v 0 (bottom)
    out = px.copy()
    band, margin = 10, 18                                    # the window's painted brown frame runs ~10 px round the opening
    for name, u0, u1, v0, v1 in rects:
        x0, x1 = int(np.floor(u0 * w)) - margin, int(np.ceil(u1 * w)) + margin
        y0, y1 = int(np.floor(v0 * h)) - margin, int(np.ceil(v1 * h)) + margin
        hh, ww = y1 - y0, x1 - x0
        bot = smooth(px[y0 - band:y0, x0:x1].mean(axis=0), 60, (0,))      # (ww, 4): the paint just outside each edge, smoothed
        top = smooth(px[y1:y1 + band, x0:x1].mean(axis=0), 60, (0,))      # well along it so grime spots don't stretch across
        left = smooth(px[y0:y1, x0 - band:x0].mean(axis=1), 60, (0,))     # (hh, 4)
        right = smooth(px[y0:y1, x1:x1 + band].mean(axis=1), 60, (0,))
        s = np.linspace(0.0, 1.0, ww)[None, :, None]
        t = np.linspace(0.0, 1.0, hh)[:, None, None]
        coons = (1 - t) * bot[None] + t * top[None] + (1 - s) * left[:, None] + s * right[:, None] \
            - ((1 - s) * (1 - t) * bot[0] + s * (1 - t) * bot[-1] + (1 - s) * t * top[0] + s * t * top[-1])
        sy0 = y0 - hh - 24                                   # the same width of door just below (v down = rows down),
        sx = 28 if name == "back" else -28                   # nudged away from that face's handle plate (back: left, front: right)
        patch = px[sy0:sy0 + hh, x0 + sx:x1 + sx]
        if name == "front":
            # the front's door below is nearly clean, so its fill came out smoother than the scuffed paint round it: borrow the
            # back face's grain instead (its same area, mirrored left to right)
            bu0 = next(r for r in rects if r[0] == "back")[1]
            bx0 = int(np.floor(bu0 * w)) - margin + 28
            patch = px[sy0:sy0 + hh, bx0:bx0 + ww][:, ::-1]
        grain = patch - smooth(patch, 10)
        fill = coons + grain
        ring = np.concatenate([px[y0 - band:y0, x0:x1].reshape(-1, 4), px[y1:y1 + band, x0:x1].reshape(-1, 4),
                               px[y0:y1, x0 - band:x0].reshape(-1, 4), px[y0:y1, x1:x1 + band].reshape(-1, 4)])
        fill += (ring.mean(axis=0) - fill.reshape(-1, 4).mean(axis=0))[None, None]      # the same average tone as the paint round it
        out[y0:y1, x0:x1] = np.clip(fill, 0.0, 1.0)
        out[y0:y1, x0:x1, 3] = px[y0:y1, x0:x1, 3].max()     # alpha untouched in value range
    new_img = bpy.data.images.new(dst, w, h, alpha=True, float_buffer=False)
    new_img.colorspace_settings.name = "Non-Color"
    new_img.pixels[:] = out.ravel()
    new_img.filepath_raw = os.path.join(D, dst + ".png")
    new_img.file_format = "PNG"
    new_img.save()
    p("wrote", dst, w, h)
    return px, out


before, after = paint("T_Door_01_BC.png", "T_Door_01_Solid_BC")
paint("T_Door_01_N.png", "T_Door_01_Solid_N")
paint("T_Door_01_ORM.png", "T_Door_01_Solid_ORM")
# preview: the door faces' part of the base colour, before | after, at half size
h = before.shape[0]
crop = slice(0, int(0.67 * h))
pv = np.concatenate([before[crop, : int(0.66 * h)], after[crop, : int(0.66 * h)]], axis=1)[::2, ::2]
img = bpy.data.images.new("preview", pv.shape[1], pv.shape[0], alpha=True)
img.colorspace_settings.name = "Non-Color"
img.pixels[:] = pv.ravel()
img.filepath_raw = os.path.join(D, "preview_bc.png")
img.file_format = "PNG"
img.save()

bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
fbx = os.path.join(D, "SM_Door_01_Solid.fbx")
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", use_mesh_modifiers=False,
                         add_leaf_bones=False, bake_anim=False, use_tspace=False, apply_scale_options="FBX_SCALE_NONE",
                         path_mode="STRIP", embed_textures=False)
p("wrote", fbx)
