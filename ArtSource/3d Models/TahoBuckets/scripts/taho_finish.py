"""Taho buckets, after prop_stage2: split the baked mesh into body and lid (vertex group "Lid"), give both a real wall
(solidify inward, 2 mm, after the bake so the inner faces reuse the outer texture), optionally add an inner divider wall
across the body (small bucket: two compartments), and export SM_<name>.fbx + SM_<name>_Lid.fbx. Both keep the bucket's
pivot (base centre), so placing them at the same transform gives the closed bucket.
Hook: the body's wall hook (at hook_deg, found with find_hooks.py) is turned to face +X. The lid gets a small wire eye on
its rim wall on the far side (-X); hanging the lid means turning it +90 deg about Y (its top faces out, the eye on top)
and dropping the eye over the hook. That pose is printed as SOCKET LidHang (UE cm / degrees) for the body mesh.
args: -- <SM_x.blend> <out_dir> <SM_name> <wall_m> <divider 0|1> <hook_deg> <hook_top_z_m> <hook_proud_m>"""
import bpy, bmesh, sys, os, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
blend, out, name, wall, divider = a[0], a[1], a[2], float(a[3]), a[4] == "1"
hook_deg, hook_z, hook_proud = float(a[5]), float(a[6]), float(a[7])
bpy.ops.wm.open_mainfile(filepath=blend)
body = bpy.data.objects[name]
def act(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
act(body); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
body.vertex_groups.active_index = body.vertex_groups["Lid"].index; bpy.ops.object.vertex_group_select()
bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
lid = next(o for o in bpy.data.objects if o.type == 'MESH' and o is not body)
lid.name = lid.data.name = name + "_Lid"
import math
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
for o in (body, lid):
    o.vertex_groups.clear()
    o.data.transform(Matrix.Rotation(math.radians(-hook_deg), 4, 'Z')); o.data.update()
co = np.array([v.co for v in body.data.vertices]); lco = np.array([v.co for v in lid.data.vertices])
seam_z = lco[:, 2].min()

if divider:
    # wall and floor found by casting rays from the bucket's axis against the body itself (exact on a low-poly wall)
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    R = float(np.hypot(co[:, 0], co[:, 1]).max())
    top = seam_z - 0.012
    hit = tree.ray_cast(Vector((0, 0, top)), Vector((0, 0, -1)))
    floor = hit[0].z + wall
    def wall_x(h, sgn):
        hit = tree.ray_cast(Vector((0, 0, h)), Vector((sgn, 0, 0))); return abs(hit[0].x) - wall - 0.0008
    hs = list(np.linspace(floor + 0.0005, floor + 0.025, 8)) + list(np.linspace(floor + 0.035, top, 5))
    wp = [wall_x(h, 1) for h in hs]; wn = [wall_x(h, -1) for h in hs]
    ws = wp
    t = 0.0015                                           # half of a 3 mm sheet
    # UVs: a small square on plain outer wall (the body face nearest the front of the wall at mid height)
    bm = bmesh.new(); bm.from_mesh(body.data); bm.faces.ensure_lookup_table(); uvl = bm.loops.layers.uv.active
    target = np.array([0.0, -wall_x((floor + top) / 2, 1), (floor + top) / 2])
    f = min(bm.faces, key=lambda f: np.linalg.norm(np.array(f.calc_center_median()) - target))
    uc = np.mean([l[uvl].uv for l in f.loops], axis=0); us = 0.004
    try:
        im = next(i for i in bpy.data.images if i.name.endswith("_D.png") or "_D" in i.name)
        w_, h_ = im.size; px = np.array(im.pixels[:]).reshape(h_, w_, -1)
        print("DIVIDER uv", uc, "D colour", px[int(uc[1] * h_) % h_, int(uc[0] * w_) % w_, :3])
    except Exception as e:
        print("DIVIDER colour check failed", e)
    outline = [(w, h) for w, h in zip(wp, hs)] + [(-w, h) for w, h in zip(wn[::-1], hs[::-1])]   # up the +x side, down the -x side
    front = [bm.verts.new((x_, -t, z_)) for x_, z_ in outline]; back = [bm.verts.new((x_, t, z_)) for x_, z_ in outline]
    def uvset(nf):
        for l in nf.loops: l[uvl].uv = (uc[0] + us * l.vert.co.x / R, uc[1] + us * (l.vert.co.z - floor) / (top - floor))
    nf = bm.faces.new(front[::-1]); uvset(nf); nf = bm.faces.new(back); uvset(nf)
    n_ = len(outline)
    for i in range(n_):
        j = (i + 1) % n_; nf = bm.faces.new((front[i], front[j], back[j], back[i])); uvset(nf)
    div = [f for f in bm.faces if any(v in front or v in back for v in f.verts)]
    bmesh.ops.recalc_face_normals(bm, faces=div)          # the divider is a closed box: point its faces outward
    bmesh.ops.triangulate(bm, faces=[f for f in div if len(f.verts) > 4])
    bm.normal_update(); bm.to_mesh(body.data); bm.free()
    print("DIVIDER floor %.3f top %.3f +x %s -x %s m" % (floor, top, [round(w, 3) for w in wp], [round(w, 3) for w in wn]))

# --- lid eye: a half ring of 3 mm wire standing out of the rim wall on the -X side
ltree = BVHTree.FromObject(lid, bpy.context.evaluated_depsgraph_get())
lr = np.hypot(lco[:, 0], lco[:, 1]); rim_top = lco[lr > 0.95 * lr.max(), 2].max()
ze = (seam_z + rim_top) / 2                                       # halfway up the lid's rim wall
rw = abs(ltree.ray_cast(Vector((-0.5, 0, ze)), Vector((1, 0, 0)))[0].x)      # from outside: the first hit is the rim wall
rho, wr, SEG, SIDES = 0.008, 0.0015, 12, 8
bm = bmesh.new(); bm.from_mesh(lid.data); uvl = bm.loops.layers.uv.active
n_lid = len(bm.verts)
bm.faces.ensure_lookup_table()
fl = min(bm.faces, key=lambda f: (Vector(f.calc_center_median()) - Vector((-rw, 0, ze))).length)
luc = np.mean([l[uvl].uv for l in fl.loops], axis=0)
rings = []
for i in range(SEG + 1):
    th = math.pi * i / SEG
    c = Vector((-rw + 0.002 - (rho + 0.002) * math.sin(th), rho * math.cos(th), ze))      # ends sink 2 mm into the wall
    tng = Vector((-(rho + 0.002) * math.cos(th), -rho * math.sin(th), 0)).normalized()
    nrm, bin_ = tng.cross(Vector((0, 0, 1))).normalized(), Vector((0, 0, 1))
    rings.append([bm.verts.new(c + wr * (math.cos(2 * math.pi * k / SIDES) * nrm + math.sin(2 * math.pi * k / SIDES) * bin_)) for k in range(SIDES)])
eye = []
for i in range(SEG):
    for k in range(SIDES):
        k2 = (k + 1) % SIDES
        f = bm.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][k2], rings[i][k2])); eye.append(f)
        for l in f.loops: l[uvl].uv = (luc[0] + 0.003 * (l.vert.co.y / rho), luc[1] + 0.003 * ((l.vert.co.z - ze) / wr) * 0.3)
