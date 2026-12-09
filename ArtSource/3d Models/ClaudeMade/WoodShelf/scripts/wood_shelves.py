"""Claude-made Filipino wooden shelves, two kinds (2026-12-07, user: "filipino style wooden shelves").
  Estante       a tall open shelf: solid side boards, five shelves, a back of vertical boards with gaps, a kick board and a
                two-board top. 0.90 x 0.32 x 1.82 m. Stands on the floor against a wall.
  WallShelf     plain and square (user: "as for the wall shelf, keep it simple, just plain square shelves"): two straight side
                boards, a bottom, a middle shelf and a top, a hanging rail at the back. 0.80 x 0.22 x 0.60 m. Hung on a wall:
                its pivot is on the wall at its underside.
(A paminggalan, the slatted kitchen cupboard, was made and dropped the same day: "Instead of the paminggalan, we will use a
plastic plate holder like this one". The dish rack is ClaudeMade/DishRack.)
Built with cm_props.Mesh, slot Wood (MI_CM_Wood); rounded edges through cm_edges (Claude-Rules section 9); world-scale
UVs with the grain along each board. Vertex colour R: 1 clean, 0 grimed (hands on the door edges, dust at the foot).
Axes (Blender; FBX to UE flips Y): width along X, centred; the front faces -Y (UE +Y); the back on y = 0 (the wall); up +Z from
the floor (WallShelf: from its underside).
Collision: one UCX box each (the WallShelf one per shelf, so things can sit on each).
Run: blender --background --factory-startup --python wood_shelves.py -- <out dir> [only=Estante,...] [render tex=<dir>]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Props", "scripts"))
from cm_props import Mesh, U, nz, OUT, ONLY, args, ucx_box   # noqa: E402
import cm_edges                                                 # noqa: E402

WOOD = "Wood"


def dust(co):
    return min(1.0, max(0.0, 0.10 - co.z) * 3.0 + max(0.0, nz(co, 2.5) - 0.35) * 0.4)


def prism(m, prof, x0, x1, slot=WOOD):
    """A board cut to the profile [(y, z)] (counter-clockwise seen from +X), from x0 to x1. Grain along the profile's long way."""
    m._close("free")
    A = [m.bm.verts.new((x0, y, z)) for y, z in prof]
    B = [m.bm.verts.new((x1, y, z)) for y, z in prof]
    n = len(prof)
    cy = sum(p[0] for p in prof) / n; cz = sum(p[1] for p in prof) / n
    for i in range(n):
        j = (i + 1) % n
        (ya, za), (yb, zb) = prof[i], prof[j]
        out = Vector((0, zb - za, -(yb - ya)))           # outward for a counter-clockwise profile in (y, z)
        f = m.bm.faces.new([A[i], A[j], B[j], B[i]]); f.normal_update()
        if f.normal.dot(out) < 0: f.normal_flip()
        f.material_index = m.slot(slot); f.smooth = False
        for l in f.loops:
            l[m.uv].uv = (l.vert.co.z / U, l.vert.co.x / U) if abs(zb - za) > abs(yb - ya) else (l.vert.co.y / U, l.vert.co.x / U)
    for ring, sgn in ((A, -1), (B, 1)):
        f = m.bm.faces.new(ring); f.normal_update()
        if f.normal.x * sgn < 0: f.normal_flip()
        f.material_index = m.slot(slot); f.smooth = False
        for l in f.loops: l[m.uv].uv = (l.vert.co.z / U, l.vert.co.y / U)
    m._close("box")


def arc(c, r, a0, a1, n):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


