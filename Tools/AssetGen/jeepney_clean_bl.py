"""Blender 4.0. The Fab jeepney's source FBX (Saved/AssetGen/import/jeepney_src/dyip.fbx, from the launcher's
VaultCache) to our own SM_Jeepney, in Saved/AssetGen/import/jeepney/:
  SM_Jeepney.fbx          LOD0-LOD3 in an FBX LOD group, slots Body, Metal, Interior, Dark, Glass
  T_Jeepney_Palette.png   the flat colours, one 4 x 4 px cell each (UV0 points every face at its cell)
  jeepney.json            the palette cells, slots, collision boxes and the numbers, for jeepney_import_ue.py
The Fab import in /Game/Fab/Pinoy_Jeep_DYIP_ isn't touched.

What it does, in order:
- Scale 2.5 (the source is about 1/2.5 real: tyres 32 cm across, 2.4 m long) to 6.0 m long, tyres 80 cm, roof 2.07 m.
  Front to +X (it was -X), pivot on the ground under the middle of the length and the wheel track. Left-hand drive
  stays on the left.
- Exact duplicate faces dropped (coincident copies z-fight).
- Hidden geometry dropped: every face gets an ID colour and is rendered one-sided (as UE draws it) from about 550
  places a player can see it from: rings 1, 3 and 8 m out at heights 0.35-11 m, looking at the long axis, and three
  from straight above. A face no view sees, with no seen face touching it, goes. The glass isn't drawn in this pass, so
  what's behind it counts as seen.
- Each LOD is cut part by part from those culled parts (LODS, BUDGET): split vertices merged, loose pieces under the
  LOD's size dropped, planar dissolve (1 deg, keeps material borders), then collapse to the part's share. The wheels
  are cut material by material (SPLIT_SHARE), so the rims stay round. Normals are recomputed, smooth up to 45 deg.
- Slots by purpose (slot_of): painted body, metal (stainless, the bare grey parts, rims), interior, dark (tyres,
  rubber, underside), glass. The colours stay the source's, in the palette; the Body slot's cells are listed in the
  json so a paint variant is a second palette.
- Each LOD gets lightmap UVs (smart project) in UV1, named LightMapUV (UE's FBX import takes that as the lightmap).
Optional args: "render" writes workbench views to Saved/AssetGen/preview/jeepney/ (before, culled, lod0-3, and coll:
LOD0 with the collision boxes' edges); "fast" skips the visibility pass (for trying budgets; don't import its output);
"highpoly" writes only Saved/AssetGen/export/jeepney/SM_Jeepney_HighPoly.fbx (the culled parts at full detail, with
the source's own normals and materials, in SM_Jeepney's space: the bake source for maps, see jeepney_export_bl.py)
and stops there, so nothing in Saved/AssetGen/import changes.
Run: .\\Tools\\AnimAuthoring\\RunBlender.ps1 .\\Tools\\AssetGen\\jeepney_clean_bl.py [render] [fast] [highpoly]"""
import json
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FBX = os.path.join(ROOT, "Saved", "AssetGen", "import", "jeepney_src", "dyip.fbx")
OUT = os.path.join(ROOT, "Saved", "AssetGen", "import", "jeepney")
EXPORT = os.path.join(ROOT, "Saved", "AssetGen", "export", "jeepney")
PREVIEW = os.path.join(ROOT, "Saved", "AssetGen", "preview", "jeepney")
TMP = os.path.join(OUT, "vis_tmp")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCALE = 2.5
SLOTS = ["Body", "Metal", "Interior", "Dark", "Glass"]
# LOD0 triangle budget per part, after the hidden faces are gone (parts already under it are left alone). Curved
# panels (the rear fenders) and the wheels need more than flat ones; the interior and underside are seen less.
BUDGET = {
    "body": 8500, "front": 4200, "side cover": 4000, "bumper": 1200, "bubung": 1300, "brace": 2800,
    "seat01": 2000, "sahig": 1000, "bubong02": 400, "mani bela": 500, "ilalim": 1800,
    "mug01": 3000, "mug02": 3000, "mug0301": 1500, "Object001": 600, "mirror r": 300, "mirrr l": 300,
    "antena": 80, "wiper": 150, "logo 01": 300, "Plane002": 120, "Plane003": 120,
}
# The wheels are cut material by material: collapsing a whole wheel keeps the tyre's tread (70% of its triangles) and
# makes the round rim an octagon. Rim 45%, tyre 40%, the hubs and nuts the rest.
SPLIT_SHARE = {"mug01": {"Material #1564": 0.45, "Material #1003": 0.40},
               "mug02": {"Material #1564": 0.45, "Material #1003": 0.40},
               "mug0301": {"Material #1564": 0.45, "Material #1003": 0.40}}
