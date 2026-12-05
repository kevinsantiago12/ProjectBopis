"""Claude-made 2002 office set: a beige 15-inch CRT monitor, a beige mid-tower PC, a beige keyboard, a ball mouse, a
thermal-paper fax machine with handset and a manual typewriter. Scripted in Blender (no Tripo), no brands or logos. Uses the Mesh helper from ClaudeMade/Props/scripts/cm_props.py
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
def crt_monitor():
    """15-inch CRT: 38 x 36 cm face, 40 cm deep with the tube's bell behind, on a swivel foot. Front at y = -0.215."""
    m = Mesh("SM_CRTMonitor")
    m.soot = grime(0.02, 0.0, 0.25, 14)
    # swivel foot and neck
    m.lathe([(0.0, 0.0), (0.105, 0.0), (0.11, 0.006), (0.1, 0.016), (0.055, 0.024), (0.0, 0.024)], CASE, seg=28, y0=0.01)
    rbox(m, (-0.055, -0.045, 0.02), (0.055, 0.07, 0.062), CASE, r=0.006)
    # front shell, then the bell tapering back
    rbox(m, (-0.19, -0.2, 0.06), (0.19, -0.06, 0.42), CASE, r=0.012)
    loft(m, (0.0, 0.245, 0.35, 0.33, -0.062), (0.0, 0.235, 0.25, 0.22, 0.2), CASE)
    for k in range(5):                                                         # vent slots on the back
        z = 0.27 + k * 0.012
        rbox(m, (-0.08, 0.199, z), (0.08, 0.2015, z + 0.005), BLACK)
    # bezel lip round the glass, and the glass bulging out of it
    sx, sz0, sz1 = 0.148, 0.135, 0.355
    lip = 0.014
    for lo, hi in (((-sx - lip, -0.212, sz1), (sx + lip, -0.199, sz1 + lip)),
                   ((-sx - lip, -0.212, sz0 - lip), (sx + lip, -0.199, sz0)),
                   ((-sx - lip, -0.212, sz0), (-sx, -0.199, sz1)),
                   ((sx, -0.212, sz0), (sx + lip, -0.199, sz1))):
        rbox(m, lo, hi, CASE, r=0.003, seg=1)
    nx, nzz = 10, 8
    grid = []
    for j in range(nzz + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx * 2 - 1, j / nzz * 2 - 1
            x, z = u * sx, sz0 + (v + 1) / 2 * (sz1 - sz0)
            y = -0.203 - 0.008 * (1 - u * u) * (1 - v * v)
            row.append(m.bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(nzz):
        for i in range(nx):
            vs = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
            m.face(vs, SCREEN, [(i / nx, j / nzz), ((i + 1) / nx, j / nzz), ((i + 1) / nx, (j + 1) / nzz),
                                (i / nx, (j + 1) / nzz)])
    # buttons along the bottom bezel, power on the right with its LED
    for k in range(4):
        x = -0.02 + k * 0.026
        rbox(m, (x, -0.204, 0.082), (x + 0.016, -0.199, 0.092), CASE, r=0.0015, seg=1)
    rbox(m, (0.12, -0.206, 0.078), (0.15, -0.199, 0.096), CASE, r=0.002, seg=1)
    rbox(m, (0.158, -0.202, 0.084), (0.164, -0.199, 0.09), LED)
    # cable out of the back, down to the desk
    m.tube([(0.06, 0.19, 0.16), (0.06, 0.235, 0.12), (0.065, 0.26, 0.05), (0.07, 0.29, 0.006), (0.09, 0.42, 0.005)],
           0.004, BLACK, sides=6)
    o = m.finish()
    return [o, ucx("SM_CRTMonitor", 0, (-0.19, -0.212, 0.06), (0.19, -0.06, 0.42)),
            ucx("SM_CRTMonitor", 1, (-0.175, -0.06, 0.13), (0.175, 0.2, 0.355)),
            ucx("SM_CRTMonitor", 2, (-0.11, -0.1, 0.0), (0.11, 0.12, 0.062))]


def pc_tower():
    """Mid-tower, 18 x 44 x 43 cm: CD drive, a blank 5.25 cover, floppy, power and reset, vent slots; PSU fan, I/O and
    card slots on the back. Front at y = -0.234."""
    m = Mesh("SM_PCTower")
    m.soot = grime(0.03, 0.4, 0.3, 12)
    for x in (-0.07, 0.055):
        for y in (-0.2, 0.19):
            rbox(m, (x, y, 0.0), (x + 0.015, y + 0.012, 0.012), BLACK, skip_bottom=True)
    rbox(m, (-0.09, -0.22, 0.012), (0.09, 0.222, 0.43), CASE, r=0.004)
    rbox(m, (-0.092, -0.232, 0.008), (0.092, -0.214, 0.436), CASE, r=0.007)          # front bezel
    yf = -0.232
    # CD-ROM drive: face, tray line, eject, LED
    rbox(m, (-0.074, yf - 0.003, 0.372), (0.074, yf + 0.002, 0.414), CASE, r=0.0015, seg=1)
    rbox(m, (-0.062, yf - 0.0035, 0.393), (0.062, yf - 0.002, 0.395), BLACK)
    rbox(m, (0.046, yf - 0.006, 0.378), (0.064, yf - 0.002, 0.386), CASE, r=0.0012, seg=1)
    rbox(m, (0.036, yf - 0.0035, 0.38), (0.04, yf - 0.002, 0.384), LED)
    # blank 5.25 cover
    rbox(m, (-0.074, yf - 0.002, 0.326), (0.074, yf + 0.002, 0.366), CASE, r=0.0015, seg=1)
    # floppy: slot, eject
    rbox(m, (-0.05, yf - 0.002, 0.272), (0.05, yf + 0.002, 0.298), CASE, r=0.0015, seg=1)
    rbox(m, (-0.044, yf - 0.0025, 0.286), (0.044, yf - 0.0015, 0.29), BLACK)
    rbox(m, (0.03, yf - 0.005, 0.276), (0.044, yf - 0.002, 0.282), CASE, r=0.001, seg=1)
    # power and reset, power and drive LEDs
    rbox(m, (-0.016, yf - 0.007, 0.2), (0.016, yf, 0.228), CASE, r=0.003, seg=2)
    rbox(m, (-0.006, yf - 0.004, 0.178), (0.006, yf, 0.186), CASE, r=0.001, seg=1)
    rbox(m, (0.03, yf - 0.002, 0.212), (0.036, yf, 0.217), LED)
    rbox(m, (0.03, yf - 0.002, 0.2), (0.036, yf, 0.205), "Plastic_Red")
    # vent slots low on the bezel
    for k in range(8):
        z = 0.04 + k * 0.013
        rbox(m, (-0.06, yf - 0.0006, z), (0.06, yf + 0.001, z + 0.005), BLACK)
    # back: PSU with fan guard, I/O plate, seven card slots
    yb = 0.222
    rbox(m, (-0.075, yb - 0.001, 0.335), (0.075, yb + 0.002, 0.42), BLACK)
    for r_ in (0.035, 0.024, 0.013):
        pts = [(0.03 + r_ * math.cos(a), yb + 0.0035, 0.378 + r_ * math.sin(a))
               for a in [2 * math.pi * k / 20 for k in range(21)]]
        m.tube(pts, 0.0012, BLACK, sides=4, caps=False)
    rbox(m, (-0.07, yb - 0.001, 0.255), (-0.02, yb + 0.002, 0.32), BLACK)
    for k in range(7):
        x = -0.07 + k * 0.02
        rbox(m, (x, yb - 0.001, 0.05), (x + 0.012, yb + 0.002, 0.2), BLACK)
    # power cord
    m.tube([(0.06, yb + 0.002, 0.4), (0.06, yb + 0.05, 0.4), (0.07, yb + 0.1, 0.32), (0.08, yb + 0.13, 0.12),
            (0.09, yb + 0.16, 0.006), (0.12, yb + 0.35, 0.005)], 0.0045, BLACK, sides=6)
    o = m.finish()
    return [o, ucx("SM_PCTower", 0, (-0.092, -0.235, 0.0), (0.092, 0.224, 0.436))]


# ANSI 104-key rows as (width in key units, slot) or None for a half-unit gap; "f" rows are the function row.
ROWS = [
    [1, None, None, 1, 1, 1, 1, None, 1, 1, 1, 1, None, 1, 1, 1, 1, None, 1, 1, 1],
    [1] * 13 + [2, None, 1, 1, 1, None, 1, 1, 1, 1],
    [1.5] + [1] * 12 + [1.5, None, 1, 1, 1, None, 1, 1, 1, ("tall", 1)],
    [1.75] + [1] * 11 + [2.25, None, 0, 0, 0, None, 1, 1, 1, 0],
    [2.25] + [1] * 10 + [2.75, None, 0, 1, 0, None, 1, 1, 1, ("tall", 1)],
    [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25, None, 1, 1, 1, None, 2, 1, 0],
]


def keyboard():
    """104 keys on a 46 x 17 cm wedge (2.2 cm at the front, 3.4 at the back). Keys every 19 mm. Front at y = -0.085."""
    m = Mesh("SM_Keyboard")
    m.soot = grime(0.05, 0.0, 0.35, 30)
    W, D, P = 0.46, 0.17, 0.019
    deck = lambda y: 0.022 + (y + D / 2) / D * 0.012                                    # body top height at y
    rbox(m, (-W / 2, -D / 2, 0.0), (W / 2, D / 2, 0.034), BEIGE, r=0.006, top=deck)
    # LEDs top right
    for k in range(3):
        x = 0.14 + k * 0.022
        y = -D / 2 + 0.155
        rbox(m, (x, y, deck(y) - 0.001), (x + 0.004, y + 0.003, deck(y) + 0.0012), LED)
    x_start, y_top = -0.218, -D / 2 + 0.148
    for r_i, row in enumerate(ROWS):
        y = y_top - P * (r_i + (0.5 if r_i else 0))
        x = x_start
        for k in row:
            if k is None:
                x += P * 0.5; continue
            tall = isinstance(k, tuple)
            w = k[1] if tall else k
            if w == 0:
                x += P; continue                                                     # an empty unit (no key)
            h = 2 if tall else 1
            x0, x1 = x + 0.0012, x + w * P - 0.0012
            y1, y0 = y + P / 2 - 0.0012, y + P / 2 - h * P + 0.0012
            zb = deck((y0 + y1) / 2) - 0.002
            zt = zb + 0.011
            inset = 0.0022
            B = [(x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb)]
            T = [(x0 + inset, y0 + inset, zt - 0.001), (x1 - inset, y0 + inset, zt - 0.001),
                 (x1 - inset, y1 - inset * 0.6, zt), (x0 + inset, y1 - inset * 0.6, zt)]
            bv = [m.bm.verts.new(p) for p in B]; tv = [m.bm.verts.new(p) for p in T]
            fs = [m.bm.faces.new(tv)]
            for j in range(4):
                fs.append(m.bm.faces.new([bv[j], bv[(j + 1) % 4], tv[(j + 1) % 4], tv[j]]))
            for f in fs:
                f.material_index = m.slot(KEYS); f.smooth = False; planar(m, f)
            x += w * P
    # cable out of the back
    m.tube([(0.0, D / 2 - 0.005, 0.02), (0.0, D / 2 + 0.03, 0.02), (0.01, D / 2 + 0.07, 0.006), (0.04, D / 2 + 0.2, 0.004)],
           0.0025, BLACK, sides=6)
    o = m.finish()
    return [o, ucx("SM_Keyboard", 0, (-W / 2, -D / 2, 0.0), (W / 2, D / 2, 0.042))]


def mouse():
    """Two-button ball mouse, 11.5 x 6.2 x 3.6 cm, hump toward the back. Front (cable end) at -Y."""
    m = Mesh("SM_Mouse")
    m.soot = grime(0.08, 0.0, 0.3, 40)
    prof = [(0.0, 0.0), (0.8, 0.0), (0.97, 0.08), (1.0, 0.25), (0.93, 0.55), (0.7, 0.82), (0.38, 0.97), (0.0, 1.0)]
    RX, RY, H = 0.031, 0.0575, 0.036
    before = set(m.bm.verts)
    m.lathe(prof, BEIGE, seg=24, rref=0.03)
    for v in set(m.bm.verts) - before:
        x, y, z = v.co
        v.co = Vector((x * RX, y * RY, z * H * (1.0 + 0.18 * y)))           # taller toward the back (+Y)
    upper = prof[3:]                                                        # r falling as z rises

    def top(x, y):
        """Height of the shell at (x, y), so the button lines sit on it."""
        r = min(math.hypot(x / RX, y / RY), 1.0)
        for (r0, z0), (r1, z1) in zip(upper, upper[1:]):
            if r1 <= r <= r0:
                t = (r0 - r) / (r0 - r1); z = z0 + (z1 - z0) * t; break
        else:
            z = upper[0][1]
        return z * H * (1.0 + 0.18 * y / RY) + 0.0002
    # button split and the gap behind the buttons
    m.tube([(0.0, y, top(0.0, y)) for y in (-0.05, -0.04, -0.03, -0.02, -0.012)], 0.0006, BLACK, sides=4)
    m.tube([(x, -0.012, top(x, -0.012)) for x in (-0.024, -0.016, -0.008, 0.0, 0.008, 0.016, 0.024)], 0.0006, BLACK,
           sides=4)
    m.tube([(0.0, -0.055, 0.012), (0.0, -0.075, 0.006), (0.01, -0.11, 0.003), (0.04, -0.2, 0.003)], 0.0018, BLACK,
           sides=5)
    o = m.finish()
    return [o]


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
    o = m.finish()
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
    o = m.finish()
    return [o, ucx("SM_Typewriter", 0, (-0.21, -0.17, 0.0), (0.21, 0.15, 0.135)),
            ucx("SM_Typewriter", 1, (-0.25, 0.09, 0.13), (0.25, 0.15, 0.19))]


PIECES = {"CRTMonitor": crt_monitor, "PCTower": pc_tower, "Keyboard": keyboard, "Mouse": mouse,
          "FaxMachine": fax_machine, "Typewriter": typewriter}


def desk_set(built):
    """Preview only: the four on a desk-top slab, as they'd sit."""
    objs = []
    def put(key, loc, rz=0.0):
        src = built[key][0]
        o = bpy.data.objects.new(src.name + "_A", src.data); bpy.context.scene.collection.objects.link(o)
        o.location = loc; o.rotation_euler = (0, 0, math.radians(rz)); objs.append(o)
    put("CRTMonitor", (0.0, 0.1, 0.0)); put("Keyboard", (0.0, -0.3, 0.0)); put("Mouse", (0.33, -0.3, 0.0), -8)
    put("PCTower", (-0.48, 0.0, 0.0), 4)
    return objs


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
        if not ONLY:
            shown["DeskSet"] = desk_set(built)
        cm_render.render_all(shown, OUT, tex_dir=os.path.join(HERE, "..", "..", "Props", "Textures"))
    print("DONE")
