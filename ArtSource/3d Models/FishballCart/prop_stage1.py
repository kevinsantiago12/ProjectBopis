"""Generic stage 1 for an upright Tripo prop: uniform scale so one axis hits a real size, origin at base centre,
save the scaled high-poly, export decimation tests. args: -- <src_fbx> <workdir> <axis x|y|z> <metres> <t1,t2,...>"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]
src, work, axis, size, targets = a[0], a[1], a[2], float(a[3]), [int(x) for x in a[4].split(",")]
os.makedirs(work, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
hi = [o for o in bpy.data.objects if o.type == 'MESH'][0]; hi.name = "Prop_High"
bpy.context.view_layer.objects.active = hi; hi.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
i = "xyz".index(axis)
s = size / hi.dimensions[i]
hi.scale = (s, s, s); bpy.ops.object.transform_apply(scale=True)
bb = [hi.matrix_world @ __import__("mathutils").Vector(c) for c in hi.bound_box]
cx = (min(v.x for v in bb) + max(v.x for v in bb)) / 2; cy = (min(v.y for v in bb) + max(v.y for v in bb)) / 2
hi.location = (-cx, -cy, -min(v.z for v in bb)); bpy.ops.object.transform_apply(location=True)
print("SCALE", round(s, 4), "DIMS", tuple(round(d, 3) for d in hi.dimensions))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(work, "high.blend"))
prev = hi
for t in targets:
    t0 = time.time()
    lo = prev.copy(); lo.data = prev.data.copy(); bpy.context.collection.objects.link(lo); lo.name = f"Prop_{t}"
    m = lo.modifiers.new("D", 'DECIMATE'); m.ratio = t / sum(len(p.vertices) - 2 for p in lo.data.polygons)
    bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    bpy.ops.object.modifier_apply(modifier="D")
    bpy.ops.export_scene.fbx(filepath=os.path.join(work, f"test_{t}.fbx"), use_selection=True, add_leaf_bones=False)
    print(f"TEST {t}: tris {sum(len(p.vertices) - 2 for p in lo.data.polygons)} ({time.time()-t0:.0f}s)")
    prev = lo
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(work, "work.blend"))
