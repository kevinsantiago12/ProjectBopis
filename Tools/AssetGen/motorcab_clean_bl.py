"""Blender 4.0. Cleans the Fab Philippines motorcab (Saved/AssetGen/import/motorcab_src/philippines_motorcab.glb)
into Saved/AssetGen/import/motorcab/SM_Motorcab.fbx for motorcab_import_ue.py.

- Drops the ground plane and the tarp cover (their own glTF meshes).
- Joins the bike and the cab into one mesh, slot 0 "Bike", slot 1 "Cab", UV0 only. The file's normals are kept.
  The spoke wheels' discs (cut out by the base colour's alpha) go to slot 2 "BikeSpokes" and 3 "CabSpokes".
- Levels it: the source sits tilted on its curved ground (about 3 degrees nose down, 4.5 rolled). The lowest points
  of the three tyres are brought onto one plane, then onto z = 0.
- Front to +X (UE +X too; the sidecar ends up on the right, UE +Y), centred on the footprint.
- Scale 0.5: the bike tyres are 1.3 m across in the source. At 0.5 they're 65 cm, the sidecar wheel 51 cm, and the
  whole thing about 2.15 m long, 1.45 m wide and 1.8 m tall.
Optional arg "render" writes workbench views to Saved/AssetGen/preview/motorcab/clean_*.png.
Run: blender --background --factory-startup --python Tools/AssetGen/motorcab_clean_bl.py [-- render]"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GLB = os.path.join(ROOT, "Saved", "AssetGen", "import", "motorcab_src", "philippines_motorcab.glb")
OUT = os.path.join(ROOT, "Saved", "AssetGen", "import", "motorcab")
PREVIEW = os.path.join(ROOT, "Saved", "AssetGen", "preview", "motorcab")
SCALE = 0.5
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def p(*a):
    print("[MOTORCAB]", *a, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
objs = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
for name in ("ground_ground_0", "ground_cover_0"):
    bpy.data.objects.remove(objs.pop(name), do_unlink=True)
bike, cab = objs["ground_motorbike_0"], objs["ground_CANOBI_0"]

# Bake every parent transform in, then join (bike first, so its material is slot 0).
for o in (bike, cab):
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw
for o in [o for o in bpy.context.scene.objects if o.type != "MESH"]:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action="DESELECT")
for o in (bike, cab):
    o.select_set(True)
bpy.context.view_layer.objects.active = bike
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.join()
mesh_obj = bpy.context.view_layer.objects.active
mesh_obj.name = mesh_obj.data.name = "SM_Motorcab"
me = mesh_obj.data
me.materials[0].name = "Bike"
me.materials[1].name = "Cab"
while len(me.uv_layers) > 1:
    me.uv_layers.remove(me.uv_layers[-1])


def holes(A, w, h, uvs):
    """(texels with alpha under 0.5, texels) whose centres the UV triangle covers."""
    P = np.array([[u.x * w, u.y * h] for u in uvs])
    (x0, y0), (x1, y1) = np.floor(P.min(0)).astype(int), np.ceil(P.max(0)).astype(int)
    X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    (ax, ay), (bx, by), (cx, cy) = P
    d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(d) < 1e-9:
        return 0, 0
    l1 = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / d
    l2 = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / d
    inside = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
    tx = np.floor(X[inside]).astype(int) % w
    ty = np.floor(Y[inside]).astype(int) % h
    return int((A[ty, tx] < 0.5).sum()), int(inside.sum())


def split_spokes():
    """The spoke wheels are flat discs whose base colour alpha cuts out the gaps. Their faces go to their own slots,
    BikeSpokes and CabSpokes, which UE renders masked; the rest stays opaque. A face is a disc face when over 1% of the
    texels it covers are holes. Sampling a few points per face missed 4 whose points all landed on spokes or the rim
    (user: "still a chunk left"). Faces next to the discs touch 1-3 hole texels at an edge; they stay opaque."""
    alphas = []
    for m in me.materials[:2]:
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        img = bsdf.inputs["Base Color"].links[0].from_node.image
        w, h = img.size
        a = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(a)
        alphas.append((a.reshape(h, w, 4)[:, :, 3], w, h))   # row 0 = v 0
    for name in ("BikeSpokes", "CabSpokes"):
        me.materials.append(bpy.data.materials.new(name))
    uv = me.uv_layers[0].data
    moved = [0, 0]
    for f in me.polygons:
        part = f.material_index
        A, w, h = alphas[part]
        pts = [uv[li].uv.copy() for li in f.loop_indices]
        low = total = 0
        for i in range(1, len(pts) - 1):   # fan into triangles
            lo, n = holes(A, w, h, (pts[0], pts[i], pts[i + 1]))
            low, total = low + lo, total + n
        if total and low > 0.01 * total:
            f.material_index = 2 + part
            moved[part] += 1
    p("spoke faces: bike %d, cab %d" % tuple(moved))


split_spokes()


def tyres(min_d):
    """The three tyre islands: thin across the vehicle (X or Y), round in the other horizontal axis and Z, at
    least min_d across; the biggest at each wheel position (the tread is outermost)."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    seen, found = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, vs = [f], set()
        while stack:
            g = stack.pop()
            if g.index in seen:
                continue
            seen.add(g.index)
            vs.update(v.index for v in g.verts)
            stack.extend(x for e in g.edges for x in e.link_faces if x.index not in seen)
        pts = [bm.verts[i].co.copy() for i in vs]
        lo = Vector([min(q[k] for q in pts) for k in range(3)])
        hi = Vector([max(q[k] for q in pts) for k in range(3)])
        s = hi - lo
        for thin, a in ((s.x, s.y), (s.y, s.x)):
            if thin < 0.6 * min(a, s.z) and abs(a - s.z) < 0.12 * max(a, s.z) and a > min_d:
                found.append(((lo + hi) / 2, a, pts))
                break
    bm.free()
    # one per wheel position: the largest island at each centre
    wheels = []
    for c, d, pts in sorted(found, key=lambda t: -t[1]):
        if all((c - w[0]).length > 0.3 for w in wheels):
            wheels.append((c, d, pts))
    # round parts that aren't wheels (the hubs' discs high in the frame) sit well off the ground: keep the 3 lowest
    return sorted(wheels, key=lambda w: min(q.z for q in w[2]))[:3]


