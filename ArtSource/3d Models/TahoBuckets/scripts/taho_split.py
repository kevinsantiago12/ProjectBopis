"""Taho buckets: split the high-poly (Prop_High in high.blend, already straightened and scaled by prop_stage1) into body and
lid where they really part: the lid's upright rim wall comes down outside and its bottom edge sits on the body's rolled lip
at height zj (read off rim_profile.py's cross-sections). Lid = everything above zj inside the rim wall's outer face (measured
per angle just above zj); the lip, even where it rises past zj outside that face, stays body. Decimate each part, and join
each pair of lows into Prop_<body>_<lid> with vertex group "Lid" so stage 2 bakes one texture set for both.
args: -- <high.blend> <workdir> <body1,lid1;body2,lid2;...> <zj metres>"""
import bpy, sys, os, time, numpy as np, bmesh
a = sys.argv[sys.argv.index("--") + 1:]
blend, work, zj = a[0], a[1], float(a[3]); pairs = [tuple(int(v) for v in p.split(",")) for p in a[2].split(";")]
bpy.ops.wm.open_mainfile(filepath=blend)
hi = bpy.data.objects["Prop_High"]; me = hi.data
n = len(me.vertices); co = np.empty(n * 3, np.float64); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
H = co[:, 2].max(); x, y, z = co[:, 0], co[:, 1], co[:, 2]
r = np.hypot(x, y); th = np.arctan2(y, x); NS = 360
sec = ((th + np.pi) / (2 * np.pi) * NS).astype(int) % NS
R = np.percentile(r[z > 0.7 * H], 99)
rs = np.full(NS, np.nan)
for s in range(NS):                                   # outer face of the lid's rim wall, 2-8 mm above the joint
    k = (sec == s) & (z > zj + 0.002) & (z < zj + 0.008)
    rs[s] = r[k].max() + 0.0005
def circ_median(v, w=5):
    p = np.r_[v[-w:], v, v[:w]]; return np.array([np.nanmedian(p[i:i + 2 * w + 1]) for i in range(len(v))])
rs = circ_median(rs)
print("SEAM zj %.4f, rim wall r %.4f-%.4f (R %.4f)" % (zj, rs.min(), rs.max(), R))
# classify faces by centroid
bm = bmesh.new(); bm.from_mesh(me)
# slice at the joint first, so the lid's bottom edge and the body's lip get a clean ring instead of a triangle staircase
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zj), plane_no=(0, 0, 1))
bm.faces.ensure_lookup_table()
fc = np.array([f.calc_center_median() for f in bm.faces])
fr = np.hypot(fc[:, 0], fc[:, 1]); fs = ((np.arctan2(fc[:, 1], fc[:, 0]) + np.pi) / (2 * np.pi) * NS).astype(int) % NS
lid = (fc[:, 2] > zj) & ((fr < rs[fs]) | (fc[:, 2] > zj + 0.004))   # the lip rises only ~2 mm past zj
print("LID faces %d of %d" % (lid.sum(), len(lid)))
def make_part(name, mask):
    b2 = bm.copy(); b2.faces.ensure_lookup_table()
    bmesh.ops.delete(b2, geom=[f for f, keep in zip(b2.faces, mask) if not keep], context='FACES')
    m2 = bpy.data.meshes.new(name); b2.to_mesh(m2); b2.free()
    for mt in me.materials: m2.materials.append(mt)
    o = bpy.data.objects.new(name, m2); bpy.context.collection.objects.link(o); return o
body_hi, lid_hi = make_part("High_Body", ~lid), make_part("High_Lid", lid)
for o in (body_hi, lid_hi):
    bm2 = bmesh.new(); bm2.from_mesh(o.data)
    print(o.name, "tris", len(bm2.faces), "boundary edges", sum(1 for e in bm2.edges if e.is_boundary),
          "loose parts?", "dims", tuple(round(d, 3) for d in o.dimensions)); bm2.free()
def act(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def dec(src, t, name):
    o = src.copy(); o.data = src.data.copy(); bpy.context.collection.objects.link(o); o.name = name
    m = o.modifiers.new("D", 'DECIMATE'); m.ratio = t / len(o.data.polygons); act(o); bpy.ops.object.modifier_apply(modifier="D")
    return o
for tb, tl in pairs:
    t0 = time.time()
    b, l = dec(body_hi, tb, "b"), dec(lid_hi, tl, "l")
    vg = l.vertex_groups.new(name="Lid"); vg.add(list(range(len(l.data.vertices))), 1.0, 'REPLACE')
    b.vertex_groups.new(name="Lid")
    bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); l.select_set(True); bpy.context.view_layer.objects.active = b
    bpy.ops.object.join(); b.name = "Prop_%d_%d" % (tb, tl)
    act(b); bpy.ops.export_scene.fbx(filepath=os.path.join(work, "test_%d_%d.fbx" % (tb, tl)), use_selection=True, add_leaf_bones=False)
    print("TEST %s tris %d (%.0fs)" % (b.name, sum(len(p.vertices) - 2 for p in b.data.polygons), time.time() - t0))
# parts as fbx for review renders of the split itself
for o in (body_hi, lid_hi):
    act(o); bpy.ops.export_scene.fbx(filepath=os.path.join(work, o.name + ".fbx"), use_selection=True, add_leaf_bones=False,
                                    path_mode='COPY', embed_textures=False)
bpy.data.objects.remove(body_hi); bpy.data.objects.remove(lid_hi)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(work, "work.blend"))
print("DONE")
