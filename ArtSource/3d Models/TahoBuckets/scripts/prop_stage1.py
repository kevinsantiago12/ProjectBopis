"""Generic stage 1 for an upright Tripo prop: uniform scale so one axis hits a real size, origin at base centre,
save the scaled high-poly, export decimation tests. args: -- <src_fbx> <workdir> <axis x|y|z> <metres> <t1,t2,...> [lo:hi]
Optional lo:hi straightens a lopsided top (taho buckets): rotate so the base plane is level, then fit the rim plane and shear
its tilt out of everything above, ramped in between heights lo and hi (fractions of the height) so the wall bends smoothly.
The shear is vertical only, so a round lid stays round seen from above."""
import bpy, sys, os, time
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
src, work, axis, size, targets = a[0], a[1], a[2], float(a[3]), [int(x) for x in a[4].split(",") if int(x) > 0]
os.makedirs(work, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
hi = [o for o in bpy.data.objects if o.type == 'MESH'][0]; hi.name = "Prop_High"
bpy.context.view_layer.objects.active = hi; hi.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def rim_plane(co, top):
    """Plane z = a x + b y + c through the rim: per 72 angle sectors, the outer verts' max z in the top quarter (or min z in
    the bottom 15%). Returns (a, b, c, tilt in degrees)."""
    z0, H = co[:, 2].min(), np.ptp(co[:, 2])
    cx, cy = (co[:, 0].min() + co[:, 0].max()) / 2, (co[:, 1].min() + co[:, 1].max()) / 2
    x, y, z = co[:, 0] - cx, co[:, 1] - cy, co[:, 2] - z0
    r = np.hypot(x, y); sec = ((np.arctan2(y, x) + np.pi) / (2 * np.pi) * 72).astype(int) % 72
    band = z >= 0.75 * H if top else z <= 0.15 * H
    P = []
    for s_ in range(72):
        k = np.where(band & (sec == s_))[0]
        if len(k) < 10: continue
        k = k[r[k] > 0.85 * r[k].max()]
        i = k[np.argmax(z[k])] if top else k[np.argmin(z[k])]
        P.append((co[i, 0], co[i, 1], co[i, 2]))
    P = np.array(P); A = np.c_[P[:, 0], P[:, 1], np.ones(len(P))]
    a, b, c = np.linalg.lstsq(A, P[:, 2], rcond=None)[0]
    return a, b, c, float(np.degrees(np.arctan(np.hypot(a, b))))


if len(a) > 5:
    lo, hi_ = (float(v) for v in a[5].split(":"))
    me = hi.data; n = len(me.vertices); co = np.empty(n * 3, np.float64); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    print("BEFORE base tilt %.2f, top tilt %.2f deg" % (rim_plane(co, False)[3], rim_plane(co, True)[3]))
    for _it in range(4):                                  # iterate: the fitted rim points shift after each turn
        ba, bb_, _, _ = rim_plane(co, False)                 # level the base: rotate its normal onto +Z
        nrm = np.array([-ba, -bb_, 1.0]); nrm /= np.linalg.norm(nrm)
        ax = np.cross(nrm, [0, 0, 1.0]); s_ = np.linalg.norm(ax); cth = nrm[2]
        if s_ > 1e-9:
            ax /= s_; K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
            R = np.eye(3) + s_ * K + (1 - cth) * K @ K
            ctr = co.mean(0); co = (co - ctr) @ R.T + ctr
    ta, tb, _, _ = rim_plane(co, True)                    # shear the rest of the top tilt out, ramped up the wall
    z0, H = co[:, 2].min(), np.ptp(co[:, 2])
    cx, cy = (co[:, 0].min() + co[:, 0].max()) / 2, (co[:, 1].min() + co[:, 1].max()) / 2
    u = np.clip(((co[:, 2] - z0) / H - lo) / (hi_ - lo), 0, 1); w = u * u * (3 - 2 * u)
    co[:, 2] -= (ta * (co[:, 0] - cx) + tb * (co[:, 1] - cy)) * w
    print("AFTER  base tilt %.2f, top tilt %.2f deg (ramp %.2f-%.2f)" % (rim_plane(co, False)[3], rim_plane(co, True)[3], lo, hi_))
    me.vertices.foreach_set("co", co.ravel().astype(np.float32)); me.update()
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
