"""Claude-made steel window grille with scrollwork (2026-12-10, user, with a photo of a green grille on a yellow house:
"can you generate a grille with this pattern?", "3d model grill, not image").

The pattern: a frame, plain vertical bars, two horizontal rails, and between the rails S-scrolls of bent flat bar, each
mirrored against its neighbour so a pair reads as a lyre. Scrolls come in groups with an empty bay between groups.

Pieces (Blender axes: width along X, centred; the wall is the plane y = 0 and the grille stands off it toward -Y;
z = 0 is the grille's bottom edge. FBX to UE flips Y, so in UE the grille stands off toward local +Y):
  WindowGrille_Scroll_Wide     2.40 x 0.75 m, the photo's long low window: 16 bays, three groups of four scrolls
  WindowGrille_Scroll_Window   1.20 x 1.40 m, for the generator's 1.10 x 1.33 m window: 8 bays, six scrolls
Steel: 12 mm square frame and bars, 20 x 5 mm flat rails, scrolls of 12 x 5 mm flat bar. Four lugs reach the wall.
Slot Steel_Green -> MI_CM_Steel_Green (repaint with _Grey / _Yellow / _Oxide / _Blue). Bar edges rounded through cm_edges
(Claude-Rules section 9); the scrolls carry their own chamfered section. Collision: one UCX box.

Run: blender -b -P window_grille.py -- [render]"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(OUT, "..", "_common"))
import cm_edges  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BAR, STAND = 0.012, 0.035            # bar size; the grille's centre plane, out from the wall
YC = -STAND


def box(bm, x0, x1, y0, y1, z0, z1):
    vs = [bm.verts.new((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for idx in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        bm.faces.new([vs[i] for i in idx])


def s_scroll(n=32, turn=2.2 * math.pi):
    """A Cornu spiral (curvature grows with length): the S a smith bends, an eye at each end. Unit height, upright, centred."""
    S = math.sqrt(2 * turn)
    s = np.linspace(-S, S, 801)
    th = 0.5 * s * s
    x = np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * np.diff(s))])
    z = np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * np.diff(s))])
    p = np.stack([x, z], 1); p -= p.mean(0)
    w, v = np.linalg.eigh(np.cov(p.T))
    ax = v[:, 1]                                              # the long axis: stand it up
    p = np.stack([p @ np.array([ax[1], -ax[0]]), p @ ax], 1)
    p /= (p[:, 1].max() - p[:, 1].min())
    p[:, 1] -= (p[:, 1].max() + p[:, 1].min()) / 2
    p[:, 0] -= (p[:, 0].max() + p[:, 0].min()) / 2
    # resample at even steps of turning, so the eyes get the points and the straight middle few
    k = np.linspace(-1, 1, n)
    pick = ((np.sign(k) * np.abs(k) ** 0.5) * 400 + 400).round().astype(int)
    # and no long facet on the wide shoulders: even steps of length as well
    keep = []
    for i in sorted(set(pick.tolist()) | set(np.linspace(0, 800, 25).round().astype(int).tolist())):
        if not keep or i - keep[-1] >= 12 or i == 800:
            keep.append(i)
    return p[keep]


def sweep(bm, pts, t=0.005, d=0.012, c=0.0012):
    """A flat bar (t thick in the grille's plane, d deep) bent along pts (x, z), with chamfered long edges."""
    # chamfered on the street side only (-Y); the wall side is never seen close
    sec = [(-t / 2, -d / 2 + c), (-t / 2 + c, -d / 2), (t / 2 - c, -d / 2), (t / 2, -d / 2 + c), (t / 2, d / 2), (-t / 2, d / 2)]
    N = len(sec)
    rings = []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, tz); nx, nz = -tz / ln, tx / ln
        rings.append([bm.verts.new((x + nx * u, YC + v, z + nz * u)) for u, v in sec])
    faces = []
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(N):
            faces.append(bm.faces.new((r0[j], r0[(j + 1) % N], r1[(j + 1) % N], r1[j])))
    faces.append(bm.faces.new(rings[0])); faces.append(bm.faces.new(rings[-1][::-1]))
    return faces