bmesh.ops.recalc_face_normals(bm, faces=eye)
bm.to_mesh(lid.data); bm.free()
print("EYE on lid rim at x %.4f z %.4f" % (-rw, ze))
# --- hang pose: R = +90 deg about Y (lid top -> +X, the eye side -X -> up); the eye's inner top rests on the hook's top
R = Matrix.Rotation(math.radians(90), 4, 'Y')
btree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
r_wall = abs(btree.ray_cast(Vector((0, 0, hook_z - 0.004)), Vector((1, 0, 0)))[0].x)
contact_lid = Vector((-rw - rho + wr, 0, ze))                    # inside of the eye's bend, farthest from the wall
hook_pt = Vector((r_wall + 0.6 * hook_proud, 0, hook_z - 0.002))
T = hook_pt - (R @ contact_lid)
def clear(T):
    M = Matrix.Translation(T) @ R
    lv = [M @ v.co for v in lid.data.vertices]
    lt = BVHTree.FromPolygons(lv, [p.vertices for p in lid.data.polygons])
    return len(lt.overlap(btree))
nudge = 0
while clear(T) and nudge < 40:                                     # push out (and the hook point with it) until the lid clears
    T.x += 0.001; nudge += 1
print("HANG overlap after %d mm nudge: %d" % (nudge, clear(T)))
print("SOCKET LidHang loc_cm (%.2f, %.2f, %.2f) rot_deg pitch -90 yaw 0 roll 0" % (T.x * 100, -T.y * 100, T.z * 100))
for o in (body, lid):
    act(o)
    m = o.modifiers.new("S", 'SOLIDIFY'); m.thickness = wall; m.offset = -1.0; m.use_rim = True; m.use_even_offset = False
    keep = len(co) if o is body else n_lid               # divider / eye are closed already: keep them out of the solidify
    if len(o.data.vertices) > keep:
        vg = o.vertex_groups.new(name="Shell"); vg.add(list(range(keep)), 1.0, 'REPLACE')
        m.vertex_group = "Shell"
    bpy.ops.object.modifier_apply(modifier="S")
    print(o.name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), "dims", tuple(round(d, 3) for d in o.dimensions))
os.makedirs(out, exist_ok=True)
for o in (body, lid):
    act(o)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, o.name + ".fbx"), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                             mesh_smooth_type='FACE', path_mode='STRIP', add_leaf_bones=False, use_tspace=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name + ".blend"))
print("SEAM_Z %.4f" % seam_z, "DONE")