# Front (the bike's front wheel) is +Y in the source; turn it to +X.
me.transform(Matrix.Rotation(math.radians(-90), 4, "Z"))

# Level: a plane through each tyre's lowest point, rotated flat. Twice, as the lowest point moves as it tilts.
for it in range(3):
    wheels = tyres(0.9)
    if len(wheels) != 3:
        raise RuntimeError("expected 3 tyres, found %d" % len(wheels))
    lows = [min(pts, key=lambda q: q.z) for _, _, pts in wheels]
    n = (lows[1] - lows[0]).cross(lows[2] - lows[0]).normalized()
    if n.z < 0:
        n = -n
    tilt = math.degrees(n.angle(Vector((0, 0, 1))))
    p("level pass %d: tyre lows %s, tilt %.2f deg" % (it, [tuple(round(c, 3) for c in q) for q in lows], tilt))
    if tilt < 0.01:
        break
    me.transform(n.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4())

me.transform(Matrix.Scale(SCALE, 4))
wheels = tyres(0.9 * SCALE)
ground = min(min(q.z for q in pts) for _, _, pts in wheels)
xs = [v.co.x for v in me.vertices]
ys = [v.co.y for v in me.vertices]
me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -ground)))
me.update()

lo = Vector([min(v.co[k] for v in me.vertices) for k in range(3)])
hi = Vector([max(v.co[k] for v in me.vertices) for k in range(3)])
p("size m", tuple(round(c, 3) for c in hi - lo), "min", tuple(round(c, 3) for c in lo), "max", tuple(round(c, 3) for c in hi))
for c, d, pts in tyres(0.9 * SCALE):
    p("tyre at x %.2f y %.2f, diameter %.3f, lowest z %.4f" % (c.x, c.y, d, min(q.z for q in pts)))
p("tris", sum(len(f.vertices) - 2 for f in me.polygons), "slots", [m.name for m in me.materials])

os.makedirs(OUT, exist_ok=True)
fbx = os.path.join(OUT, "SM_Motorcab.fbx")
bpy.ops.object.select_all(action="DESELECT")
mesh_obj.select_set(True)
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"MESH"}, mesh_smooth_type="OFF",
                         use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, use_tspace=False,
                         apply_scale_options="FBX_SCALE_NONE", path_mode="STRIP", embed_textures=False)
p("wrote", fbx)

if "render" in args:
    os.makedirs(PREVIEW, exist_ok=True)
    scn = bpy.context.scene
    scn.render.engine = "BLENDER_WORKBENCH"
    scn.display.shading.light = "STUDIO"
    scn.display.shading.color_type = "TEXTURE"
    scn.render.resolution_x, scn.render.resolution_y = 1200, 900
    for m in me.materials:  # show the base colour, not whichever texture node is active
        for nd in m.node_tree.nodes:
            if nd.type == "BSDF_PRINCIPLED" and nd.inputs["Base Color"].links:
                m.node_tree.nodes.active = nd.inputs["Base Color"].links[0].from_node
        m.use_backface_culling = False
    floor = bpy.data.objects.new("floor", bpy.data.meshes.new("floor"))
    fb = bmesh.new()
    bmesh.ops.create_grid(fb, x_segments=1, y_segments=1, size=3)
    fb.to_mesh(floor.data)
    fb.free()
    scn.collection.objects.link(floor)
    centre = (lo + hi) / 2
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    for name, yaw, pitch in (("front34", 40, 12), ("rear34", 220, 12), ("right", 90, 3), ("left", 270, 3), ("front", 0, 2)):
        y, pt = math.radians(yaw), math.radians(pitch)
        d = Vector((math.cos(y) * math.cos(pt), math.sin(y) * math.cos(pt), math.sin(pt)))
        cam.location = centre + d * 6.0
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = os.path.join(PREVIEW, "clean_%s.png" % name)
        bpy.ops.render.render(write_still=True)
    p("renders in", PREVIEW)