def build(name, W, H, bays, filled, z_lo, z_hi):
    S = s_scroll()
    # the bars, frame, rails and lugs: closed boxes, rounded together
    bm = bmesh.new()
    h = BAR / 2
    box(bm, -W / 2, W / 2, YC - h, YC + h, 0, BAR); box(bm, -W / 2, W / 2, YC - h, YC + h, H - BAR, H)
    box(bm, -W / 2, -W / 2 + BAR, YC - h, YC + h, BAR, H - BAR); box(bm, W / 2 - BAR, W / 2, YC - h, YC + h, BAR, H - BAR)
    pitch = (W - BAR) / bays
    xs = [-W / 2 + h + pitch * i for i in range(bays + 1)]
    for x in xs[1:-1]:
        box(bm, x - 0.005, x + 0.005, YC - 0.005, YC + 0.005, BAR, H - BAR)
    for z in (z_lo, z_hi):                                    # the rails lie on the bars' outer face
        box(bm, -W / 2 + BAR, W / 2 - BAR, YC - 0.010, YC - 0.005, z - 0.010, z + 0.010)
    for x in (-W / 2 + 0.06, W / 2 - 0.06):                   # lugs into the wall
        for z in (0.0, H - BAR):
            box(bm, x - 0.012, x + 0.012, YC + h, 0.0, z, z + BAR)
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new("SM_" + name, me)
    bpy.context.scene.collection.objects.link(ob)
    mat = bpy.data.materials.get("Steel_Green") or bpy.data.materials.new("Steel_Green")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.33, 0.17, 1)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
    me.materials.append(mat)
    n, k, bad = cm_edges.round_object(ob, bm, widths={0: 0.0015}, segments=1, weld_parts=False)
    # the scrolls, added after the rounding
    bm = bmesh.new(); bm.from_mesh(me)
    band = z_hi - z_lo - 0.020
    gap = pitch - 0.010 - 0.005
    sc = min(band, gap / (S[:, 0].max() - S[:, 0].min()))
    count = 0
    for i in range(bays):
        if not filled[i]:
            continue
        cx = (xs[i] + xs[i + 1]) / 2
        m = -1 if i % 2 else 1
        for f in sweep(bm, [(cx + m * px * sc, (z_lo + z_hi) / 2 + pz * sc) for px, pz in S]):
            f.smooth = True
        count += 1
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    # world-scale UVs (0.5 m per unit), boxed by each face's normal; vertex colour R = 1 (clean)
    uv = bm.loops.layers.uv.verify(); col = bm.loops.layers.color.verify()
    for f in bm.faces:
        a = max(range(3), key=lambda q: abs(f.normal[q]))
        u_ax, v_ax = [(1, 2), (0, 2), (0, 1)][a]
        for l in f.loops:
            l[uv].uv = (l.vert.co[u_ax] * 2, l.vert.co[v_ax] * 2); l[col] = (1, 1, 1, 1)
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    bm.to_mesh(me); bm.free()
    me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(40)
    # collision
    cb = bmesh.new(); box(cb, -W / 2, W / 2, YC - 0.012, 0.0, 0, H)
    cme = bpy.data.meshes.new("UCX_SM_%s_01" % name); cb.to_mesh(cme); cb.free()
    cob = bpy.data.objects.new("UCX_SM_%s_01" % name, cme); bpy.context.scene.collection.objects.link(cob)
    print("BUILT %s: %.2f x %.2f m, %d scrolls (%.0f mm tall), %d triangles, %d edges rounded" % (name, W, H, count, sc * 1000, tris, k))
    return [ob, cob]


def E(n): return [False] * n
def F(n): return [True] * n


PIECES = {
    "WindowGrille_Scroll_Wide": lambda: build("WindowGrille_Scroll_Wide", 2.40, 0.75, 16, E(1) + F(4) + E(1) + F(4) + E(1) + F(4) + E(1), 0.14, 0.61),
    "WindowGrille_Scroll_Window": lambda: build("WindowGrille_Scroll_Window", 1.20, 1.40, 8, E(1) + F(6) + E(1), 0.46, 0.94),
}


def render(built):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.eevee.use_gtao = True
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.85, 0.95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.5; sun.data.angle = 0.05
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35)); sc.collection.objects.link(sun)
    wm = bmesh.new(); box(wm, -4, 4, 0, 0.2, -1.5, 3)
    wme = bpy.data.meshes.new("wall"); wm.to_mesh(wme); wm.free()
    mat = bpy.data.materials.new("wall"); mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.75, 0.6, 0.2, 1); wme.materials.append(mat)
    wall = bpy.data.objects.new("wall", wme); sc.collection.objects.link(wall)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    for o in sc.objects:
        if o.name.startswith("UCX"): o.hide_render = True
    a, b = built["WindowGrille_Scroll_Wide"][0], built["WindowGrille_Scroll_Window"][0]
    b.location = (2.2, 0, -0.3)
    shots = {"front": ((0.9, -6.2, 0.45), (0.9, 0, 0.4), 50), "angle": ((-2.2, -1.6, 0.9), (-0.3, 0, 0.35), 50),
             "closeup": ((-0.75, -0.55, 0.62), (-0.9, -0.035, 0.5), 50)}
    for k, (eye, at, lens) in shots.items():
        cam.data.lens = lens; cam.location = eye
        cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT, "preview_%s.png" % k); bpy.ops.render.render(write_still=True)
    b.location = (0, 0, 0)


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
