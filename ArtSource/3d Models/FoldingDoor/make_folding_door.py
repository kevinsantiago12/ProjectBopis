"""Folding steel shop door (zigzag accordion door), scripted. Builds three fold states, exports one FBX each, renders a preview.
Run: blender --background --python make_folding_door.py -- [width_m] [height_m]
Origin: bottom of the fixed (left) end, door running along +X, street side facing -Y. Panels bunch toward x=0 when opened."""
import bpy, bmesh, math, os, sys
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
W = float(argv[0]) if len(argv) > 0 else 2.4          # opening width (m)
H = float(argv[1]) if len(argv) > 1 else 2.3          # door height (m)
P = 0.10                                               # panel width
T = 0.0012                                             # sheet thickness
GAP = 0.01                                             # clearance above the ground
RIB_D, RIB_HW = 0.003, 0.006                           # pressed rib depth / half width
CLOSED_DEG = 22                                        # fold angle of a closed door (0 = flat)
TRACK_H, TRACK_D = 0.05, 0.13
COLOR = (0.32, 0.62, 0.02, 1)                          # lime green enamel (linear)

PROFILE = [(0.0, 0), (P / 3 - RIB_HW, 0), (P / 3, RIB_D), (P / 3 + RIB_HW, 0),
           (2 * P / 3 - RIB_HW, 0), (2 * P / 3, RIB_D), (2 * P / 3 + RIB_HW, 0), (P, 0)]
N = math.ceil(W / (P * math.cos(math.radians(CLOSED_DEG))))
N += N % 2                                             # even count: both ends on the street-side line


def material(name, color, rough, metal=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m


def build_state(label, span):
    """span: how far the folded panels reach along X."""
    theta = math.acos(min(1.0, span / (N * P)))
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    hinges = [Vector((i * P * math.cos(theta), (i % 2) * P * math.sin(theta), 0)) for i in range(N + 1)]
    for i in range(N):
        a, b = hinges[i], hinges[i + 1]
        d = (b - a).normalized(); n = Vector((-d.y, d.x, 0))
        if n.y > 0: n = -n                                 # ribs pressed toward the street on every panel
        pts = [a + d * u + n * h for u, h in PROFILE]
        lo = [bm.verts.new((p.x, p.y, GAP)) for p in pts]
        hi = [bm.verts.new((p.x, p.y, H)) for p in pts]
        dist = 0.0
        for k in range(len(pts) - 1):
            seg = (pts[k + 1] - pts[k]).length
            f = bm.faces.new((lo[k], lo[k + 1], hi[k + 1], hi[k]))
            if f.normal.dot(n) < 0: f.normal_flip()
            for loop in f.loops:                           # world-scale UVs: 1 unit = 1 m (tiling paint texture)
                along = dist + (seg if loop.vert in (lo[k + 1], hi[k + 1]) else 0)
                loop[uv].uv = ((i * P + along), loop.vert.co.z)
            dist += seg
    me = bpy.data.meshes.new(f"SM_FoldingDoor_{label}"); bm.to_mesh(me); bm.free()
    door = bpy.data.objects.new(f"SM_FoldingDoor_{label}", me); bpy.context.collection.objects.link(door)
    s = door.modifiers.new("Sheet", 'SOLIDIFY'); s.thickness = T; s.offset = 0
    bpy.context.view_layer.objects.active = door; bpy.ops.object.modifier_apply(modifier="Sheet")
    door.data.materials.append(MAT_PAINT)

    parts = [door]
    # hinge knuckles at every fold line
    for h in hinges:
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.004, depth=H - GAP, location=(h.x, h.y, (H + GAP) / 2))
        o = bpy.context.active_object; o.data.materials.append(MAT_PAINT); parts.append(o)
    # top guide track, fixed across the whole opening (C-channel read as a box)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(W / 2, TRACK_D / 2 - 0.015, H + TRACK_H / 2))
    o = bpy.context.active_object; o.scale = (W, TRACK_D, TRACK_H); o.data.materials.append(MAT_PAINT); parts.append(o)
    # pull handle + hasp on the free end panel
    e = hinges[-1]
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.008, depth=0.22, location=(e.x - 0.03, e.y - 0.025, 1.0))
    o = bpy.context.active_object; o.data.materials.append(MAT_STEEL); parts.append(o)
    for z in (0.89, 1.11):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(e.x - 0.03, e.y - 0.0125, z))
        o = bpy.context.active_object; o.scale = (0.012, 0.025, 0.012); o.data.materials.append(MAT_STEEL); parts.append(o)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(e.x - 0.03, e.y - 0.004, 0.75))
    o = bpy.context.active_object; o.scale = (0.03, 0.006, 0.07); o.data.materials.append(MAT_STEEL); parts.append(o)

    bpy.ops.object.select_all(action='DESELECT')
    for p_ in parts: p_.select_set(True)
    bpy.context.view_layer.objects.active = door; bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    tris = sum(len(p.vertices) - 2 for p in door.data.polygons)
    print(f"{label}: span {span:.2f} m, fold {math.degrees(theta):.0f} deg, {N} panels, {tris} tris, dims {tuple(round(v, 3) for v in door.dimensions)}")
    bpy.ops.object.select_all(action='DESELECT'); door.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, door.name + ".fbx"), use_selection=True,
                             apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', add_leaf_bones=False)
    return door


