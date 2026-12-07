"""Offline: furniture for S4's first room, H1's back room in Lvl_01_Slum (2026-12-07; user: "S4, first room in in an office so put a
desk and couch in there", then "Replace them" of the placeholder blocks SM_Cube5/6/7). Room from analysis/dump_room_ue.py
(Saved/LinearSlums/room_H1K.json): inside x -1029..-608.5, y -1979..-1391.5, floor 18. The yard door is on the back wall (x -1030,
y -1892..-1782, swings in to x -940), the door to the front room on the partition (x -600, y -1545..-1435, swings in to x -690);
windows on the west wall (y -1980, x -881..-769) and the back wall (y -1621..-1509), sills at 110.
- Desk: QAPoliceStation BP_SteelTankerDesk_A (the steel tanker desk with its drawers; 76 x 152 x 74, drawers on its +X side) under the
  west window, its drawers to the room (yaw 90).
- Chair: SM_ChairOffice_Green (faces its -X) at the desk, tucked 5 cm under its edge (yaw 90).
- Sofa: AsiaSlum SM_Sofa_A_001 (228 x 94 x 97, faces its +Y) against the back wall under its window, facing the room (yaw -90).
The way from the yard door to the front room's door passes clear of all three. Writes Saved/LinearSlums/furnish_h1_office.json
for place_furniture_ue.py.

Run: "C:/Users/kevin/AppData/Local/Programs/Python/Python311/python.exe" -I Tools/LevelGen/analysis/furnish_h1_office.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "..", "Saved", "LinearSlums", "furnish_h1_office.json")
FLOOR = 18.0
WALL_W, WALL_BACK = -1979.0, -1029.0           # inner faces: west wall (y), back wall (x)

desk = {"label": "H1_Office_Desk", "asset": "/Game/QAPoliceStation/Blueprints/BP_SteelTankerDesk_A",
        "loc": [-825.0, WALL_W + 3.0 + 38.1, FLOOR], "rot": [0.0, 90.0, 0.0], "scale": [1, 1, 1]}
chair = {"label": "H1_Office_Chair", "asset": "/Game/QAPoliceStation/Meshes/Props/SM_ChairOffice_Green",
         "loc": [-825.0, WALL_W + 3.0 + 76.2 + 33.4 - 5.0, FLOOR], "rot": [0.0, 90.0, 0.0], "scale": [1, 1, 1]}
sofa = {"label": "H1_Office_Sofa", "asset": "/Game/AsiaSlum/FBX/Interior/SM_Sofa_A_001",
        "loc": [WALL_BACK + 9.0 + 46.9, -1565.0, FLOOR + 0.5], "rot": [0.0, -90.0, 0.0], "scale": [1, 1, 1]}
# the back window's frame stands 8 cm into the room from 106.6 up and the sofa's back is 97 tall: 9 cm off the wall, not 2 (2026-12-07)
plan = {"remove": [{"label": l, "mesh": "SM_Cube"} for l in ("SM_Cube5", "SM_Cube6", "SM_Cube7")]
        + [{"label": "H1_Office_Sofa", "mesh": "SM_Sofa_A_001"}],          # re-placed after the first run
        "add": [desk, chair, sofa], "tag": "S4", "folder": "Slums/Interiors/Furniture",
        "room": [-1029.0, -1979.0, FLOOR, -608.5, -1391.5, 350.0]}
json.dump(plan, open(OUT, "w"), indent=1)
for a in plan["add"]:
    print(a["label"].ljust(18), a["loc"], a["rot"][1])
# the way through: yard door (-1030, -1837) to the front room's door (-600, -1490)
for x in (-933.0, -825.0, -749.0):
    t = (-1030.0 - x) / (-1030.0 + 600.0)
    print("path at x %.0f: y %.0f" % (x, -1837.0 + t * 347.0))
