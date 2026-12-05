"""Stage 1: orient the Tripo walis upright (handle up), scale to real length, origin at base;
save the oriented high-poly, and export decimation tests. args: -- <src_fbx> <workdir> <length_m>"""
import bpy, sys, os, numpy as np, time
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]
src, work, length = a[0], a[1], float(a[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
hi = [o for o in bpy.data.objects if o.type == 'MESH'][0]
hi.name = "Walis_High"
bpy.context.view_layer.objects.active = hi; hi.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

me = hi.data
co = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3).astype(np.float64)
c = co.mean(0); X = co - c
w, v = np.linalg.eigh(np.cov(X[::7].T))
axis = v[:, np.argmax(w)]
t = X @ axis
# handle end = the end with the smaller spread around the axis
perp = X - np.outer(t, axis); r = np.linalg.norm(perp, axis=1)
lo_end, hi_end = t < np.percentile(t, 10), t > np.percentile(t, 90)
if r[lo_end].mean() < r[hi_end].mean():
    axis = -axis  # make +axis point at the handle
print("axis", axis.round(3), "raw length", round(t.max() - t.min(), 4))
# rotate axis -> +Z, keep the broom's flat spread facing the camera (2nd axis -> X)
second = v[:, np.argsort(w)[-2]]; second -= axis * (second @ axis); second /= np.linalg.norm(second)
third = np.cross(axis, second)
R = np.array([second, third, axis])            # rows: new X, Y, Z
Y = X @ R.T
Y *= length / (Y[:, 2].max() - Y[:, 2].min())
Y[:, 0] -= (Y[:, 0].max() + Y[:, 0].min()) / 2
Y[:, 1] -= (Y[:, 1].max() + Y[:, 1].min()) / 2
Y[:, 2] -= Y[:, 2].min()
me.vertices.foreach_set("co", Y.astype(np.float32).ravel())
me.update()
print("dims", tuple(round(d, 4) for d in hi.dimensions))
# normals follow the rotation (det(R) may be -1 -> fix winding)
if np.linalg.det(R) < 0:
    me.flip_normals(); print("flipped winding")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(work, "walis_high_oriented.blend"))

# decimation tests (cascade so each step is fast)
prev = hi
for target in (120000, 40000, 16000, 8000):
    t0 = time.time()
    lo = prev.copy(); lo.data = prev.data.copy(); bpy.context.collection.objects.link(lo)
    lo.name = f"Walis_{target}"
    cur = sum(len(p.vertices) - 2 for p in lo.data.polygons)
    m = lo.modifiers.new("D", 'DECIMATE'); m.ratio = target / cur
    bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    bpy.ops.object.modifier_apply(modifier="D")
    tris = sum(len(p.vertices) - 2 for p in lo.data.polygons)
    bpy.ops.export_scene.fbx(filepath=os.path.join(work, f"test_{target}.fbx"), use_selection=True,
                             path_mode='COPY', embed_textures=False, add_leaf_bones=False)
    print(f"TEST {target}: tris {tris} ({time.time()-t0:.0f}s)")
    prev = lo
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(work, "walis_work.blend"))
