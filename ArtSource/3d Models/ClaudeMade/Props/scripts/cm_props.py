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

    # --- tube along a polyline
    def tube(self, pts, r, slot, sides=8, caps=True):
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

    # --- box from 8 corners (or axis-aligned), planar UVs
    def box(self, lo, hi, slot, rot=None, origin=(0, 0, 0), grain=0):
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

    def disk(self, r, z, slot, seg=32, x0=0.0, y0=0.0, up=True):
        c = self.bm.verts.new((x0, y0, z))
        ring = [self.bm.verts.new((x0 + r * math.cos(2 * math.pi * k / seg), y0 + r * math.sin(2 * math.pi * k / seg), z))
                for k in range(seg)]
        for k in range(seg):
            vs = [c, ring[k], ring[(k + 1) % seg]] if up else [c, ring[(k + 1) % seg], ring[k]]
            self.face(vs, slot, [((v.co.x) / U, (v.co.y) / U) for v in vs], smooth=False)

    def finish(self, solidify=None, weld=True):
        bm = self.bm
        if weld:
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bm.normal_update()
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
        print("%s tris %d dims %s slots %s" % (self.name, tris, tuple(round(d, 3) for d in o.dimensions), self.slots))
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
        q(pts if sx > 0 else list(reversed(pts)))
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


PROPS = {"Batya": batya, "Banga": banga, "Palayok": palayok, "Kaldero": kaldero, "Kawali": kawali,
         "FishballWok": fishball_wok, "ClayKalan": clay_kalan, "Gasera": gasera, "Pandakot": pandakot,
         "SqueezeBottle": squeeze_bottle, "SauceTub": sauce_tub, "SkewerCup": skewer_cup, "Bilao": bilao,
         "BanigRolled": banig_rolled, "IhawGrill": ihaw_grill}

if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    built = {}
    for key, fn in PROPS.items():
        if ONLY and key not in ONLY: continue
        built[key] = fn()
    os.makedirs(OUT, exist_ok=True)
    names = {key: [o.name for o in objs] for key, objs in built.items()}
    blend = os.path.join(OUT, "CM_Props.blend")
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
            bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, o.name + ".fbx"), use_selection=True,
                                     apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', path_mode='STRIP',
                                     add_leaf_bones=False, use_tspace=True, colors_type='LINEAR')
    if "render" in args:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import cm_render
        cm_render.render_all(built, OUT)
    print("DONE")
