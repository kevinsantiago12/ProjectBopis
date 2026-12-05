"""Paint Tripo's invented brand out of the retopologized stove's T_GasStove_D.png and _N.png (made by stove_retopo.py; the
lettering is embossed in the normal map too, so run on both). Top-down pixels in the 2048 maps.
ROWS: the front panel's stripes run straight along the texture's Y, so each marked row is replaced with a random clean row
from a band nearby (4-row blends at the ends). BLOCKS: flat panels, where a clean patch from beside the mark (offset dx, dy)
is copied over it with a feathered edge.
Run: blender --background --python paint_out_branding_retopo.py -- <T_GasStove_D.png> <T_GasStove_N.png>"""
import bpy, sys, numpy as np
paths = sys.argv[sys.argv.index("--") + 1:]
ROWS = [   # x0, x1, target rows, clean source rows
    (80, 210, 975, 1064, 1236, 1292),     # sticker on the left red band
    (80, 210, 1203, 1230, 1236, 1292),    # small triangle
    (80, 210, 1293, 1368, 1236, 1292),    # model number
    (80, 210, 1428, 1662, 1666, 1762),    # "CRIDIVN" + crown logo
]
BLOCKS = [  # x0, x1, y0, y1, dx, dy
    (118, 170, 495, 535, 0, 55),          # front strip: letters at the left end
    (300, 340, 495, 535, 0, 55),          # front strip: "V"
    (850, 1010, 490, 540, 0, 60),         # front strip: letters at the right end
    (1365, 1455, 755, 845, -150, 0),      # end face: stamped label
]
for path in paths:
    im = bpy.data.images.load(path); w, h = im.size
    if "_N" in path: im.colorspace_settings.name = 'Non-Color'
    p = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy()
    rng = np.random.default_rng(7)
    for x0, x1, t0, t1, s0, s1 in ROWS:
        src = p[s0:s1, x0:x1].copy()
        for y in range(t0, t1):
            a = min(1.0, (min(y - t0, t1 - 1 - y) + 1) / 5.0)
            p[y, x0:x1] = p[y, x0:x1] * (1 - a) + src[rng.integers(0, len(src))] * a
    for x0, x1, y0, y1, dx, dy in BLOCKS:
        src = p[y0 + dy:y1 + dy, x0 + dx:x1 + dx].copy()
        yy, xx = np.mgrid[y0:y1, x0:x1]
        a = np.minimum(np.minimum(yy - y0, y1 - 1 - yy), np.minimum(xx - x0, x1 - 1 - xx)) + 1
        a = np.clip(a / 6.0, 0, 1)[..., None]
        p[y0:y1, x0:x1] = p[y0:y1, x0:x1] * (1 - a) + src * a
    im.pixels = p[::-1].ravel(); im.save()
    print("PAINTED", len(ROWS), "row jobs +", len(BLOCKS), "blocks in", path)
