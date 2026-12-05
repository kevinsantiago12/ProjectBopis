"""Claude-made steel kit: wall ladders, steel stairs, catwalks and grating, scripted in Blender (no Tripo).
Uses the Mesh helper from ClaudeMade/Props/scripts/cm_props.py (world-scale UVs, 0.5 m per UV unit; vertex colour R = 1
clean, 0 rusted/grimed).

Slots: Steel_Grey (structure), Steel_Yellow (rails, posts), Grating (masked bar grating, two quads 3 cm apart).
The UE import maps slot X to MI_CM_X; repaint by swapping in MI_CM_Steel_Green / _Oxide / ... .
Collision is authored here as UCX_ boxes (exported with each mesh): stairs are a ramp, catwalks a deck slab plus a wall
per railed side, so the auto hull never fills the rails. The ladder top and the cage have none.

Axes (Blender; FBX to UE flips Y): metres, pivot centred in X.
  Ladders     the wall face is the plane y = 0, the wall on +Y, the ladder in front on -Y (rungs 0.2 m off the wall).
              Sections 1 m / 0.5 m, pivot at their foot; rungs every 0.25 m from 0.125 m, so sections stack. The top
              piece sits at landing level (z = 0 = the floor it reaches) and bends over onto it, its feet at y = +0.2.
              The cage section is 1 m, one hoop at 0.5 m; stack it from about 2.2 m up.
  Stairs      climb +Y. Pivot at the floor under the first nosing; the landing edge is at y = (n - 1) * going,
              z = rise. 20 cm risers, 25 cm treads, 0.9 m clear; the ship's ladder is 25 cm / 15 cm, 0.6 m.
  Catwalks    deck top at z = 0, centred; runs along Y. 1 m wide. Ends are open so runs butt together; _End closes +Y.
              The corner has rails on +X and +Y and opens to -X and -Y. The post is 2.85 m (a 3 m deck) on its foot.
  Grating     1 x 1 m floor panel, top at z = 0.
Run: blender --background --factory-startup --python steel_kit.py -- <out dir> [only=Name,Name] [render]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Props", "scripts"))
from cm_props import Mesh, U, nz, smoothstep, OUT, ONLY, args   # noqa: E402

GREY, YELLOW, GRATE = "Steel_Grey", "Steel_Yellow", "Grating"


# ----------------------------------------------------------------------------------------------- helpers
def prism(m, poly, x0, x1, slot):
    """Solid from a (y, z) polygon, extruded along X from x0 to x1."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))
    if area < 0: poly = poly[::-1]
    A = [m.bm.verts.new((x0, y, z)) for y, z in poly]
    B = [m.bm.verts.new((x1, y, z)) for y, z in poly]
    m.face(B, slot, [(y / U, z / U) for y, z in poly], smooth=False)
    m.face(A[::-1], slot, [(y / U, z / U) for y, z in poly[::-1]], smooth=False)
    s = 0.0
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        d = math.hypot(poly[j][0] - poly[i][0], poly[j][1] - poly[i][1])
        m.face([A[i], A[j], B[j], B[i]], slot,
               [(s / U, x0 / U), ((s + d) / U, x0 / U), ((s + d) / U, x1 / U), (s / U, x1 / U)], smooth=False)
        s += d


def grating(m, x0, x1, y0, y1, z, along="y", depth=0.03):
    """Two grating quads (top up, bottom down). Bearing bars run along `along`."""
    for zz, up in ((z, True), (z - depth, False)):
        vs = [m.bm.verts.new(p) for p in ((x0, y0, zz), (x1, y0, zz), (x1, y1, zz), (x0, y1, zz))]
        if not up: vs = vs[::-1]
        uvs = [(v.co.x / U, v.co.y / U) if along == "y" else (v.co.y / U, v.co.x / U) for v in vs]
        m.face(vs, GRATE, uvs, smooth=False)