# Every LOD is cut from the culled full-detail parts, part by part (collapsing the joined mesh spends a far LOD's
# triangles on rails and bolts and spikes the panels): (share of each part's LOD0 budget, loose pieces smaller than
# this many cm across dropped, parts dropped, triangles for parts that need more than the share). At LOD3 the grille,
# bumper bars and body trims spike when collapsed to the share, so they keep more.
LODS = [
    (1.0, 0.0, (), {}),
    (0.5, 2.0, (), {}),
    (0.25, 6.0, ("antena", "wiper"), {}),
    (0.11, 20.0, ("antena", "wiper", "brace", "logo 01", "Plane002", "Plane003", "mani bela", "mirror r", "mirrr l",
                  "Box003", "bubong02", "Object001"), {"front": 900, "bumper": 300, "body": 1400}),
]
SMOOTH_DEG = 45.0
PALETTE_CELLS, CELL_PX = 16, 4   # 16 x 16 cells of 4 x 4 px: a 64 px texture
# Collision, cm on the final mesh (front +X, ground z = 0, Blender's +Y = the jeepney's left = UE -Y; the import
# flips y): (name, x0, x1, y0, y1, z0, z1). From the parts' bounds and the side view: sill 122 cm, roof header 176,
# roof top 207, hood 118, skirt 30. The window band stays open, so a shot through the open sides carries on (as the
# motorcab's doorway); the rear entrance is closed up to the sill, so nobody walks in.
BOXES = [
    ("body",          -297, 105, -92, 92, 30, 122),     # the cabin and the driver's cab up to the sill
    ("rear fenders",  -264, -78, -97.5, 97.5, 34, 121),
    ("hood",           105, 252, -86, 86, 28, 118),     # hood, grille, front fenders
    ("bumper",         252, 291, -87, 87, 21, 76),
    ("front wheels",   173, 253, -87, 87, 0, 30),
    ("rear wheels",   -216, -136, -87, 87, 0, 34),
    ("windscreen",      98, 113, -86, 86, 118, 200),
    ("roof",          -300, 113, -89, 89, 176, 207),
    ("rear corner L", -297, -285, 60, 92, 122, 176),
    ("rear corner R", -297, -285, -92, -60, 122, 176),
    ("spare tyre",      66, 146, 77, 112, 44, 124),     # on the left, behind the front wheel
]

# What each part is, for its default slot. Materials and colours can move a face elsewhere (slot_of).
PART_SLOT = {
    "body": "Body", "front": "Body", "side cover": "Body", "bumper": "Body", "bubung": "Body", "logo 01": "Body",
    "Box003": "Body", "Plane002": "Body", "Plane003": "Body",
    "seat01": "Interior", "sahig": "Interior", "mani bela": "Interior", "bubong02": "Interior",
    "ilalim": "Dark", "wiper": "Dark",
    "mug01": "Metal", "mug02": "Metal", "mug0301": "Metal", "brace": "Metal", "antena": "Metal",
    "Object001": "Metal", "mirror r": "Metal", "mirrr l": "Metal", "Glass": "Metal",
}
MAT_SLOT = {"stain": "Metal", "mirror": "Metal", "rubber": "Dark", "Glass 01": "Glass", "leath": "Interior"}
T0 = time.time()


def p(*a):
    print("[JEEPNEY %5.0fs]" % (time.time() - T0), *a, flush=True)


def tris_of(me):
    n = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_total", n)
    return int((n - 2).sum())


def loop_faces(me):
    """the face of every loop, and every loop's vertex"""
    nf = len(me.polygons)
    ls, lt = np.empty(nf, np.int32), np.empty(nf, np.int32)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    lf = np.empty(len(me.loops), np.int64)
    idx = np.repeat(np.arange(nf), lt)
    lf[np.repeat(ls, lt) + np.arange(len(me.loops)) - np.repeat(np.cumsum(lt) - lt, lt)] = idx
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    return lf, lv


