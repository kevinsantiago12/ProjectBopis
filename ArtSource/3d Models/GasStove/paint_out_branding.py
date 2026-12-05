"""Paint the Tripo-invented brand (crown logo, "CRIDIVN", model number, sticker) and the side strip's stamped marks out of
T_GasStove_D.png (the game-ready bake, not the Tripo source). The panel stripes run straight along the texture's Y, so each
marked row is replaced with a clean row from the same stripe set nearby (picked at random from a clean band, so the grain
varies), with 4 px blends at the ends. Re-run after any re-bake: stage2 overwrites T_GasStove_D.png.
Coordinates are top-down pixels in the 2048 texture.
The lettering is also embossed in the normal map, so run it on T_GasStove_N.png too (same rows; the panel's normals are
uniform along its length as well).
Run: blender --background --python paint_out_branding.py -- <T_GasStove_D.png> <T_GasStove_N.png>"""
import bpy, sys, numpy as np
paths = sys.argv[sys.argv.index("--") + 1:]

# (x0, x1, target rows y0..y1, clean source band y0..y1)
JOBS = [
    (55, 180, 1505, 1770, 1468, 1498),   # crown logo + "CRIDIVN" + model number
    (136, 176, 1924, 1976, 1755, 1790),  # sticker near the lower knob (right red band only)
    (1424, 1482, 1122, 1280, 1296, 1352),  # side strip: stamped letters
    (1424, 1482, 1392, 1470, 1296, 1352),  # side strip: marks above the switch
    (1424, 1482, 1570, 1630, 1296, 1352),  # side strip: marks below the switch
    (1424, 1482, 1660, 1768, 1296, 1352),  # side strip: marks and triangle
    (1424, 1482, 1862, 1958, 1296, 1352),  # side strip: bottom letters
    (1466, 1534, 680, 818, 826, 876),      # end face: faint stamped label under the switch
]
for path in paths:
    im = bpy.data.images.load(path); w, h = im.size
    if "_N" in path: im.colorspace_settings.name = 'Non-Color'
    p = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy()   # top-down
    rng = np.random.default_rng(7)                       # same row picks in every map, so D and N stay in step
    for x0, x1, t0, t1, s0, s1 in JOBS:
        src = p[s0:s1, x0:x1]
        for y in range(t0, t1):
            new = src[rng.integers(0, len(src))]
            d = min(y - t0, t1 - 1 - y)
            a = min(1.0, (d + 1) / 5.0)                  # blend the first/last 4 rows
            p[y, x0:x1] = p[y, x0:x1] * (1 - a) + new * a
    im.pixels = p[::-1].ravel()
    im.save()
    print("PAINTED", len(JOBS), "regions in", path)
