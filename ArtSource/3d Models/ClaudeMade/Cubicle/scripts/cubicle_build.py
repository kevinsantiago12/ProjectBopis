"""Scripted build of a 2002 office cubicle kit (2026-12-06, user: "generate a cubicle asset"): the fabric panel system of a
1990s-2000s open-plan office (Mission 6's campaign floor). Metres here, cm in UE.
Pieces (front, where there is one, toward -Y in Blender = +Y in UE):
  SM_CubiclePanel_150 / _120 / _90 / _60  fabric panel, 150 cm tall, 6 cm thick, fabric both faces in a putty frame with a
                     rounded top cap, black base rail. Pivot at the bottom of its start end, centred in thickness; runs along +X.
  SM_CubiclePost     6 x 6 cm post for the joins and ends of a run (L, T, end). Pivot at its bottom centre.
  SM_CubicleWorksurface_150  150 x 75 cm laminate top at 74 cm with a T-mould edge, hung on two steel brackets. Pivot at the
                     back-left corner on the floor; the back edge is the panel face it hangs on (place it 3 cm off the panel line).
  SM_CubicleWorksurface_Corner  the L-shaped corner top, 150 along the back, 150 down the left side, both 75 deep. Same pivot.
  SM_CubiclePedestal mobile pedestal on casters, 40 x 55 x 62 cm: two box drawers and a file drawer. Pivot at its bottom centre.
  SM_CubicleWorkstation  one whole cubicle in one mesh: three panels (back and both sides, 150 cm), four posts, the corner top
                     and a pedestal. Inner 150 x 150 cm, open to the front. Pivot at the middle of its footprint on the floor.
Slots: Fabric, Laminate, Painted, Edge, Plastic (textures from cubicle_textures.py; UV scales in its docstring).
Each FBX carries UCX boxes for collision (panels and tops block; the pedestal is one box).
Edges are rounded with ../../_common/cm_edges.py (Claude-Rules section 9): radius by material in BEVEL.
Run: blender --background --factory-startup --python cubicle_build.py -- <out dir> [render]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
RENDER = "render" in args
H, T = 1.50, 0.03                 # panel height, half thickness
BASE = 0.03                       # base rail height
F = 0.025                         # frame border width on the faces
REC = 0.002                       # fabric field recess
TOP = 0.74                        # worksurface top
SLAB = 0.025
DEP = 0.75
MATS = ["Fabric", "Laminate", "Painted", "Edge", "Plastic"]
UVS = {"Fabric": 0.5, "Laminate": 1.0, "Painted": 0.5, "Edge": 0.5, "Plastic": 0.5}
# edge radius by material (cm_edges sizes): the powder-coated steel and aluminium frame, the laminate top and its PVC
# T-mould, the black plastic rails, glides and pulls, and the fabric where it wraps a panel edge
BEVEL = {"Painted": 0.005, "Laminate": 0.004, "Edge": 0.004, "Plastic": 0.0025, "Fabric": 0.004}
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_common"))
import cm_edges


class Piece:
    """A mesh being built. place() sets a transform (offset and a quarter-turn yaw) for the parts that follow; UVs are taken from
    the part's own local coordinates, so a turned panel keeps its fabric running the same way."""

    def __init__(self, name):
        self.name, self.bm = name, bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.grp, self.gid = self.bm.verts.layers.int.new("part"), 0     # placement group: doubles merge only inside one
        self.ox, self.oy, self.oz, self.turn = 0.0, 0.0, 0.0, 0
        self.ucx = []                 # collision boxes, world (x0, y0, z0, x1, y1, z1)

    def place(self, ox=0.0, oy=0.0, turn=0, oz=0.0):
        self.ox, self.oy, self.oz, self.turn = ox, oy, oz, turn % 4
        self.gid += 1

    def w(self, p):
        x, y, z = p
        for _ in range(self.turn):
            x, y = -y, x
        return (x + self.ox, y + self.oy, z + self.oz)

    def face(self, pts, mat, smooth=False):
        lp = [Vector(p) for p in pts]
        n = (lp[1] - lp[0]).cross(lp[2] - lp[0])
        if n.length < 1e-12 and len(lp) > 3:
            n = (lp[2] - lp[0]).cross(lp[3] - lp[0])
        n = n.normalized() if n.length > 0 else Vector((0, 0, 1))
        U = UVS[mat]
        uvs = []
        for p in lp:
            if abs(n.z) > 0.7:
                u, v = p.x, -p.y
            elif abs(n.y) >= abs(n.x):
                u, v = p.x * (1 if n.y < 0 else -1), H - p.z
            else:
                u, v = p.y * (1 if n.x > 0 else -1), H - p.z
            uvs.append((u / U, 1 - v / U))
        vs = [self.bm.verts.new(self.w(p)) for p in pts]
        for v in vs:
            v[self.grp] = self.gid
        f = self.bm.faces.new(vs)
        f.material_index = MATS.index(mat)
        f.smooth = smooth
        for l, uv in zip(f.loops, uvs):
            l[self.uv].uv = uv
        return f

    def box(self, x0, x1, y0, y1, z0, z1, mat, skip=(), mats=None):
        V = lambda x, y, z: (x, y, z)
        Fc = {"top": [V(x0, y0, z1), V(x1, y0, z1), V(x1, y1, z1), V(x0, y1, z1)],
              "bottom": [V(x0, y1, z0), V(x1, y1, z0), V(x1, y0, z0), V(x0, y0, z0)],
              "front": [V(x0, y0, z0), V(x1, y0, z0), V(x1, y0, z1), V(x0, y0, z1)],
              "back": [V(x1, y1, z0), V(x0, y1, z0), V(x0, y1, z1), V(x1, y1, z1)],
              "left": [V(x0, y1, z0), V(x0, y0, z0), V(x0, y0, z1), V(x0, y1, z1)],
              "right": [V(x1, y0, z0), V(x1, y1, z0), V(x1, y1, z1), V(x1, y0, z1)]}
        for k, pts in Fc.items():
            if k not in skip:
                self.face(pts, (mats or {}).get(k, mat))

    def cyl(self, cx, cy, z0, z1, r, mat, sides=8):
        ring = [(cx + r * math.cos(2 * math.pi * k / sides), cy + r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
        for k in range(sides):
            a, b = ring[k], ring[(k + 1) % sides]
            self.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], mat, smooth=True)
        self.face([(x, y, z1) for x, y in ring], mat)
        self.face([(x, y, z0) for x, y in reversed(ring)], mat)

    def collide(self, x0, x1, y0, y1, z0, z1):
        a, b = self.w((x0, y0, z0)), self.w((x1, y1, z1))
        self.ucx.append((min(a[0], b[0]), min(a[1], b[1]), a[2], max(a[0], b[0]), max(a[1], b[1]), b[2]))

    def obj(self):
        me = bpy.data.meshes.new(self.name)
        for m in MATS:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        o = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(o)
        # rounded edges (Claude-Rules section 9): weld T-junctions, weight convex edges by material, bevel, triangulate
        o["splits"], o["rounded"], o["flipped"] = cm_edges.round_object(o, self.bm, {MATS.index(k): r for k, r in BEVEL.items()}, segments=2)
        for x in bpy.context.scene.objects:
            x.select_set(False)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.material_slot_remove_unused()
        o.select_set(False)
        cols = []
        for i, (x0, y0, z0, x1, y1, z1) in enumerate(self.ucx):
            cm = bpy.data.meshes.new("UCX_%s_%02d" % (self.name, i))
            b2 = bmesh.new()
            bmesh.ops.create_cube(b2, size=1.0)
            for v in b2.verts:
                v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
            b2.to_mesh(cm); b2.free()
            co = bpy.data.objects.new(cm.name, cm)
            bpy.context.scene.collection.objects.link(co)
            co.hide_render = True
            cols.append(co)
        o["ucx"] = [c.name for c in cols]
        return o