def ucx(owner, i, lo, hi, rot=None, origin=(0, 0, 0)):
    """A convex collision box, UCX_<owner>_<nn>, no material."""
    bm = bmesh.new()
    x0, y0, z0 = lo; x1, y1, z1 = hi
    C = [Vector(v) for v in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    if rot is not None: C = [rot @ v for v in C]
    vs = [bm.verts.new(v + Vector(origin)) for v in C]
    for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
        bm.faces.new([vs[k] for k in q])
    name = "UCX_%s_%02d" % (owner, i)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.hide_render = True
    return o


def rust_low(h=0.25, patch=0.6):
    """Rust grime: heavy at the foot (z < h), plus patches from noise."""
    return lambda co: max(smoothstep(h, 0.0, co.z) * 0.8, max(0.0, nz(co, 2.5) - 0.25) * patch)


def rust_patches(patch=0.6):
    return lambda co: max(0.0, nz(co, 2.5) - 0.25) * patch


# ----------------------------------------------------------------------------------------------- ladders
LX = 0.225          # stile inner face, half clear width 0.45 m
LY = -0.2           # rung line, off the wall


def ladder_section(h):
    name = "SM_SteelLadder_%s" % ("1m" if h == 1.0 else "0_5m")
    m = Mesh(name)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * LX, sx * (LX + 0.01)))
        m.box((x0, LY - 0.03, 0.0), (x1, LY + 0.03, h), GREY, grain=2)                    # stile, flat bar 60 x 10
        bz = h / 2
        x0, x1 = sorted((sx * (LX + 0.01), sx * (LX + 0.018)))
        m.box((x0, LY + 0.03, bz - 0.025), (x1, -0.011, bz + 0.025), GREY)                  # bracket to the wall
        x0, x1 = sorted((sx * (LX - 0.03), sx * (LX + 0.05)))
        m.box((x0, -0.011, bz - 0.06), (x1, -0.001, bz + 0.06), GREY)                      # wall plate
    z = 0.125
    while z < h:
        m.tube([(-LX - 0.002, LY, z), (LX + 0.002, LY, z)], 0.01, GREY, sides=6, caps=False)
        z += 0.25
    m.soot = rust_patches(0.5)
    o = m.finish()
    return [o, ucx(name, 0, (-LX - 0.02, LY - 0.035, 0.0), (LX + 0.02, LY + 0.035, h))]


def ladder_top():
    m = Mesh("SM_SteelLadder_Top")
    for sx in (-1, 1):
        x = sx * (LX + 0.005)
        pts = [(x, LY, -0.06), (x, LY, 0.8)]
        for k in range(1, 10):
            t = math.pi * k / 10
            pts.append((x, -0.2 * math.cos(t), 0.8 + 0.2 * math.sin(t)))
        pts += [(x, 0.2, 0.8), (x, 0.2, 0.012)]
        m.tube(pts, 0.016, GREY, sides=8)
        m.box((x - 0.04, 0.16, 0.0), (x + 0.04, 0.24, 0.012), GREY)                         # foot plate
    m.soot = rust_patches(0.5)
    return [m.finish()]


def ladder_cage():
    m = Mesh("SM_SteelLadder_Cage")
    R, cy, z = 0.36, -0.56, 0.5
    for zz in (z,):
        pts = [(LX + 0.02, LY, zz), (R, cy + 0.12, zz)]
        for k in range(0, 17):
            t = math.pi * k / 16
            pts.append((R * math.cos(t), cy - R * math.sin(t), zz))
        pts += [(-R, cy + 0.12, zz), (-LX - 0.02, LY, zz)]
        m.tube(pts, 0.009, GREY, sides=6)
    for f in (0.1, 0.3, 0.5, 0.7, 0.9):
        t = math.pi * f
        x, y = (R + 0.016) * math.cos(t), cy - (R + 0.016) * math.sin(t)
        m.tube([(x, y, 0.0), (x, y, 1.0)], 0.007, GREY, sides=4, caps=False)
    m.soot = rust_patches(0.5)
    return [m.finish()]