def coords(me):
    co = np.empty(len(me.vertices) * 3, np.float64)
    me.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def bounds(objs):
    pts = np.concatenate([coords(o.data) for o in objs if len(o.data.vertices)])
    return Vector(pts.min(0)), Vector(pts.max(0))


def linear_to_srgb(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def base_colour(m):
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.node_tree else None
    return tuple(bsdf.inputs["Base Color"].default_value[:3]) if bsdf else (0.588, 0.588, 0.588)


def slot_of(part, mat):
    """Body, Metal, Interior, Dark or Glass for a face of this part with this material"""
    name = mat.name if mat else ""
    if name in MAT_SLOT:
        return MAT_SLOT[name]
    r, g, b = base_colour(mat)
    slot = PART_SLOT.get(part, "Metal")
    grey = max(r, g, b) - min(r, g, b) < 0.02
    if grey and max(r, g, b) < 0.25 and slot in ("Body", "Metal"):
        return "Dark"     # tyres, black trim, the grille's dark parts
    if grey and abs(r - 0.588) < 0.002 and slot == "Body":
        return "Metal"    # 3ds Max's default grey on the outside: the unpainted (stainless) panels
    return slot


def drop_faces(o, drop):
    if not len(drop):
        return
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[int(i)] for i in drop], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


# --- Load, scale and orient -------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX)
scn = bpy.context.scene
parts = sorted([o for o in scn.objects if o.type == "MESH"], key=lambda o: o.name)
for o in parts:
    if o.data.users > 1:
        o.data = o.data.copy()
    mw = o.matrix_world.copy()
    o.parent = None
    o.data.transform(mw)
    o.matrix_world = Matrix.Identity(4)
for o in [o for o in scn.objects if o.type != "MESH"]:
    bpy.data.objects.remove(o, do_unlink=True)
turn = Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Scale(SCALE, 4)   # front was -X
for o in parts:
    o.data.transform(turn)
wheels = [o for o in parts if o.name in ("mug01", "mug02")]
wlo, whi = bounds(wheels)
lo, hi = bounds(parts)
# x: the middle of the whole length; y: the wheel track's middle (the spare tyre and one mirror stick out on opposite
# sides, so the bounding box's middle is 7 cm off the body's); z = 0 under the tyres
shift = Matrix.Translation((-(lo.x + hi.x) / 2, -(wlo.y + whi.y) / 2, -wlo.z))
for o in parts:
    o.data.transform(shift)
    o.data.update()
lo, hi = bounds(parts)
p("size m", tuple(round(c, 3) for c in hi - lo), "min", tuple(round(c, 3) for c in lo), "max",
  tuple(round(c, 3) for c in hi))
stats = {o.name: {"source": tris_of(o.data), "materials": len({f.material_index for f in o.data.polygons})}
         for o in parts}
src_mats = sorted({m.name for o in parts for m in o.data.materials if m})
p("source: %d parts, %d triangles, %d materials" % (len(parts), sum(s["source"] for s in stats.values()),
                                                   len(src_mats)))
measure = {}
for o in parts:
    a, b = bounds([o])
    measure[o.name] = [[round(c * 100, 1) for c in a], [round(c * 100, 1) for c in b]]


# --- Previews ----------------------------------------------------------------------------------------------
VIEWS = [("front34", 35, 14, 1.6), ("rear34", 215, 14, 1.6), ("left", 90, 4, 1.5), ("right", 270, 4, 1.5),
         ("front", 0, 4, 1.3), ("top34", 150, 55, 1.6), ("window", 75, 2, 0.45), ("under", 300, -2, 0.75)]


