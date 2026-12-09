"""Claude-made Filipino household and street props, scripted in Blender (no Tripo). Each prop is SM_<Name>.fbx (lids as
SM_<Name>_Lid.fbx on the same pivot). Pivot on the floor / the prop's base, centred; a front, where there is one, faces -Y
in Blender (= +Y in UE).
Material slots are named after the shared texture families in cm_textures.py plus an instance (Plastic_Blue, Clay, Tin,
Liquid_Oil ...); the UE import maps slot "X" to MI_CM_X. UVs are world scale, 0.5 m per UV unit.
Vertex colour R: 1 clean, 0 sooted / charred / grimed; the master material darkens by it.
Run: blender --background --factory-startup --python cm_props.py -- <out dir> [only=Name,Name] [render]"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, noise

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
ONLY = next((a[5:].split(",") for a in args if a.startswith("only=")), None)
U = 0.5                              # metres per UV unit
rnd = random.Random(7)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_common"))
import cm_edges                      # noqa: E402  rounded edges (Claude-Rules section 9)

# edge radius by material family (the slot name's first word), cm_edges sizes. 0 = stays sharp. Only box-built and
# face-built parts round: lathed and tube parts have their roundness drawn into the profile already.
ROUND = {"Plastic": 0.003, "Steel": 0.002, "Iron": 0.002, "Tin": 0.001, "Clay": 0.003, "Wood": 0.003,
         "Grating": 0.0, "Liquid": 0.0, "Banig": 0.0, "BanigRolled": 0.0}


def radius(slot):
    return ROUND.get(slot.split("_")[0], 0.002)


def nz(p, scale=8.0):
    return noise.noise(Vector(p) * scale)          # about -1..1


class Mesh:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.col = self.bm.loops.layers.color.new("Col")
        self.slots = []
        self.soot = lambda co: 0.0          # 0..1 at a point
        # parts: each primitive call is one; verts made straight on the bmesh (prisms, gratings) form "free" parts
        self.grp, self.gid, self.kinds, self._n = self.bm.verts.layers.int.new("part"), 0, {}, 0

    def _close(self, kind):
        """Tag the verts made since the last call as one part of this kind (box, lathe, tube, disk, free)."""
        self.bm.verts.ensure_lookup_table()
        n = len(self.bm.verts)
        if n > self._n:
            self.gid += 1; self.kinds[self.gid] = kind
            for i in range(self._n, n):
                self.bm.verts[i][self.grp] = self.gid
            self._n = n

    def slot(self, name):
        if name not in self.slots: self.slots.append(name)
        return self.slots.index(name)

    def face(self, vs, slot, uvs, smooth=True):
        f = self.bm.faces.new(vs)
        f.material_index = self.slot(slot); f.smooth = smooth
        for l, uv in zip(f.loops, uvs): l[self.uv].uv = uv
        return f

    # --- lathe: profile [(r, z)], revolved; r = 0 points collapse to the axis
    def lathe(self, prof, slot, seg=40, rref=None, x0=0.0, y0=0.0, perturb=None):
        self._close("free")
        rref = rref or max(r for r, z in prof)
        circ = 2 * math.pi * rref
        s = [0.0]
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            s.append(s[-1] + math.hypot(r1 - r0, z1 - z0))
        rings = []
        for (r, z) in prof:
            if r < 1e-6:
                v = self.bm.verts.new((x0, y0, z)); rings.append([v] * seg)
            else:
                ring = []
                for k in range(seg):
                    a = 2 * math.pi * k / seg
                    rr = r * (1 + (perturb((math.cos(a), math.sin(a), z)) if perturb else 0))
                    ring.append(self.bm.verts.new((x0 + rr * math.cos(a), y0 + rr * math.sin(a), z)))
                rings.append(ring)
        for i in range(len(prof) - 1):
            for k in range(seg):
                k1 = (k + 1) % seg
                a, b, c_, d = rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]
                uvs = [(k / seg * circ / U, s[i] / U), ((k + 1) / seg * circ / U, s[i] / U),
                       ((k + 1) / seg * circ / U, s[i + 1] / U), (k / seg * circ / U, s[i + 1] / U)]
                vs, us = [], []
                for v, uv in zip((a, b, c_, d), uvs):
                    if v not in vs: vs.append(v); us.append(uv)
                if len(vs) >= 3:
                    self.face(vs, slot, us)
        self._close("lathe")

    # --- tube along a polyline
    def tube(self, pts, r, slot, sides=8, caps=True):
        self._close("free")
        pts = [Vector(p) for p in pts]
        tang = [((pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()) for i in range(len(pts))]
        up = Vector((0, 0, 1)) if abs(tang[0].z) < 0.9 else Vector((1, 0, 0))
        side = tang[0].cross(up).normalized()
        rings, s = [], 0.0
        for i, (p, t) in enumerate(zip(pts, tang)):
            side = (side - t * side.dot(t)).normalized(); nrm = t.cross(side)
            if i: s += (pts[i] - pts[i - 1]).length
            rings.append(([self.bm.verts.new(p + (side * math.cos(a) + nrm * math.sin(a)) * r)
                           for a in [2 * math.pi * k / sides for k in range(sides)]], s))
        circ = 2 * math.pi * r
        for (r0, s0), (r1, s1) in zip(rings, rings[1:]):
            for k in range(sides):
                k1 = (k + 1) % sides
                self.face([r0[k], r0[k1], r1[k1], r1[k]], slot,
                          [(s0 / U, k / sides * circ / U), (s0 / U, (k + 1) / sides * circ / U),
                           (s1 / U, (k + 1) / sides * circ / U), (s1 / U, k / sides * circ / U)])
        if caps:
            self.face(list(reversed(rings[0][0])), slot, [(0, 0)] * sides, smooth=False)
            self.face(rings[-1][0], slot, [(0, 0)] * sides, smooth=False)
        self._close("tube")

    # --- box from 8 corners (or axis-aligned), planar UVs
    def box(self, lo, hi, slot, rot=None, origin=(0, 0, 0), grain=0):
        self._close("free")
        x0, y0, z0 = lo; x1, y1, z1 = hi
        C = [Vector(v) for v in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                 (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
        if rot is not None:
            C = [rot @ v for v in C]
        C = [v + Vector(origin) for v in C]
        vs = [self.bm.verts.new(v) for v in C]
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            f = self.bm.faces.new([vs[i] for i in q]); f.material_index = self.slot(slot); f.smooth = False
            f.normal_update(); n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i])); rest = [i for i in range(3) if i != ax]
            if grain in rest: rest = [grain] + [i for i in rest if i != grain]
            for l in f.loops: l[self.uv].uv = (l.vert.co[rest[0]] / U, l.vert.co[rest[1]] / U)
        self._close("box")

    def disk(self, r, z, slot, seg=32, x0=0.0, y0=0.0, up=True):
        self._close("free")
        c = self.bm.verts.new((x0, y0, z))
        ring = [self.bm.verts.new((x0 + r * math.cos(2 * math.pi * k / seg), y0 + r * math.sin(2 * math.pi * k / seg), z))
                for k in range(seg)]
        for k in range(seg):
            vs = [c, ring[k], ring[(k + 1) % seg]] if up else [c, ring[(k + 1) % seg], ring[k]]
            self.face(vs, slot, [((v.co.x) / U, (v.co.y) / U) for v in vs], smooth=False)
        self._close("disk")

    def finish(self, solidify=None, weld=True, bevel=None, soft=True, keep=None):
        """soft: rounded edges through cm_edges (box and free parts, radius by slot family; keep(edge) -> True stays
        square). Off for solidified sheets and for the legacy bevel=(width, segments) path (the plastic drawer, whose
        8 mm all-edge rounding the user approved)."""
        self._close("free")
        bm = self.bm
        top = 0.0
        self.rounded = 0
        if weld and soft and not solidify and not bevel:
            cm_edges.weld(bm, eps=1e-6)
            kinds, grp = self.kinds, self.grp
            hard = lambda e: kinds.get(e.verts[0][grp]) not in ("box", "free") or kinds.get(e.verts[1][grp]) not in ("box", "free") \
                or (keep is not None and keep(e))
            top, self.rounded = cm_edges.mark(bm, {i: radius(s) for i, s in enumerate(self.slots)}, keep=hard)
        elif weld:
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bm.normal_update()
        self.flipped = cm_edges.flipped(bm)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me); bm.free()
        me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(40)
        for s in self.slots:
            me.materials.append(bpy.data.materials.get(s) or bpy.data.materials.new(s))
        o = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(o)
        if solidify:
            for x in bpy.context.scene.objects: x.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o
            m = o.modifiers.new("S", "SOLIDIFY"); m.thickness = solidify; m.offset = -1; m.use_even_offset = True
            bpy.ops.object.modifier_apply(modifier="S")
        if bevel:                                     # (width, segments): rounded moulded edges on box builds
            for x in bpy.context.scene.objects: x.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o
            m = o.modifiers.new("B", "BEVEL"); m.width = bevel[0]; m.segments = bevel[1]
            m.limit_method = 'ANGLE'; m.angle_limit = math.radians(40); m.harden_normals = True
            bpy.ops.object.modifier_apply(modifier="B")
        if top > 0:                                   # small radii: one segment, a chamfer the hardened normals shade round
            cm_edges.apply_bevel(o, top, 1 if top <= 0.002 else 2)
        elif weld and soft and not solidify and not bevel:
            cm_edges.clean(o.data)                     # the weld merged flat faces into n-gons: triangulate them
        # vertex colour from the soot field, written after any solidify
        me = o.data
        ca = me.color_attributes.get("Col") or me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
        for poly in me.polygons:
            for li in poly.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                v = 1.0 - max(0.0, min(1.0, self.soot(co)))
                ca.data[li].color = (v, v, v, 1.0)
        me.update()                                   # or the depsgraph (render, FBX export) keeps the old colours
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        print("%s tris %d dims %s slots %s rounded %d FLIPPED %d" % (self.name, tris, tuple(round(d, 3) for d in o.dimensions), self.slots, self.rounded, self.flipped))
        return o


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


# ===================================================================== props
def batya():
    m = Mesh("SM_Batya")
    prof = [(0, 0), (0.205, 0), (0.215, 0.006), (0.218, 0.012), (0.296, 0.235), (0.302, 0.243), (0.312, 0.248),
            (0.316, 0.256), (0.31, 0.263), (0.3, 0.262), (0.294, 0.252), (0.214, 0.016), (0.2, 0.012), (0, 0.012)]
    m.lathe(prof, "Plastic_Blue", seg=56)
    for sx in (-1, 1):                                 # moulded grip tabs under the rim
        m.box((-0.035, -0.045, -0.006), (0.035, 0.0, 0.006), "Plastic_Blue",
              rot=Matrix.Rotation(sx * math.pi / 2, 3, 'Z'), origin=(sx * 0.312, 0, 0.25))
    m.soot = lambda co: 0.35 * smoothstep(0.05, 0.0, co.z) + 0.15 * max(0, nz(co, 6))
    return [m.finish()]


def banga():
    m = Mesh("SM_Banga")
    prof = [(0, 0), (0.11, 0), (0.125, 0.006), (0.2, 0.07), (0.262, 0.18), (0.27, 0.25), (0.255, 0.33), (0.2, 0.42),
            (0.13, 0.48), (0.098, 0.505), (0.094, 0.525), (0.106, 0.545), (0.122, 0.556), (0.124, 0.564), (0.114, 0.566),
            (0.098, 0.552), (0.082, 0.53), (0.08, 0.5), (0.1, 0.46)]
    m.lathe(prof, "Clay", seg=48, perturb=lambda p: 0.012 * nz(p, 3))
    m.disk(0.098, 0.47, "Liquid_Water", seg=48)        # water inside, a hand below the neck
    m.soot = lambda co: 0.55 * smoothstep(0.12, 0.0, co.z) * (0.6 + 0.4 * nz(co, 7)) + 0.25 * smoothstep(0.3, 0.0, co.z) * max(0, nz(co, 4))
    return [m.finish()]


def palayok():
    m = Mesh("SM_Palayok")
    prof = [(0, 0), (0.05, 0.002), (0.1, 0.018), (0.135, 0.05), (0.152, 0.09), (0.15, 0.125), (0.138, 0.15), (0.124, 0.163),
            (0.122, 0.17), (0.13, 0.18), (0.136, 0.184), (0.134, 0.19), (0.124, 0.19), (0.116, 0.178), (0.116, 0.165),
            (0.13, 0.145), (0.143, 0.1), (0.128, 0.05), (0.09, 0.02), (0, 0.009)]
    m.lathe(prof, "Clay", seg=44, perturb=lambda p: 0.01 * nz(p, 3))
    m.soot = lambda co: smoothstep(0.17 + 0.025 * nz(co, 6), 0.07, co.z) * (0.85 + 0.15 * nz(co, 9)) * (1 if math.hypot(co.x, co.y) > 0.12 or co.z < 0.03 else 0.2)
    lid = Mesh("SM_Palayok_Lid")
    lp = [(0, 0.238), (0.018, 0.238), (0.022, 0.232), (0.02, 0.222), (0.03, 0.218), (0.08, 0.205), (0.12, 0.193),
          (0.138, 0.188), (0.14, 0.184), (0.128, 0.186), (0.115, 0.19), (0.07, 0.2), (0.02, 0.208), (0, 0.209)]
    lid.lathe(lp, "Clay", seg=44, perturb=lambda p: 0.008 * nz(p, 3))
    lid.soot = lambda co: 0.3 * max(0, nz(co, 5))
    return [m.finish(), lid.finish()]


def kaldero():
    m = Mesh("SM_Kaldero")
    dent = lambda p: 0.012 * max(0, nz(p, 5) - 0.3) * -1
    prof = [(0, 0), (0.13, 0), (0.138, 0.004), (0.14, 0.012), (0.14, 0.15), (0.144, 0.153), (0.146, 0.157), (0.142, 0.158),
            (0.137, 0.153), (0.137, 0.013), (0.13, 0.004), (0, 0.004)]
    m.lathe(prof, "Alu", seg=48, perturb=dent)
    for sx in (-1, 1):                                   # riveted loop handles
        x = sx * 0.14
        m.tube([(x, -0.04, 0.13), (x + sx * 0.03, -0.035, 0.133), (x + sx * 0.04, 0, 0.134), (x + sx * 0.03, 0.035, 0.133),
                (x, 0.04, 0.13)], 0.005, "Alu", 8)
        for y in (-0.04, 0.04):
            m.tube([(x, y, 0.13), (x + sx * 0.006, y, 0.13)], 0.007, "Alu", 8)
    m.soot = lambda co: smoothstep(0.05, 0.0, co.z) * (0.85 + 0.15 * nz(co, 9)) if math.hypot(co.x, co.y) > 0.13 or co.z < 0.002 else 0.0
    lid = Mesh("SM_Kaldero_Lid")
    lp = [(0, 0.171), (0.06, 0.168), (0.12, 0.161), (0.146, 0.156), (0.148, 0.153), (0.144, 0.152), (0.12, 0.158),
          (0.06, 0.165), (0, 0.168)]
    lid.lathe(lp, "Alu", seg=48, perturb=dent)
    lid.lathe([(0, 0.196), (0.014, 0.196), (0.016, 0.19), (0.008, 0.184), (0.007, 0.171)], "Iron", seg=16)   # knob
    return [m.finish(), lid.finish()]


def wok(name, R, depth, handles="loop", oil=None):
    m = Mesh(name)
    n = 12
    outer = [(R * math.sin(math.pi / 2 * i / n), depth * (1 - math.cos(math.pi / 2 * i / n))) for i in range(n + 1)]
    outer = [(r, z) for r, z in outer]
    t = 0.003
    prof = [(0, 0)] + outer[1:] + [(R + 0.002, depth + 0.002), (R - t, depth)] + \
           [(max(0, r - t), z + t) for r, z in reversed(outer[1:-1])] + [(0, t)]
    m.lathe(prof, "Iron", seg=48, rref=R * 0.7)
    zh = depth - 0.012
    for sx in (-1, 1):
        x = sx * (R - 0.004)
        m.tube([(x, -0.035, zh), (x + sx * 0.03, -0.03, zh + 0.006), (x + sx * 0.042, 0, zh + 0.008),
                (x + sx * 0.03, 0.03, zh + 0.006), (x, 0.035, zh)], 0.006, "Iron", 8)
    if oil:
        zo = oil
        ro = R * math.sin(math.acos(1 - zo / depth)) - t
        m.disk(ro, zo + t, "Liquid_Oil", seg=48)
    m.soot = lambda co: (smoothstep(depth * 0.9, 0.0, co.z) * 0.9 if co.z < depth - 0.001 and
                         math.hypot(co.x, co.y) > 0.001 + R * math.sin(math.acos(max(-1, min(1, 1 - co.z / depth)))) - 0.0015
                         else 0.25 * max(0, nz(co, 6)))
    return m


def kawali():
    return [wok("SM_Kawali", 0.18, 0.085).finish()]


def fishball_wok():
    return [wok("SM_FishballWok", 0.21, 0.10, oil=0.03).finish()]


def clay_kalan():
    m = Mesh("SM_ClayKalan")
    prof = [(0, 0), (0.15, 0), (0.165, 0.01), (0.175, 0.06), (0.176, 0.14), (0.168, 0.2), (0.158, 0.23), (0.16, 0.245),
            (0.152, 0.252), (0.125, 0.25), (0.118, 0.24), (0.12, 0.2), (0.128, 0.14), (0.124, 0.08), (0.112, 0.055), (0, 0.05)]
    m.lathe(prof, "Clay", seg=48, perturb=lambda p: 0.012 * nz(p, 3))
    o = m.finish(weld=True)
    # cut the stoking mouth in the front (-Y): an arch-topped cutter, boolean
    cut = bpy.data.meshes.new("cut"); bm = bmesh.new()
    arch = [(-0.075, 0.035), (0.075, 0.035)] + [(0.075 * math.cos(t), 0.12 + 0.065 * math.sin(t))
                                                for t in [math.pi * i / 10 for i in range(11)]]
    front = [bm.verts.new((x, -0.3, z)) for x, z in arch]; back = [bm.verts.new((x, 0.0, z)) for x, z in arch]
    bm.faces.new(front); bm.faces.new(list(reversed(back)))
    for i in range(len(arch)):
        j = (i + 1) % len(arch); bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(cut); bm.free()
    co = bpy.data.objects.new("cut", cut); bpy.context.scene.collection.objects.link(co)
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    b = o.modifiers.new("B", "BOOLEAN"); b.operation = "DIFFERENCE"; b.object = co; b.solver = "EXACT"
    bpy.ops.object.modifier_apply(modifier="B")
    bpy.data.objects.remove(co)
    rests = Mesh("SM_ClayKalan_rests")                     # three clay lumps on the rim, added after the cut
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        rests.lathe([(0, 0.283), (0.012, 0.281), (0.022, 0.27), (0.027, 0.252), (0.028, 0.242)], "Clay", seg=14,
                    x0=0.138 * math.cos(a), y0=0.138 * math.sin(a), perturb=lambda p: 0.08 * nz(p, 30))
    ro = rests.finish()
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True); ro.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    # soot round the mouth and the rim, written after the cut
    me = o.data; ca = me.color_attributes["Col"]
    for poly in me.polygons:
        for li in poly.loop_indices:
            p = me.vertices[me.loops[li].vertex_index].co
            mouth = smoothstep(0.21, 0.08, math.hypot(p.x, (p.z - 0.1) * 1.1)) * smoothstep(0.0, -0.1, p.y)
            plume = smoothstep(0.12, 0.03, abs(p.x) - (p.z - 0.15) * 0.4) * smoothstep(0.12, 0.2, p.z) * smoothstep(0.0, -0.1, p.y)
            mouth = max(mouth, plume * 0.85)                 # smoke climbs the front from the mouth to the rim
            rim = smoothstep(0.2, 0.26, p.z) * 0.9
            inside = 0.9 if math.hypot(p.x, p.y) < 0.13 and p.z < 0.245 else 0.0
            s = max(mouth * (0.7 + 0.3 * nz(p, 8)), rim * (0.6 + 0.4 * nz(p, 6)), inside)
            v = 1 - max(0, min(1, s)); ca.data[li].color = (v, v, v, 1)
    me.update()
    print("SM_ClayKalan after cut tris", sum(len(pp.vertices) - 2 for pp in me.polygons))
    return [o]


def gasera():
    m = Mesh("SM_Gasera")
    prof = [(0, 0), (0.038, 0), (0.041, 0.003), (0.041, 0.006), (0.039, 0.009), (0.04, 0.05), (0.039, 0.093),
            (0.041, 0.096), (0.041, 0.1), (0.037, 0.102), (0.012, 0.106), (0.007, 0.106)]
    m.lathe(prof, "Tin", seg=32)
    m.tube([(0, 0, 0.104), (0, 0, 0.15)], 0.006, "Tin", 10)               # burner tube
    m.tube([(0, 0, 0.15), (0, 0, 0.162)], 0.0045, "Iron", 8)              # charred wick
    m.tube([(0.043 * math.cos(math.pi * i / 16), 0, 0.092 + 0.07 * math.sin(math.pi * i / 16)) for i in range(17)],
           0.0012, "Tin", 6)                                              # wire bail
    m.soot = lambda co: max(smoothstep(0.085, 0.15, co.z), 0.3 * smoothstep(0.06, 0.1, co.z)) * (0.75 + 0.25 * nz(co, 10))
    return [m.finish()]


def pandakot():
    m = Mesh("SM_Pandakot")
    W, Dp, Hb = 0.25, 0.21, 0.09
    bm = m.bm
    def q(pts, slot="Tin"):
        vs = [bm.verts.new(p) for p in pts]; f = bm.faces.new(vs); f.material_index = m.slot(slot); f.smooth = False
        f.normal_update(); n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); r = [i for i in range(3) if i != ax]
        for l in f.loops: l[m.uv].uv = (l.vert.co[r[0]] / U, l.vert.co[r[1]] / U)
    lip = -Dp
    q([(-W / 2, lip, 0.002), (W / 2, lip, 0.002), (W / 2, 0, 0.004), (-W / 2, 0, 0.004)])          # floor, front edge on the ground
    q([(-W / 2, 0, 0.004), (W / 2, 0, 0.004), (W / 2, 0.01, Hb), (-W / 2, 0.01, Hb)])              # back wall
    for sx in (-1, 1):
        x = sx * W / 2
        pts = [(x, lip, 0.002), (x, 0, 0.004), (x, 0.01, Hb), (x, -0.05, Hb * 0.7)]
        q(pts if sx < 0 else list(reversed(pts)))                    # inward, like the floor and back (was flipped to 2026-12-06)
    o = m.finish(solidify=0.0012)
    h = Mesh("SM_Pandakot_h")                                                                      # stick handle, nailed on
    rot = Matrix.Rotation(math.radians(-62), 3, 'X')
    h.box((-0.013, -0.013, 0.0), (0.013, 0.013, 0.42), "Wood", rot=rot, origin=(0, 0.002, 0.03), grain=2)
    h.tube([(0, -0.004, 0.06), (0, 0.02, 0.06)], 0.0025, "Iron", 6)
    ho = h.finish()
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True); ho.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    return [o]


def squeeze_bottle():
    m = Mesh("SM_SqueezeBottle")
    prof = [(0, 0), (0.028, 0), (0.031, 0.004), (0.031, 0.125), (0.026, 0.142), (0.014, 0.15)]
    m.lathe(prof, "Plastic_Red", seg=28)
    cap = [(0.0145, 0.148), (0.016, 0.15), (0.016, 0.166), (0.012, 0.17), (0.005, 0.2), (0.002, 0.205), (0, 0.205)]
    m.lathe(cap, "Plastic_White", seg=20)
    m.soot = lambda co: 0.5 * smoothstep(0.14, 0.17, co.z) * max(0, nz(co, 20) + 0.2) + 0.25 * max(0, nz(co, 9) - 0.2)
    return [m.finish()]


def sauce_tub():
    m = Mesh("SM_SauceTub")
    prof = [(0, 0), (0.06, 0), (0.063, 0.004), (0.075, 0.068), (0.079, 0.07), (0.077, 0.074), (0.072, 0.07), (0.06, 0.006), (0, 0.004)]
    m.lathe(prof, "Plastic_White", seg=36)
    m.disk(0.068, 0.05, "Liquid_Vinegar", seg=36)
    # small ladle leaning on the rim
    lad = [(0, 0), (0.018, 0.004), (0.026, 0.014), (0.028, 0.022), (0.026, 0.022), (0.024, 0.015), (0.016, 0.006), (0, 0.003)]
    lm = Mesh("ladle"); lm.lathe(lad, "Alu", seg=20)
    lm.tube([(0.027, 0, 0.02), (0.06, 0, 0.05), (0.13, 0, 0.11)], 0.003, "Alu", 6)
    lo = lm.finish()
    lo.matrix_world = Matrix.Translation((-0.025, 0.0, 0.025)) @ Matrix.Rotation(math.radians(-10), 4, 'Y')
    o = m.finish()
    for x in bpy.context.scene.objects: x.select_set(False)
    lo.select_set(True); bpy.context.view_layer.objects.active = lo
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    return [o]


def skewer_cup():
    m = Mesh("SM_SkewerCup")
    prof = [(0, 0), (0.026, 0), (0.028, 0.003), (0.036, 0.115), (0.038, 0.118), (0.036, 0.12), (0.033, 0.117), (0.025, 0.004), (0, 0.003)]
    m.lathe(prof, "Plastic_Green", seg=28)
    r = random.Random(3)
    for i in range(36):
        a = r.uniform(0, 2 * math.pi); d = math.sqrt(r.uniform(0, 1)) * 0.022
        bx, by = d * math.cos(a), d * math.sin(a)
        lean = Vector((bx, by, 0)) * 1.6 + Vector((r.uniform(-0.01, 0.01), r.uniform(-0.01, 0.01), 0))
        top = Vector((bx, by, 0.004)) + Vector((lean.x, lean.y, 0.24 + r.uniform(-0.03, 0.02)))
        m.tube([(bx, by, 0.004), tuple(top)], 0.0015, "Wood", 4, caps=False)
    m.soot = lambda co: 0.4 * smoothstep(0.0, 0.06, -co.z + 0.06) * max(0, nz(co, 8))
    return [m.finish()]


def bilao():
    m = Mesh("SM_Bilao")
    R, dep = 0.25, 0.025
    n = 10
    prof = [(R * i / n, dep * (i / n) ** 2) for i in range(n + 1)]
    # woven tray, planar UV so the weave stays square
    seg = 48
    bm = m.bm
    rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z))] * seg)
        else: rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for i in range(n):
        for k in range(seg):
            k1 = (k + 1) % seg
            vs = []
            for v in (rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]):
                if v not in vs: vs.append(v)
            m.face(vs, "Weave", [(v.co.x / U, v.co.y / U) for v in vs])
    o = m.finish(solidify=0.004)
    rim = Mesh("SM_Bilao_rim")
    rp = [(R - 0.006, dep - 0.004), (R + 0.006, dep - 0.004), (R + 0.008, dep + 0.008), (R + 0.002, dep + 0.014),
          (R - 0.008, dep + 0.01), (R - 0.008, dep - 0.004)]
    rim.lathe(rp + [rp[0]], "Wood", seg=64)
    for k in range(10):                                         # rattan lashings round the hoop
        a = 2 * math.pi * k / 10 + 0.2
        c = Vector((R * math.cos(a), R * math.sin(a), dep + 0.004))
        t = Vector((-math.sin(a), math.cos(a), 0)) * 0.012
        rim.tube([tuple(c - t), tuple(c + t)], 0.0125, "Wood", 8)
    ro = rim.finish()
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True); ro.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    return [o]


def banig_rolled():
    m = Mesh("SM_BanigRolled")
    L, turns, r0, r1, seg = 1.0, 4.5, 0.025, 0.07, 22
    bm = m.bm
    npts = int(turns * seg)
    pts, s = [], 0.0
    for i in range(npts + 1):
        t = i / npts
        a = 2 * math.pi * turns * t
        r = r0 + (r1 - r0) * t
        pts.append((r * math.cos(a), r * math.sin(a) + 0.0, r1 + r * math.sin(a) * 0 + 0))
    # spiral in the YZ plane, extruded along X
    prev = None
    for i in range(npts + 1):
        t = i / npts; a = 2 * math.pi * turns * t; r = r0 + (r1 - r0) * t
        y, z = r * math.cos(a), r1 + r * math.sin(a)
        if prev:
            seg_len = math.hypot(y - prev[0], z - prev[1])
            vs = [bm.verts.new((-L / 2, prev[0], prev[1])), bm.verts.new((L / 2, prev[0], prev[1])),
                  bm.verts.new((L / 2, y, z)), bm.verts.new((-L / 2, y, z))]
            uvs = [(0, s / U), (L / U, s / U), (L / U, (s + seg_len) / U), (0, (s + seg_len) / U)]
            m.face(vs, "Banig", uvs)
            s += seg_len
        prev = (y, z)
    o = m.finish(solidify=0.003)
    tie = Mesh("SM_BanigRolled_tie")
    for x in (-0.3, 0.32):
        ring = [(x, (r1 + 0.004) * math.cos(2 * math.pi * k / 20), r1 + (r1 + 0.004) * math.sin(2 * math.pi * k / 20)) for k in range(21)]
        tie.tube(ring, 0.0025, "Plastic_Red", 6, caps=False)
    to = tie.finish()
    for xo in bpy.context.scene.objects: xo.select_set(False)
    o.select_set(True); to.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    return [o]


def ihaw_grill():
    m = Mesh("SM_IhawGrill")
    L, R, H = 0.85, 0.28, 0.72                       # drum length, radius, rim height
    zc = H                                           # drum axis at the rim height: the lower half is the firebox
    seg = 20
    bm = m.bm
    # half drum shell (lower half), open on top, along X
    arc = [(R * math.cos(math.pi + math.pi * i / seg), R * math.sin(math.pi + math.pi * i / seg)) for i in range(seg + 1)]
    s = 0.0
    for i in range(seg):
        (y0, z0), (y1, z1) = arc[i], arc[i + 1]
        dl = math.hypot(y1 - y0, z1 - z0)
        vs = [bm.verts.new((-L / 2, y0, zc + z0)), bm.verts.new((-L / 2, y1, zc + z1)),
              bm.verts.new((L / 2, y1, zc + z1)), bm.verts.new((L / 2, y0, zc + z0))]
        m.face(vs, "Tin", [(s / U, 0), ((s + dl) / U, 0), ((s + dl) / U, L / U), (s / U, L / U)])
        s += dl
    for x, rev in ((-L / 2, True), (L / 2, False)):             # half-disc ends
        c = bm.verts.new((x, 0, zc))
        ring = [bm.verts.new((x, y, zc + z)) for y, z in arc]
        for i in range(seg):
            vs = [c, ring[i], ring[i + 1]] if not rev else [c, ring[i + 1], ring[i]]
            m.face(vs, "Tin", [(v.co.y / U, v.co.z / U) for v in vs], smooth=False)
    shell = m.finish(solidify=0.0015)
    f = Mesh("SM_IhawGrill_frame")
    # legs (angle iron as thin boxes), splayed slightly; a stretcher each side
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (L / 2 - 0.06), sy * (R * 0.72)
            f.tube([(x + sx * 0.03, y + sy * 0.04, 0.0), (x, y, zc - R * 0.69)], 0.012, "Iron", 4)
        f.tube([(sx * (L / 2 - 0.045), -R * 0.75, 0.18), (sx * (L / 2 - 0.045), R * 0.75, 0.18)], 0.008, "Iron", 4)
    f.tube([(-L / 2 + 0.06, R * 0.76, 0.18), (L / 2 - 0.06, R * 0.76, 0.18)], 0.008, "Iron", 4)
    # rolled rim bars along the cut edge
    for sy in (-1, 1):
        f.tube([(-L / 2, sy * R, zc), (L / 2, sy * R, zc)], 0.006, "Iron", 6)
    # grate: rods along X every 2.5 cm, three cross bars
    gw = R * 0.98
    for i in range(int(2 * gw / 0.025) + 1):
        y = -gw + i * 0.025
        f.tube([(-L / 2 + 0.02, y, zc + 0.01), (L / 2 - 0.02, y, zc + 0.01)], 0.002, "Iron", 4, caps=False)
    for x in (-L / 2 + 0.03, 0, L / 2 - 0.03):
        f.tube([(x, -gw, zc + 0.006), (x, gw, zc + 0.006)], 0.004, "Iron", 4)
    # ash bed and a few coals
    ash = R * 0.55
    f.box((-L / 2 + 0.01, -ash, zc - R * 0.6), (L / 2 - 0.01, ash, zc - R * 0.6 + 0.004), "Liquid_Ash")
    r = random.Random(9)
    for _ in range(16):
        x, y = r.uniform(-L / 2 + 0.08, L / 2 - 0.08), r.uniform(-ash * 0.8, ash * 0.8)
        sz = r.uniform(0.012, 0.025)
        f.box((-sz, -sz * 0.8, 0), (sz, sz * 0.8, sz * 0.9), "Liquid_Coal",
              rot=Matrix.Rotation(r.uniform(0, 6.3), 3, 'Z'), origin=(x, y, zc - R * 0.6 + 0.003))
    fo = f.finish()
    for x in bpy.context.scene.objects: x.select_set(False)
    shell.select_set(True); fo.select_set(True); bpy.context.view_layer.objects.active = shell
    bpy.ops.object.join()
    # soot: the drum inside and its rim
    me = shell.data; ca = me.color_attributes["Col"]
    for poly in me.polygons:
        for li in poly.loop_indices:
            p = me.vertices[me.loops[li].vertex_index].co
            inside = math.hypot(p.y, p.z - zc) < R - 0.0007 and p.z < zc
            sv = 0.95 if inside else (0.6 * smoothstep(zc - 0.12, zc, p.z) * (0.6 + 0.4 * nz(p, 6)))
            if p.z < zc - R - 0.01: sv = 0.15 * max(0, nz(p, 5))
            v = 1 - sv; ca.data[li].color = (v, v, v, 1)
    me.update()
    return [shell]


def ucx_box(name, lo, hi):
    """UCX_<name>: a convex box hull exported with the mesh (UE keeps it with auto_generate_collision on)."""
    me = bpy.data.meshes.new("UCX_" + name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector([lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("UCX_" + name, me); bpy.context.scene.collection.objects.link(o)
    o.hide_render = True
    return o


def ucx_hull(name, pts):
    """UCX_<name>: the convex hull of the points, exported with the mesh. A mesh with several hulls names them
    <mesh>_00, <mesh>_01 ... (UE's UCX_<Mesh>_## convention); the export picks up all of them."""
    me = bpy.data.meshes.new("UCX_" + name); bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    bmesh.ops.convex_hull(bm, input=vs)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("UCX_" + name, me); bpy.context.scene.collection.objects.link(o)
    o.hide_render = True
    return o


def rounded_slab(m, x0, x1, y0, y1, z0, z1, r, rc, slot, seg=4, cseg=4):
    """A slab with its top edges rounded over (radius r) and its corners rounded in plan (radius rc); flat bottom.
    The rounding is smooth shaded, the flat top and bottom are not. UVs world scale, projected along each face's
    main axis like box()."""
    def ring(inset, z):
        rr = max(rc - inset, 0.002)
        pts = []
        for cx, cy, a0 in ((x1 - rc, y0 + rc, -90), (x1 - rc, y1 - rc, 0), (x0 + rc, y1 - rc, 90), (x0 + rc, y0 + rc, 180)):
            for k in range(cseg + 1):
                a = math.radians(a0 + 90 * k / cseg)
                pts.append(m.bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), z)))
        return pts                                     # counter-clockwise seen from above

    def uv(vs):
        n = (vs[1].co - vs[0].co).cross(vs[-1].co - vs[0].co)
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        return [(v.co[a] / U, v.co[b] / U) for v in vs]

    rings = [ring(0.0, z0)] + [ring(r * (1 - math.cos(math.pi / 2 * k / seg)), z1 - r + r * math.sin(math.pi / 2 * k / seg))
                               for k in range(seg + 1)]
    n = len(rings[0])
    for i in range(len(rings) - 1):
        for j in range(n):
            q = [rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j]]
            m.face(q, slot, uv(q), smooth=i > 0)
    m.face(rings[-1], slot, uv(rings[-1]), smooth=False)
    m.face(rings[0][::-1], slot, uv(rings[0][::-1]), smooth=False)


