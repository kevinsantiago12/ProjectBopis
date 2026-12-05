"""Scripted build of the modular tiled concrete kitchen counter (lababo), 85 cm high, 60 cm deep.
Pieces (pivot at the back-left-bottom corner; length along +X, front toward -Y in Blender = +Y in UE; the back is open,
it stands against a wall):
  SM_KitchenCounter_Sink   100 cm: tiled top with a stainless basin and faucet, drain pipe, gingham curtain below
  SM_KitchenCounter_Plain  100 cm: tiled top, curtain below
  SM_KitchenCounter_Open   100 cm: tiled top, no curtain, a concrete shelf at 40 cm
  SM_KitchenCounter_Pier    10 cm: concrete pier, tiled top and front, tiled band at the slab on its sides, between two
                                   sections (sections have open ends; the pier closes them)
  SM_KitchenCounter_PierEndL / _PierEndR: the same at the left / right end of a run, its outer corners rounded too
Exposed corners are rounded (BEVEL); edges that butt against another piece stay square so the joints close.
Tiles are 10 cm, so the grid lines up across pieces placed on a 10 cm grid. Material slots: Tile, Concrete, Steel, Cloth,
Plastic (textures from counter_textures.py; UV scales are in its docstring).
Run: blender --background --factory-startup --python counter_build.py -- <out dir> [render]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
RENDER = "render" in args
H, DEP, SLAB = 0.85, 0.60, 0.06
ZB = H - SLAB                     # slab underside
CUR_Y = -0.565                    # curtain plane
BEVEL = 0.006                     # corner rounding radius, m
MATS = ["Tile", "Concrete", "Steel", "Cloth", "Plastic"]
UVS = {"Tile": 0.8, "Concrete": 1.0, "Steel": 0.5, "Plastic": 0.5}


def plane_uv(co, n, unit, ox=0.0):
    """World-scale UV in UE orientation (v down), stored Blender-style (1 - v)."""
    x, y, z = co.x + ox, co.y, co.z
    if abs(n.z) > 0.7:                       # top / bottom: u along X, v back from the front edge
        u, v = x, (y + DEP)
    elif abs(n.y) > 0.7:                     # front / back faces
        u, v = x * (1 if n.y < 0 else -1), (H - z)
    else:                                    # end faces
        u, v = y * (1 if n.x > 0 else -1), (H - z)
    return (u / unit, 1 - v / unit)


class Piece:
    def __init__(self, name, ox=0.0):
        self.name, self.bm, self.ox = name, bmesh.new(), ox
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.keep_sharp = lambda e: False            # edges that butt against another piece stay square

    def face(self, pts, mat, uvs=None, smooth=False):
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = MATS.index(mat)
        f.smooth = smooth
        n = f.normal if f.normal.length > 0 else Vector((0, 0, 1))
        if uvs is None:
            f.normal_update(); n = f.normal
            uvs = [plane_uv(Vector(p), n, UVS[mat], self.ox) for p in pts]
        for l, uv in zip(f.loops, uvs):
            l[self.uv].uv = uv
        return f

    def quad(self, a, b, c, d, mat):
        return self.face([a, b, c, d], mat)

    def tube(self, pts, r, mat, sides=8, caps=True):
        """Tube along a polyline; mitred joints from averaged tangents."""
        pts = [Vector(p) for p in pts]
        tang = []
        for i in range(len(pts)):
            a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
            tang.append((b - a).normalized())
        up = Vector((0, 0, 1)) if abs(tang[0].z) < 0.9 else Vector((1, 0, 0))
        rings, s = [], 0.0
        side = tang[0].cross(up).normalized()
        for i, (p, t) in enumerate(zip(pts, tang)):
            side = (side - t * side.dot(t)).normalized()            # parallel transport
            nrm = t.cross(side)
            scale = 1.0
            if 0 < i < len(pts) - 1:
                d0 = (pts[i] - pts[i - 1]).normalized(); scale = 1.0 / max(0.5, d0.dot(t))
            ring = [p + (side * math.cos(a) * scale + nrm * math.sin(a)) * r
                    for a in [2 * math.pi * k / sides for k in range(sides)]]
            if i: s += (pts[i] - pts[i - 1]).length
            rings.append((ring, s))
        U = UVS[mat]
        for (r0, s0), (r1, s1) in zip(rings, rings[1:]):
            for k in range(sides):
                k1 = (k + 1) % sides
                uv = [(k / sides * 2 * math.pi * r / U, 1 - s0 / U), ((k + 1) / sides * 2 * math.pi * r / U, 1 - s0 / U),
                      ((k + 1) / sides * 2 * math.pi * r / U, 1 - s1 / U), (k / sides * 2 * math.pi * r / U, 1 - s1 / U)]
                self.face([r0[k], r0[k1], r1[k1], r1[k]], mat, uv, smooth=True)
        if caps:
            for ring, rev in ((rings[0][0], True), (rings[-1][0], False)):
                pp = list(reversed(ring)) if rev else ring
                self.face(pp, mat, [(0.5 + 0.02 * math.cos(2 * math.pi * k / sides), 0.5) for k in range(sides)])

    def obj(self):
        me = bpy.data.meshes.new(self.name)
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        # round the exposed corners of the tile and concrete a little: convex edges between two Tile/Concrete faces.
        # Open ends, the wall side and the floor have only one face on the edge, so they stay sharp and butt cleanly.
        bw = bm.edges.layers.float.get("bevel_weight_edge") or bm.edges.layers.float.new("bevel_weight_edge")
        n = 0
        for e in bm.edges:
            fs = e.link_faces
            if len(fs) == 2 and all(f.material_index in (0, 1) for f in fs) and e.is_convex                     and fs[0].normal.angle(fs[1].normal) > math.radians(60) and not self.keep_sharp(e):
                e[bw] = 1.0; n += 1
        for f in bm.faces:
            f.smooth = True                          # auto smooth keeps the flat faces flat
        bm.to_mesh(me); bm.free()
        me.use_auto_smooth = True
        me.auto_smooth_angle = math.radians(46)
        for m in MATS:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        o = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.material_slot_remove_unused()
        if n:
            m = o.modifiers.new("Round", "BEVEL")
            m.limit_method = "WEIGHT"; m.width = BEVEL; m.segments = 3; m.profile = 0.5
            m.harden_normals = True; m.miter_outer = "MITER_ARC"
            bpy.ops.object.modifier_apply(modifier="Round")
        o.select_set(False)
        return o


def box_faces(p, x0, x1, y0, y1, z0, z1, mats, skip=()):
    """Axis box; mats maps face key (top, bottom, front, back, left, right) to a slot; keys in skip are left out."""
    V = lambda x, y, z: (x, y, z)
    F = {
        "top": [V(x0, y0, z1), V(x1, y0, z1), V(x1, y1, z1), V(x0, y1, z1)],
        "bottom": [V(x0, y1, z0), V(x1, y1, z0), V(x1, y0, z0), V(x0, y0, z0)],
        "front": [V(x0, y0, z0), V(x1, y0, z0), V(x1, y0, z1), V(x0, y0, z1)],
        "back": [V(x1, y1, z0), V(x0, y1, z0), V(x0, y1, z1), V(x1, y1, z1)],
        "left": [V(x0, y1, z0), V(x0, y0, z0), V(x0, y0, z1), V(x0, y1, z1)],
        "right": [V(x1, y0, z0), V(x1, y1, z0), V(x1, y1, z1), V(x1, y0, z1)],
    }
    for k, pts in F.items():
        if k not in skip:
            p.face(pts, mats[k])


def slab(p, x0=0.0, x1=1.0, hole=None):
    """Counter top: tiled top and front lip, concrete underside. Open ends. hole = (x0, x1, y0, y1) for a basin."""
    y0, y1 = -DEP, 0.0
    if hole is None:
        p.quad((x0, y0, H), (x1, y0, H), (x1, y1, H), (x0, y1, H), "Tile")
        p.quad((x0, y1, ZB), (x1, y1, ZB), (x1, y0, ZB), (x0, y0, ZB), "Concrete")
    else:
        hx0, hx1, hy0, hy1 = hole
        for z, m, up in ((H, "Tile", True), (ZB, "Concrete", False)):
            rects = [(x0, x1, y0, hy0), (x0, x1, hy1, y1), (x0, hx0, hy0, hy1), (hx1, x1, hy0, hy1)]
            for a0, a1, b0, b1 in rects:
                q = [(a0, b0, z), (a1, b0, z), (a1, b1, z), (a0, b1, z)]
                p.face(q if up else q[::-1], m)
    p.quad((x0, y0, ZB), (x1, y0, ZB), (x1, y0, H), (x0, y0, H), "Tile")


def curtain(p, x0, x1):
    """Gingham curtain on a wire behind the lip: two panels with soft folds and a small gap in the middle."""
    zt, zb = ZB - 0.005, 0.025
    mid = (x0 + x1) / 2
    for a, b, ph in ((x0 + 0.012, mid - 0.006, 0.0), (mid + 0.006, x1 - 0.012, 1.3)):
        n = int((b - a) / 0.01)
        xs = [a + (b - a) * i / n for i in range(n + 1)]
        def y_at(x, z):
            t = x - a                                    # folds of uneven width and depth, no fixed cycle
            amp = 0.006 + 0.007 * math.sin(t * 7.3 + ph * 2.1) ** 2 + 0.002 * (z - zb) / (zt - zb)
            phase = 2 * math.pi * t / 0.075 + 1.6 * math.sin(t * 11.0 + ph) + 0.7 * math.sin(t * 29.0 + 2 * ph)
            return CUR_Y + amp * math.sin(phase)
        zs = [zt, zt - 0.25, zt - 0.5, zb]
        # arc length along the top row for U
        arc = [0.0]
        for i in range(1, len(xs)):
            arc.append(arc[-1] + math.hypot(xs[i] - xs[i - 1], y_at(xs[i], zt) - y_at(xs[i - 1], zt)))
        for i in range(n):
            for j in range(len(zs) - 1):
                za, zc = zs[j], zs[j + 1]
                pts = [(xs[i], y_at(xs[i], zc), zc), (xs[i + 1], y_at(xs[i + 1], zc), zc),
                       (xs[i + 1], y_at(xs[i + 1], za), za), (xs[i], y_at(xs[i], za), za)]
                v = lambda z: 1 - (zt + 0.005 - z) / 0.76
                uv = [(arc[i] / 0.5, v(zc)), (arc[i + 1] / 0.5, v(zc)), (arc[i + 1] / 0.5, v(za)), (arc[i] / 0.5, v(za))]
                p.face(pts, "Cloth", uv, smooth=True)
    p.tube([(x0 + 0.003, CUR_Y, ZB - 0.004), (x1 - 0.003, CUR_Y, ZB - 0.004)], 0.002, "Steel", 6)   # the wire


def pier(name, exposed):
    """exposed: the side faces (x = 0 and/or 0.1) that face the room. A side a section butts against keeps square edges
    from the slab line up, so the joint closes; rounding them would leave a dark groove across the top."""
    p = Piece(name)
    x0, x1, y0, y1 = 0.0, 0.10, -DEP, 0.0
    p.keep_sharp = lambda e: (min(v.co.z for v in e.verts) > ZB - 1e-4 and
                              any(all(abs(v.co.x - sx) < 1e-5 for v in e.verts) for sx in (x0, x1) if sx not in exposed))
    p.quad((x0, y0, H), (x1, y0, H), (x1, y1, H), (x0, y1, H), "Tile")
    p.quad((x0, y0, 0), (x1, y0, 0), (x1, y0, ZB), (x0, y0, ZB), "Tile")      # split at the slab line, so its
    p.quad((x0, y0, ZB), (x1, y0, ZB), (x1, y0, H), (x0, y0, H), "Tile")      # corners share edges with the sides
    for x, sgn in ((x0, -1), (x1, 1)):
        for za, zb_, m in ((0.0, ZB, "Concrete"), (ZB, H, "Tile")):
            q = [(x, y0, za), (x, y1, za), (x, y1, zb_), (x, y0, zb_)]
            p.face(q if sgn > 0 else [q[1], q[0], q[3], q[2]], m)
    return p.obj()


def plain():
    p = Piece("SM_KitchenCounter_Plain")
    slab(p); curtain(p, 0.0, 1.0)
    return p.obj()


def open_shelf():
    p = Piece("SM_KitchenCounter_Open")
    slab(p)
    box_faces(p, 0.0, 1.0, -0.58, 0.0, 0.38, 0.42, {k: "Concrete" for k in ("top", "bottom", "front")},
              skip=("back", "left", "right"))
    return p.obj()


def sink():
    p = Piece("SM_KitchenCounter_Sink")
    hx0, hx1, hy0, hy1 = 0.26, 0.74, -0.48, -0.12           # basin opening (48 x 36 cm)
    slab(p, hole=(hx0, hx1, hy0, hy1))
    curtain(p, 0.0, 1.0)
    FL, FT, ZBOT, INS = 0.02, 0.003, 0.67, 0.015             # flange width, flange height, basin floor, taper inset
    zf = H + FT
    o = [(hx0 - FL, hy0 - FL), (hx1 + FL, hy0 - FL), (hx1 + FL, hy1 + FL), (hx0 - FL, hy1 + FL)]
    i = [(hx0, hy0), (hx1, hy0), (hx1, hy1), (hx0, hy1)]
    b = [(hx0 + INS, hy0 + INS), (hx1 - INS, hy0 + INS), (hx1 - INS, hy1 - INS), (hx0 + INS, hy1 - INS)]
    for k in range(4):
        k1 = (k + 1) % 4
        p.quad((*o[k], zf), (*o[k1], zf), (*i[k1], zf), (*i[k], zf), "Steel")          # flange top
        p.quad((*o[k], H), (*o[k1], H), (*o[k1], zf), (*o[k], zf), "Steel")            # flange edge
        p.quad((*i[k], zf), (*i[k1], zf), (*i[k1], ZB), (*i[k], ZB), "Steel")          # straight wall through the slab
        p.quad((*i[k], ZB), (*i[k1], ZB), (*b[k1], ZBOT), (*b[k], ZBOT), "Steel")      # tapered wall
        p.quad((*b[k], ZBOT), (*b[k1], ZBOT), (*i[k1], ZB), (*i[k], ZB), "Steel")      # outside of it, seen from below
    # floor with a drain hole, and a recessed drain cup
    cx, cy, R, NS = 0.5, (hy0 + hy1) / 2, 0.035, 16
    ring = [(cx + R * math.cos(2 * math.pi * k / NS), cy + R * math.sin(2 * math.pi * k / NS)) for k in range(NS)]
    bm = p.bm
    rv = [bm.verts.new((*b[k], ZBOT)) for k in range(4)]
    cv = [bm.verts.new((x, y, ZBOT)) for x, y in ring]
    edges = [bm.edges.new((rv[k], rv[(k + 1) % 4])) for k in range(4)] + \
            [bm.edges.new((cv[k], cv[(k + 1) % NS])) for k in range(NS)]
    res = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges, normal=Vector((0, 0, 1)))
    for f in [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)]:
        f.material_index = MATS.index("Steel")
        if f.normal.z < 0: f.normal_flip()
        for l in f.loops:
            l[p.uv].uv = (l.vert.co.x / 0.5, 1 - (l.vert.co.y + DEP) / 0.5)
        p.face([v.co.copy() for v in reversed(f.verts)], "Steel")             # underside
    for k in range(NS):
        k1 = (k + 1) % NS
        p.quad((*ring[k1], ZBOT), (*ring[k], ZBOT), (*ring[k], ZBOT - 0.012), (*ring[k1], ZBOT - 0.012), "Plastic")
    p.face([(*ring[k], ZBOT - 0.012) for k in range(NS)], "Plastic")
    # drain pipe, PVC, down then back into the wall
    p.tube([(cx, cy, ZBOT - 0.012), (cx, cy, 0.48), (cx, cy + 0.05, 0.43), (cx, -0.02, 0.43)], 0.02, "Plastic", 10)
    # faucet: riser from the back edge, spout forward over the basin, lever on top
    fx, fy = 0.5, -0.06
    p.tube([(fx, fy, H), (fx, fy, 1.06), (fx, fy - 0.03, 1.09), (fx, -0.22, 1.09), (fx, -0.235, 1.075), (fx, -0.235, 1.05)],
           0.011, "Steel", 10)
    p.tube([(fx, fy, H), (fx, fy, H + 0.012)], 0.022, "Steel", 12)                  # escutcheon
    box_faces(p, fx - 0.006, fx + 0.006, fy - 0.004, fy + 0.07, 1.10, 1.112, {k: "Plastic" for k in
              ("top", "bottom", "front", "back", "left", "right")})
    p.tube([(fx, fy, 1.09), (fx, fy, 1.106)], 0.009, "Steel", 8)
    return p.obj()


bpy.ops.wm.read_factory_settings(use_empty=True)
objs = [sink(), plain(), open_shelf(), pier("SM_KitchenCounter_Pier", ()), pier("SM_KitchenCounter_PierEndL", (0.0,)),
        pier("SM_KitchenCounter_PierEndR", (0.10,))]
for o in objs:
    print(o.name, "tris", sum(len(pl.vertices) - 2 for pl in o.data.polygons), "slots", [m.name for m in o.data.materials],
          "dims", tuple(round(d, 3) for d in o.dimensions))
os.makedirs(out, exist_ok=True)
for o in objs:
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, o.name + ".fbx"), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                             mesh_smooth_type='FACE', path_mode='STRIP', add_leaf_bones=False, use_tspace=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "KitchenCounter.blend"))

if RENDER:
    tex = lambda n: bpy.data.images.load(os.path.join(out, n + ".png"), check_existing=True)
    names = {"Tile": "KitchenTile", "Concrete": "KitchenConcrete", "Steel": "KitchenSteel", "Cloth": "KitchenCloth"}
    for m in bpy.data.materials:
        m.use_nodes = True
        nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
        if m.name in names:
            d = nt.nodes.new("ShaderNodeTexImage"); d.image = tex("T_%s_D" % names[m.name]); d.image.alpha_mode = "CHANNEL_PACKED"
            nt.links.new(d.outputs["Color"], bsdf.inputs["Base Color"])
            orm = nt.nodes.new("ShaderNodeTexImage"); orm.image = tex("T_%s_ORM" % names[m.name])
            orm.image.colorspace_settings.name = "Non-Color"
            sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(orm.outputs["Color"], sep.inputs[0])
            nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"]); nt.links.new(sep.outputs[2], bsdf.inputs["Metallic"])
        else:
            bsdf.inputs["Base Color"].default_value = (0.25, 0.25, 0.24, 1); bsdf.inputs["Roughness"].default_value = 0.5
    # layout: pier, sink, pier, plain, pier, open, pier
    x = 0.0
    layout = []
    for nm in ["PierEndL", "Sink", "Pier", "Plain", "Pier", "Open", "PierEndR"]:
        src = bpy.data.objects["SM_KitchenCounter_" + nm]
        o = src if src.name not in [l.name for l in layout] else src.copy()
        if o is not src: bpy.context.scene.collection.objects.link(o)
        o.location.x = x; layout.append(o)
        x += 0.10 if nm.startswith("Pier") else 1.0
    wall = bpy.data.meshes.new("wall"); wo = bpy.data.objects.new("wall", wall); bpy.context.scene.collection.objects.link(wo)
    bm = bmesh.new()
    for q in (((-1, 0.001, 0), (5, 0.001, 0), (5, 0.001, 2.4), (-1, 0.001, 2.4)), ((-1, -3, 0), (5, -3, 0), (5, 0.001, 0), (-1, 0.001, 0))):
        bm.faces.new([bm.verts.new(v) for v in q])
    bm.to_mesh(wall); bm.free()
    wm = bpy.data.materials.new("wallmat"); wm.use_nodes = True
    wm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.33, 0.3, 1)
    wall.materials.append(wm)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.device = "CPU"
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.0
    so = bpy.data.objects.new("sun", sun); so.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(so)
    cam = bpy.data.cameras.new("cam"); cam.lens = 30
    shots = args[2:] if len(args) > 2 else ["wide"]
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
    views = {"wide": ((1.7, -3.6, 1.9), (1.7, -0.3, 0.6)), "corner": ((1.42, -1.0, 1.08), (1.05, -0.6, 0.82)), "sink": ((0.65, -1.25, 1.55), (0.6, -0.3, 0.8)),
             "low": ((2.2, -1.8, 0.55), (1.6, -0.4, 0.45))}
    for v in [s for s in args if s in views]:
        loc, tgt = views[v]
        co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, "preview_%s.png" % v)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", v)
print("DONE")