def render_views(prefix, objs, colour_type, only=None):
    if "render" not in args:
        return
    os.makedirs(PREVIEW, exist_ok=True)
    keep = {o.name: o.hide_render for o in scn.objects}
    for o in scn.objects:
        if o.type == "MESH":
            o.hide_render = o not in objs
    scn.render.engine = "BLENDER_WORKBENCH"
    sh = scn.display.shading
    sh.light, sh.color_type = "STUDIO", colour_type
    sh.show_backface_culling = True
    sh.show_cavity = sh.show_shadows = sh.show_object_outline = False
    sh.show_specular_highlight = True
    scn.display.render_aa = "8"
    scn.view_settings.view_transform = "Standard"
    scn.render.film_transparent = False
    scn.render.resolution_x, scn.render.resolution_y = 1400, 900
    a, b = bounds([o for o in objs if o.type == "MESH" and not o.name.startswith("box_")])
    centre, size = (a + b) / 2, (b - a).length
    cam = scn.camera
    for name, yaw, pitch, k in VIEWS:
        if only and name not in only:
            continue
        y, pt = math.radians(yaw), math.radians(pitch)
        d = Vector((math.cos(y) * math.cos(pt), math.sin(y) * math.cos(pt), math.sin(pt)))
        c = centre + Vector((0, 0, -0.5)) if name == "under" else centre
        cam.location = c + d * size * k
        cam.data.angle = math.radians(40)
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = os.path.join(PREVIEW, "%s_%s.png" % (prefix, name))
        bpy.ops.render.render(write_still=True)
    for o in scn.objects:
        o.hide_render = keep[o.name]
    p("rendered %s_*.png" % prefix)


cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scn.collection.objects.link(cam)
scn.camera = cam
cam.data.clip_start, cam.data.clip_end = 0.02, 200
for m in bpy.data.materials:
    m.diffuse_color = base_colour(m) + (1,)
render_views("before", parts, "MATERIAL")

# --- Exact duplicate faces ---------------------------------------------------------------------------------
seen_faces = set()
for o in parts:
    me = o.data
    q = np.round(coords(me) * 10000).astype(np.int64)   # 0.1 mm
    drop = []
    for f in me.polygons:
        key = tuple(sorted(tuple(q[i]) for i in f.vertices))
        if key in seen_faces:
            drop.append(f.index)
        else:
            seen_faces.add(key)
    drop_faces(o, drop)
    stats[o.name]["duplicate_faces"] = len(drop)
p("duplicate faces dropped:", {k: v["duplicate_faces"] for k, v in stats.items() if v["duplicate_faces"]})


# --- Hidden geometry: face-ID renders ----------------------------------------------------------------------
def viewpoints(lo, hi):
    """(location, target, fov deg): rings 1, 3 and 8 m out from the footprint, at player heights and above"""
    out = []
    sx, sy = (hi.x - lo.x), (hi.y - lo.y)
    for h in (0.35, 0.9, 1.6, 2.4, 4.0, 7.0, 11.0):
        tz = min(h, 1.25) if h <= 1.6 else 1.0
        for r, step, fov in ((1.0, 0.8, 100), (3.0, 1.2, 75), (8.0, 3.2, 50)):
            # a rounded rectangle r out from the footprint: straight sides and quarter circles
            segs = ((sx, lambda t: (lo.x + t, lo.y - r)),
                    (math.pi * r / 2, lambda t: (hi.x + r * math.sin(t / r), lo.y - r * math.cos(t / r))),
                    (sy, lambda t: (hi.x + r, lo.y + t)),
                    (math.pi * r / 2, lambda t: (hi.x + r * math.cos(t / r), hi.y + r * math.sin(t / r))),
                    (sx, lambda t: (hi.x - t, hi.y + r)),
                    (math.pi * r / 2, lambda t: (lo.x - r * math.sin(t / r), hi.y + r * math.cos(t / r))),
                    (sy, lambda t: (lo.x - r, hi.y - t)),
                    (math.pi * r / 2, lambda t: (lo.x - r * math.cos(t / r), lo.y - r * math.sin(t / r))))
            per = sum(s[0] for s in segs)
            n = max(8, int(per / step))
            for i in range(n):
                s = per * i / n
                for seg_len, fn in segs:
                    if s <= seg_len:
                        x, y = fn(s)
                        break
                    s -= seg_len
                tx = min(max(x, lo.x + 0.3), hi.x - 0.3)
                out.append((Vector((x, y, h)), Vector((tx, 0.0, tz)), fov))
    for x in (lo.x + 0.5, 0.0, hi.x - 0.5):   # straight down from a third floor
        out.append((Vector((x, 0.01, 12.0)), Vector((x, 0.0, 0.0)), 60))
    return out


