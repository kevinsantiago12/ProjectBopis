"""Blender 4.0. The jeepney's wheels swapped for the VehicleVarietyPack pickup's (user: "the wheels are looking bad still,
an you actually take the wheel from the pickup, scale it the same size as the jeepney tires and spare, and use that
instead?"). From Saved/AssetGen/import/jeepney_tex/: SM_Jeepney_Textured.fbx (jeepney_textures_bl.py) and SM_Pickup.fbx
(jeepney_wheels_export_ue.py), to SM_Jeepney_Wheels.fbx there:
- the pickup's front left wheel: its tyre and everything inside the tyre's box (rim, hub, nuts), with its own UVs, which
  point into M_Pickup_Under's maps;
- scaled to each jeepney wheel (its diameter from the jeepney's tyre, WHEEL_WIDTH wide), turned to face out (the right
  side's by 180 degrees, not mirrored), at the four road wheels and the spare (centres in uv.json, jeepney_uv_bl.py);
- the jeepney's own wheel faces (its Metal and Dark slots inside each wheel's cylinder) taken out of every LOD;
- in a slot of its own, "Wheels" (M_Pickup_Under in UE); LOD1-3 get the wheel cut to LOD_SHARE of its triangles;
- every LOD's lightmap UV made again (smart project), the wheels in it.
Optional arg "render": workbench views with the wheels in yellow to Saved/AssetGen/preview/jeepney/wheels_<view>.png.
Run: .\\Tools\\AnimAuthoring\\RunBlender.ps1 .\\Tools\\AssetGen\\jeepney_wheels_bl.py [render]"""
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
SRC = os.path.join(ROOT, "Saved", "AssetGen", "import", "jeepney_tex")
PREVIEW = os.path.join(ROOT, "Saved", "AssetGen", "preview", "jeepney")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
WHEEL_WIDTH = 0.26                       # m: the jeepney's tyres
LOD_SHARE = [1.0, 0.5, 0.25, 0.12]      # of the pickup wheel's triangles, per LOD
CUT_MARGIN_R, CUT_HALF_W = 0.02, 0.16   # m: the jeepney's wheel faces: within its radius + this, this far either side
SPARE_HALF_W = 0.22                      # m: the same for the spare, whose old tyre was wider
info = {}
t0 = time.time()


def p(*a):
    print("[JEEPNEY %5.0fs]" % (time.time() - t0), *a, flush=True)


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == "MESH":
            mw = o.matrix_world.copy()
            o.parent = None
            if o.data.users > 1:
                o.data = o.data.copy()
            o.data.transform(mw)
            o.matrix_world = Matrix.Identity(4)
    meshes = [o for o in new if o.type == "MESH"]
    for o in [o for o in new if o.type != "MESH"]:
        bpy.data.objects.remove(o, do_unlink=True)
    return meshes


def faces_np(o):
    me = o.data
    ctr = np.array([f.center for f in me.polygons])
    mi = np.array([f.material_index for f in me.polygons])
    return ctr, mi


def delete_faces(o, drop):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[int(i)] for i in np.nonzero(drop)[0]], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def tris(o):
    return sum(len(f.vertices) - 2 for f in o.data.polygons)


bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
lods = {o.name.split(".")[0]: o for o in import_fbx(os.path.join(SRC, "SM_Jeepney_Textured.fbx"))}
lods = [lods["SM_Jeepney_LOD%d" % i] for i in range(4)]
pk = import_fbx(os.path.join(SRC, "SM_Pickup.fbx"))[0]
centres = [np.array(c) for c in json.load(open(os.path.join(SRC, "uv.json")))["wheels"]]
p("jeepney LODs %s; pickup %d faces, slots %s; wheels at %s" % (
    [tris(o) for o in lods], len(pk.data.polygons), [m.name for m in pk.data.materials], [c.round(2).tolist() for c in centres]))

# --- The pickup's front left wheel ----------------------------------------------------------------------------------
pm = pk.data
pco = np.array([v.co for v in pm.vertices])
bm = bmesh.new()
bm.from_mesh(pm)
par = list(range(len(bm.verts)))


def fnd(a):
    while par[a] != a:
        par[a] = par[par[a]]
        a = par[a]
    return a


for e in bm.edges:
    a, b = fnd(e.verts[0].index), fnd(e.verts[1].index)
    if a != b:
        par[a] = b
bm.free()
vroot = np.array([fnd(i) for i in range(len(pco))])
froot = np.array([vroot[f.vertices[0]] for f in pm.polygons])
pieces = {}
for f, r in enumerate(froot):
    pieces.setdefault(int(r), []).append(f)
box = {}
for r, fs in pieces.items():
    vs = np.unique(np.concatenate([list(pm.polygons[f].vertices) for f in fs]))
    box[r] = (pco[vs].min(0), pco[vs].max(0))