def bowed(m, x0, x1, z0, z1, yback, cx, hw, yc, ye, slot, n=10):
    """A closed block whose front face bows out: y = ye at x = cx +- hw, yc at cx, a parabola between. Built only over
    x0..x1 (a part of that front), so a front can be put together from pieces with a gap (the grip slot) between them.
    The front face is smooth shaded; UVs world scale like box()."""
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    yf = [yc + (ye - yc) * ((x - cx) / hw) ** 2 for x in xs]
    bm = m.bm
    F0 = [bm.verts.new((x, y, z0)) for x, y in zip(xs, yf)]
    F1 = [bm.verts.new((x, y, z1)) for x, y in zip(xs, yf)]
    B0 = [bm.verts.new((x, yback, z0)) for x in xs]
    B1 = [bm.verts.new((x, yback, z1)) for x in xs]
    uv_xz = lambda vs: [(v.co.x / U, v.co.z / U) for v in vs]
    uv_xy = lambda vs: [(v.co.x / U, v.co.y / U) for v in vs]
    uv_yz = lambda vs: [(v.co.y / U, v.co.z / U) for v in vs]
    for i in range(n):
        q = [F0[i], F0[i + 1], F1[i + 1], F1[i]]; m.face(q, slot, uv_xz(q), smooth=True)            # front
        q = [F1[i], F1[i + 1], B1[i + 1], B1[i]]; m.face(q, slot, uv_xy(q), smooth=False)           # top
        q = [B0[i], B0[i + 1], F0[i + 1], F0[i]]; m.face(q, slot, uv_xy(q), smooth=False)           # bottom
        q = [B1[i], B1[i + 1], B0[i + 1], B0[i]]; m.face(q, slot, uv_xz(q), smooth=False)           # back
    q = [F0[0], F1[0], B1[0], B0[0]]; m.face(q, slot, uv_yz(q), smooth=False)                      # ends
    q = [B0[-1], B1[-1], F1[-1], F0[-1]]; m.face(q, slot, uv_yz(q), smooth=False)