# ---- parts ------------------------------------------------------------------------------------------------------------
def panel(p, W):
    """A panel along +X from 0 to W, centred on y = 0."""
    # black base rail, set in from the faces
    p.box(0.0, W, -T + 0.008, T - 0.008, 0.0, BASE, "Plastic", skip=("bottom",))
    z0, z1 = BASE, H - 0.012
    for s in (-1, 1):                                    # s = -1: the -Y face, s = +1: the +Y face
        y, yr = s * T, s * (T - REC)
        fx0, fx1, fz0, fz1 = F, W - F, z0 + 0.02, z1 - F
        # the frame as four mitred strips: seams run corner to corner, so none ends partway along the rounded outer edge
        # (a seam vertex there makes the bevel corner and spike)
        for quad in (((0.0, z0), (W, z0), (fx1, fz0), (fx0, fz0)), ((W, z0), (W, z1), (fx1, fz1), (fx1, fz0)),
                     ((W, z1), (0.0, z1), (fx0, fz1), (fx1, fz1)), ((0.0, z1), (0.0, z0), (fx0, fz0), (fx0, fz1))):
            q = [(a, y, b) for a, b in quad]
            p.face(q if s < 0 else q[::-1], "Painted")
        q = [(fx0, yr, fz0), (fx1, yr, fz0), (fx1, yr, fz1), (fx0, yr, fz1)]
        p.face(q if s < 0 else q[::-1], "Fabric")
        # the recess's four little walls
        for (ax, az), (bx, bz) in (((fx0, fz0), (fx1, fz0)), ((fx1, fz0), (fx1, fz1)), ((fx1, fz1), (fx0, fz1)), ((fx0, fz1), (fx0, fz0))):
            q = [(ax, y, az), (bx, y, bz), (bx, yr, bz), (ax, yr, az)]
            p.face(q if s < 0 else q[::-1], "Painted")
        # the panel's underside either side of the base rail
        q = [(0.0, y, z0), (W, y, z0), (W, s * (T - 0.008), z0), (0.0, s * (T - 0.008), z0)]
        p.face(q if s > 0 else q[::-1], "Painted")
    # rounded top cap: a low arch across the thickness, run along X
    prof = [(-T + 2 * T * k / 6, z1 + 0.012 * math.sin(math.pi * k / 6)) for k in range(7)]
    for (ya, za), (yb, zb) in zip(prof, prof[1:]):
        p.face([(0.0, ya, za), (0.0, yb, zb), (W, yb, zb), (W, ya, za)][::-1], "Painted", smooth=True)
    # ends
    for x, sgn in ((0.0, 1), (W, -1)):                  # the x = 0 end faces -X (it was inside out before 2026-12-06)
        pts = [(x, -T, z0)] + [(x, y, z) for y, z in prof] + [(x, T, z0)]
        p.face(pts if sgn > 0 else pts[::-1], "Painted")
    p.collide(0.0, W, -T, T, 0.0, H)


