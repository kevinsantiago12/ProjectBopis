"""Zoomed rim cross-sections of Prop_High (high.blend): r vs z for thin slices at 8 angles, outer 25% of radius, top 30%.
Grey lines every 2 mm of height, dark every 10 mm (labelled in the log). args: -- <high.blend> <out.png>"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); o = bpy.data.objects["Prop_High"]
n = len(o.data.vertices); co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
H = co[:, 2].max(); r = np.hypot(co[:, 0], co[:, 1]); th = np.arctan2(co[:, 1], co[:, 0]); R = r.max()
z0 = 0.7 * H; r0 = 0.75 * R; sc = 3000 / (H - z0); W = int((R * 1.02 - r0) * sc) + 20; Hh = int((H - z0) * sc) + 20
panels = []
cols = [(1, 0, 0), (0, 0, 1), (0, .6, 0), (.8, 0, .8)]
for g in range(2):
    img = np.ones((Hh, W, 4), np.float32)
    for mm in range(0, int((H - z0) * 1000) + 1, 2):
        py = int(Hh - 10 - (mm / 1000) * sc)
        if 0 <= py < Hh: img[py, :, :3] = np.minimum(img[py, :, :3], 0.4 if mm % 10 == 0 else 0.85)
    for c, ang in enumerate(np.radians([0, 90, 180, 270]) + g * np.radians(45)):
        d = np.angle(np.exp(1j * (th - ang)))
        k = (np.abs(d * r) < 0.0006) & (co[:, 2] > z0) & (r > r0)
        px = ((r[k] - r0) * sc + 10).astype(int); py = (Hh - 10 - (co[k, 2] - z0) * sc).astype(int)
        ok = (px >= 0) & (px < W) & (py >= 0) & (py < Hh); img[py[ok], px[ok], :3] = cols[c]
    panels.append(img)
img = np.concatenate([panels[0], np.ones((Hh, 20, 4), np.float32), panels[1]], 1)
im = bpy.data.images.new("p", img.shape[1], Hh, alpha=True); im.pixels = img[::-1].ravel(); im.filepath_raw = a[1]; im.file_format = 'PNG'; im.save()
print("RIMPROFILE z0 %.4f m (bottom of image), dark lines every 10 mm from z0, H %.4f, scale %.0f px/m" % (z0, H, sc))