def visibility(objs, occluder_only):
    """{object name: bool array, face seen}. occluder_only objects are left out of the render."""
    os.makedirs(TMP, exist_ok=True)
    total, offs = 0, {}
    for o in objs:
        me = o.data
        offs[o.name] = total
        lf, _ = loop_faces(me)
        ids = lf + total + 1   # 0 = background
        total += len(me.polygons)
        col = np.zeros((len(me.loops), 4), np.float32)
        col[:, 0] = (ids & 255) / 255.0
        col[:, 1] = ((ids >> 8) & 255) / 255.0
        col[:, 2] = ((ids >> 16) & 255) / 255.0
        col[:, 3] = 1.0
        attr = me.color_attributes.new("vid", "FLOAT_COLOR", "CORNER")
        attr.data.foreach_set("color", col.ravel())
        me.color_attributes.active_color = attr
        try:
            me.color_attributes.render_color_index = me.color_attributes.active_color_index
        except Exception:
            pass
    for o in scn.objects:
        if o.type == "MESH":
            o.hide_render = o not in objs or o in occluder_only
    scn.render.engine = "BLENDER_WORKBENCH"
    sh = scn.display.shading
    sh.light, sh.color_type = "FLAT", "VERTEX"
    sh.show_backface_culling = True
    sh.show_cavity = sh.show_shadows = sh.show_object_outline = sh.show_specular_highlight = False
    sh.show_xray = False
    scn.display.render_aa = "OFF"
    scn.view_settings.view_transform = "Raw"   # the IDs come back byte for byte
    scn.view_settings.look = "None"
    scn.view_settings.exposure, scn.view_settings.gamma = 0.0, 1.0
    scn.render.dither_intensity = 0.0
    scn.render.film_transparent = True
    scn.render.image_settings.file_format, scn.render.image_settings.color_mode = "PNG", "RGBA"
    scn.render.image_settings.color_depth = "8"
    scn.render.resolution_x, scn.render.resolution_y = 1280, 800
    seen = np.zeros(total + 1, bool)
    vps = viewpoints(*bounds(objs))
    path = os.path.join(TMP, "vid.png")
    bad = 0
    for i, (loc, tgt, fov) in enumerate(vps):
        cam.location = loc
        cam.data.angle = math.radians(fov)
        cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = path
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path, check_existing=False)
        img.colorspace_settings.name = "Non-Color"
        px = np.empty(img.size[0] * img.size[1] * 4, np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        px = np.round(px.reshape(-1, 4) * 255).astype(np.int64)
        fg = px[px[:, 3] > 127]
        ids = fg[:, 0] + (fg[:, 1] << 8) + (fg[:, 2] << 16)
        bad += int((ids > total).sum() + (ids == 0).sum())
        seen[ids[(ids > 0) & (ids <= total)]] = True
        if i % 100 == 0:
            p("visibility view %d/%d, faces seen so far %d of %d, bad pixels %d" % (
                i, len(vps), int(seen.sum()), total, bad))
    p("visibility: %d views, %d of %d faces seen, %d pixels decoded to no face" % (
        len(vps), int(seen.sum()), total, bad))
    os.remove(path)
    os.rmdir(TMP)
    out = {}
    for o in objs:
        me = o.data
        out[o.name] = seen[offs[o.name] + 1: offs[o.name] + 1 + len(me.polygons)]
        me.color_attributes.remove(me.color_attributes["vid"])
    for o in scn.objects:
        o.hide_render = False
    return out, len(vps)


def cull(o, seen):
    """keep the faces seen and the faces touching them (one ring, so sub-pixel faces between seen ones stay)"""
    me = o.data
    lf, lv = loop_faces(me)
    vis_v = np.zeros(len(me.vertices), bool)
    vis_v[lv[seen[lf]]] = True
    keep = np.zeros(len(me.polygons), bool)
    np.logical_or.at(keep, lf, vis_v[lv])
    keep |= seen
    before = tris_of(me)
    drop_faces(o, np.nonzero(~keep)[0])
    return before - tris_of(me)


glass = [o for o in parts if o.name == "Glass"]
if "fast" in args:
    p("fast: no visibility pass")
    n_views = 0
else:
    seen, n_views = visibility(parts, glass)
    for o in parts:
        stats[o.name]["hidden"] = 0 if o in glass else cull(o, seen[o.name])
    p("hidden triangles dropped:", {k: v["hidden"] for k, v in stats.items()})
for o in parts:
    stats[o.name]["after_cull"] = tris_of(o.data)
render_views("culled", parts, "MATERIAL")

if "highpoly" in args:   # the bake source, before the split normals are cleared below; nothing else is written
    os.makedirs(EXPORT, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    hp = os.path.join(EXPORT, "SM_Jeepney_HighPoly.fbx")
    bpy.ops.export_scene.fbx(filepath=hp, use_selection=True, object_types={"MESH"}, mesh_smooth_type="OFF",
                             use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, use_tspace=False,
                             apply_scale_options="FBX_SCALE_NONE", path_mode="STRIP", embed_textures=False)
    p("wrote %s: %d parts, %d triangles; stopping (highpoly)" % (hp, len(parts), sum(tris_of(o.data) for o in parts)))
    sys.exit(0)

# The culled parts, ready to cut: the FBX's split normals cleared (recomputed after cutting), split vertices merged.
for o in parts:
    if o.data.has_custom_normals:
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o],
                                       selected_editable_objects=[o]):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0002)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    o.hide_render = True