def post(p, h=H + 0.006):
    r = 0.03
    p.box(-r + 0.006, r - 0.006, -r + 0.006, r - 0.006, 0.0, BASE, "Plastic", skip=("bottom", "top"))
    p.box(-r, r, -r, r, BASE, h, "Painted", skip=("bottom",))
    p.face([(-r, -r, BASE), (r, -r, BASE), (r, r, BASE), (-r, r, BASE)][::-1], "Painted")
    p.collide(-r, r, -r, r, 0.0, h)


def bracket(p, x, depth=0.40):
    """A steel cantilever plate under the top, from the panel face down to 42 cm."""
    t = 0.004
    z1 = TOP - SLAB
    tri = [(0.0, z1), (-depth, z1), (0.0, z1 - 0.30)]
    for xx, s in ((x - t, -1), (x + t, 1)):
        pts = [(xx, y, z) for y, z in tri]
        p.face(pts if s > 0 else pts[::-1], "Painted")
    for (ya, za), (yb, zb) in zip(tri, tri[1:] + tri[:1]):
        p.face([(x - t, yb, zb), (x + t, yb, zb), (x + t, ya, za), (x - t, ya, za)], "Painted")


def top_rect(p, x0, x1, y0, y1, edges):
    """A laminate slab; edges: which sides get the T-mould edge face (front, back, left, right)."""
    z0, z1 = TOP - SLAB, TOP
    p.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "Laminate")
    p.face([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], "Laminate")
    E = {"front": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
         "back": [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
         "left": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
         "right": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]}
    for k in edges:
        p.face(E[k], "Edge")


def worksurface(p, W=1.5):
    top_rect(p, 0.0, W, -DEP, 0.0, ("front", "back", "left", "right"))
    for x in (0.06, W - 0.06):
        bracket(p, x)
    p.collide(0.0, W, -DEP, 0.0, TOP - SLAB, TOP)


