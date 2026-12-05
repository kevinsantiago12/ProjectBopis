"""Reduce the heavy QAPoliceStation meshes (exported by Tools/AssetGen/qa_heavy_export_ue.py into ../source/) to lighter
copies, SM_<name>_Lite.fbx in ../reduced/. The pack's own assets are never touched: the Lite meshes import as new assets and
reuse the pack's materials, so they keep its textures (UVs are kept; only the triangle count drops).
Each source FBX holds the pack's LOD0, its lower LODs and its UCX hulls. Only LOD0 is reduced; the UCX hulls ride along
(renamed UCX_SM_<name>_Lite_NN) so the Lite mesh keeps the pack's collision.
Steps: weld, planar dissolve of flat areas (limited by UV seams, material borders and sharp edges), triangulate, collapse to
the target, then the pack's own normals copied back from LOD0 (data transfer), so the pack's normal maps still shade right.
Renders compare_<name>.png: pack LOD0 | Lite | pack LOD1, with a UV checker so stretched UVs show. Writes counts_reduced.txt.
Run: blender --background --factory-startup --python qa_reduce.py -- <QAPoliceStation dir> [only=Name,Name] [render]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
ROOT = a[0]
ONLY = next((x[5:].split(",") for x in a if x.startswith("only=")), None)
SRC, OUT = os.path.join(ROOT, "source"), os.path.join(ROOT, "reduced")
os.makedirs(OUT, exist_ok=True)
# target LOD0 triangles
TARGET = {"SM_Armchair": 4500, "SM_ArmchairB": 4500, "SM_Sofa": 4000, "SM_InformationBoard_01": 2500,
          "SM_Phone": 2600, "SM_PhoneA": 2600, "SM_PhoneB": 2600, "SM_PhoneC": 2600, "SM_BlindsVertical": 3500,
          "SM_RadioSets": 2000, "SM_InformationBoard_05_InformationBoard_05_LOD0": 2200,
          "SM_BlindsVertical_closed": 2800, "SM_FanHead": 2800}
# phones: the coiled cord is ~7.3k of their ~8.1k triangles; only the cord (largest loose part) is reduced, the rest stays
CORD = {"SM_Phone", "SM_PhoneA", "SM_PhoneB", "SM_PhoneC"}
# SM_StorageShelvingWeapon (4.2k) is left out: its triangles are in small repeated hooks, and 4k is fine for a 1.1 m shelf


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def load(path):
    """Returns (lod0, lod1 or None, [ucx]) with transforms applied."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type != "MESH": continue
        for x in bpy.data.objects: x.select_set(x == o)
        bpy.context.view_layer.objects.active = o
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    meshes = [o for o in new if o.type == "MESH"]
    for o in new:
        if o.type != "MESH": bpy.data.objects.remove(o)
    ucx = [o for o in meshes if o.name.startswith("UCX_")]
    lods = sorted([o for o in meshes if o not in ucx], key=lambda o: (0 if "_LOD" not in o.name else int(o.name.rsplit("_LOD", 1)[1][:1] or 0)))
    lod0 = lods[0]
    lod1 = next((o for o in lods if o.name.endswith("_LOD1")), None)
    for o in lods[1:]:
        if o is not lod1: bpy.data.objects.remove(o)
    return lod0, lod1, ucx


def reduce_cord(o, target):
    """Collapse only the largest loose part (the phone cord); returns the re-joined object."""
    t0 = tris(o)
    for x in bpy.data.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
    parts = list(bpy.context.selected_objects)
    cord = max(parts, key=tris)
    rest = sum(tris(x) for x in parts) - tris(cord)
    c = cord.modifiers.new("C", "DECIMATE"); c.decimate_type = "COLLAPSE"
    c.ratio = max(target - rest, 300) / tris(cord)
    bpy.context.view_layer.objects.active = cord; bpy.ops.object.modifier_apply(modifier="C")
    for x in bpy.data.objects: x.select_set(x in parts)
    bpy.context.view_layer.objects.active = o if o in parts else parts[0]
    bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active
    return j, t0, t0, tris(j)