# --- Palette and slots ---------------------------------------------------------------------------------------
slot_mats = []
for s in SLOTS:
    m = bpy.data.materials.new(s)
    m.use_nodes = True
    slot_mats.append(m)
cells = {}   # (slot, sRGB 8-bit) -> cell index
cell_info = []
for o in parts:   # every colour of every part gets its cell now, so all LODs share one palette
    for m in o.data.materials:
        slot = slot_of(o.name, m)
        srgb = tuple(int(round(linear_to_srgb(max(0.0, min(1.0, c))) * 255)) for c in base_colour(m))
        if (slot, srgb) not in cells:
            cells[(slot, srgb)] = len(cell_info)
            cell_info.append({"cell": len(cell_info), "slot": slot, "srgb": list(srgb),
                              "linear": [round(c, 4) for c in base_colour(m)], "sources": []})
        cell_info[cells[(slot, srgb)]]["sources"].append([o.name, m.name if m else None])
if len(cell_info) > PALETTE_CELLS ** 2:
    raise RuntimeError("palette full: %d cells" % len(cell_info))
size = PALETTE_CELLS * CELL_PX
img = bpy.data.images.new("T_Jeepney_Palette", size, size, alpha=False)
px = np.zeros((size, size, 4), np.float32)
px[:, :, 3] = 1.0
px[:, :, :3] = 0.5   # unused cells: mid grey
for c in cell_info:
    cx, cy = c["cell"] % PALETTE_CELLS, c["cell"] // PALETTE_CELLS
    px[cy * CELL_PX:(cy + 1) * CELL_PX, cx * CELL_PX:(cx + 1) * CELL_PX, :3] = np.array(c["srgb"]) / 255.0
    c["uv"] = [(cx * CELL_PX + CELL_PX / 2) / size, (cy * CELL_PX + CELL_PX / 2) / size]
img.pixels.foreach_set(px.ravel())
os.makedirs(OUT, exist_ok=True)
img.filepath_raw = os.path.join(OUT, "T_Jeepney_Palette.png")
img.file_format = "PNG"
img.save()
img.reload()
for m in slot_mats:   # previews: the palette through UV0
    nt = m.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes.active = tex
cell_uv = np.array([c["uv"] for c in cell_info], np.float32)
p("palette: %d cells; per slot %s" % (len(cell_info), {s: sum(1 for c in cell_info if c["slot"] == s)
                                                         for s in SLOTS}))


def to_slots(o, part):
    """the part's own materials to the five slots, its colours to palette cells in UV0"""
    me = o.data
    fi = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", fi)
    slot_idx = np.zeros(len(me.materials), np.int32)
    cell_idx = np.zeros(len(me.materials), np.int32)
    for k, m in enumerate(me.materials):
        slot = slot_of(part, m)
        srgb = tuple(int(round(linear_to_srgb(max(0.0, min(1.0, c))) * 255)) for c in base_colour(m))
        slot_idx[k], cell_idx[k] = SLOTS.index(slot), cells[(slot, srgb)]
    me.materials.clear()
    for m in slot_mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", slot_idx[fi])
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name="UVMap")
    lf, _ = loop_faces(me)
    uv.data.foreach_set("uv", cell_uv[cell_idx[fi][lf]].ravel())
    me.update()


