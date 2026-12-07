"""Claude-made 2002 office set: a thermal-paper fax machine with handset and a manual typewriter. (The CRT monitor, tower,
keyboard and mouse were removed 2026-12-07: "remove the pc set from the project, I will buy an actual asset for that".) Scripted in Blender (no Tripo), no brands or logos. Uses the Mesh helper from ClaudeMade/Props/scripts/cm_props.py
(world-scale UVs, 0.5 m per UV unit; vertex colour R = 1 clean, 0 grimed).

Slots (the UE import maps slot X to MI_CM_X):
  Casing_Beige    monitor and tower shells: the shared Plastic textures, aged-beige tint, Electronics surface
  Plastic_Beige   keyboard body and mouse; Plastic_BeigeDark the key caps
  Plastic_Black   drive slots, vents, back panels, cables, feet
  Plastic_Green   power LEDs
  Plastic_White   paper (fax stack and sheet, the typewriter's sheet)
  Painted_Olive   the typewriter's painted steel: the Plastic textures, olive tint, Metal surface
  Alu             typewriter chrome (key stems, space bar, carriage rail, return lever)
  Screen          the CRT glass (and the fax's LCD): M_CM_Screen, dark glossy, with a Glow scalar for a screen that's on (Glass surface)
Axes (Blender; FBX to UE flips Y): metres, pivot on the floor, centred; fronts face -Y (= +Y in UE).
Collision is authored as UCX_ boxes for the monitor, tower and keyboard; the mouse gets UE's auto box.
Run: blender --background --factory-startup --python office_tech.py -- <out dir> [only=Name,Name] [render]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Props", "scripts"))
from cm_props import Mesh, U, nz, smoothstep, OUT, ONLY, args   # noqa: E402

CASE, BEIGE, KEYS, BLACK, LED, SCREEN = "Casing_Beige", "Plastic_Beige", "Plastic_BeigeDark", "Plastic_Black", \
    "Plastic_Green", "Screen"
PAPER, PAINT, ALU = "Plastic_White", "Painted_Olive", "Alu"


# ----------------------------------------------------------------------------------------------- helpers
def done(m):
    """finish() with rounded edges, except the keycaps: already tapered and dished, too small and too many to pay for."""
    k = m.slots.index(KEYS) if KEYS in m.slots else -1
    return m.finish(keep=lambda e: any(f.material_index == k for f in e.link_faces))


def planar(m, f):
    """World-scale planar UVs on the face's dominant axis."""
    f.normal_update(); n = f.normal
    ax = max(range(3), key=lambda i: abs(n[i])); rest = [i for i in range(3) if i != ax]
    for l in f.loops: l[m.uv].uv = (l.vert.co[rest[0]] / U, l.vert.co[rest[1]] / U)