def reduce(o, src, target):
    me = o.data
    t0 = tris(o)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me); bm.free()
    for x in bpy.data.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.seams_from_islands(mark_seams=True, mark_sharp=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if me.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(40)
    d = o.modifiers.new("P", "DECIMATE"); d.decimate_type = "DISSOLVE"; d.angle_limit = math.radians(1.0)
    d.delimit = {"UV", "MATERIAL", "SEAM", "SHARP"}
    bpy.ops.object.modifier_apply(modifier="P")
    t = o.modifiers.new("T", "TRIANGULATE"); bpy.ops.object.modifier_apply(modifier="T")
    t1 = tris(o)
    if t1 > target:
        c = o.modifiers.new("C", "DECIMATE"); c.decimate_type = "COLLAPSE"; c.ratio = target / t1
        c.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier="C")
    # the pack's shading back from its LOD0
    dt = o.modifiers.new("N", "DATA_TRANSFER"); dt.object = src; dt.use_loop_data = True
    dt.data_types_loops = {"CUSTOM_NORMAL"}; dt.loop_mapping = "POLYINTERP_NEAREST"
    bpy.ops.object.modifier_apply(modifier="N")
    return t0, t1, tris(o)


def checker_mat():
    m = bpy.data.materials.new("checker"); m.use_nodes = True; nt = m.node_tree
    c = nt.nodes.new("ShaderNodeTexChecker"); c.inputs["Scale"].default_value = 24
    c.inputs["Color1"].default_value = (0.85, 0.85, 0.82, 1); c.inputs["Color2"].default_value = (0.25, 0.32, 0.45, 1)
    uv = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(uv.outputs["UV"], c.inputs["Vector"])
    nt.links.new(c.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
    return m


def render_row(name, objs, chk):
    sc = bpy.context.scene
    for o in objs:
        o.data = o.data.copy() if o.data.users > 1 else o.data
        o.data.materials.clear(); o.data.materials.append(chk)
    pts = [objs[0].matrix_world @ Vector(c) for c in objs[0].bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    size = hi - lo; gap = max(size.x, size.y) * 1.25
    for i, o in enumerate(objs): o.location = (gap * i, 0, 0)
    span = gap * (len(objs) - 1)
    ctr = (lo + hi) / 2 + Vector((span / 2, 0, 0)); r = (hi - lo + Vector((span, 0, 0))).length / 2
    cam = sc.camera
    cam.location = ctr + Vector((0.25, -1, 0.45)).normalized() * r / math.tan(math.radians(17))
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = o not in objs
    sc.render.filepath = os.path.join(ROOT, "compare_%s.png" % name)
    bpy.ops.render.render(write_still=True)
    for o in objs: o.hide_render = True


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
render = "render" in a
if render:
    sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.render.resolution_x, sc.render.resolution_y = 1200, 520
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    sun = bpy.data.lights.new("s", "SUN"); sun.energy = 3; so = bpy.data.objects.new("s", sun)
    so.rotation_euler = (math.radians(50), 0, math.radians(-35)); sc.collection.objects.link(so)
    cd = bpy.data.cameras.new("c"); cd.lens = 50; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); sc.camera = co
    chk = checker_mat()
lines = []
for f in sorted(os.listdir(SRC)):
    name = f[:-4]
    if not f.endswith(".fbx") or name not in TARGET or (ONLY and name not in ONLY):
        continue
    orig, lod1, ucx = load(os.path.join(SRC, f))
    orig.name = name + "_orig"
    lite = orig.copy(); lite.data = orig.data.copy(); sc.collection.objects.link(lite)
    lite.name = lite.data.name = name + "_Lite"
    if name in CORD:
        lite, t0, t1, t2 = reduce_cord(lite, TARGET[name])
        lite.name = lite.data.name = name + "_Lite"
    else:
        t0, t1, t2 = reduce(lite, orig, TARGET[name])
    for i, u in enumerate(ucx):
        u.name = "UCX_%s_Lite_%02d" % (name, i)
    for x in bpy.data.objects: x.select_set(x == lite or x in ucx)
    bpy.context.view_layer.objects.active = lite
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + "_Lite.fbx"), use_selection=True,
                             apply_scale_options="FBX_SCALE_UNITS", mesh_smooth_type="FACE", path_mode="STRIP",
                             add_leaf_bones=False, use_tspace=True)
    line = "%s: LOD0 %d -> %d (planar) -> %d tris; pack LOD1 %s; ucx %d; slots %s; size %s cm" % (
        name, t0, t1, t2, tris(lod1) if lod1 else "-", len(ucx), [m.name for m in lite.data.materials],
        tuple(round(v * 100, 1) for v in lite.dimensions))
    print("RED", line); lines.append(line)
    if render:
        render_row(name, [orig, lite] + ([lod1] if lod1 else []), chk)
    for o in [orig, lite] + ([lod1] if lod1 else []) + ucx:
        bpy.data.objects.remove(o)
open(os.path.join(ROOT, "counts_reduced.txt"), "w").write("\n".join(lines) + "\n")
print("DONE")
