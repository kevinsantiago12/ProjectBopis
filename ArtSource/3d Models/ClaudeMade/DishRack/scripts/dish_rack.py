"""Claude-made covered plastic dish drainer (2026-12-07, user, with a product photo: "Instead of the paminggalan, we will use a
plastic plate holder like this one"). The common Filipino kitchen kind: a blue plastic tray with a lip, a plate comb on the left,
a cutlery caddy at the front right, a cup grid at the back right, and a frosted clear hood hinged at the back. Generic: no
brand, no label.
  DishRack         the tray and everything fixed in it. Pivot on the counter at the tray's back-centre, front toward -Y
                   (UE +Y). 0.47 x 0.41 x 0.09 m (0.31 m with the hood).
  DishRack_Hood    the hood, its pivot ON THE HINGE AXIS (x along the hinge): place it at the tray's pivot + HINGE and it sits
                   closed. It opens by turning about its local X (in UE, roll; about 105 degrees fully open, back over the hinge).
  DishRack_Dishes  four tumblers upside down on the grid, spoons and forks in the caddy (no plates: user, "remove the plates").
                   Same pivot as DishRack. Leave it out for an empty rack.
Slots: Plastic_Blue (tray), Plastic_Clear (the hood: MI_CM_Plastic_Clear, translucent, made by the import), Plastic_Teal (tumblers), Alu (cutlery). Rounded edges through cm_edges (Claude-Rules section 9).
Run: blender --background --factory-startup --python dish_rack.py -- <out dir> [only=DishRack,...] [render tex=<dir>]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Props", "scripts"))
from cm_props import Mesh, U, nz, OUT, ONLY, args, ucx_box   # noqa: E402
import cm_edges                                                 # noqa: E402

BLUE, CLEAR, WHITE, GREEN, TEAL, ALU = "Plastic_Blue", "Plastic_Clear", "Plastic_White", "Plastic_Green", "Plastic_Teal", "Alu"
TW, TD, TH, WT = 0.46, 0.40, 0.085, 0.004              # tray: width, depth, wall height, wall thickness
HINGE = Vector((0.0, -0.022, 0.075))                    # the hood's hinge axis, in the tray's frame
PLATE_X, PLATE_R = -0.112, 0.105
PLATE_YS = [-0.330 + k * 0.031 for k in range(9)]


def grime(co):
    return max(0.0, nz(co, 6.0) - 0.45) * 0.3


def turned(m, prof, slot, at, axis, seg=20, flat=None):
    """A lathe profile [(r, z)] about +Z, turned so +Z points along `axis`, moved to `at`. flat: scale its local Y first."""
    n0 = len(m.bm.verts)
    m.lathe(prof, slot, seg=seg)
    m.bm.verts.ensure_lookup_table()
    if flat:
        bmesh.ops.scale(m.bm, vec=(1.0, flat, 1.0), verts=list(m.bm.verts[n0:]))
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axis)).to_matrix().to_4x4()
    bmesh.ops.transform(m.bm, matrix=Matrix.Translation(at) @ rot, verts=list(m.bm.verts[n0:]))


def prism(m, prof, x0, x1, slot):
    """The profile [(y, z)] extruded from x0 to x1 (end faces n-gons)."""
    m._close("free")
    A = [m.bm.verts.new((x0, y, z)) for y, z in prof]
    B = [m.bm.verts.new((x1, y, z)) for y, z in prof]
    n = len(prof)
    area = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    for i in range(n):
        j = (i + 1) % n
        (ya, za), (yb, zb) = prof[i], prof[j]
        out = Vector((0, zb - za, -(yb - ya))) * sgn
        f = m.bm.faces.new([A[i], A[j], B[j], B[i]]); f.normal_update()
        if f.normal.dot(out) < 0: f.normal_flip()
        f.material_index = m.slot(slot); f.smooth = True
        for l in f.loops: l[m.uv].uv = (l.vert.co.x / U, (l.vert.co.y + l.vert.co.z) / U)
    for ring, s in ((A, -1), (B, 1)):
        f = m.bm.faces.new(ring); f.normal_update()
        if f.normal.x * s < 0: f.normal_flip()
        f.material_index = m.slot(slot); f.smooth = False
        for l in f.loops: l[m.uv].uv = (l.vert.co.y / U, l.vert.co.z / U)
    m._close("box")


def arc(c, r, a0, a1, n):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def chamfered(m):
    """finish() with one-segment chamfers (cm_edges: small parts repeated many times; hardened normals shade them round)."""
    full = cm_edges.apply_bevel
    cm_edges.apply_bevel = lambda obj, width, segments=2: full(obj, width, 1)
    try:
        return m.finish()
    finally:
        cm_edges.apply_bevel = full


RC = 0.060                                              # the tray's corner radius in plan (user: "the blue bottom needs to be
                                                        # more rounder", "rounder on the edges")
# the tray wall's section, as (inset from the tray's outline, z): the rounded bottom edge, up the outside, flaring into a rolled
# lip, over it, down the inside, a fillet into the floor. Lofted round the rounded-rectangle plan, closed by the floor and base.
SHELL = [(0.030, 0.0), (0.018, 0.0015), (0.009, 0.006), (0.003, 0.014), (0.0, 0.026), (0.0, TH - 0.014), (-0.004, TH - 0.007),
         (-0.009, TH - 0.004), (-0.011, TH - 0.001), (-0.009, TH + 0.002), (-0.004, TH + 0.003), (0.001, TH + 0.002),
         (WT, TH - 0.003), (WT, 0.030), (WT + 0.004, 0.017), (WT + 0.011, 0.010), (WT + 0.024, 0.007)]


def ring(d, z, n=8):
    """The rounded-rectangle outline inset by d (outward if negative), at height z."""
    r = max(RC - d, 0.004)
    hx, hy, cy = TW / 2 - RC, TD / 2 - RC, -TD / 2
    pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((sx * hx + r * math.cos(a), cy + sy * hy + r * math.sin(a), z))
    return pts


def shell(m):
    """The tray as one moulded shell, smooth (its roundness is modelled, so cm_edges leaves it alone)."""
    m._close("free")
    rings = [[m.bm.verts.new(p) for p in ring(d, z)] for d, z in SHELL]
    faces = []
    n = len(rings[0])
    for ra, rb in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            f = m.bm.faces.new([ra[i], ra[j], rb[j], rb[i]]); faces.append(f)
    faces.append(m.bm.faces.new(rings[0]))                # the base
    faces.append(m.bm.faces.new(rings[-1]))               # the floor inside
    bmesh.ops.recalc_face_normals(m.bm, faces=faces)
    for f in faces:
        f.material_index = m.slot(BLUE); f.smooth = len(f.verts) == 4
        for l in f.loops: l[m.uv].uv = ((l.vert.co.x + l.vert.co.y) / U, l.vert.co.z / U)
    for f in faces[-2:]:
        for l in f.loops: l[m.uv].uv = (l.vert.co.x / U, l.vert.co.y / U)
    m._close("tube")


# --- the tray ------------------------------------------------------------------------------------------------------------------
def rack(name):
    m = Mesh(name)
    x0, x1, y0, y1 = -TW / 2, TW / 2, -TD, 0.0
    shell(m)
    L = 0.011                                                                       # the rolled lip's reach
    for s_ in (-1, 1):                                                              # hinge bosses on the sides
        turned(m, [(0.0, 0.0), (0.014, 0.0), (0.014, 0.012), (0.0, 0.012)], BLUE,
               Vector((s_ * (TW / 2 + L - 0.004), HINGE.y, HINGE.z)), (s_, 0, 0), seg=14)
    # plate comb: two rails along Y with fins between the plates
    for rx in (PLATE_X - 0.065, PLATE_X + 0.065):
        m.box((rx - 0.008, -0.360, 0.006), (rx + 0.008, -0.040, 0.020), BLUE)
        for k in range(len(PLATE_YS) + 1):
            y = PLATE_YS[0] - 0.0155 + k * 0.031
            h = 0.075 if k in (0, len(PLATE_YS)) else 0.055
            m.box((rx - 0.006, y - 0.002, 0.020), (rx + 0.006, y + 0.002, 0.020 + h), BLUE)
    # cutlery caddy, front right: open box, slotted look from a divider
    cx0, cx1, cy0, cy1, cz = 0.070, 0.185, -0.360, -0.250, 0.13     # clear of the rounded front-right corner
    m.box((cx0, cy0, 0.006), (cx1, cy0 + 0.003, cz), BLUE)
    m.box((cx0, cy1 - 0.003, 0.006), (cx1, cy1, cz), BLUE)
    m.box((cx0, cy0 + 0.003, 0.006), (cx0 + 0.003, cy1 - 0.003, cz), BLUE)
    m.box((cx1 - 0.003, cy0 + 0.003, 0.006), (cx1, cy1 - 0.003, cz), BLUE)
    m.box(((cx0 + cx1) / 2 - 0.0015, cy0 + 0.003, 0.006), ((cx0 + cx1) / 2 + 0.0015, cy1 - 0.003, cz - 0.02), BLUE)
    # cup grid, back right: ribs both ways
    for gx in (0.030, 0.105, 0.180):
        m.box((gx - 0.003, -0.225, 0.006), (gx + 0.003, -0.045, 0.024), BLUE)
    for gy in (-0.222, -0.133, -0.048):
        m.box((0.030, gy - 0.003, 0.006), (0.180, gy + 0.003, 0.024), BLUE)
    m.soot = grime
    o = chamfered(m)
    return [o, ucx_box(name, (x0 - L, y0 - L, 0.0), (x1 + L, y1 + L, TH + 0.002))]


# --- the hood ------------------------------------------------------------------------------------------------------------------
HOOD_OUT = 0.014                                        # the hood's skirt stands this far outside the tray's outline (the lip
                                                        # reaches 11 mm), so it closes down over the lip
HOOD_ZB, HOOD_TOP = TH - 0.008, 0.31                    # skirt foot (just under the lip's top), crown
HOOD_R1, HOOD_R2 = 0.05, 0.20                           # the round over the back and the sides; the long sweep down the front


def hood_ring(z, t):
    """The hood's outline at height z, t in from its outer skin: the tray's rounded plan (user: "make the top fit the bottom
    when closed"), its front drawn back by the front sweep, its back and sides by the round over the top."""
    def round_over(R):                                  # how far an edge of radius R has drawn in at this height
        z0 = HOOD_TOP - R
        if z <= z0: return 0.0
        dz = min(z - z0, R - t)
        return (R - t) - math.sqrt(max((R - t) ** 2 - dz * dz, 0.0))
    o = HOOD_OUT - t
    hx = TW / 2 + o - round_over(HOOD_R1)
    yb = o - round_over(HOOD_R1)
    yf = -TD - o + round_over(HOOD_R2)
    hy, cy = (yb - yf) / 2, (yb + yf) / 2
    rc = min(RC + o, hx - 0.002, hy - 0.002)
    ix, iy = hx - rc, hy - rc
    pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(9):
            ang = math.radians(a0 + 90 * k / 8)
            pts.append((sx * ix + rc * math.cos(ang), cy + sy * iy + rc * math.sin(ang), z))
    return pts


def hood(name):
    m = Mesh(name)
    T = 0.003                                            # wall thickness
    # heights: the straight skirt, then denser up the front sweep so the curve stays round
    zs = [HOOD_ZB] + [HOOD_TOP - HOOD_R2 + HOOD_R2 * math.sin(math.radians(a)) for a in range(0, 91, 9)]
    m._close("free")
    outer = [[m.bm.verts.new(p) for p in hood_ring(z, 0.0)] for z in zs]
    inner = [[m.bm.verts.new(p) for p in hood_ring(min(z, HOOD_TOP - T), T)] for z in zs]
    faces = []
    n = len(outer[0])
    for rings in (outer, inner):
        for ra, rb in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                faces.append(m.bm.faces.new([ra[i], ra[j], rb[j], rb[i]]))
        faces.append(m.bm.faces.new(rings[-1]))          # the crown
    for i in range(n):                                   # the skirt's foot, between the skins
        j = (i + 1) % n
        faces.append(m.bm.faces.new([outer[0][i], outer[0][j], inner[0][j], inner[0][i]]))
    bmesh.ops.recalc_face_normals(m.bm, faces=faces)
    for f in faces:
        f.material_index = m.slot(CLEAR); f.smooth = len(f.verts) == 4
        for l in f.loops: l[m.uv].uv = ((l.vert.co.x + l.vert.co.y) / U, l.vert.co.z / U)
    m._close("tube")
    o = m.finish()
    xo = TW / 2 + HOOD_OUT
    c = ucx_box(name, (-xo, -TD - HOOD_OUT, HOOD_ZB), (xo, HOOD_OUT, HOOD_TOP))
    for ob in (o, c):                                    # pivot on the hinge axis
        ob.data.transform(Matrix.Translation(-HINGE))
    return [o, c]


# --- the dishes ----------------------------------------------------------------------------------------------------------------
CUP = [(0.0, 0.0), (0.030, 0.0), (0.035, 0.100), (0.0335, 0.100), (0.0285, 0.003), (0.0, 0.003)]


def dishes(name):
    m = Mesh(name)
    for cx, cy in ((0.060, -0.180), (0.140, -0.180), (0.060, -0.080), (0.140, -0.080)):
        turned(m, CUP, TEAL, Vector((cx, cy, 0.124)), (0, 0, -1), seg=12)   # upside down: the open end on the grid
    for k in range(6):                                   # spoons and forks, handles down in the caddy, leaning a little
        x = (0.086, 0.100, 0.116, 0.136, 0.150, 0.164)[k]
        y = -0.330 + (k % 2) * 0.03
        lean = (0.008 if k % 2 else -0.006)
        m.tube([(x, y, 0.012), (x + lean, y, 0.150)], 0.0035, ALU, sides=6)
        if k % 2:
            m.box((x + lean - 0.011, y - 0.002, 0.150), (x + lean + 0.011, y + 0.002, 0.180), ALU)    # fork head
        else:
            turned(m, [(0.0, 0.0), (0.014, 0.004), (0.015, 0.020), (0.009, 0.036), (0.0, 0.038)], ALU,
                   Vector((x + lean, y, 0.148)), (0, 0, 1), seg=10, flat=0.3)                             # spoon bowl
    o = chamfered(m)
    return [o, ucx_box(name, (0.02, -0.36, 0.006), (0.19, -0.04, 0.22))]


PIECES = {"DishRack": lambda: rack("SM_DishRack"),
          "DishRack_Hood": lambda: hood("SM_DishRack_Hood"),
          "DishRack_Dishes": lambda: dishes("SM_DishRack_Dishes")}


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
    blend = os.path.join(OUT, "CM_DishRack.blend")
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
    if "render" in args and not ONLY:
        import cm_render
        tex = next(a[4:] for a in args if a.startswith("tex="))
        # assembled: the rack with dishes, the hood open (left) and a second set closed (right)
        objs = []
        for dx, ang in ((-0.35, -105.0), (0.35, 0.0)):
            for key in ("DishRack", "DishRack_Dishes"):
                src = built[key][0]
                o = bpy.data.objects.new(src.name + "_A", src.data); bpy.context.scene.collection.objects.link(o)
                o.location = (dx, 0, 0); objs.append(o)
            src = built["DishRack_Hood"][0]
            h = bpy.data.objects.new(src.name + "_A", src.data); bpy.context.scene.collection.objects.link(h)
            h.location = Vector((dx, 0, 0)) + HINGE; h.rotation_euler = (math.radians(ang), 0, 0); objs.append(h)
        shown = {key: [objs_[0]] for key, objs_ in built.items()}
        shown["DishRack_Assembly"] = objs
        cm_render.render_all(shown, OUT, tex_dir=tex)
        closeup(objs, OUT, {"DishRack_close": (Vector((-0.75, -0.95, 0.75)), Vector((-0.35, -0.18, 0.12)))})
    print("DONE")
