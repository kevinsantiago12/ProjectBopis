"""Claude-made wooden door leaves, three kinds (2026-12-07, user: "then make a wooden door after that", "3 variations").
Common Filipino house doors:
  Panel      four raised panels in a stile-and-rail frame, brass knob both sides, three butt hinges.
  FlushVent  a flush lauan (plywood) door with a louvred vent low down, as on a CR door; brass knob both sides.
  Plank      vertical boards on a Z brace (two ledges and a diagonal, on the back), an iron D pull and a barrel bolt in front.
Sized for the swinging doors (BP_SwingDoor, ASwingDoor), which fit any leaf to the jamb by its bounds: 103.8 x 213.7 cm
(Lvl_01_Slum S4's jambs), so the leaves are built at that size and come in at scale about 1.
Axes (Blender; FBX to UE flips Y): width along X, centred; height along Z from 0; thickness along Y, centred. The handle
is on the +X edge, the hinges on -X (ASwingDoor's convention: LeafQuarterTurns 0, hinge left keeps the handle free).
Built with cm_props.Mesh: slots Wood (MI_CM_Wood), Alu_Brass (knobs), Iron (hinges, pull, bolt); rounded edges through
cm_edges (Claude-Rules section 9), world-scale UVs with the grain along each piece's length.
Collision: one UCX box, the leaf's slab.
Run: blender --background --factory-startup --python wood_doors.py -- <out dir> [only=Panel,...] [render tex=<dir>]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Props", "scripts"))
from cm_props import Mesh, nz, OUT, ONLY, args, ucx_box   # noqa: E402

W, H = 1.038, 2.137
WOOD, BRASS, IRON = "Wood", "Alu_Brass", "Iron"
HX = W / 2 - 0.065                                      # knob / pull centre: in from the free (+X) edge
HZ = 0.95                                               # handle height


def grime(co):
    """Hands round the handle, scuffs along the foot, faint patches."""
    hand = max(0.0, 1.0 - ((co.x - HX) ** 2 + (co.z - HZ) ** 2) ** 0.5 / 0.25) * 0.5
    foot = max(0.0, 0.25 - co.z) * 1.6
    return min(1.0, hand + foot + max(0.0, nz(co, 2.5) - 0.35) * 0.35)


def turned(m, prof, slot, at, axis, seg=20):
    """A lathe profile [(r, z)] turned about an axis: built on +Z, then rotated so +Z points along `axis`, moved to `at`."""
    n0 = len(m.bm.verts)
    m.lathe(prof, slot, seg=seg)
    m.bm.verts.ensure_lookup_table()
    vs = m.bm.verts[n0:]
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axis)).to_matrix().to_4x4()
    bmesh.ops.transform(m.bm, matrix=Matrix.Translation(at) @ rot, verts=list(vs))


KNOB = [(0.0, 0.0), (0.030, 0.0), (0.030, 0.005), (0.026, 0.008), (0.009, 0.011), (0.008, 0.032), (0.016, 0.038),
        (0.026, 0.050), (0.028, 0.060), (0.024, 0.071), (0.013, 0.077), (0.0, 0.079)]


def knobs(m, T):
    for s in (-1, 1):                                    # both faces
        turned(m, KNOB, BRASS, Vector((HX, s * T / 2, HZ)), (0, s, 0))


def hinges(m, T):
    """Butt hinge knuckles on the -X edge (the leaves are mortised in, only the knuckle shows)."""
    for z in (0.25, 1.05, 1.88):
        turned(m, [(0.0, 0.0), (0.0075, 0.0), (0.0075, 0.10), (0.0, 0.10)], IRON, Vector((-W / 2 - 0.004, -T / 2 + 0.008, z)),
               (0, 0, 1), seg=10)


def panel(name):
    m = Mesh(name)
    T, S, TOP, LOCK, BOT, MUN = 0.040, 0.120, 0.120, 0.200, 0.230, 0.100
    PT, RF = 0.016, 0.024                                # panel board, raised field
    z_lock = HZ - LOCK / 2
    m.box((-W / 2, -T / 2, 0), (-W / 2 + S, T / 2, H), WOOD, grain=2)                 # stiles, full height
    m.box((W / 2 - S, -T / 2, 0), (W / 2, T / 2, H), WOOD, grain=2)
    xi0, xi1 = -W / 2 + S, W / 2 - S
    for z0, z1 in ((0, BOT), (z_lock, z_lock + LOCK), (H - TOP, H)):                  # rails between them
        m.box((xi0, -T / 2, z0), (xi1, T / 2, z1), WOOD, grain=0)
    for z0, z1 in ((BOT, z_lock), (z_lock + LOCK, H - TOP)):                          # the muntin, then the four panels
        m.box((-MUN / 2, -T / 2, z0), (MUN / 2, T / 2, z1), WOOD, grain=2)
        for x0, x1 in ((xi0, -MUN / 2), (MUN / 2, xi1)):
            m.box((x0, -PT / 2, z0), (x1, PT / 2, z1), WOOD, grain=2)                  # board, sunk into the frame's grooves
            i = 0.045
            m.box((x0 + i, -RF / 2, z0 + i), (x1 - i, RF / 2, z1 - i), WOOD, grain=2)  # the raised field, both faces
    knobs(m, T); hinges(m, T)
    m.soot = grime
    o = m.finish()
    return [o, ucx_box(name, (-W / 2, -T / 2, 0), (W / 2, T / 2, H))]


def flush_vent(name):
    m = Mesh(name)
    T = 0.035
    vx0, vx1, vz0, vz1 = -0.30, 0.30, 0.16, 0.42        # the vent's opening
    # the slab round the opening, split only along the vent's own edges, where its trim covers the joins
    m.box((-W / 2, -T / 2, 0), (W / 2, T / 2, vz0), WOOD, grain=2)
    m.box((-W / 2, -T / 2, vz1), (W / 2, T / 2, H), WOOD, grain=2)
    m.box((-W / 2, -T / 2, vz0), (vx0, T / 2, vz1), WOOD, grain=2)
    m.box((vx1, -T / 2, vz0), (W / 2, T / 2, vz1), WOOD, grain=2)
    for z0, z1 in ((vz0 - 0.03, vz0), (vz1, vz1 + 0.03)):                             # a thin frame round the vent, both faces
        for s in (-1, 1):
            m.box((vx0 - 0.03, s * T / 2 - (0.006 if s < 0 else 0), z0), (vx1 + 0.03, s * T / 2 + (0.006 if s > 0 else 0), z1), WOOD, grain=0)
    for x0, x1 in ((vx0 - 0.03, vx0), (vx1, vx1 + 0.03)):
        for s in (-1, 1):
            m.box((x0, s * T / 2 - (0.006 if s < 0 else 0), vz0), (x1, s * T / 2 + (0.006 if s > 0 else 0), vz1), WOOD, grain=2)
    n = 6                                                # slats, 45 degrees, front edge down so nobody sees in
    pitch = (vz1 - vz0) / n
    rot = Matrix.Rotation(math.radians(-45), 3, "X")
    for k in range(n):
        zc = vz0 + (k + 0.5) * pitch
        m.box((vx0 - 0.004, -0.0045, -0.026), (vx1 + 0.004, 0.0045, 0.026), WOOD, rot=rot, origin=(0, 0, zc), grain=0)
    knobs(m, T); hinges(m, T)
    m.soot = grime
    o = m.finish()
    return [o, ucx_box(name, (-W / 2, -T / 2, 0), (W / 2, T / 2, H))]


def plank(name):
    m = Mesh(name)
    T, n, gap = 0.025, 6, 0.004
    bw = (W - gap * (n - 1)) / n
    for k in range(n):                                   # boards, a hair different in length so the foot isn't ruled
        x0 = -W / 2 + k * (bw + gap)
        m.box((x0, -T / 2, 0.006 * ((k * 7) % 3) / 2), (x0 + bw, T / 2, H - 0.004 * ((k * 5) % 3)), WOOD, grain=2)
    LT, LH, yb = 0.025, 0.12, T / 2                      # ledges and brace on the back (+Y)
    lz = (0.24, H - 0.36)
    for z in lz:
        m.box((-W / 2 + 0.03, yb, z), (W / 2 - 0.03, yb + LT, z + LH), WOOD, grain=0)
    # the diagonal: from the top of the low ledge at the hinge side up to the high ledge's foot at the handle side
    p0 = Vector((-W / 2 + 0.10, 0, lz[0] + LH)); p1 = Vector((W / 2 - 0.10, 0, lz[1]))
    d = p1 - p0
    L, ang = d.length, math.atan2(d.z, d.x)
    rot = Matrix.Rotation(-ang, 3, "Y")                  # Blender: positive about Y turns +X toward -Z
    mid = (p0 + p1) / 2
    m.box((-L / 2, yb, -LH / 2), (L / 2, yb + LT, LH / 2), WOOD, rot=rot, origin=(mid.x, 0, mid.z), grain=0)
    # iron D pull on the front, and a barrel bolt above it
    y = -T / 2
    m.box((HX - 0.012, y - 0.004, HZ - 0.10), (HX + 0.012, y, HZ - 0.07), IRON)
    m.box((HX - 0.012, y - 0.004, HZ + 0.07), (HX + 0.012, y, HZ + 0.10), IRON)
    pts = [(HX, y - 0.002, HZ - 0.085), (HX, y - 0.045, HZ - 0.07), (HX, y - 0.055, HZ - 0.03), (HX, y - 0.055, HZ + 0.03),
           (HX, y - 0.045, HZ + 0.07), (HX, y - 0.002, HZ + 0.085)]
    m.tube(pts, 0.007, IRON, sides=8)
    bz = HZ + 0.32
    m.box((HX - 0.11, y - 0.004, bz - 0.02), (HX + 0.02, y, bz + 0.02), IRON)               # bolt plate
    m.tube([(HX - 0.10, y - 0.011, bz), (HX + 0.05, y - 0.011, bz)], 0.006, IRON, sides=8)  # the bolt, shot past the edge
    m.tube([(HX - 0.04, y - 0.011, bz), (HX - 0.04, y - 0.035, bz)], 0.005, IRON, sides=6)  # its knob
    for z in (0.33, H - 0.27):                           # strap hinges on the back, over the ledges, from the hinge edge
        m.box((-W / 2 - 0.004, yb + LT, z - 0.02), (-W / 2 + 0.30, yb + LT + 0.004, z + 0.02), IRON)
    m.soot = grime
    o = m.finish()
    return [o, ucx_box(name, (-W / 2, -T / 2, 0), (W / 2, T / 2, H))]


PIECES = {"Door_Wood_Panel": lambda: panel("SM_Door_Wood_Panel"),
          "Door_Wood_FlushVent": lambda: flush_vent("SM_Door_Wood_FlushVent"),
          "Door_Wood_Plank": lambda: plank("SM_Door_Wood_Plank")}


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
    blend = os.path.join(OUT, "CM_WoodDoor.blend")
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
        for key, objs in built.items():                  # the handle side, close, from the front; the back from the hinge side
            o = objs[0]
            closeup([o], OUT, {key + "_front": (Vector((W / 2 + 0.25, -0.9, HZ + 0.35)), Vector((HX - 0.1, 0.0, HZ - 0.05))),
                               key + "_back": (Vector((-W / 2 - 0.6, 1.6, 1.6)), Vector((0.0, 0.0, 1.0)))})
    print("DONE")