def corner(p, W=1.5, L=1.5):
    """The back leg along X (0..W, -DEP..0), the left leg down -Y (0..DEP, -L..-DEP), one top."""
    z0, z1 = TOP - SLAB, TOP
    for (a0, a1, b0, b1) in ((0.0, DEP, -DEP, 0.0), (DEP, W, -DEP, 0.0), (0.0, DEP, -L, -DEP)):
        p.face([(a0, b0, z1), (a1, b0, z1), (a1, b1, z1), (a0, b1, z1)], "Laminate")
        p.face([(a0, b1, z0), (a1, b1, z0), (a1, b0, z0), (a0, b0, z0)], "Laminate")
    ring = [(0.0, 0.0), (W, 0.0), (W, -DEP), (DEP, -DEP), (DEP, -L), (0.0, -L)]   # the outline, clockwise seen from above
    pts = []
    for i in range(len(ring)):                      # split the back and left edges where the top's quads meet them
        pts.append(ring[i])
        if ring[i] == (0.0, 0.0):
            pts.append((DEP, 0.0))
        if ring[i] == (0.0, -L):
            pts.append((0.0, -DEP))
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        p.face([(bx, by, z0), (ax, ay, z0), (ax, ay, z1), (bx, by, z1)], "Edge")
    for x in (0.06, W - 0.06):
        bracket(p, x)
    keep = p.turn
    p.turn = (keep + 1) % 4                        # brackets on the left panel: a quarter turn on top of the piece's own
    for y in (0.06 + DEP, L - 0.06):
        bracket(p, -y)
    p.turn = keep
    p.collide(0.0, W, -DEP, 0.0, z0, z1)
    p.collide(0.0, DEP, -L, -DEP, z0, z1)


def pedestal(p):
    """40 x 55 x 62 cm on casters; drawers face -Y. Pivot at the bottom centre."""
    hw, hd, zb, zt = 0.20, 0.275, 0.05, 0.62
    FT = 0.018                                           # drawer front thickness
    # the carcase: a closed steel box behind the fronts, so its edges round on their own (Claude-Rules section 9)
    p.box(-hw, hw, -hd + FT, hd, zb, zt, "Painted")
    yf = -hd
    G = 0.003                                            # gap between the fronts
    for z0, z1 in ((zt - 0.15 + G / 2, zt - G / 2), (zt - 0.30 + G / 2, zt - 0.15 - G / 2), (zb + G, zt - 0.30 - G / 2)):
        p.box(-hw + 0.002, hw - 0.002, yf, yf + FT, z0, z1, "Painted", skip=("back",))
        # a pull bar along the drawer's top
        p.box(-0.07, 0.07, yf - 0.014, yf, z1 - 0.035, z1 - 0.02, "Plastic", skip=("back",))
    for x in (-hw + 0.04, hw - 0.04):
        for y in (-hd + 0.05, hd - 0.05):
            p.cyl(x, y, 0.0, 0.05, 0.022, "Plastic", sides=8)
    p.collide(-hw, hw, -hd, hd, 0.0, zt)


def workstation(p):
    """Back panel and both side panels between four posts, the corner top in, a pedestal under the right of the back leg."""
    S = 1.5
    q = S + 2 * T                                  # post centre to post centre
    c = q / 2                                      # pivot at the footprint's middle
    for x, y in ((0, 0), (q, 0), (0, -q), (q, -q)):
        p.place(x - c, y + c); post(p)
    p.place(T - c, 0 + c); panel(p, S)                       # back, along +X
    p.place(0 - c, -T + c, 3); panel(p, S)                   # left side, along -Y
    p.place(q - c, -T + c, 3); panel(p, S)                   # right side
    p.place(T - c, -T + c); corner(p, S, S)
    p.place(T + S - 0.30 - c, -T - 0.30 + c); pedestal(p)      # clear of the bracket 6 cm in from the right panel
    p.place()


bpy.ops.wm.read_factory_settings(use_empty=True)
objs = []
for W in (1.5, 1.2, 0.9, 0.6):
    p = Piece("SM_CubiclePanel_%d" % round(W * 100)); panel(p, W); objs.append(p.obj())
p = Piece("SM_CubiclePost"); post(p); objs.append(p.obj())
p = Piece("SM_CubicleWorksurface_150"); worksurface(p); objs.append(p.obj())
p = Piece("SM_CubicleWorksurface_Corner"); corner(p); objs.append(p.obj())
p = Piece("SM_CubiclePedestal"); pedestal(p); objs.append(p.obj())
p = Piece("SM_CubicleWorkstation"); workstation(p); objs.append(p.obj())
for o in objs:
    tiny = sum(1 for pl in o.data.polygons if pl.area < 1e-9)
    print(o.name, "welds", o["splits"], "rounded", o["rounded"], "FLIPPED", o["flipped"], "degenerate", tiny, "tris", sum(len(pl.vertices) - 2 for pl in o.data.polygons), "slots", [m.name for m in o.data.materials],
          "dims", tuple(round(d, 3) for d in o.dimensions), "ucx", len(o["ucx"]),
          "xrange", round(min(v.co.x for v in o.data.vertices), 4), round(max(v.co.x for v in o.data.vertices), 4))