# ----------------------------------------------------------------------------------------------- stairs
def stair(name, n, r, g, W, rail_h=0.9, channel=True):
    m = Mesh(name)
    k = r / g; a = math.atan(k); ca = math.cos(a)
    D = 0.22 if channel else 0.15
    Dv = D / ca
    off = 0.04
    zu = lambda y: r + off + y * k
    yf = -(r + off) / k
    ys = yf + Dv / k
    yt = (n - 1) * g
    for sx in (-1, 1):
        web = [(yf, 0.0), (ys, 0.0), (yt, zu(yt) - Dv), (yt, zu(yt))]
        x0, x1 = sorted((sx * W / 2, sx * (W / 2 + 0.01)))
        prism(m, web, x0, x1, GREY)
        if channel:
            t = 0.012
            x0, x1 = sorted((sx * (W / 2 + 0.01), sx * (W / 2 + 0.085)))
            prism(m, [(yf, 0.0), (yt, zu(yt)), (yt, zu(yt) - t), (yf + t / k, 0.0)], x0, x1, GREY)
            prism(m, [(ys - t / k, 0.0), (ys, 0.0), (yt, zu(yt) - Dv), (yt, zu(yt) - Dv + t)], x0, x1, GREY)
    for i in range(1, n):
        zt, yb, ye = i * r, (i - 1) * g, i * g
        m.box((-W / 2, yb, zt - 0.03), (W / 2, yb + 0.03, zt), GREY, grain=0)               # nosing bar
        for sx in (-1, 1):
            x0, x1 = sorted((sx * W / 2, sx * (W / 2 - 0.006)))
            m.box((x0, yb, zt - 0.06), (x1, ye, zt), GREY)                                  # carrier plate
        grating(m, -W / 2 + 0.006, W / 2 - 0.006, yb + 0.03, ye, zt, along="x")
    # rails, bolted to the outside of each stringer
    rr = 0.021 if channel else 0.017
    xs = W / 2 + (0.035 if channel else 0.03)
    y0, y1 = (0.15, yt - 0.1) if channel else (0.05, yt - 0.05)
    cnt = max(2, math.ceil((y1 - y0) / 1.2) + 1)
    posts = [y0 + (y1 - y0) * i / (cnt - 1) for i in range(cnt)]
    for sx in (-1, 1):
        x = sx * xs
        for y in posts:
            m.tube([(x, y, zu(y) - 0.12), (x, y, zu(y) + rail_h + rr)], rr, YELLOW, sides=8)
        e = 0.12
        for hgt in (rail_h, rail_h / 2):
            p0 = (x, posts[0] - e, zu(posts[0] - e) + hgt)
            p1 = (x, posts[-1] + e, zu(posts[-1] + e) + hgt)
            m.tube([p0, p1], rr, YELLOW, sides=8)
    m.soot = rust_low(0.3, 0.5)
    o = m.finish()
    rot = Matrix.Rotation(a, 3, "X")
    L = (yt + g) / ca
    cols = [ucx(name, 0, (-W / 2 - 0.09, 0.0, -0.25), (W / 2 + 0.09, L, 0.0), rot, (0, -g, 0))] if channel else []
    if not channel:     # too steep for a ramp: one box per step, which the character steps up
        for i in range(1, n):
            cols.append(ucx(name, i - 1, (-W / 2, (i - 1) * g - 0.02, 0.0), (W / 2, i * g, i * r)))
    hp = (rail_h + 0.05) * ca
    for j, sx in enumerate((-1, 1)):
        x0, x1 = sorted((sx * (W / 2), sx * (W / 2 + 0.06)))
        cols.append(ucx(name, len(cols), (x0, 0.0, 0.0), (x1, L, hp), rot, (0, -g, r)))
    return [o] + cols


# ----------------------------------------------------------------------------------------------- catwalks
def edge_boxes(m, axis, s, u0, u1, railed, lo_trim=0.0, hi_trim=0.0, posts=()):
    """Side channel (and toe board, posts, rails when railed) along one edge of the deck.
    axis 'x': the edge is at x = s * 0.5 and runs along Y over [u0, u1]; axis 'y': at y = s * 0.5, runs along X."""
    def B(ua, ub, wa, wb, za, zb, slot):
        w0, w1 = sorted((s * wa, s * wb))
        if axis == "x": m.box((w0, ua, za), (w1, ub, zb), slot, grain=1)
        else: m.box((ua, w0, za), (ub, w1, zb), slot, grain=0)
    a, b = u0 + lo_trim, u1 - hi_trim
    B(a, b, 0.49, 0.5, -0.15, 0.10 if railed else 0.0, GREY)        # web, up into a toe board when railed
    B(a, b, 0.44, 0.49, -0.15, -0.14, GREY)                         # bottom flange
    B(a, b, 0.44, 0.49, -0.042, -0.03, GREY)                        # deck seat
    if not railed: return
    for u in posts:
        B(u - 0.02, u + 0.02, 0.51, 0.55, -0.12, 1.0, YELLOW)
    w = s * 0.53
    for zc in (0.979, 0.5):
        p0, p1 = ((w, u0, zc), (w, u1, zc)) if axis == "x" else ((u0, w, zc), (u1, w, zc))
        m.tube([p0, p1], 0.021, YELLOW, sides=8)


