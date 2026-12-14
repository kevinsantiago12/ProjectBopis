"""Claude-made patio gates in the scroll grille's pattern (2026-12-10, user: "do option 1": a gate leaf in the cage's own
flat bar and scrolls, door height, sheet-metal lower half, with a fixed grille transom over it so the cage keeps one height).

Blender axes as window_grille.py: width along X, centred; z = 0 the ground; the street is -Y (UE local +Y).
  PatioGate_Scroll_Full   1.00 x 2.98 m: jambs and head, a 2.06 m leaf (sheet to 1.05 m, bars and scrolls above), bars and
                          scrolls in the transom. For a caged patio.
  PatioGate_Scroll_Low    1.00 x 1.20 m: two posts and a low leaf (sheet to 0.62 m, scrolls above). For an open patio.
The sheet is on the street face of the leaf's frame (Claude-Rules: a gate shows its plain sheet to the street).
Slot Steel_Green -> MI_CM_Steel_Green; override with the cage's steel. One UCX box.

Run: blender -b -P patio_gate.py -- [render]"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(OUT, "..", "_common"))
import cm_edges  # noqa: E402
import window_grille as wg  # noqa: E402

box, YC = wg.box, wg.YC
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
W, J, F = 1.00, 0.025, 0.020           # opening width, jamb tube, leaf frame tube
BAYS = 6


def build(name, H, leaf_top, sheet_top, transom):
    S = wg.s_scroll()
    bm = bmesh.new()
    j, f = J / 2, F / 2
    for x in (-W / 2, W / 2 - J):                                         # jambs (posts)
        box(bm, x, x + J, YC - j, YC + j, 0, H)
    if transom:
        box(bm, -W / 2 + J, W / 2 - J, YC - j, YC + j, H - J, H)          # head
        box(bm, -W / 2 + J, W / 2 - J, YC - j, YC + j, leaf_top + 0.01, leaf_top + 0.01 + J)   # transom bar
    lx0, lx1, lz0 = -W / 2 + J + 0.005, W / 2 - J - 0.005, 0.03           # the leaf
    box(bm, lx0, lx0 + F, YC - f, YC + f, lz0, leaf_top); box(bm, lx1 - F, lx1, YC - f, YC + f, lz0, leaf_top)
    for z in (lz0, sheet_top, leaf_top - F):
        box(bm, lx0 + F, lx1 - F, YC - f, YC + f, z, z + F)
    pitch = (lx1 - lx0 - F) / BAYS
    xs = [lx0 + f + pitch * i for i in range(BAYS + 1)]
    spans = [(sheet_top + F, leaf_top - F)] + ([(leaf_top + 0.01 + J, H - J)] if transom else [])
    for z0, z1 in spans:
        for x in xs[1:-1]:
            box(bm, x - 0.005, x + 0.005, YC - 0.005, YC + 0.005, z0, z1)
    for i, z in enumerate([0.30, leaf_top - 0.30] if transom else [0.25, leaf_top - 0.25]):   # hinge knuckles
        box(bm, -W / 2 + J - 0.004, -W / 2 + J + 0.012, YC - j - 0.014, YC - j, z, z + 0.09)
    lz = sheet_top - 0.10                                                 # latch box and its keeper
    box(bm, lx1 - 0.075, lx1 - 0.005, YC - f - 0.022, YC - f - 0.003, lz, lz + 0.11)
    box(bm, W / 2 - J - 0.002, W / 2 - 0.003, YC - j - 0.012, YC - j, lz + 0.03, lz + 0.08)
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new("SM_" + name, me)
    bpy.context.scene.collection.objects.link(ob)
    mat = bpy.data.materials.get("Steel_Green") or bpy.data.materials.new("Steel_Green")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.33, 0.17, 1)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
    me.materials.append(mat)
    n, k, bad = cm_edges.round_object(ob, bm, widths={0: 0.002}, segments=1, weld_parts=False)
    # thin pieces and scrolls, after the rounding: the sheet on the street face, the flat rails, the scrolls
    bm = bmesh.new(); bm.from_mesh(me)
    box(bm, lx0 + 0.004, lx1 - 0.004, YC - f - 0.003, YC - f, lz0 + 0.004, sheet_top + F - 0.004)
    count = 0
    for z0, z1 in spans:
        h = z1 - z0
        band = min(0.50, h - 0.16)
        zl, zh = (z0 + z1) / 2 - band / 2, (z0 + z1) / 2 + band / 2
        for z in (zl, zh):
            box(bm, lx0 + F if z0 < leaf_top else -W / 2 + J, lx1 - F if z0 < leaf_top else W / 2 - J, YC - 0.010, YC - 0.005, z - 0.010, z + 0.010)
        sc = min(band - 0.02, (pitch - 0.015) / (S[:, 0].max() - S[:, 0].min()))
        for i in range(BAYS):
            cx = (xs[i] + xs[i + 1]) / 2
            m = -1 if i % 2 else 1
            for fc in wg.sweep(bm, [(cx + m * px * sc, (zl + zh) / 2 + pz * sc) for px, pz in S]):
                fc.smooth = True
            count += 1
    bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 4])
    uv = bm.loops.layers.uv.verify(); col = bm.loops.layers.color.verify()
    for fc in bm.faces:
        a = max(range(3), key=lambda q: abs(fc.normal[q]))
        u_ax, v_ax = [(1, 2), (0, 2), (0, 1)][a]
        for l in fc.loops:
            l[uv].uv = (l.vert.co[u_ax] * 2, l.vert.co[v_ax] * 2); l[col] = (1, 1, 1, 1)
    tris = sum(len(fc.verts) - 2 for fc in bm.faces)
    bm.to_mesh(me); bm.free()
    me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(40)
    cb = bmesh.new(); box(cb, -W / 2, W / 2, YC - 0.02, YC + 0.02, 0, H)
    cme = bpy.data.meshes.new("UCX_SM_%s_01" % name); cb.to_mesh(cme); cb.free()
    cob = bpy.data.objects.new("UCX_SM_%s_01" % name, cme); bpy.context.scene.collection.objects.link(cob)
    print("BUILT %s: %.2f x %.2f m, %d scrolls, %d triangles, %d edges rounded, bad %s" % (name, W, H, count, tris, k, bad))
    return [ob, cob]


PIECES = {
    "PatioGate_Scroll_Full": lambda: build("PatioGate_Scroll_Full", 2.98, 2.09, 1.05, True),
    "PatioGate_Scroll_Low": lambda: build("PatioGate_Scroll_Low", 1.20, 1.18, 0.60, False),
}


def render(built):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
    sc.eevee.use_gtao = True
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.85, 0.95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.5; sun.data.angle = 0.05
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35)); sc.collection.objects.link(sun)
    wm = bmesh.new(); box(wm, -4, 4, 1.8, 2.0, 0, 3.2); box(wm, -4, 4, -3, 2.0, -0.1, 0)
    wme = bpy.data.meshes.new("wall"); wm.to_mesh(wme); wm.free()
    mat = bpy.data.materials.new("wall"); mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.75, 0.6, 0.2, 1); wme.materials.append(mat)
    sc.collection.objects.link(bpy.data.objects.new("wall", wme))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    for o in sc.objects:
        if o.name.startswith("UCX"): o.hide_render = True
    built["PatioGate_Scroll_Low"][0].location = (1.6, 0, 0)
    shots = {"front": ((0.8, -6.5, 1.5), (0.8, 0, 1.5), 50), "angle": ((-1.8, -2.6, 1.6), (0.3, 0, 1.4), 40),
             "closeup": ((0.0, -0.75, 1.15), (0.33, -0.035, 1.05), 40)}
    for k, (eye, at, lens) in shots.items():
        cam.data.lens = lens; cam.location = eye
        cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT, "preview_gate_%s.png" % k); bpy.ops.render.render(write_still=True)
    built["PatioGate_Scroll_Low"][0].location = (0, 0, 0)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    built = {k: fn() for k, fn in PIECES.items()}
    for key, objs in built.items():
        for x in bpy.context.scene.objects: x.select_set(False)
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, objs[0].name + ".fbx"), use_selection=True,
                                 apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', path_mode='STRIP',
                                 add_leaf_bones=False, use_tspace=True, colors_type='LINEAR')
        print("EXPORTED", objs[0].name)
    if "render" in args:
        render(built)
    print("DONE")