def rbox(m, lo, hi, slot, r=0.0, seg=2, top=None, skip_bottom=False):
    """Box with its edges rounded by r (seg segments). top(y) -> z overrides the top height (wedges)."""
    x0, y0, z0 = lo; x1, y1, z1 = hi
    t = top or (lambda y: z1)
    C = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, t(y0)), (x1, y0, t(y0)), (x1, y1, t(y1)), (x0, y1, t(y1))]
    vs = [m.bm.verts.new(v) for v in C]
    quads = [(4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]
    if not skip_bottom: quads.append((0, 3, 2, 1))
    faces = []
    for q in quads:
        f = m.bm.faces.new([vs[i] for i in q]); f.material_index = m.slot(slot); f.smooth = r > 0
        faces.append(f)
    if r > 0:
        edges = list({e for f in faces for e in f.edges if not (skip_bottom and all(v.co.z <= z0 + 1e-9 for v in e.verts))})
        res = bmesh.ops.bevel(m.bm, geom=edges, offset=r, segments=seg, affect='EDGES', profile=0.5, clamp_overlap=True)
        faces = list({f for f in faces if f.is_valid} | set(res["faces"]))
        for f in faces:
            f.material_index = m.slot(slot); f.smooth = True
    for f in faces:
        if f.is_valid: planar(m, f)
    return faces


def loft(m, a, b, slot, cap_a=False, cap_b=True):
    """Tapered shell between two rectangles a, b = (cx, cz, w, h, y) facing along Y (a in front, b behind)."""
    def ring(cx, cz, w, h, y):
        return [m.bm.verts.new(p) for p in ((cx - w / 2, y, cz - h / 2), (cx + w / 2, y, cz - h / 2),
                                            (cx + w / 2, y, cz + h / 2), (cx - w / 2, y, cz + h / 2))]
    A, B = ring(*a), ring(*b)
    out = []
    for k in range(4):
        k1 = (k + 1) % 4
        f = m.bm.faces.new([A[k], A[k1], B[k1], B[k]]); f.material_index = m.slot(slot); f.smooth = False; out.append(f)
    if cap_b:
        f = m.bm.faces.new(B[::-1]); f.material_index = m.slot(slot); f.smooth = False; out.append(f)
    if cap_a:
        f = m.bm.faces.new(A); f.material_index = m.slot(slot); f.smooth = False; out.append(f)
    bmesh.ops.recalc_face_normals(m.bm, faces=out)
    for f in out: planar(m, f)
    return out


def front_panel(m, x0, x1, z0, z1, y, slot, depth=0.002):
    """A thin plate standing proud of a -Y facing surface at y (its front at y - depth)."""
    return rbox(m, (x0, y - depth, z0), (x1, y + 0.001, z1), slot, skip_bottom=True)


def ucx(owner, i, lo, hi):
    bm = bmesh.new()
    x0, y0, z0 = lo; x1, y1, z1 = hi
    vs = [bm.verts.new(v) for v in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                     (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
        bm.faces.new([vs[k] for k in q])
    name = "UCX_%s_%02d" % (owner, i)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.hide_render = True
    return o


def grime(base=0.0, foot=0.0, speck=0.0, scale=20.0):
    """Light office grime: an even film, darker at the foot, specks from noise."""
    return lambda co: base + foot * smoothstep(0.03, 0.0, co.z) + speck * max(0.0, nz(co, scale) - 0.2)


# ----------------------------------------------------------------------------------------------- pieces
def fax_machine():
    """Desktop thermal-paper fax with handset: 30 x 26 cm, 7-9.5 cm tall, sloped paper feed at the back with a stack on
    it, keypad, LCD, start/stop, output tray in front with a received sheet. Front at y = -0.2 (tray)."""
    m = Mesh("SM_FaxMachine")
    m.soot = grime(0.03, 0.2, 0.3, 14)
    ftop = lambda y: 0.07 + (y + 0.13) / 0.26 * 0.025
    rbox(m, (-0.15, -0.13, 0.0), (0.15, 0.13, 0.1), CASE, r=0.008, top=ftop)
    # handset on the left, ear end at the back
    rbox(m, (-0.14, -0.1, ftop(-0.1) - 0.004), (-0.1, 0.1, 0.0), BEIGE, r=0.006, top=lambda y: ftop(y) + 0.022)
    for y0, y1 in ((-0.105, -0.06), (0.055, 0.105)):
        rbox(m, (-0.145, y0, ftop(y0) - 0.002), (-0.095, y1, 0.0), BEIGE, r=0.008, top=lambda y: ftop(y) + 0.034)
    # coiled cord from the mouthpiece end, down the left side
    A, B = Vector((-0.158, -0.09, 0.07)), Vector((-0.158, 0.06, 0.025))
    turns, per = 10, 8
    pts = []
    for i in range(turns * per + 1):
        t = i / (turns * per); a = 2 * math.pi * i / per
        c = A + (B - A) * t
        pts.append(c + Vector((math.cos(a) * 0.006, 0.0, math.sin(a) * 0.006)))
    m.tube([(-0.145, -0.085, ftop(-0.085) + 0.015), (-0.155, -0.09, 0.075)] + pts + [(-0.152, 0.07, 0.02)], 0.0018,
           BLACK, sides=4, caps=False)
    # keypad 3 x 4, function keys, start (green) and stop (red), LCD
    for r_ in range(4):
        for c_ in range(3):
            x, y = 0.04 + c_ * 0.026, -0.105 + r_ * 0.019
            rbox(m, (x, y, ftop(y) - 0.002), (x + 0.018, y + 0.012, 0.0), KEYS, r=0.0015, seg=1,
                 top=lambda yy: ftop(yy) + 0.004)
    for k in range(4):
        x, y = -0.07 + k * 0.026, -0.105
        rbox(m, (x, y, ftop(y) - 0.002), (x + 0.018, y + 0.012, 0.0), KEYS, r=0.0015, seg=1,
             top=lambda yy: ftop(yy) + 0.004)
    for x, slot in ((-0.07, LED), (-0.04, "Plastic_Red")):
        y = -0.08
        rbox(m, (x, y, ftop(y) - 0.002), (x + 0.024, y + 0.016, 0.0), slot, r=0.002, seg=1,
             top=lambda yy: ftop(yy) + 0.005)
    rbox(m, (-0.01, -0.01, ftop(-0.01) - 0.002), (0.12, 0.018, 0.0), BLACK, top=lambda yy: ftop(yy) + 0.002)
    rbox(m, (0.0, -0.004, ftop(-0.004)), (0.11, 0.012, 0.0), SCREEN, top=lambda yy: ftop(yy) + 0.0025)
    # paper feed: sloped plate at the back with a stack of sheets
    rot = Matrix.Rotation(math.radians(35), 3, "X")
    m.box((-0.11, 0.0, 0.0), (0.11, 0.13, 0.003), CASE, rot=rot, origin=(0.0, 0.09, 0.088))
    m.box((-0.105, 0.012, 0.003), (0.105, 0.125, 0.009), PAPER, rot=rot, origin=(0.0, 0.09, 0.088))
    # output slot, tray and a received sheet
    rbox(m, (-0.11, -0.1306, 0.035), (-0.11 + 0.22, -0.129, 0.042), BLACK)
    rbox(m, (-0.1, -0.2, 0.018), (0.1, -0.125, 0.022), CASE, r=0.0015, seg=1)
    rbox(m, (-0.095, -0.19, 0.022), (0.095, -0.13, 0.0233), PAPER)
    m.tube([(0.12, 0.13, 0.03), (0.12, 0.17, 0.02), (0.13, 0.2, 0.004), (0.16, 0.33, 0.004)], 0.0025, BLACK, sides=6)
    o = done(m)
    return [o, ucx("SM_FaxMachine", 0, (-0.16, -0.2, 0.0), (0.15, 0.13, 0.13)),
            ucx("SM_FaxMachine", 1, (-0.11, 0.09, 0.088), (0.11, 0.2, 0.17))]


def typewriter():
    """Manual office typewriter, painted olive steel: 42 cm body, 48 cm carriage, four stepped rows of round keys, chrome
    space bar, ribbon spools, platen with knobs, return lever, an A4 sheet in the platen. Keys at -Y."""
    m = Mesh("SM_Typewriter")
    m.soot = grime(0.04, 0.3, 0.35, 14)
    ttop = lambda y: 0.04 + (y + 0.17) / 0.32 * 0.07
    rbox(m, (-0.21, -0.17, 0.0), (0.21, 0.15, 0.1), PAINT, r=0.01, top=ttop)
    # hood over the type basket, its opening, ribbon spools
    rbox(m, (-0.2, -0.01, 0.06), (0.2, 0.12, 0.0), PAINT, r=0.012, top=lambda y: 0.115 + (y + 0.01) / 0.13 * 0.015)
    rbox(m, (-0.08, -0.0115, 0.085), (0.08, -0.009, 0.112), BLACK)
    for x in (-0.13, 0.13):
        m.lathe([(0.0, 0.122), (0.03, 0.122), (0.03, 0.13), (0.0, 0.13)], BLACK, seg=16, x0=x, y0=0.06)
    # keys: four rows, stepped up toward the back, round black caps on chrome stems
    for r_, n in enumerate((10, 11, 11, 11)):
        y = -0.13 + r_ * 0.026
        zt = ttop(y) + 0.026 + r_ * 0.006
        for k in range(n):
            x = (k - (n - 1) / 2) * 0.032 + (0.008 if r_ % 2 else 0.0)
            rbox(m, (x - 0.0015, y - 0.0015, ttop(y) - 0.004), (x + 0.0015, y + 0.0015, zt - 0.004), ALU,
                 skip_bottom=True)
            m.lathe([(0.0, zt - 0.004), (0.0085, zt - 0.004), (0.0085, zt), (0.0, zt)], BLACK, seg=10, x0=x, y0=y)
    yb = -0.158
    rbox(m, (-0.11, yb - 0.005, ttop(yb) + 0.012), (0.11, yb + 0.005, 0.0), ALU, r=0.002, seg=1,
         top=lambda yy: ttop(yb) + 0.019)
    for x in (-0.09, 0.09):
        rbox(m, (x - 0.002, yb - 0.002, ttop(yb) - 0.004), (x + 0.002, yb + 0.002, ttop(yb) + 0.013), ALU, skip_bottom=True)
    # carriage: rail, platen with knobs, paper support and sheet, return lever
    rbox(m, (-0.24, 0.095, 0.128), (0.24, 0.135, 0.142), ALU, r=0.003, seg=1)
    m.tube([(-0.222, 0.12, 0.165), (0.222, 0.12, 0.165)], 0.022, BLACK, sides=14)
    for x0, x1 in ((-0.245, -0.222), (0.222, 0.245)):
        m.tube([(x0, 0.12, 0.165), (x1, 0.12, 0.165)], 0.017, BLACK, sides=14)
    rot = Matrix.Rotation(math.radians(-14), 3, "X")
    m.box((-0.125, 0.004, -0.01), (0.125, 0.007, 0.13), PAINT, rot=rot, origin=(0.0, 0.14, 0.16))
    m.box((-0.105, 0.0, 0.0), (0.105, 0.0012, 0.2), PAPER, rot=rot, origin=(0.0, 0.14, 0.15))
    m.tube([(-0.24, 0.12, 0.172), (-0.255, 0.1, 0.2), (-0.255, 0.04, 0.212), (-0.245, 0.0, 0.207)], 0.004, ALU, sides=6)
    o = done(m)
    return [o, ucx("SM_Typewriter", 0, (-0.21, -0.17, 0.0), (0.21, 0.15, 0.135)),
            ucx("SM_Typewriter", 1, (-0.25, 0.09, 0.13), (0.25, 0.15, 0.19))]


PIECES = {"FaxMachine": fax_machine, "Typewriter": typewriter}


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    built = {}
    for key, fn in PIECES.items():
        if ONLY and key not in ONLY: continue
        built[key] = fn()
    os.makedirs(OUT, exist_ok=True)
    names = {key: [o.name for o in objs] for key, objs in built.items()}
    blend = os.path.join(OUT, "CM_OfficeTech.blend")
    for objs in built.values():
        o = objs[0]
        for x in bpy.context.scene.objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
        t = o.modifiers.new("T", "TRIANGULATE"); t.min_vertices = 5; t.keep_custom_normals = True
        bpy.ops.object.modifier_apply(modifier="T")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    bpy.ops.wm.open_mainfile(filepath=blend)        # colours written through the data API need a fresh load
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
        shown = {key: [objs[0]] for key, objs in built.items()}
        cm_render.render_all(shown, OUT, tex_dir=os.path.join(HERE, "..", "..", "Props", "Textures"))
    print("DONE")