# Plastic drawer cabinet: shared measures (Blender, front -Y). After the user's photo, on the shape of Tripo's model of it.
PD_W, PD_D, PD_H = 0.283, 0.211, 1.06                  # half width, half depth, height
PD_BASE, PD_TOP, PD_GAP = 0.035, 1.03, 0.025           # drawer zone between base and top slab; rail between rows
PD_PITCH = (PD_TOP - PD_BASE) / 5
PD_ROWH = PD_PITCH - PD_GAP                            # every row the same height, so one big drawer mesh serves four
PD_YC, PD_YE, PD_YB = -PD_D + 0.003, -PD_D + 0.015, -PD_D + 0.043   # front: centre, ends, back face (4 cm deep)
PD_TRAY = 0.355                                        # tray depth behind the front
PD_SMALL = [(-PD_W + 0.008, -0.008), (0.008, PD_W - 0.008)]         # the two small fronts' spans
PD_BIG = (-PD_W + 0.008, PD_W - 0.008)


def pd_row(i):
    """Bottom and top of row i (0 = bottom, 4 = the small drawers)."""
    b = PD_BASE + i * PD_PITCH + PD_GAP / 2
    return b, b + PD_ROWH


def pd_frame(m, interior):
    """The cabinet without its drawers. interior: open bays (shelves, top-bay divider) for the openable body;
    without it the bays stay hidden behind the fronts and get nothing."""
    W, D, H, BASE, TOP, GAP, YB = PD_W, PD_D, PD_H, PD_BASE, PD_TOP, PD_GAP, PD_YB
    BODY, FIELD = "Plastic_Putty", "Basket_Putty"
    m.box((-W, -D + 0.008, 0.0), (W, D, BASE), BODY)                                          # base
    rounded_slab(m, -W - 0.002, W + 0.002, -D, D + 0.002, TOP, H, 0.012, 0.015, BODY)          # top slab, edges rounded over
    m.box((-W + 0.035, -D + 0.035, H - 0.001), (W - 0.035, D - 0.035, H + 0.0015), FIELD)     # its textured field
    m.box((-W + 0.008, D - 0.012, BASE - 0.004), (W - 0.008, D, TOP + 0.004), BODY)           # back
    lines = [PD_BASE + i * PD_PITCH for i in range(6)]
    for sx in (-1, 1):
        xo, xi = sx * W, sx * (W - 0.006)                       # outer face of posts and rails, recessed panel face
        lo, hi = min(xo, xi), max(xo, xi)
        m.box((min(xi, sx * (W - 0.03)), -D + 0.04, BASE - 0.004), (max(xi, sx * (W - 0.03)), D - 0.01, TOP + 0.004), FIELD)
        m.box((lo, PD_YE + 0.003, BASE - 0.004), (hi, YB + 0.05, TOP + 0.004), BODY)          # front post, up to the fronts
        m.box((lo, D - 0.035, BASE - 0.004), (hi, D, TOP + 0.004), BODY)                      # back post
        for z in lines[1:5]:                                                                  # side rails
            m.box((lo, YB + 0.05, z - GAP / 2), (hi, D - 0.035, z + GAP / 2), BODY)
    for i, z in enumerate(lines):                                                             # front rails
        z0, z1 = max(z - GAP / 2, BASE - 0.002), min(z + GAP / 2, TOP + 0.002)
        m.box((-W + 0.006, PD_YE + 0.002, z0), (W - 0.006, YB + 0.02, z1), BODY)
    if interior:
        for z in lines[1:5]:                                                                  # shelves between the bays
            m.box((-W + 0.03, YB + 0.02, z - 0.003), (W - 0.03, D - 0.012, z + 0.003), BODY)
        m.box((-0.004, YB + 0.005, lines[4]), (0.004, D - 0.012, TOP), BODY)                 # divider, small drawers' bay