# --- Cutting ---------------------------------------------------------------------------------------------------
def apply_modifiers(o):
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = o.data
    o.modifiers.clear()
    o.data = new
    bpy.data.meshes.remove(old)


def drop_small_pieces(o, min_cm):
    """loose pieces (connected by shared vertices) smaller than min_cm across"""
    if min_cm <= 0:
        return 0
    me = o.data
    lf, lv = loop_faces(me)
    parent = np.arange(len(me.vertices))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    ls = np.empty(len(me.polygons), np.int32)
    lt = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    for s, t in zip(ls, lt):
        r0 = find(lv[s])
        for k in range(s + 1, s + t):
            r = find(lv[k])
            if r != r0:
                parent[r] = r0
    roots = np.array([find(v) for v in range(len(me.vertices))])
    co = coords(me)
    lo_ = np.full((len(me.vertices), 3), np.inf)
    hi_ = np.full((len(me.vertices), 3), -np.inf)
    np.minimum.at(lo_, roots, co)
    np.maximum.at(hi_, roots, co)
    diag = np.linalg.norm(hi_ - lo_, axis=1) * 100
    small_v = diag[roots] < min_cm
    face_small = small_v[lv[ls]]
    n = tris_of(me)
    drop_faces(o, np.nonzero(face_small)[0])
    return n - tris_of(o.data)


def collapse(o, target):
    n = tris_of(o.data)
    if n <= target:
        return
    m = o.modifiers.new("dec", "DECIMATE")
    m.decimate_type = "COLLAPSE"
    m.ratio = target / n
    m.use_collapse_triangulate = True
    apply_modifiers(o)


def smooth(me):
    me.use_auto_smooth = True
    me.auto_smooth_angle = math.radians(SMOOTH_DEG)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.update()


def cut_plain(o, target):
    if tris_of(o.data) > target:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), use_dissolve_boundaries=False,
                                 verts=bm.verts[:], edges=bm.edges[:], delimit={"MATERIAL"})
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
        collapse(o, target)


def cut(o, target, min_cm, shares=None):
    """(the cut object, triangles dropped as small pieces). With shares ({material: share of target}), each of those
    materials is cut on its own and the rest shares what's left."""
    dropped = drop_small_pieces(o, min_cm)
    if shares and tris_of(o.data) > target:
        names = [m.name if m else "" for m in o.data.materials]
        groups = [({k for k, n in enumerate(names) if n == mat}, share) for mat, share in shares.items()]
        named = set().union(*(g for g, _ in groups))
        groups.append(({k for k in range(len(names)) if k not in named}, max(0.05, 1 - sum(shares.values()))))
        pieces = []
        for idx, share in groups:
            c = o.copy()
            c.data = o.data.copy()
            scn.collection.objects.link(c)
            fi = np.empty(len(c.data.polygons), np.int32)
            c.data.polygons.foreach_get("material_index", fi)
            drop_faces(c, np.nonzero(~np.isin(fi, list(idx)))[0])
            if not len(c.data.polygons):
                bpy.data.objects.remove(c, do_unlink=True)
                continue
            cut_plain(c, max(12, int(target * share)))
            pieces.append(c)
        bpy.ops.object.select_all(action="DESELECT")
        for c in pieces:
            c.select_set(True)
        bpy.context.view_layer.objects.active = pieces[0]
        bpy.ops.object.join()
        bpy.data.objects.remove(o, do_unlink=True)
        o = pieces[0]
    else:
        cut_plain(o, target)
    smooth(o.data)
    return o, dropped


def lightmap_uvs(o):
    me = o.data
    uv = me.uv_layers.new(name="LightMapUV")
    me.uv_layers.active = uv
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    me.uv_layers.active = me.uv_layers["UVMap"]
    me.uv_layers["UVMap"].active_render = True


