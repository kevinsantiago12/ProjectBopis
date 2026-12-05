"""Adds a convex-hull collider to the fixed PC set for the headless reimport (the commandlet can't make hulls):
reads <Name>/SM_<Name>.fbx (written by pcset_geo_fix.py), adds UCX_SM_<Name> = convex hull of the 32 farthest-spread hull points,
writes <Name>/SM_<Name>_ue.fbx. Run: blender --background --factory-startup --python pcset_ucx.py -- "<ArtSource/3d Models>" """
import bpy, bmesh, sys, os, numpy as np
ROOT = sys.argv[sys.argv.index("--") + 1]
for name in ("CRTMonitor", "PCTower", "Keyboard"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d = os.path.join(ROOT, name)
    bpy.ops.import_scene.fbx(filepath=os.path.join(d, "SM_%s.fbx" % name))
    o = [x for x in bpy.data.objects if x.type == 'MESH'][0]
    o.name = "SM_" + name
    # hull points, then the 32 farthest-spread of them (seeded with the 6 axis extremes), hulled again
    P = np.array([v.co[:] for v in o.data.vertices])
    bm = bmesh.new()
    for p in P: bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    H = np.array([v.co[:] for v in bm.verts if v.is_valid and v.link_faces]); bm.free()
    pick = sorted({int(H[:, a].argmin()) for a in range(3)} | {int(H[:, a].argmax()) for a in range(3)})
    dist = np.min(np.linalg.norm(H[:, None] - H[pick][None], axis=2), axis=1)
    while len(pick) < 32:
        i = int(dist.argmax()); pick.append(i); dist = np.minimum(dist, np.linalg.norm(H - H[i], axis=1))
    bm = bmesh.new()
    for p in H[pick]: bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=[v for v in r["geom_interior"] + r["geom_unused"] if isinstance(v, bmesh.types.BMVert)], context='VERTS')
    me = bpy.data.meshes.new("ucx"); bm.to_mesh(me); bm.free()
    u = bpy.data.objects.new("UCX_SM_" + name, me); bpy.context.scene.collection.objects.link(u)
    u.matrix_world = o.matrix_world.copy()
    for x in bpy.data.objects: x.select_set(x in (o, u))
    bpy.ops.export_scene.fbx(filepath=os.path.join(d, "SM_%s_ue.fbx" % name), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                             mesh_smooth_type='FACE', path_mode='STRIP', add_leaf_bones=False, use_tspace=True)
    print("UCX", name, "hull verts", len(u.data.vertices), "mesh dims", tuple(round(v, 3) for v in o.dimensions),
          "hull dims", tuple(round(v, 3) for v in u.dimensions))
print("DONE")