lowz = pco[:, 2].min()
tyre = max((r for r, (lo, hi) in box.items() if lo[2] < lowz + 0.02 and lo[0] > 0 and lo[1] > 0
            and (hi[2] - lo[2]) > 0.4 and (hi[1] - lo[1]) < 0.3), key=lambda r: box[r][1][2] - box[r][0][2])
tlo, thi = box[tyre]
inside = [r for r, (lo, hi) in box.items() if (lo >= tlo - 0.01).all() and (hi <= thi + 0.01).all()]
keep = np.zeros(len(pm.polygons), bool)
for r in inside:
    keep[pieces[r]] = True
wheel = pk.copy()
wheel.data = pm.copy()
scn.collection.objects.link(wheel)
delete_faces(wheel, ~keep)
bpy.data.objects.remove(pk, do_unlink=True)
wheel.name = wheel.data.name = "pickup_wheel"
mats_used = sorted({f.material_index for f in wheel.data.polygons})
wmat = bpy.data.materials.new("Wheels")
wheel.data.materials.clear()
wheel.data.materials.append(wmat)
for f in wheel.data.polygons:
    f.material_index = 0
for u in list(wheel.data.uv_layers):
    if u.name != wheel.data.uv_layers[0].name:
        wheel.data.uv_layers.remove(u)
wheel.data.uv_layers[0].name = "UVMap"
c_p = (tlo + thi) / 2
d_p, w_p = thi[2] - tlo[2], thi[1] - tlo[1]
info["pickup_wheel"] = {"pieces": len(inside), "triangles": tris(wheel), "diameter": round(float(d_p), 3),
                        "width": round(float(w_p), 3), "pickup_slots_used": mats_used}
p("pickup wheel: %s" % info["pickup_wheel"])

# --- The jeepney's wheels: sizes from LOD0's tyres, then out of every LOD ------------------------------------------------
slot_names = [m.name.split(".")[0] for m in lods[0].data.materials]
cut_slots = [slot_names.index(n) for n in ("Metal", "Dark")]
ctr0, mi0 = faces_np(lods[0])
sizes = []
for c in centres:   # the tyre's outside: the far end of the Dark faces' distances from the axle (a box round the rear
    sel = (np.isin(mi0, [slot_names.index("Dark")]) & (np.abs(ctr0[:, 1] - c[1]) < 0.14)   # wheels took in chassis)
           & (np.hypot(ctr0[:, 0] - c[0], ctr0[:, 2] - c[2]) < 0.45))
    vs = np.unique(np.concatenate([list(lods[0].data.polygons[int(f)].vertices) for f in np.nonzero(sel)[0]]))
    co0 = np.array([lods[0].data.vertices[int(v)].co for v in vs])
    r = np.hypot(co0[:, 0] - c[0], co0[:, 2] - c[2])
    sizes.append(float(2 * np.percentile(r[r < 0.45], 98)))
sizes = [float(np.median(sizes))] * len(sizes)   # one size: the source's tyres are all alike (the rears read a bit big,
                                                  # fender liner in the measure)
info["wheels"] = [{"centre": [round(float(x), 3) for x in c], "diameter": round(d, 3)} for c, d in zip(centres, sizes)]
p("jeepney wheels: %s" % info["wheels"])
info["removed"] = []
for o in lods:
    ctr, mi = faces_np(o)
    drop = np.zeros(len(mi), bool)
    for c, d in zip(centres, sizes):
        half_w = SPARE_HALF_W if c[2] > 0.6 else CUT_HALF_W   # the spare (up on the side) was wider: 35 cm
        drop |= (np.isin(mi, cut_slots) & (np.abs(ctr[:, 1] - c[1]) < half_w)
                 & (np.hypot(ctr[:, 0] - c[0], ctr[:, 2] - c[2]) < d / 2 + CUT_MARGIN_R))
    before = tris(o)
    delete_faces(o, drop)
    info["removed"].append(before - tris(o))
p("jeepney wheel triangles removed per LOD: %s" % info["removed"])