def catwalk(name, length, rails, end=False):
    """Straight catwalk along Y, 1 m wide. rails: which long sides get a rail, a subset of (+1, -1) (x sides)."""
    m = Mesh(name)
    y0, y1 = -length / 2, length / 2
    posts = (-0.75, 0.75) if length >= 3 else (0.0,)
    for s in (1, -1):
        edge_boxes(m, "x", s, y0, y1, s in rails, posts=posts)
    if end:
        edge_boxes(m, "y", 1, -0.5, 0.5, True, lo_trim=0.01, hi_trim=0.01, posts=(0.0,))
    for c in posts:
        m.box((-0.49, c - 0.025, -0.12), (0.49, c + 0.025, -0.042), GREY)                    # cross member
    grating(m, -0.49, 0.49, y0, y1 - (0.01 if end else 0.0), 0.0, along="y")
    m.soot = rust_patches(0.55)
    o = m.finish()
    cols = [ucx(name, 0, (-0.5, y0, -0.15), (0.5, y1, 0.0))]
    for s in rails:
        x0, x1 = sorted((s * 0.49, s * 0.56))
        cols.append(ucx(name, len(cols), (x0, y0, 0.0), (x1, y1, 1.0)))
    if end:
        cols.append(ucx(name, len(cols), (-0.49, 0.49, 0.0), (0.49, 0.56, 1.0)))
    return [o] + cols


def catwalk_corner():
    name = "SM_SteelCatwalk_Corner"
    m = Mesh(name)
    edge_boxes(m, "x", 1, -0.5, 0.5, True, posts=())
    edge_boxes(m, "y", 1, -0.5, 0.5, True, hi_trim=0.01, posts=())
    m.box((0.51, 0.51, -0.12), (0.55, 0.55, 1.0), YELLOW)                                    # corner post
    m.box((-0.5, -0.025, -0.12), (0.49, 0.025, -0.042), GREY)
    grating(m, -0.5, 0.49, -0.5, 0.49, 0.0, along="y")
    m.soot = rust_patches(0.55)
    o = m.finish()
    return [o, ucx(name, 0, (-0.5, -0.5, -0.15), (0.5, 0.5, 0.0)),
            ucx(name, 1, (0.49, -0.5, 0.0), (0.56, 0.56, 1.0)),
            ucx(name, 2, (-0.5, 0.49, 0.0), (0.49, 0.56, 1.0))]


def catwalk_post():
    name = "SM_SteelCatwalk_Post"
    m = Mesh(name)
    m.box((-0.125, -0.125, 0.0), (0.125, 0.125, 0.012), GREY)                                # base plate
    m.box((-0.05, -0.05, 0.012), (0.05, 0.05, 2.838), GREY, grain=2)                         # SHS 100
    m.box((-0.1, -0.1, 2.838), (0.1, 0.1, 2.85), GREY)                                       # cap plate
    m.soot = rust_low(0.35, 0.45)
    o = m.finish()
    return [o, ucx(name, 0, (-0.125, -0.125, 0.0), (0.125, 0.125, 2.85))]