def pd_front(m, x0, x1, b, t, small):
    """One drawer front over x0..x1, rows b..t: bowed 1.2 cm, a deep grip slot near the bottom, a lock if small."""
    FRONT, SLOT = "Basket_Teal", "Plastic_Teal"
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    s0, s1 = b + 0.009, b + 0.029                                   # the grip slot's band
    g0, g1 = x0 + 0.035, x1 - 0.035                                 # and its ends
    kw = dict(yback=PD_YB, cx=cx, hw=hw, yc=PD_YC, ye=PD_YE, slot=FRONT)
    bowed(m, x0, x1, s1, t, n=6, **kw)                              # above the slot
    bowed(m, x0, x1, b, s0, n=6, **kw)                              # below it
    bowed(m, x0, g0, s0 - 0.0005, s1 + 0.0005, n=2, **kw)           # the slot's two ends
    bowed(m, g1, x1, s0 - 0.0005, s1 + 0.0005, n=2, **kw)
    m.box((g0 - 0.001, PD_YB - 0.003, s0 - 0.001), (g1 + 0.001, PD_YB + 0.012, s1 + 0.001), SLOT)  # slot back
    if small:                                                       # key lock, top centre
        m.tube([(cx, PD_YC + 0.001, t - 0.03), (cx, PD_YC - 0.005, t - 0.03)], 0.011, "Alu_Brass", 14)


