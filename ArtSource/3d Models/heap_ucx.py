"""Adds a convex-hull collider to a heap prop for the headless import (the commandlet can't make hulls), after retopo_pass.py.
Reads <dir>/SM_<Name>.fbx, keeps it as SM_<Name>_noucx.fbx, writes SM_<Name>.fbx again with UCX_SM_<Name> = convex hull of the
48 farthest-spread hull points (heaps are walked on, so a few more points than the PC set's 32 keep the slope close).
Same method as PCTower/pcset_ucx.py. Also zeroes metallic (ORM blue) in T_<Name>_ORM.png: Tripo speckles it on stone and sand. Run: blender --background --factory-startup --python heap_ucx.py -- <dir> <Name>"""
import bpy, bmesh, sys, os, shutil, numpy as np
d, name = sys.argv[sys.argv.index("--") + 1:][:2]
src = os.path.join(d, "SM_%s.fbx" % name)
keep = os.path.join(d, "SM_%s_noucx.fbx" % name)
if not os.path.exists(keep):
    shutil.copyfile(src, keep)
bpy.ops.wm.read_factory_settings(use_empty=True)
orm = bpy.data.images.load(os.path.join(d, "T_%s_ORM.png" % name))
px = np.array(orm.pixels[:]).reshape(-1, 4); print("METAL before", round(float(px[:, 2].mean()), 3)); px[:, 2] = 0
orm.pixels[:] = px.ravel(); orm.save()
bpy.ops.import_scene.fbx(filepath=keep)
o = [x for x in bpy.data.objects if x.type == 'MESH'][0]
o.name = "SM_" + name
P = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
bm = bmesh.new()
for p in P: bm.verts.new(p)
bmesh.ops.convex_hull(bm, input=bm.verts[:])
H = np.array([v.co[:] for v in bm.verts if v.is_valid and v.link_faces]); bm.free()
pick = sorted({int(H[:, a].argmin()) for a in range(3)} | {int(H[:, a].argmax()) for a in range(3)})
dist = np.min(np.linalg.norm(H[:, None] - H[pick][None], axis=2), axis=1)
while len(pick) < min(48, len(H)):
    i = int(dist.argmax()); pick.append(i); dist = np.minimum(dist, np.linalg.norm(H - H[i], axis=1))
bm = bmesh.new()
for p in H[pick]: bm.verts.new(p)
r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
bmesh.ops.delete(bm, geom=[v for v in r["geom_interior"] + r["geom_unused"] if isinstance(v, bmesh.types.BMVert)], context='VERTS')
me = bpy.data.meshes.new("ucx"); bm.to_mesh(me); bm.free()
u = bpy.data.objects.new("UCX_SM_" + name, me); bpy.context.scene.collection.objects.link(u)
for x in bpy.data.objects: x.select_set(x in (o, u))
bpy.ops.export_scene.fbx(filepath=src, use_selection=True, apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE',
                         path_mode='STRIP', add_leaf_bones=False, use_tspace=True)
print("UCX", name, "hull verts", len(u.data.vertices), "mesh dims", tuple(round(v, 3) for v in o.dimensions),
      "hull dims", tuple(round(v, 3) for v in u.dimensions))
