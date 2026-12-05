"""Scripted build of a Filipino wooden sala set: 3-seater sofa, armchair and centre table. Varnished hardwood frames
(square legs tapering to the floor, flat armrests on slats, a slatted back under an arched top rail with the back posts
standing proud of it) and loose floral foam cushions on the seats and against the backs.
Pivot at the floor, centred; the front faces -Y in Blender = +Y in UE. Slots: Wood, Fabric.
UV: wood grain runs along each part's length (u = 1.0 m, v = 0.5 m per UV unit, random offset per part, so no two slats
match); fabric 0.5 m per UV unit, box-mapped on each cushion. Exposed wood edges rounded (BEVEL).
Run: blender --background --factory-startup --python sala_build.py -- <out dir> [render [views...]]"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
BEVEL = 0.004
rnd = random.Random(31)


class Builder:
    def __init__(self, name):
        self.name = name
        self.wood = bmesh.new(); self.wuv = self.wood.loops.layers.uv.new("UVMap")
        self.cush = []                                           # cushion bmeshes

    # ------------------------------------------------------------ wood
    def _face(self, pts, grain, off):
        bm = self.wood
        f = bm.faces.new([bm.verts.new(p) for p in pts])
        f.normal_update(); n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))              # the axis the face looks along
        rest = [i for i in range(3) if i != ax]
        if grain in rest:
            ua, va = grain, [i for i in rest if i != grain][0]
        else:                                                    # end grain
            ua, va = rest
        for l in f.loops:
            co = l.vert.co
            l[self.wuv].uv = (co[ua] / 1.0 + off[0], co[va] / 0.5 + off[1])
        return f

    def box(self, x0, x1, y0, y1, z0, z1, grain, taper=1.0):
        """Box; grain 0/1/2 = x/y/z. taper < 1 shrinks the bottom (legs)."""
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        def b(x, y):                                             # bottom corner, tapered toward the centre
            return (cx + (x - cx) * taper, cy + (y - cy) * taper)
        P = {
            "000": (*b(x0, y0), z0), "100": (*b(x1, y0), z0), "110": (*b(x1, y1), z0), "010": (*b(x0, y1), z0),
            "001": (x0, y0, z1), "101": (x1, y0, z1), "111": (x1, y1, z1), "011": (x0, y1, z1)}
        off = (rnd.random(), rnd.random())
        for q in (("001", "101", "111", "011"), ("010", "110", "100", "000"), ("000", "100", "101", "001"),
                  ("110", "010", "011", "111"), ("010", "000", "001", "011"), ("100", "110", "111", "101")):
            self._face([P[k] for k in q], grain, off)

    def profile(self, pts_xz, y0, y1):
        """Board cut to an outline in XZ (counter-clockwise seen from -Y), thickness y0..y1, grain along X."""
        off = (rnd.random(), rnd.random())
        front = [(x, y0, z) for x, z in pts_xz]
        back = [(x, y1, z) for x, z in pts_xz]
        self._face(front, 0, off)
        self._face(list(reversed(back)), 0, off)
        n = len(pts_xz)
        for i in range(n):
            j = (i + 1) % n
            self._face([front[j], front[i], back[i], back[j]], 0, off)

    # ------------------------------------------------------------ cushions
    def cushion(self, w, d, h, r, centre, tilt_deg=0.0, bulge=0.012, cuts=7):
        """Rounded foam block: w (x) x d (y) x h (z), edge radius r, crowned top and bottom, tilted about X."""
        bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
        # UVs from the undeformed cube, per face direction, in metres / 0.5
        dims = Vector((w, d, h))
        bm.normal_update()
        for f in bm.faces:
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); u_, v_ = [i for i in range(3) if i != ax]
            for l in f.loops:
                l[uv].uv = (l.vert.co[u_] * dims[u_] / 0.5, l.vert.co[v_] * dims[v_] / 0.5)
        half = dims / 2
        inner = Vector((half.x - r, half.y - r, half.z - r))
        for v in bm.verts:
            p = Vector([0.5 * math.sin(math.pi * c) for c in v.co])            # denser near the edges
            P = Vector((p.x * dims.x, p.y * dims.y, p.z * dims.z))
            q = Vector([max(-inner[i], min(inner[i], P[i])) for i in range(3)])
            dv = P - q
            if dv.length > 1e-9:
                P = q + dv.normalized() * r
            crown = bulge * (1 - (2 * P.x / w) ** 2) * (1 - (2 * P.y / d) ** 2)
            P.z += crown * (1 if P.z > 0 else -0.4)
            v.co = P
        for f in bm.faces: f.smooth = True
        bmesh.ops.transform(bm, matrix=Matrix.Rotation(math.radians(tilt_deg), 4, 'X'), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(centre), verts=bm.verts)
        self.cush.append(bm)

    # ------------------------------------------------------------ finish
    def build(self):
        me_w = bpy.data.meshes.new(self.name + "_w")
        bmesh.ops.remove_doubles(self.wood, verts=self.wood.verts, dist=1e-6)
        for f in self.wood.faces: f.smooth = True
        self.wood.to_mesh(me_w); self.wood.free()
        me_w.use_auto_smooth = True; me_w.auto_smooth_angle = math.radians(35)
        ow = bpy.data.objects.new(self.name, me_w); bpy.context.scene.collection.objects.link(ow)
        ow.data.materials.append(MAT["Wood"])
        bpy.context.view_layer.objects.active = ow
        for o in bpy.context.scene.objects: o.select_set(False)
        ow.select_set(True)
        m = ow.modifiers.new("Round", "BEVEL")
        m.limit_method = "ANGLE"; m.angle_limit = math.radians(40); m.width = BEVEL; m.segments = 2
        m.harden_normals = True
        bpy.ops.object.modifier_apply(modifier="Round")
        objs = [ow]
        for i, bm in enumerate(self.cush):
            me = bpy.data.meshes.new("%s_c%d" % (self.name, i)); bm.to_mesh(me); bm.free()
            me.materials.append(MAT["Fabric"])
            o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); objs.append(o)
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = ow
        bpy.ops.object.join()
        ow.select_set(False)
        print(self.name, "tris", sum(len(p.vertices) - 2 for p in ow.data.polygons),
              "dims", tuple(round(d, 3) for d in ow.dimensions))
        return ow


def seat_frame(B, W, D, back_h=0.88, arm_h=0.60, slats=9, seats=3):
    """Shared frame for the sofa (seats=3) and the armchair (seats=1)."""
    L = 0.05                                            # leg section
    xo, yf, yb = W / 2 - L / 2, -D / 2 + L / 2, D / 2 - L / 2
    for sx in (-1, 1):
        x0, x1 = sx * xo - L / 2, sx * xo + L / 2
        B.box(x0, x1, yf - L / 2, yf + L / 2, 0, arm_h, 2, taper=0.72)            # front leg / arm post
        B.box(x0, x1, yb - L / 2, yb + L / 2, 0, back_h, 2, taper=0.72)          # back leg / back post
        B.box(sx * xo - 0.015, sx * xo + 0.015, yf + L / 2, yb - L / 2, 0.28, 0.36, 1)   # side seat rail
        B.box(sx * xo - 0.055, sx * xo + 0.055, -D / 2 - 0.04, yb - L / 2, arm_h, arm_h + 0.03, 1)   # armrest
        for y in (-0.15, 0.0, 0.15):                                              # slats under the armrest
            yy = y * (D - 0.1) / 0.62
            B.box(sx * xo - 0.01, sx * xo + 0.01, yy - 0.02, yy + 0.02, 0.36, arm_h, 2)
    xi = xo - L / 2
    B.box(-xi, xi, -D / 2, -D / 2 + 0.03, 0.27, 0.36, 0)                          # front rail
    B.box(-xi, xi, D / 2 - 0.03, D / 2, 0.27, 0.36, 0)                            # back rail
    B.box(-xi, xi, -D / 2 + 0.03, D / 2 - 0.03, 0.34, 0.36, 0)                    # seat deck
    B.box(-xi, xi, yb - 0.015, yb + 0.015, 0.36, 0.42, 0)                         # lower back rail
    # arched top rail: the posts stand 6 cm proud of its ends
    top_end, top_mid, bot = back_h - 0.07, back_h - 0.01, back_h - 0.17
    n = 16
    arch = [(-xi + 2 * xi * i / n, top_end + (top_mid - top_end) * math.sin(math.pi * i / n)) for i in range(n + 1)]
    B.profile([(-xi, bot), (xi, bot)] + list(reversed(arch)), yb - 0.014, yb + 0.014)
    for i in range(slats):                                                        # back slats
        x = -xi + 2 * xi * (i + 1) / (slats + 1)
        B.box(x - 0.025, x + 0.025, yb - 0.01, yb + 0.01, 0.42, bot, 2)
    # cushions
    gap = 0.012
    cw = (2 * xi - gap * (seats + 1)) / seats
    for i in range(seats):
        x = -xi + gap + cw / 2 + i * (cw + gap)
        B.cushion(cw, D - 0.12, 0.10, 0.03, (x, -0.035, 0.41))
        B.cushion(cw, 0.10, 0.34, 0.03, (x, yb - 0.105, 0.64), tilt_deg=-11, bulge=0.0)


def sofa():
    B = Builder("SM_SalaSofa"); seat_frame(B, 1.80, 0.72, slats=9, seats=3); return B.build()


def chair():
    B = Builder("SM_SalaChair"); seat_frame(B, 0.80, 0.72, slats=4, seats=1); return B.build()


def table():
    B = Builder("SM_SalaTable")
    W, D, H, L = 1.00, 0.55, 0.42, 0.045
    B.box(-W / 2, W / 2, -D / 2, D / 2, H - 0.03, H, 0)                            # top
    xo, yo = W / 2 - 0.035 - L / 2, D / 2 - 0.035 - L / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box(sx * xo - L / 2, sx * xo + L / 2, sy * yo - L / 2, sy * yo + L / 2, 0, H - 0.03, 2, taper=0.75)
    for sy in (-1, 1):
        B.box(-xo + L / 2, xo - L / 2, sy * yo - 0.012, sy * yo + 0.012, H - 0.11, H - 0.03, 0)   # aprons
        B.box(-xo - L / 2 + 0.004, xo + L / 2 - 0.004, sy * (yo - 0.02) - 0.012, sy * (yo - 0.02) + 0.012, 0.075, 0.10, 0)
    for sx in (-1, 1):
        B.box(sx * xo - 0.012, sx * xo + 0.012, -yo + L / 2, yo - L / 2, H - 0.11, H - 0.03, 1)
    B.box(-xo, xo, -yo + 0.008, yo - 0.008, 0.10, 0.12, 0)                         # lower shelf on the stretchers
    return B.build()


bpy.ops.wm.read_factory_settings(use_empty=True)
MAT = {m: bpy.data.materials.new(m) for m in ("Wood", "Fabric")}
objs = [sofa(), chair(), table()]
os.makedirs(out, exist_ok=True)
for o in objs:
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, o.name + ".fbx"), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                             mesh_smooth_type='FACE', path_mode='STRIP', add_leaf_bones=False, use_tspace=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "SalaSet.blend"))

if "render" in args:
    for key, base in (("Wood", "T_SalaWood"), ("Fabric", "T_SalaFabric")):
        m = MAT[key]; m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(out, base + "_D.png"))
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
        o_ = nt.nodes.new("ShaderNodeTexImage"); o_.image = bpy.data.images.load(os.path.join(out, base + "_ORM.png"))
        o_.image.colorspace_settings.name = "Non-Color"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(o_.outputs[0], sp.inputs[0])
        nt.links.new(sp.outputs[1], b.inputs["Roughness"])
    sofa_o, chair_o, table_o = objs
    sofa_o.location = (0, 0.6, 0)
    chair_o.location = (-1.45, -0.25, 0); chair_o.rotation_euler = (0, 0, math.radians(-75))
    c2 = chair_o.copy(); bpy.context.scene.collection.objects.link(c2)
    c2.location = (1.45, -0.25, 0); c2.rotation_euler = (0, 0, math.radians(75))
    table_o.location = (0, -0.35, 0)
    sc = bpy.context.scene
    fl = bpy.data.meshes.new("fl"); fo = bpy.data.objects.new("fl", fl); sc.collection.objects.link(fo)
    bm = bmesh.new()
    for q in (((-3, 1.0, 0), (3, 1.0, 0), (3, 1.0, 2.5), (-3, 1.0, 2.5)), ((-3, -3, 0), (3, -3, 0), (3, 1.0, 0), (-3, 1.0, 0))):
        bm.faces.new([bm.verts.new(v) for v in q])
    bm.to_mesh(fl); bm.free()
    fm = bpy.data.materials.new("fm"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.31, 0.28, 1)
    fl.materials.append(fm)
    sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.device = "CPU"
    sc.render.resolution_x, sc.render.resolution_y = 1400, 850
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.0
    so = bpy.data.objects.new("sun", sun); so.rotation_euler = (math.radians(50), 0, math.radians(-25)); sc.collection.objects.link(so)
    cam = bpy.data.cameras.new("cam"); cam.lens = 32
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
    views = {"set": ((1.2, -3.4, 1.7), (0, 0.1, 0.4)), "sofa": ((0.9, -1.2, 1.0), (0.2, 0.55, 0.55)),
             "side": ((2.2, 0.5, 0.8), (0, 0.6, 0.5))}
    for v in [s for s in args if s in views]:
        loc, tgt = views[v]
        co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, "preview_%s.png" % v)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", v)
print("DONE")