def pd_tray(m, cx, hw, b):
    """The open box behind a front: floor, sides, back; plain plastic."""
    T, S = 0.005, "Plastic_Teal"
    z0, z1, y0, y1 = b + 0.004, b + PD_ROWH - 0.012, PD_YB, PD_YB + PD_TRAY
    m.box((cx - hw, y0, z0), (cx + hw, y1, z0 + T), S)                                        # floor
    for sx in (-1, 1):
        m.box((cx + sx * hw - (T if sx > 0 else 0), y0, z0), (cx + sx * hw + (T if sx < 0 else 0), y1, z1), S)  # sides
    m.box((cx - hw, y1 - T, z0), (cx + hw, y1, z1), S)                                         # back


PD_SOOT = lambda co: 0.3 * smoothstep(0.1, 0.0, co.z) * (0.6 + 0.4 * nz(co, 6)) + 0.05 * max(0.0, nz(co, 4) - 0.45)


def plastic_drawer():
    """Free-standing stacked plastic drawer cabinet, the moulded kind every 2002 house had. After the user's photo
    (2026-12-06), rebuilt on the shape of Tripo's model of it ("the tripo3d is closer to the shape but the claude is
    cleaner"), every edge soft ("its smooth edges"): 57 x 43 x 106 cm, front -Y, no brand, no stickers.
    Five equal rows (two small drawers on top), fronts nearly the full width, 4 cm deep and bowed 1.2 cm, each with a deep
    finger slot near its bottom; grey rails between the rows; sides of posts, rails and recessed panels.
    Openable (user, 2026-12-06: "make it openable"):
      SM_PlasticDrawer             closed, one piece: dressing that is never opened
      SM_PlasticDrawer_Body        the cabinet with open bays
      SM_PlasticDrawer_DrawerBig   front + tray, rows 0-3; pivot at the front's back face, bottom, centre
      SM_PlasticDrawer_DrawerSmall front + tray, row 4 (two of them); same pivot
    A drawer slides out along -Y (UE +Y) from its row's pivot: x = 0 (big) or the small span's centre, y = PD_YB,
    z = pd_row(i)[0]. Slots: Plastic_Putty (frame), Basket_Putty (side panels, top field), Basket_Teal (fronts),
    Plastic_Teal (grip slots, trays), Alu_Brass (locks)."""
    W, D, H = PD_W, PD_D, PD_H
    out = []
    # closed
    m = Mesh("SM_PlasticDrawer")
    pd_frame(m, interior=False)
    for r in range(5):
        b, t = pd_row(r)
        for x0, x1 in (PD_SMALL if r == 4 else [PD_BIG]):
            pd_front(m, x0, x1, b, t, r == 4)
    m.soot = PD_SOOT
    out.append(m.finish(weld=False, bevel=(0.008, 2)))       # moulded plastic: every edge soft (user, 2026-12-06)
    ucx_box(out[-1].name, (-W - 0.002, -D, 0.0), (W + 0.002, D + 0.002, H + 0.002))
    # body
    m = Mesh("SM_PlasticDrawer_Body")
    pd_frame(m, interior=True)
    m.soot = PD_SOOT
    out.append(m.finish(weld=False, bevel=(0.008, 2)))
    ucx_box(out[-1].name, (-W - 0.002, PD_YB, 0.0), (W + 0.002, D + 0.002, H + 0.002))
    # drawers, built in place on row 0 / row 4, then moved so the pivot is the origin
    for name, (x0, x1), r, small, tray_hw in (("SM_PlasticDrawer_DrawerBig", PD_BIG, 0, False, 0.243),
                                               ("SM_PlasticDrawer_DrawerSmall", PD_SMALL[1], 4, True, 0.105)):
        b, t = pd_row(r)
        cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
        m = Mesh(name)
        pd_front(m, x0, x1, b, t, small)
        pd_tray(m, cx, tray_hw, b)
        bmesh.ops.translate(m.bm, verts=m.bm.verts, vec=Vector((-cx, -PD_YB, -b)))
        m.soot = lambda co: 0.05 * max(0.0, nz(co, 4) - 0.45)
        out.append(m.finish(weld=False, bevel=(0.008, 2)))
        ucx_box(name, (-hw, PD_YC - PD_YB - 0.002, 0.0), (hw, PD_TRAY, PD_ROWH))
    return out


