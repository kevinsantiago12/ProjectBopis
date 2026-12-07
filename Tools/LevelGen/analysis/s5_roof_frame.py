"""Offline: the timber frame under Lvl_01_Slum's covered-alley lean-to (S5), from kit/timber.py (user 2026-12-06: "also apply the awning
fix", after the yard's garage roof got its frame). The roof as story_interiors' sheet_roof built it (read by analysis/lean_to_dump_ue.py):
along UE y 400..1900, falling along x from the compound wall (-622, sheets' underside 395) to the plywood rooms' back wall (-1500, 335).
No posts: it rests on the compound wall (a plate along it) and on the plywood rooms' walls (top 318): a beam on the back wall's line
(the wall's top runs inside it) and one on the front wall's line, lifted onto the front wall's studs by short timber blocks.
Writes Saved/LinearSlums/s5_roof_frame.json for place_roof_frame_ue.py (ROOF_PLAN=s5_roof_frame.json).

Run: "C:/Users/kevin/AppData/Local/Programs/Python/Python311/python.exe" -I Tools/LevelGen/analysis/s5_roof_frame.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from kit.timber import roof_frame, rest_blocks  # noqa: E402

OUT = os.path.join(HERE, "..", "..", "..", "Saved", "LinearSlums", "s5_roof_frame.json")
S_HI, S_LO, Z_HI, Z_LO = -622.0, -1500.0, 395.0, 335.0
FRONT, BACK, WALL_TOP = -1053.0, -1497.0, 318.0            # the plywood rooms' front and back wall lines (sheet + studs), their top
# the high edge's plate against the compound wall's face (-620), not 2 cm off it: start the frame at the face, its underside followed on
s_hi = -620.5
z_hi = Z_HI + (S_HI - s_hi) / (S_LO - S_HI) * (Z_LO - Z_HI)
pieces, beam_bottom = roof_frame("CoveredAlley", "y", 401.0, 1899.0, s_hi, S_LO, z_hi, Z_LO, post_lines=(FRONT, BACK))
# the front wall's studs (x -1056.2..-1051.2) at the rooms' ends, carried up to the beam
# (the studs either side of a room wall touch: one block over both)
studs = [(400.0, 10.0), (890.0, 20.0), (1390.0, 20.0), (1890.0, 10.0)]
blocks = rest_blocks("CoveredAlley", [(-1056.2, y, 5.0, w) for y, w in studs], WALL_TOP, beam_bottom(FRONT))
print("front beam bottom %.1f, back beam %.1f..%.1f, wall top %.1f" % (beam_bottom(FRONT), beam_bottom(BACK), beam_bottom(BACK) + 15.0, WALL_TOP))
add = [{"label": l, "asset": m, "loc": [round(v, 2) for v in p], "rot": [round(v, 3) for v in r], "scale": [round(v, 4) for v in s]}
       for l, m, p, r, s in pieces]
add += [{"label": l, "asset": m, "loc": [round(v, 2) for v in p], "rot": [0.0, 0.0, 0.0], "scale": [round(v, 4) for v in s], "mats": mats}
        for l, m, p, s, mats in blocks]
json.dump({"add": add, "posts": {}, "tag": "S5", "folder": "Slums/Roofs"}, open(OUT, "w"), indent=1)
for a in add:
    print(a["label"].ljust(24), a["loc"], a["rot"], a["scale"])