# --- Estante -------------------------------------------------------------------------------------------------------------------
def estante(name):
    m = Mesh(name)
    W, D, H, T = 0.90, 0.32, 1.82, 0.020
    xs = W / 2 - T
    m.box((-W / 2, -D, 0), (-xs, 0, H - 0.04), WOOD, grain=2)                     # side boards
    m.box((xs, -D, 0), (W / 2, 0, H - 0.04), WOOD, grain=2)
    m.box((-W / 2 - 0.012, -D - 0.012, H - 0.04), (W / 2 + 0.012, 0.0, H - 0.02), WOOD, grain=0)   # top, two boards
    m.box((-W / 2 - 0.025, -D - 0.025, H - 0.02), (W / 2 + 0.025, 0.0, H), WOOD, grain=0)
    m.box((-xs, -D + 0.012, 0.0), (xs, -D + 0.030, 0.085), WOOD, grain=0)          # kick board, set back
    for z in (0.085, 0.43, 0.775, 1.12, 1.46):                                      # shelves, the last under the top's gap
        m.box((-xs, -D + 0.006, z), (xs, -0.012, z + 0.022), WOOD, grain=0)
    nb, gap = 9, 0.004                                                              # back boards, vertical, with gaps
    bw = (2 * xs - gap * (nb - 1)) / nb
    for k in range(nb):
        x0 = -xs + k * (bw + gap)
        m.box((x0, -0.012, 0.085), (x0 + bw, 0.0, H - 0.04), WOOD, grain=2)
    m.soot = dust
    o = m.finish()
    return [o, ucx_box(name, (-W / 2 - 0.025, -D - 0.025, 0), (W / 2 + 0.025, 0, H))]


# --- Wall shelf ----------------------------------------------------------------------------------------------------------------
def wall_shelf(name):
    m = Mesh(name)
    W, D, H, T = 0.80, 0.22, 0.60, 0.018
    xs = W / 2 - T
    m.box((-W / 2, -D, 0.0), (-xs, 0.0, H), WOOD, grain=2)                         # side boards
    m.box((xs, -D, 0.0), (W / 2, 0.0, H), WOOD, grain=2)
    zs = (0.0, 0.29, H - T)
    for z in zs:                                                                    # bottom, middle shelf, top
        m.box((-xs, -D, z), (xs, 0.0, z + T), WOOD, grain=0)
    m.box((-xs, -0.012, H - T - 0.08), (xs, 0.0, H - T), WOOD, grain=0)              # hanging rail under the top, at the back
    m.soot = dust
    o = m.finish()
    c1 = ucx_box(name, (-W / 2, -D, 0.0), (W / 2, 0, zs[1] + T)); c1.name = "UCX_%s_00" % name
    c2 = ucx_box(name, (-W / 2, -D, zs[1] + T), (W / 2, 0, H)); c2.name = "UCX_%s_01" % name
    return [o, c1, c2]


PIECES = {"Shelf_Estante": lambda: estante("SM_Shelf_Estante"),
          "Shelf_WallShelf": lambda: wall_shelf("SM_Shelf_WallShelf")}


def closeup(objs, out, shots):
    sc = bpy.context.scene
    co = sc.camera
    for o in sc.objects:
        if o.type == "MESH": o.hide_render = o not in objs
    for k, (eye, at) in shots.items():
        co.location = eye
        co.rotation_euler = (at - eye).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, "preview_%s.png" % k)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", k)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    built = {}
    for key, fn in PIECES.items():
        if ONLY and key not in ONLY: continue
        built[key] = fn()
    os.makedirs(OUT, exist_ok=True)
    names = {key: [o.name for o in objs] for key, objs in built.items()}
    blend = os.path.join(OUT, "CM_WoodShelf.blend")
    for objs in built.values():
        o = objs[0]
        for x in bpy.context.scene.objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
        t = o.modifiers.new("T", "TRIANGULATE"); t.min_vertices = 5; t.keep_custom_normals = True
        bpy.ops.object.modifier_apply(modifier="T")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    bpy.ops.wm.open_mainfile(filepath=blend)
    built = {key: [bpy.data.objects[n] for n in ns] for key, ns in names.items()}
    for key, objs in built.items():
        for x in bpy.context.scene.objects: x.select_set(False)
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, objs[0].name + ".fbx"), use_selection=True,
                                 apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', path_mode='STRIP',
                                 add_leaf_bones=False, use_tspace=True, colors_type='LINEAR')
        print("EXPORTED", objs[0].name, "with", len(objs) - 1, "UCX")
    if "render" in args:
        import cm_render
        tex = next(a[4:] for a in args if a.startswith("tex="))
        cm_render.render_all({key: [objs[0]] for key, objs in built.items()}, OUT, tex_dir=tex)
        shots = {"Shelf_Estante": (Vector((0.75, -1.1, 1.3)), Vector((0.2, -0.2, 1.0))),
                 "Shelf_WallShelf": (Vector((0.9, -0.9, 0.75)), Vector((0.2, -0.1, 0.30)))}
        for key, objs in built.items():
            closeup([objs[0]], OUT, {key + "_close": shots[key]})
    print("DONE")
