"""Offline: the timber frame under Lvl_01_Slum's garage roof in the yard (S3), from kit/timber.py (user 2026-12-05: "There is nothing
holding those sheet metals", "like this image except wood"). The roof as story_ground's sheet_roof built it (and the map still has
it, read by analysis/s3_roofs_ue.py): along UE x -2300..-1050, falling along y from -1978 (sheets' underside 330) to -1250 (255);
post rows at y -1265 (GarageRoof_Post0-4) and -1963 (Post5-6). Writes Saved/LinearSlums/s3_roof_frame.json: the pieces to add and
the posts' new heights (they stop under the beams).

Run: "C:/Users/kevin/AppData/Local/Programs/Python/Python311/python.exe" -I Tools/LevelGen/analysis/s3_roof_frame.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from kit.timber import roof_frame  # noqa: E402

OUT = os.path.join(HERE, "..", "..", "..", "Saved", "LinearSlums", "s3_roof_frame.json")
pieces, beam_bottom = roof_frame("GarageRoof", "x", -2300.0, -1050.0, -1978.0, -1250.0, 330.0, 255.0, post_lines=(-1265.0, -1963.0))
posts = {"GarageRoof_Post%d" % i: round(beam_bottom(-1265.0 if i < 5 else -1963.0), 2) for i in range(7)}
json.dump({"add": [{"label": l, "asset": m, "loc": [round(v, 2) for v in p], "rot": [round(v, 3) for v in r], "scale": [round(v, 4) for v in s]}
                   for l, m, p, r, s in pieces], "posts": posts, "tag": "S3", "folder": "Slums/Roofs"}, open(OUT, "w"), indent=1)
for l, m, p, r, s in pieces:
    print(l.ljust(22), [round(v, 1) for v in p], [round(v, 2) for v in r], [round(v, 3) for v in s])
print("post tops:", posts)
# clearances: the lowest timber over the things parked under the roof
for name, (x0, x1, y0, y1, top) in {"Tricycle_S3_0": (-2190, -2032, -1580, -1354, 237.0), "Car_S3_Hatchback": (-1751, -1309, -1614, -1412, 138.4)}.items():
    ys = max(y0, y1)
    lowest = 330.0 + (ys + 1978.0) / 728.0 * (255.0 - 330.0) - 6.0 - 12.0
    print("%s: top %.1f, rafter bottom over it %.1f (clear %.1f)" % (name, top, lowest, lowest - top))
