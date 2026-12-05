"""Collapsible steel scissor gate (accordion security gate), scripted: parts for BP_ScissorGate plus a 3-state preview.
Run: blender --background --python make_scissor_gate.py
Mechanism (same in the Blueprint): vertical channel bars at spacing d; between each pair, rows of X straps pivoted at
their centre (mid-bay, fixed heights), ends sliding in the channels. Strap length L fixed, so the X angle from horizontal
is a = acos(d / L): flat-ish when closed, near vertical when bunched.
Origin: bottom of the fixed (left) bar, gate along +X, street side -Y (Unreal +Y)."""
import bpy, bmesh, math, os
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
H = 2.2                      # bar height
BAR_W, BAR_D, BAR_T = 0.022, 0.016, 0.0015     # channel width (along X), depth (Y), wall
STRAP_L, STRAP_W, STRAP_T = 0.30, 0.022, 0.004  # pivot-to-pivot length, height, thickness
D_CLOSED, D_OPEN = 0.12, 0.026                  # bar spacing closed / fully bunched
ROW = STRAP_L * math.sqrt(1 - (D_CLOSED / STRAP_L) ** 2)   # X height when closed = row spacing
TRACK_W, TRACK_H = 0.05, 0.035
COLOR = (0.02, 0.09, 0.04, 1)                    # dark green enamel (linear)


def material(name, color, rough, metal):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m


def box(sx, sy, sz, loc, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat); return o


def cyl(r, depth, loc, rot, mat, verts=8):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object; o.data.materials.append(mat); return o


def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name; o.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def export(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, o.name + ".fbx"), use_selection=True,
                             apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', add_leaf_bones=False)
    print(f"PART {o.name}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} tris, dims {tuple(round(v, 3) for v in o.dimensions)}")


bpy.ops.wm.read_factory_settings(use_empty=True)
PAINT = material("M_ScissorGate_Paint", COLOR, 0.35, 0.2)
STEEL = material("M_ScissorGate_Steel", (0.3, 0.3, 0.31, 1), 0.5, 1.0)

# --- bar: U channel opening to the street (-Y), origin at bottom centre ---------------------------
y0 = -0.003                                    # bars sit just behind the straps
bar = join([box(BAR_W, BAR_T, H, (0, y0 + BAR_D / 2, H / 2), PAINT),                     # web (back)
            box(BAR_T, BAR_D, H, (-BAR_W / 2 + BAR_T / 2, y0, H / 2), PAINT),             # flanges
            box(BAR_T, BAR_D, H, (BAR_W / 2 - BAR_T / 2, y0, H / 2), PAINT)], "SM_ScissorGate_Bar")
for f in bar.data.polygons: pass
# UVs: world scale along the bar
bm = bmesh.new(); bm.from_mesh(bar.data); uv = bm.loops.layers.uv.verify()
for f in bm.faces:
    for l in f.loops: l[uv].uv = (l.vert.co.x + l.vert.co.y, l.vert.co.z)
bm.to_mesh(bar.data); bm.free()

# --- strap: flat bar along X, origin = centre pivot, on the street side, rivet heads at pivots --
ys = -BAR_D / 2 - 0.004 - STRAP_T / 2
parts = [box(STRAP_L + STRAP_W, STRAP_T, STRAP_W, (0, ys, 0), PAINT)]
for x in (-STRAP_L / 2, 0, STRAP_L / 2):
    parts.append(cyl(0.0055, 0.004, (x, ys - STRAP_T / 2 - 0.0015, 0), (math.pi / 2, 0, 0), STEEL, 6))
strap = join(parts, "SM_ScissorGate_Strap")

# --- track: 1 m C-channel box (scale X in Unreal), origin at its left end, centred on the bar line -
track = join([box(1.0, TRACK_W, TRACK_H, (0.5, -0.004, TRACK_H / 2), PAINT)], "SM_ScissorGate_Track")

# --- latch: slide bolt + padlock hasp, origin on the bar face -------------------------------------
latch = join([box(0.03, 0.012, 0.11, (0, -0.018, 1.0), STEEL),
              cyl(0.006, 0.09, (0.045, -0.026, 1.0), (0, math.pi / 2, 0), STEEL),
              box(0.012, 0.02, 0.05, (0.0, -0.03, 0.9), STEEL)], "SM_ScissorGate_Latch")

for o in (bar, strap, track, latch):
    export(o)


# --- preview: assemble 3 states exactly as the Blueprint will -------------------------------------
def assemble(width, open_amt, x0):
    n = math.ceil(width / D_CLOSED) + 1
    d = width / (n - 1) * (1 - open_amt) + D_OPEN * open_amt
    a = math.acos(min(1.0, d / STRAP_L))
    rows = int((H - 0.12) // ROW)
    z0 = (H - rows * ROW) / 2 + ROW / 2
    objs = []
    for i in range(n):
        o = bar.copy(); o.data = bar.data; o.location = (x0 + i * d, 0, 0); bpy.context.collection.objects.link(o); objs.append(o)
    for i in range(n - 1):
        for r in range(rows):
            for s in (1, -1):
                o = strap.copy(); o.data = strap.data; bpy.context.collection.objects.link(o)
                o.location = (x0 + (i + 0.5) * d, 0.0 if s > 0 else -STRAP_T * 1.2, z0 + r * ROW)
                o.rotation_euler = (0, s * a, 0); objs.append(o)
    for z in (H, -TRACK_H):
        o = track.copy(); o.data = track.data; o.location = (x0, 0, z); o.scale = (width, 1, 1)
        bpy.context.collection.objects.link(o); objs.append(o)
    o = latch.copy(); o.data = latch.data; o.location = (x0 + (n - 1) * d, 0, 0); bpy.context.collection.objects.link(o)
    print(f"STATE open {open_amt}: {n} bars, {rows} rows, spacing {d * 100:.1f} cm, strap angle {math.degrees(a):.0f} deg, "
          f"~{n * 12 + (n - 1) * rows * 2 * 32 + 24 + 30} tris")


W = 2.4
for k, amt in enumerate((0.0, 0.5, 1.0)):
    assemble(W, amt, k * (W + 0.6))
bar.hide_render = strap.hide_render = track.hide_render = latch.hide_render = True   # after: copies inherit it
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); bpy.context.collection.objects.link(cam)
mid = Vector(((3 * W + 1.2) / 2, 0, H / 2))
cam.location = mid + Vector((1.2, -9.0, 1.6)); cam.rotation_euler = (mid - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 35; bpy.context.scene.camera = cam
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sun.data.energy = 3.5
sun.rotation_euler = (math.radians(55), 0, math.radians(-30)); bpy.context.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=30, location=(mid.x, 0, -TRACK_H))
w = bpy.data.worlds.new("W"); bpy.context.scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 1600, 700
sc.render.filepath = os.path.join(OUT, "ScissorGate_preview.png")
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ScissorGate.blend"))
print("ROW", round(ROW, 4), "DONE")