def grating_panel():
    name = "SM_GratingPanel_1x1"
    m = Mesh(name)
    t = 0.005
    m.box((-0.5, -0.5, -0.03), (0.5, -0.5 + t, 0.0), GREY, grain=0)
    m.box((-0.5, 0.5 - t, -0.03), (0.5, 0.5, 0.0), GREY, grain=0)
    m.box((-0.5, -0.5 + t, -0.03), (-0.5 + t, 0.5 - t, 0.0), GREY, grain=1)
    m.box((0.5 - t, -0.5 + t, -0.03), (0.5, 0.5 - t, 0.0), GREY, grain=1)
    grating(m, -0.5 + t, 0.5 - t, -0.5 + t, 0.5 - t, 0.0, along="y")
    m.soot = rust_patches(0.5)
    o = m.finish()
    return [o, ucx(name, 0, (-0.5, -0.5, -0.03), (0.5, 0.5, 0.0))]


PIECES = {
    "Ladder_1m": lambda: ladder_section(1.0),
    "Ladder_0_5m": lambda: ladder_section(0.5),
    "Ladder_Top": ladder_top,
    "Ladder_Cage": ladder_cage,
    "Stair_1m": lambda: stair("SM_SteelStair_1m", 5, 0.2, 0.25, 0.9),
    "Stair_2m": lambda: stair("SM_SteelStair_2m", 10, 0.2, 0.25, 0.9),
    "Stair_3m": lambda: stair("SM_SteelStair_3m", 15, 0.2, 0.25, 0.9),
    "Stair_Ship": lambda: stair("SM_SteelStair_Ship", 10, 0.25, 0.15, 0.6, rail_h=0.85, channel=False),
    "Catwalk_3m": lambda: catwalk("SM_SteelCatwalk_3m", 3.0, (1, -1)),
    "Catwalk_3m_OneRail": lambda: catwalk("SM_SteelCatwalk_3m_OneRail", 3.0, (1,)),
    "Catwalk_1m": lambda: catwalk("SM_SteelCatwalk_1m", 1.0, (1, -1)),
    "Catwalk_1m_OneRail": lambda: catwalk("SM_SteelCatwalk_1m_OneRail", 1.0, (1,)),
    "Catwalk_1m_End": lambda: catwalk("SM_SteelCatwalk_1m_End", 1.0, (1, -1), end=True),
    "Catwalk_Corner": catwalk_corner,
    "Catwalk_Post": catwalk_post,
    "GratingPanel": grating_panel,
}


def assembly(built):
    """Preview only (never exported): a stair up to a catwalk with a corner, posts, and a caged ladder on a wall."""
    objs = []
    def put(key, loc, rz=0.0):
        src = built[key][0]
        o = bpy.data.objects.new(src.name + "_A", src.data); bpy.context.scene.collection.objects.link(o)
        o.location = loc; o.rotation_euler = (0, 0, math.radians(rz)); objs.append(o)
    put("Stair_3m", (0, 0, 0))
    put("Catwalk_3m", (0, 5.0, 3.0)); put("Catwalk_Corner", (0, 7.0, 3.0))
    put("Catwalk_3m", (-2.0, 7.0, 3.0), 90); put("Catwalk_1m_End", (-4.0, 7.0, 3.0), 90)
    for y in (4.25, 5.75): put("Catwalk_Post", (0, y, 0))
    for x in (-1.25, -2.75): put("Catwalk_Post", (x, 7.0, 0))
    for i in range(3): put("Ladder_1m", (3.0, 6.0, i))
    put("Ladder_Top", (3.0, 6.0, 3.0))
    put("Ladder_Cage", (3.0, 6.0, 2.0))
    for gx in range(-1, 2):
        put("GratingPanel", (gx * 1.0 + 1.5, 1.5, 0.0))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    me = bpy.data.meshes.new("wall"); bm.to_mesh(me); bm.free()
    w = bpy.data.objects.new("wall", me); bpy.context.scene.collection.objects.link(w)
    w.scale = (2.0, 0.25, 3.0); w.location = (3.0, 6.125, 1.5); objs.append(w)
    return objs


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    built = {}
    for key, fn in PIECES.items():
        if ONLY and key not in ONLY: continue
        built[key] = fn()
    os.makedirs(OUT, exist_ok=True)
    names = {key: [o.name for o in objs] for key, objs in built.items()}
    blend = os.path.join(OUT, "CM_SteelKit.blend")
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
            shown["Assembly"] = assembly(built)
        cm_render.render_all(shown, OUT)
    print("DONE")
