"""Scripted build of a Filipino flushless (pour-flush, de-buhos) toilet: a tankless white ceramic pedestal bowl, no seat,
flushed with a tabo from a pail. One loft of rings from the foot, up the pedestal, over the rolled rim and down the bowl to
the water in the trap, plus the water surface and two bolt caps at the foot.
Pivot at the floor, centred in X, on the wall plane (Y = 0); the bowl stands in front of it toward -Y (Blender) = +Y (UE).
UV: one island, u = around (seam at the back), v = along the loft from the foot (v=1 at the top of the texture... stored
Blender-style). The v of the key rings goes to rings.json, which toilet_textures.py uses to place stains.
Slots: Ceramic, Water.
Run: blender --background --factory-startup --python toilet_build.py -- <out dir> [render [views...]]"""
import bpy, bmesh, sys, os, math, json
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
SEG = 56
# (name, centre y, half width x, half length y, z, superellipse n, egg) - foot up, over the rim, down into the bowl
RINGS = [
    ("foot",       -0.255, 0.120, 0.170, 0.000, 2.8, 0.00),
    ("plinth",     -0.255, 0.121, 0.171, 0.012, 2.8, 0.00),
    ("plinth_in",  -0.255, 0.108, 0.158, 0.020, 2.8, 0.00),
    ("ped_lo",     -0.256, 0.100, 0.150, 0.080, 2.6, 0.02),
    ("ped_hi",     -0.266, 0.108, 0.166, 0.170, 2.5, 0.04),
    ("shoulder",   -0.290, 0.140, 0.215, 0.235, 2.3, 0.08),
    ("skirt_lo",   -0.304, 0.167, 0.250, 0.275, 2.2, 0.11),
    ("skirt",      -0.310, 0.177, 0.261, 0.330, 2.15, 0.12),
    ("rim_out",    -0.310, 0.180, 0.265, 0.366, 2.15, 0.12),
    ("rim_round",  -0.310, 0.176, 0.261, 0.380, 2.15, 0.12),
    ("rim_top",    -0.310, 0.163, 0.248, 0.386, 2.15, 0.12),
    ("rim_in_top", -0.310, 0.138, 0.221, 0.385, 2.15, 0.12),
    ("rim_in",     -0.310, 0.130, 0.212, 0.374, 2.15, 0.12),
    ("rim_lip",    -0.310, 0.128, 0.209, 0.356, 2.15, 0.12),   # the lip's underside rolls back under the rim
    ("rim_under",  -0.310, 0.134, 0.216, 0.348, 2.15, 0.12),
    ("bowl_hi",    -0.305, 0.122, 0.196, 0.330, 2.1, 0.12),
    ("bowl_mid",   -0.282, 0.100, 0.156, 0.286, 2.0, 0.10),
    ("bowl_lo",    -0.252, 0.086, 0.112, 0.252, 2.0, 0.06),
    ("water",      -0.236, 0.076, 0.090, 0.236, 2.0, 0.04),
]


def ring(cy, rx, ry, z, n, egg):
    pts = []
    for k in range(SEG):
        t = 2 * math.pi * k / SEG + math.pi / 2       # k = 0 at the back (+Y), so the UV seam is against the wall
        c, s = math.cos(t), math.sin(t)
        sp = lambda a: math.copysign(abs(a) ** (2.0 / n), a)
        w = 1 + egg * s                                # wider at the back, narrower at the front
        pts.append(Vector((rx * w * sp(c), cy + ry * sp(s), z)))
    return pts


bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")
rings = [ring(*r[1:]) for r in RINGS]
# v along the loft: arc length of the ring centroids' profile (front point), normalised
prof = [r[SEG // 2] for r in rings]                    # the front-most point of each ring
acc = [0.0]
for a, b in zip(prof, prof[1:]):
    acc.append(acc[-1] + (b - a).length)
L = acc[-1]
V = [a / L for a in acc]
verts = [[bm.verts.new(p) for p in r] for r in rings]
for i in range(len(rings) - 1):
    for k in range(SEG):
        k1 = (k + 1) % SEG
        f = bm.faces.new((verts[i][k], verts[i][k1], verts[i + 1][k1], verts[i + 1][k]))
        f.smooth = True; f.material_index = 0
        for l, (kk, ii) in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
            l[uvl].uv = (kk / SEG, 1 - V[ii])
# normals should point out of the ceramic; the loft goes foot -> rim -> bowl, check against the first ring
bm.normal_update()
f0 = next(f for f in bm.faces if verts[0][0] in f.verts)
if f0.normal.dot(Vector((verts[0][0].co.x, verts[0][0].co.y + 0.315, 0))) < 0:
    for f in bm.faces: f.normal_flip()
# water surface in the trap
wz = RINGS[-1][4]
wc = Vector((0, RINGS[-1][1], wz))
cv = bm.verts.new(wc)
for k in range(SEG):
    k1 = (k + 1) % SEG
    f = bm.faces.new((cv, verts[-1][k], verts[-1][k1]))
    f.material_index = 1; f.smooth = False
    f.normal_update()
    if f.normal.z < 0: f.normal_flip()
    for l in f.loops:
        l[uvl].uv = ((l.vert.co.x + 0.1) / 0.2, (l.vert.co.y + 0.36) / 0.2)
# bolt caps on the plinth, left and right (ceramic domes, mapped to a clean patch low on the pedestal)
for sx in (-1, 1):
    c = Vector((sx * 0.113, -0.235, 0.012))
    rr, segs = 0.014, 10
    base = [bm.verts.new(c + Vector((rr * math.cos(2 * math.pi * k / segs), rr * math.sin(2 * math.pi * k / segs), 0)))
            for k in range(segs)]
    mid = [bm.verts.new(c + Vector((0.8 * rr * math.cos(2 * math.pi * k / segs), 0.8 * rr * math.sin(2 * math.pi * k / segs), 0.011)))
           for k in range(segs)]
    top = bm.verts.new(c + Vector((0, 0, 0.016)))
    for k in range(segs):
        k1 = (k + 1) % segs
        for f in (bm.faces.new((base[k], base[k1], mid[k1], mid[k])), bm.faces.new((mid[k], mid[k1], top))):
            f.smooth = True; f.material_index = 0
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - c) < 0: f.normal_flip()
            for l in f.loops:
                l[uvl].uv = (0.25 + (l.vert.co.x - c.x) * 0.5, 1 - (V[3] + 0.01 + (l.vert.co.y - c.y) * 0.5))

me = bpy.data.meshes.new("SM_ToiletBowl")
for m in ("Ceramic", "Water"):
    me.materials.append(bpy.data.materials.new(m))
o = bpy.data.objects.new("SM_ToiletBowl", me)
bpy.context.scene.collection.objects.link(o)
# glazed ceramic has no sharp edge: the plinth step and any other hard ring round by 3 mm (Claude-Rules section 9,
# ../../_common/cm_edges.py); the rim is already drawn round in RINGS, the foot on the floor stays square
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_common"))
import cm_edges
splits, rounded, bad = cm_edges.round_object(o, bm, {0: 0.003, 1: 0.0}, segments=2)
if hasattr(me, "use_auto_smooth"):
    me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(60)
print("SM_ToiletBowl tris", sum(len(p.vertices) - 2 for p in me.polygons), "dims", tuple(round(d, 3) for d in o.dimensions),
      "rounded", rounded, "FLIPPED", bad)
os.makedirs(out, exist_ok=True)
json.dump(dict({r[0]: V[i] for i, r in enumerate(RINGS)}, _length_m=L), open(os.path.join(out, "rings.json"), "w"), indent=1)
o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.fbx(filepath=os.path.join(out, "SM_ToiletBowl.fbx"), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                         mesh_smooth_type='FACE', path_mode='STRIP', add_leaf_bones=False, use_tspace=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "ToiletBowl.blend"))

if "render" in args:
    def img(n, lin=False):
        p = os.path.join(out, n + ".png")
        if not os.path.exists(p): return None
        i = bpy.data.images.load(p)
        if lin: i.colorspace_settings.name = "Non-Color"
        return i
    cer, wat = me.materials
    for m in (cer, wat):
        m.use_nodes = True
    b = cer.node_tree.nodes["Principled BSDF"]; nt = cer.node_tree
    d, orm = img("T_ToiletBowl_D"), img("T_ToiletBowl_ORM", True)
    if d:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = d; nt.links.new(t.outputs[0], b.inputs["Base Color"])
    if orm:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = orm
        sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(t.outputs[0], sp.inputs[0])
        nt.links.new(sp.outputs[1], b.inputs["Roughness"])
    else:
        b.inputs["Base Color"].default_value = (0.85, 0.84, 0.8, 1); b.inputs["Roughness"].default_value = 0.1
    wb = wat.node_tree.nodes["Principled BSDF"]
    wb.inputs["Base Color"].default_value = (0.22, 0.22, 0.19, 1); wb.inputs["Roughness"].default_value = 0.03
    sc = bpy.context.scene
    fl = bpy.data.meshes.new("fl"); fo = bpy.data.objects.new("fl", fl); sc.collection.objects.link(fo)
    bm = bmesh.new()
    for q in (((-1.5, 0, 0), (1.5, 0, 0), (1.5, 0, 2), (-1.5, 0, 2)), ((-1.5, -2, 0), (1.5, -2, 0), (1.5, 0, 0), (-1.5, 0, 0))):
        bm.faces.new([bm.verts.new(v) for v in q])
    bm.to_mesh(fl); bm.free()
    fm = bpy.data.materials.new("fm"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.3, 0.32, 0.3, 1)
    fl.materials.append(fm)
    sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.device = "CPU"
    sc.render.resolution_x, sc.render.resolution_y = 1000, 1000
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.0
    so = bpy.data.objects.new("sun", sun); so.rotation_euler = (math.radians(45), 0, math.radians(-35)); sc.collection.objects.link(so)
    cam = bpy.data.cameras.new("cam"); cam.lens = 40
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
    views = {"three": ((0.75, -1.25, 0.95), (0, -0.3, 0.2)), "top": ((0.12, -0.62, 1.15), (0, -0.3, 0.25)),
             "side": ((1.3, -0.32, 0.3), (0, -0.32, 0.2))}
    for v in [s for s in args if s in views]:
        loc, tgt = views[v]
        co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, "preview_%s.png" % v)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", v)
print("DONE")
