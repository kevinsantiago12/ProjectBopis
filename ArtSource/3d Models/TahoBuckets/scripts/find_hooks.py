"""List fittings sticking out of a bucket's wall: per 2-degree sector, how far the outermost vert in each 5 mm height band
stands proud of the wall (median radius of that band). args: -- <high.blend> <zmin> <zmax>"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); zmin, zmax = float(a[1]), float(a[2])
o = bpy.data.objects["Prop_High"]; n = len(o.data.vertices); co = np.empty(n * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
r = np.hypot(co[:, 0], co[:, 1]); th = np.degrees(np.arctan2(co[:, 1], co[:, 0])) % 360
hits = []
for z0 in np.arange(zmin, zmax, 0.005):
    k = (co[:, 2] >= z0) & (co[:, 2] < z0 + 0.005)
    if k.sum() < 100: continue
    wall = np.percentile(r[k], 60)
    for s in range(0, 360, 2):
        kk = k & (th >= s) & (th < s + 2)
        if kk.sum() == 0: continue
        p = r[kk].max() - wall
        if p > 0.006: hits.append((s, round(z0, 3), round(p * 1000)))
# group by angle
from collections import defaultdict
g = defaultdict(list)
for s, z, p in hits: g[s].append((z, p))
prev = None; grp = []
for s in sorted(g):
    if prev is not None and s - prev > 4: print("FITTING at %d-%d deg: z %.3f-%.3f m, proud up to %d mm" % (grp[0][0], grp[-1][0], min(z for _, zz in grp for z, _ in zz), max(z for _, zz in grp for z, _ in zz), max(p for _, zz in grp for _, p in zz))); grp = []
    grp.append((s, g[s])); prev = s
if grp: print("FITTING at %d-%d deg: z %.3f-%.3f m, proud up to %d mm" % (grp[0][0], grp[-1][0], min(z for _, zz in grp for z, _ in zz), max(z for _, zz in grp for z, _ in zz), max(p for _, zz in grp for _, p in zz)))