def tabo():
    """The tabo: the plastic dipper by every Filipino bathroom's water pail (2026-12-09, user: "can you generate me a game
    ready "Tabo""). After the common moulded kind: a tapered cup about 1.2 L, rolled rim, recessed base, and one flat
    handle leaving the wall just under the rim, rising about 20 degrees, half-round at the tip.
    Cup 14.9 cm across the rim, 11.5 cm at the foot, 11.4 cm tall; handle 15.5 cm out from the wall, 34 -> 24 mm wide,
    7 mm thick.
    The cup is lathed with its roundness in the profile (rolled rim, soft foot); the handle is a strap cm_edges rounds.
    Its start is sunk 1.2 mm into the cup wall (the wall is 2 mm) and stays square there. Plastic_Blue; any
    MI_CM_Plastic_<Colour> swaps in. Collision: two convex hulls (cup, handle), so it can be a light physics prop."""
    m = Mesh("SM_Tabo")
    S = "Plastic_Blue"
    # (r, z): underside (recessed), foot, outer wall, rolled rim, inner wall, inner bottom
    prof = [(0, 0.003), (0.047, 0.003), (0.051, 0.0), (0.0555, 0.0007), (0.0575, 0.004), (0.0700, 0.101),
            (0.0725, 0.1065), (0.0742, 0.1105), (0.0733, 0.1135), (0.0712, 0.1132), (0.0690, 0.1085),
            (0.0555, 0.0078), (0.0525, 0.005), (0, 0.005)]
    m.lathe(prof, S, seg=36)
    r_out = lambda z: 0.0575 + (z - 0.004) / (0.101 - 0.004) * (0.0700 - 0.0575)   # outer wall radius at height z

    # handle: a strap in its own (u along it, v across, w through it) frame, built at w = +t/2, extruded down by t
    a, t, L = math.radians(20), 0.007, 0.155
    HU, HV, HW = Vector((math.cos(a), 0, math.sin(a))), Vector((0, 1, 0)), Vector((-math.sin(a), 0, math.cos(a)))
    z0 = 0.096
    S0 = Vector((r_out(z0), 0, z0))
    P = lambda u, v, w=t / 2: S0 + HU * u + HV * v + HW * w
    # No hanging hole: a 4.5 mm hole fights the 3 mm rounding (the first build's tip went lumpy) and no one sees it in play.
    R, uc = 0.012, L - 0.012                                        # tip half-round radius and centre
    bm = m.bm
    starts = [bm.verts.new(P(-0.002, v)) for v in (-0.017, -0.0085, 0.0, 0.0085, 0.017)]   # snapped onto the wall below
    side_r, side_l = bm.verts.new(P(0.025, -0.0135)), bm.verts.new(P(0.025, 0.0135))
    tip = [bm.verts.new(P(uc + R * math.cos(p), R * math.sin(p)))
           for p in [math.radians(-90 + 15 * k) for k in range(13)]]    # half-round, 12 sides
    # counter-clockwise seen from +W: start edge's right end, right side, round the tip, left side, back along the start
    outline = [starts[0], side_r] + tip + [side_l, starts[4], starts[3], starts[2], starts[1]]
    top = [bm.faces.new(outline)]
    ext = bmesh.ops.extrude_face_region(bm, geom=top, use_keep_orig=True)
    new_v = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=new_v, vec=-HW * t)
    handle_f = list({f for v in outline + new_v for f in v.link_faces})
    bmesh.ops.recalc_face_normals(bm, faces=handle_f)
    handle_v = {v for f in handle_f for v in f.verts}
    for v in handle_v:                                              # the start edge: 1.2 mm into the wall, at its own height
        if (v.co - S0).dot(HU) < 0.001:
            d = Vector((v.co.x, v.co.y, 0))
            v.co.xy = (d.normalized() * (r_out(v.co.z) - 0.0012)).xy
    for f in handle_f:                                              # material, flat shading, world-scale planar UVs
        f.material_index = m.slot(S); f.smooth = False
        f.normal_update(); n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i])); rest = [i for i in range(3) if i != ax]
        for l in f.loops: l[m.uv].uv = (l.vert.co[rest[0]] / U, l.vert.co[rest[1]] / U)
    m._close("free")
    inside = lambda v: math.hypot(v.co.x, v.co.y) < r_out(min(max(v.co.z, 0.004), 0.101)) + 0.0002
    m.soot = lambda co: 0.25 * smoothstep(0.03, 0.0, co.z)   # wet-floor grime low down (noise went blotchy on the lathe faces)
    o = m.finish(keep=lambda e: inside(e.verts[0]) and inside(e.verts[1]))
    ucx_hull(o.name + "_00", [(r * math.cos(2 * math.pi * k / 8), r * math.sin(2 * math.pi * k / 8), z)
                              for r, z in ((0.0575, 0.0), (0.0745, 0.1135)) for k in range(8)])
    ucx_hull(o.name + "_01", [tuple(P(u, v, w)) for u in (0.0, L) for v in (-0.017, 0.017) for w in (-t / 2, t / 2)])
    return [o]