os.makedirs(out, exist_ok=True)
for o in objs:
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True)
    for n in o["ucx"]:
        bpy.data.objects[n].select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, o.name + ".fbx"), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                             mesh_smooth_type='FACE', path_mode='STRIP', add_leaf_bones=False, use_tspace=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "Cubicle.blend"))

if RENDER:
    for n in [c for o in objs for c in o["ucx"]]:
        bpy.data.objects[n].hide_set(True)
    tex = lambda n: bpy.data.images.load(os.path.join(out, n + ".png"), check_existing=True)
    names = {"Fabric": "CubicleFabric", "Laminate": "CubicleLaminate", "Painted": "CubiclePainted"}
    tint = {"Fabric": (0.30, 0.36, 0.48)}
    flat = {"Edge": (0.12, 0.12, 0.12), "Plastic": (0.03, 0.03, 0.03)}
    for m in bpy.data.materials:
        m.use_nodes = True
        nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
        if m.name in names:
            d = nt.nodes.new("ShaderNodeTexImage"); d.image = tex("T_%s_D" % names[m.name])
            src = d.outputs["Color"]
            if m.name in tint:
                mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
                mul.inputs[0].default_value = 1.0
                nt.links.new(d.outputs["Color"], mul.inputs[6]); mul.inputs[7].default_value = (*tint[m.name], 1)
                src = mul.outputs[2]
            nt.links.new(src, bsdf.inputs["Base Color"])
            orm = nt.nodes.new("ShaderNodeTexImage"); orm.image = tex("T_%s_ORM" % names[m.name])
            orm.image.colorspace_settings.name = "Non-Color"
            sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(orm.outputs["Color"], sep.inputs[0])
            nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"]); nt.links.new(sep.outputs[2], bsdf.inputs["Metallic"])
            nm = nt.nodes.new("ShaderNodeTexImage"); nm.image = tex("T_%s_N" % names[m.name])
            nm.image.colorspace_settings.name = "Non-Color"
            nmap = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nm.outputs["Color"], nmap.inputs["Color"])
            nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
        elif m.name in flat:
            bsdf.inputs["Base Color"].default_value = (*flat[m.name], 1); bsdf.inputs["Roughness"].default_value = 0.5
    sc = bpy.context.scene
    # the layout: two workstations side by side, a loose run of panels and posts, a worksurface and a pedestal
    def put(nm, x, y):
        o = bpy.data.objects[nm].copy(); sc.collection.objects.link(o); o.location = (x, y, 0.0); o.hide_render = False
    for o in objs:
        o.hide_render = True
    put("SM_CubicleWorkstation", 0.0, 0.0)
    put("SM_CubicleWorkstation", 1.56, 0.0)
    for nm, x in (("SM_CubiclePost", 3.4), ("SM_CubiclePanel_150", 3.43), ("SM_CubiclePost", 4.96),
                  ("SM_CubiclePanel_90", 4.99), ("SM_CubiclePost", 5.92)):
        put(nm, x, 0.78)
    put("SM_CubicleWorksurface_150", 3.43, 0.75)
    put("SM_CubiclePedestal", 5.3, 0.2)
    fl = bpy.data.meshes.new("floor"); fo = bpy.data.objects.new("floor", fl); sc.collection.objects.link(fo)
    bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-4, -6, 0), (9, -6, 0), (9, 4, 0), (-4, 4, 0))]); bm.to_mesh(fl); bm.free()
    fm = bpy.data.materials.new("floormat"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.3, 0.27, 1)
    fl.materials.append(fm)
    sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.device = "CPU"
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.0
    so = bpy.data.objects.new("sun", sun); so.rotation_euler = (math.radians(45), 0, math.radians(-35)); sc.collection.objects.link(so)
    cam = bpy.data.cameras.new("cam"); cam.lens = 28
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
    views = {"wide": ((2.4, -5.2, 2.6), (2.6, 0.2, 0.7)), "inside": ((0.2, -1.6, 1.65), (-0.2, 0.2, 0.75)),
             "detail": ((5.75, -0.55, 1.2), (5.25, 0.6, 0.6))}
    for v in [s for s in args if s in views] or ["wide"]:
        loc, tgt = views[v]
        co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, "preview_%s.png" % v)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", v)
print("DONE")