# --- The pickup wheel at each, per LOD ------------------------------------------------------------------------------------
info["added"] = []
for li, o in enumerate(lods):
    src = wheel.copy()
    src.data = wheel.data.copy()
    scn.collection.objects.link(src)
    if LOD_SHARE[li] < 1:
        m = src.modifiers.new("dec", "DECIMATE")
        m.decimate_type = "COLLAPSE"
        m.ratio = LOD_SHARE[li]
        m.use_collapse_triangulate = True
        dg = bpy.context.evaluated_depsgraph_get()
        new = bpy.data.meshes.new_from_object(src.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        old = src.data
        src.modifiers.clear()
        src.data = new
        bpy.data.meshes.remove(old)
    parts = []
    for c, d in zip(centres, sizes):
        w = src.copy()
        w.data = src.data.copy()
        scn.collection.objects.link(w)
        turn = Matrix.Rotation(math.pi, 4, "Z") if c[1] < 0 else Matrix.Identity(4)   # face out on the right
        mtx = (Matrix.Translation(Vector(c)) @ turn @ Matrix.Diagonal((d / d_p, WHEEL_WIDTH / w_p, d / d_p, 1))
               @ Matrix.Translation(-Vector(c_p)))
        w.data.transform(mtx)
        w.data.update()
        parts.append(w)
    bpy.data.objects.remove(src, do_unlink=True)
    info["added"].append(sum(tris(w) for w in parts))
    bpy.ops.object.select_all(action="DESELECT")
    for w in parts:
        w.select_set(True)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
p("pickup wheel triangles added per LOD: %s" % info["added"])
bpy.data.objects.remove(wheel, do_unlink=True)

# --- Lightmap UVs again, every LOD -------------------------------------------------------------------------------------
for o in lods:
    me = o.data
    if "LightMapUV" in me.uv_layers:
        me.uv_layers.remove(me.uv_layers["LightMapUV"])
    lm = me.uv_layers.new(name="LightMapUV")
    me.uv_layers.active = lm
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006, area_weight=0.0, correct_aspect=True,
                             scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    me.uv_layers.active = me.uv_layers["UVMap"]
    me.uv_layers["UVMap"].active_render = True
    info.setdefault("uv_layers", []).append([u.name for u in me.uv_layers])
    info.setdefault("slots", []).append([m.name.split(".")[0] for m in me.materials])

# --- Export: the LOD group ------------------------------------------------------------------------------------------
group = bpy.data.objects.new("SM_Jeepney", None)
group["fbx_type"] = "LodGroup"
scn.collection.objects.link(group)
for o in lods:   # the FBX lists a group's children in the order they were linked, and UE numbers the LODs by it
    for col in list(o.users_collection):
        col.objects.unlink(o)
for i, o in enumerate(lods):
    scn.collection.objects.link(o)
    o.name = o.data.name = "SM_Jeepney_LOD%d" % i
    o.parent = group
bpy.ops.object.select_all(action="DESELECT")
group.select_set(True)
for o in lods:
    o.select_set(True)
fbx = os.path.join(SRC, "SM_Jeepney_Wheels.fbx")
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"EMPTY", "MESH"}, mesh_smooth_type="OFF",
                         use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, use_tspace=False,
                         apply_scale_options="FBX_SCALE_NONE", path_mode="STRIP", embed_textures=False)
info["lod_tris"] = [tris(o) for o in lods]
p("wrote %s, LODs %s, slots %s" % (fbx, info["lod_tris"], info["slots"][0]))

if "render" in args:
    os.makedirs(PREVIEW, exist_ok=True)
    for m in bpy.data.materials:
        n = m.name.split(".")[0]
        m.diffuse_color = {"Wheels": (0.95, 0.8, 0.1, 1), "Body": (0.6, 0.15, 0.12, 1), "Stainless": (0.7, 0.7, 0.75, 1),
                           "Dark": (0.15, 0.15, 0.15, 1)}.get(n, (0.45, 0.45, 0.47, 1))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    cam.data.angle = math.radians(40)
    scn.render.engine = "BLENDER_WORKBENCH"
    sh = scn.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_backface_culling = True
    scn.render.resolution_x, scn.render.resolution_y = 1400, 800
    for li in (0, 2):
        for o in lods:
            o.hide_render = o is not lods[li]
        for name, yaw, pitch, dist, ctr in (("right", -90, 3, 8.5, (0, 0, 0.8)), ("left", 90, 3, 8.5, (0, 0, 0.8)),
                                            ("front_wheel", -60, 8, 2.6, (2.13, -0.7, 0.4)),
                                            ("spare", 75, 6, 2.6, (1.06, 0.94, 0.84))):
            if li and name in ("front_wheel", "spare"):
                continue
            y, pt = math.radians(yaw), math.radians(pitch)
            dvec = Vector((math.cos(y) * math.cos(pt), math.sin(y) * math.cos(pt), math.sin(pt)))
            cam.location = Vector(ctr) + dvec * dist
            cam.rotation_euler = (Vector(ctr) - cam.location).to_track_quat("-Z", "Y").to_euler()
            scn.render.filepath = os.path.join(PREVIEW, "wheels_lod%d_%s.png" % (li, name))
            bpy.ops.render.render(write_still=True)
    p("rendered wheels_*.png")
with open(os.path.join(SRC, "jeepney_wheels.json"), "w") as f:
    json.dump(info, f, indent=1)
p("wrote jeepney_wheels.json")