def timba():
    """The timba: the plastic water pail of a Filipino bathroom, the tabo's partner (2026-12-09, user: "Make a "Timba"
    after"). About 17 L: 30 cm across the rim, 24.6 cm at the foot, 29.7 cm tall; a moulded band under a rolled rim,
    two lugs at +-X, and a galvanised wire bail with a black plastic grip, lying tipped 65 degrees towards -Y (UE +Y, the
    front) as a pail's handle rests. Body Plastic_Red (any MI_CM_Plastic_<Colour> swaps in), wire Alu, grip Plastic_Black.
    The body is lathed with its roundness in the profile; the lugs are boxes cm_edges rounds, sunk into the wall and
    square there. Collision: one convex hull round the body (the wire is too thin to bother)."""
    m = Mesh("SM_Timba")
    S = "Plastic_Red"
    outer = [(0.123, 0.006), (0.1430, 0.250), (0.1465, 0.254), (0.1465, 0.264), (0.1445, 0.267), (0.1460, 0.282)]
    prof = [(0, 0.004), (0.112, 0.004), (0.116, 0.0), (0.121, 0.001)] + outer + \
           [(0.1495, 0.286), (0.1510, 0.291), (0.1500, 0.296), (0.1478, 0.2965), (0.1458, 0.293), (0.1435, 0.288),
            (0.1205, 0.0085), (0.117, 0.0065), (0, 0.0065)]
    m.lathe(prof, S, seg=48)

    def r_out(z):                                                   # outer wall radius at height z
        for (r0, z0), (r1, z1) in zip(outer, outer[1:]):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-9)
        return outer[0][0] if z < outer[0][1] else outer[-1][0]

    LUG_Z, PIV_Z = (0.254, 0.280), 0.267
    for sx in (-1, 1):                                              # the lugs, 1.4 cm proud of the wall
        m.box((0.1438, -0.012, LUG_Z[0]), (0.1580, 0.012, LUG_Z[1]), S,
              rot=Matrix.Rotation(0 if sx > 0 else math.pi, 3, 'Z'))
    # the bail: an arc from lug to lug, swung about the X axis (the pivots) by TILT towards -Y
    TILT, RX, RH = math.radians(65), 0.1545, 0.17
    def bail(p):
        h = RH * math.sin(p)
        return (RX * math.cos(p), -h * math.sin(TILT), PIV_Z + h * math.cos(TILT))
    m.tube([bail(math.pi * i / 24) for i in range(25)], 0.0028, "Alu", 8, caps=True)
    m.tube([bail(math.pi / 2 + d) for d in (-0.34, -0.17, 0.0, 0.17, 0.34)], 0.010, "Plastic_Black", 12)
    inside = lambda v: math.hypot(v.co.x, v.co.y) < r_out(v.co.z) + 0.0002
    m.soot = lambda co: 0.3 * smoothstep(0.05, 0.0, co.z)   # base grime only: noise shows as hard triangles on the long lathe faces
    o = m.finish(keep=lambda e: inside(e.verts[0]) and inside(e.verts[1]))
    ucx_hull(o.name, [(r * math.cos(2 * math.pi * k / 12), r * math.sin(2 * math.pi * k / 12), z)
                      for r, z in ((0.123, 0.0), (0.151, 0.2965)) for k in range(12)])
    return [o]