bpy.ops.wm.read_factory_settings(use_empty=True)
MAT_PAINT = material("M_FoldingDoor_Paint", COLOR, 0.3, 0.0)
MAT_STEEL = material("M_FoldingDoor_Steel", (0.35, 0.35, 0.36, 1), 0.45, 1.0)
states = [("Closed", N * P * math.cos(math.radians(CLOSED_DEG))), ("Half", W * 0.5), ("Open", N * P * math.cos(math.radians(84)))]
doors = [build_state(l, s) for l, s in states]

# ---- modular parts for an animated Blueprint door ----------------------------------------------
# SM_FoldingDoor_Panel: one ribbed panel lying along +X from its hinge at the origin, street side -Y,
#   bottom at GAP, with its hinge knuckle. A Blueprint places panel i at hinge i and yaws it +/-theta
#   (alternating), theta = acos(span / (N * P)), span driven by a 0-1 open amount.
# SM_FoldingDoor_Track: 1 m long guide track (scale X to the opening width), origin at its left end.
# SM_FoldingDoor_Handle: pull handle + hasp, origin on the panel face.
def export_part(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    print(f"PART {name}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} tris, dims {tuple(round(v, 3) for v in o.dimensions)}")
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True,
                             apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', add_leaf_bones=False)
    o.hide_render = True; o.hide_set(True)

bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
lo = [bm.verts.new((u, -h, GAP)) for u, h in PROFILE]; hi = [bm.verts.new((u, -h, H)) for u, h in PROFILE]
dist = 0.0
for k in range(len(PROFILE) - 1):
    seg = (Vector(lo[k + 1].co) - Vector(lo[k].co)).length
    f = bm.faces.new((lo[k], lo[k + 1], hi[k + 1], hi[k]))
    if f.normal.y > 0: f.normal_flip()
    for loop in f.loops:
        loop[uvl].uv = (dist + (seg if loop.vert in (lo[k + 1], hi[k + 1]) else 0), loop.vert.co.z)
    dist += seg
me = bpy.data.meshes.new("panel"); bm.to_mesh(me); bm.free()
panel = bpy.data.objects.new("panel", me); bpy.context.collection.objects.link(panel)
s = panel.modifiers.new("Sheet", 'SOLIDIFY'); s.thickness = T; s.offset = 0
bpy.context.view_layer.objects.active = panel; bpy.ops.object.modifier_apply(modifier="Sheet")
panel.data.materials.append(MAT_PAINT)
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.004, depth=H - GAP, location=(0, 0, (H + GAP) / 2))
kn = bpy.context.active_object; kn.data.materials.append(MAT_PAINT)
export_part([panel, kn], "SM_FoldingDoor_Panel")

bpy.ops.mesh.primitive_cube_add(size=1, location=(0.5, TRACK_D / 2 - 0.015, H + TRACK_H / 2))
tr = bpy.context.active_object; tr.scale = (1.0, TRACK_D, TRACK_H); tr.data.materials.append(MAT_PAINT)
export_part([tr], "SM_FoldingDoor_Track")

bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.008, depth=0.22, location=(0, -0.025, 1.0))
hp = [bpy.context.active_object]; hp[0].data.materials.append(MAT_STEEL)
for z in (0.89, 1.11):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.0125, z))
    o = bpy.context.active_object; o.scale = (0.012, 0.025, 0.012); o.data.materials.append(MAT_STEEL); hp.append(o)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.004, 0.75))
o = bpy.context.active_object; o.scale = (0.03, 0.006, 0.07); o.data.materials.append(MAT_STEEL); hp.append(o)
export_part(hp, "SM_FoldingDoor_Handle")

# preview: three states side by side
for k, d in enumerate(doors): d.location = (k * (W + 0.6), 0, 0)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); bpy.context.collection.objects.link(cam)
mid = Vector(((3 * W + 1.2) / 2, 0, H / 2))
cam.location = mid + Vector((1.5, -9.5, 2.5)); cam.rotation_euler = (mid - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 35; bpy.context.scene.camera = cam
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sun.data.energy = 3.5
sun.rotation_euler = (math.radians(55), 0, math.radians(-30)); bpy.context.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=30, location=(mid.x, 0, 0))
w = bpy.data.worlds.new("W"); bpy.context.scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 1600, 700
sc.render.filepath = os.path.join(OUT, "FoldingDoor_preview.png")
bpy.ops.render.render(write_still=True)
for k, d in enumerate(doors): d.location = (0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "FoldingDoor.blend"))
print("DONE")