lods = []
for li, (share, min_cm, drop_parts, more) in enumerate(LODS):
    pieces = []
    for o in parts:
        if o.name in drop_parts:
            continue
        c = o.copy()
        c.data = o.data.copy()
        scn.collection.objects.link(c)
        c.hide_render = False
        full = tris_of(c.data)
        target = more.get(o.name) or max(12, int(BUDGET.get(o.name, full) * share))
        c, dropped = cut(c, target, min_cm, SPLIT_SHARE.get(o.name))
        if not len(c.data.polygons):
            bpy.data.objects.remove(c, do_unlink=True)
            continue
        to_slots(c, o.name)
        stats[o.name]["lod%d" % li] = tris_of(c.data)
        if dropped:
            stats[o.name]["lod%d_small_dropped" % li] = dropped
        pieces.append(c)
    bpy.ops.object.select_all(action="DESELECT")
    for c in pieces:
        c.select_set(True)
    bpy.context.view_layer.objects.active = pieces[0]
    bpy.ops.object.join()
    lod = bpy.context.view_layer.objects.active
    lod.name = lod.data.name = "SM_Jeepney_LOD%d" % li
    smooth(lod.data)
    lightmap_uvs(lod)
    lods.append(lod)
    p("LOD%d: %d triangles" % (li, tris_of(lod.data)))

for name in sorted(stats):
    s = stats[name]
    p("%-11s source %6d  hidden %5d  lods %s" % (name, s["source"], s.get("hidden", 0),
                                                 [s.get("lod%d" % i, 0) for i in range(len(LODS))]))
lod_tris = [tris_of(o.data) for o in lods]
lod_slots = []
for o in lods:
    mi = np.empty(len(o.data.polygons), np.int32)
    o.data.polygons.foreach_get("material_index", mi)
    lod_slots.append([int((mi == k).sum()) for k in range(len(SLOTS))])
p("LOD triangles %s; LOD0 per slot %s" % (lod_tris, dict(zip(SLOTS, lod_slots[0]))))
lo, hi = bounds([lods[0]])
p("final size cm", tuple(round(c * 100, 1) for c in hi - lo), "min", tuple(round(c * 100, 1) for c in lo),
  "max", tuple(round(c * 100, 1) for c in hi))
for i, o in enumerate(lods):
    render_views("lod%d" % i, [o], "TEXTURE")

# Collision boxes' edges over LOD0, to check them against the body
if "render" in args:
    frames = []
    for name, x0, x1, y0, y1, z0, z1 in BOXES:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me := bpy.data.meshes.new("box_" + name))
        bm.free()
        me.transform(Matrix.Translation(((x0 + x1) / 200, (y0 + y1) / 200, (z0 + z1) / 200)) @
                     Matrix.Diagonal(((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100, 1)))
        b = bpy.data.objects.new("box_" + name, me)
        scn.collection.objects.link(b)
        w = b.modifiers.new("w", "WIREFRAME")
        w.thickness = 0.03
        mat = bpy.data.materials.new("coll")
        mat.diffuse_color = (1.0, 0.85, 0.0, 1)
        me.materials.append(mat)
        frames.append(b)
    render_views("coll", [lods[0]] + frames, "MATERIAL", only=("front34", "rear34", "left", "top34", "front"))
    for b in frames:
        bpy.data.objects.remove(b, do_unlink=True)

# --- Export --------------------------------------------------------------------------------------------------
group = bpy.data.objects.new("SM_Jeepney", None)
group["fbx_type"] = "LodGroup"
scn.collection.objects.link(group)
for o in lods:
    o.parent = group
bpy.ops.object.select_all(action="DESELECT")
group.select_set(True)
for o in lods:
    o.select_set(True)
fbx = os.path.join(OUT, "SM_Jeepney.fbx")
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"EMPTY", "MESH"}, mesh_smooth_type="OFF",
                         use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, use_tspace=False,
                         apply_scale_options="FBX_SCALE_NONE", path_mode="STRIP", embed_textures=False)
p("wrote", fbx)

with open(os.path.join(OUT, "jeepney.json"), "w") as f:
    json.dump({"scale": SCALE, "slots": SLOTS, "palette": {"size": size, "cells": cell_info},
               "body_cells": [c["cell"] for c in cell_info if c["slot"] == "Body"],
               "lod_tris": lod_tris, "lod_slot_tris": lod_slots, "lods": LODS,
               "bounds_cm": [[round(c * 100, 2) for c in lo], [round(c * 100, 2) for c in hi]],
               "boxes_cm": BOXES, "parts": stats, "source_materials": src_mats, "views": n_views,
               "measure_cm": measure}, f, indent=1)
p("wrote jeepney.json; source %d tris, LODs %s" % (sum(s["source"] for s in stats.values()), lod_tris))