PROPS = {"Batya": batya, "Banga": banga, "Palayok": palayok, "Kaldero": kaldero, "Kawali": kawali,
         "FishballWok": fishball_wok, "ClayKalan": clay_kalan, "Gasera": gasera, "Pandakot": pandakot,
         "SqueezeBottle": squeeze_bottle, "SauceTub": sauce_tub, "SkewerCup": skewer_cup, "Bilao": bilao,
         "BanigRolled": banig_rolled, "IhawGrill": ihaw_grill, "PlasticDrawer": plastic_drawer, "Tabo": tabo,
         "Timba": timba}

if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    built = {}
    for key, fn in PROPS.items():
        if ONLY and key not in ONLY: continue
        built[key] = fn()
    os.makedirs(OUT, exist_ok=True)
    names = {key: [o.name for o in objs] for key, objs in built.items()}
    # an only= run keeps its own blend, so it doesn't replace the full set's CM_Props.blend
    blend = os.path.join(OUT, "CM_Props.blend" if not ONLY else "CM_Props_%s.blend" % "_".join(ONLY))
    for objs in built.values():
        for o in objs:
            for x in bpy.context.scene.objects: x.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o
            t = o.modifiers.new("T", "TRIANGULATE"); t.min_vertices = 5; t.keep_custom_normals = True
            bpy.ops.object.modifier_apply(modifier="T")              # n-gon caps to triangles, so tangents export
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    # reopen: colours written through the data API only reach the depsgraph (render, FBX export) from a fresh load
    bpy.ops.wm.open_mainfile(filepath=blend)
    built = {key: [bpy.data.objects[n] for n in ns] for key, ns in names.items()}
    for key, objs in built.items():
        for o in objs:
            for x in bpy.context.scene.objects: x.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o
            base = "UCX_" + o.name                                       # its collision hulls, if it has any:
            for ucx in [x for x in bpy.data.objects if x.name == base     # UCX_<mesh>, or UCX_<mesh>_## (not another
                        or (x.name.startswith(base + "_") and x.name[len(base) + 1:].isdigit())]:   # mesh's _Body)
                ucx.hide_set(False); ucx.select_set(True)
            bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, o.name + ".fbx"), use_selection=True,
                                     apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', path_mode='STRIP',
                                     add_leaf_bones=False, use_tspace=True, colors_type='LINEAR')
    if "render" in args:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import cm_render
        cm_render.render_all(built, OUT, sheet=not ONLY)
    print("DONE")
