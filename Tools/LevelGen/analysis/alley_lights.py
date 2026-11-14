"""Offline: the covered alley's light pass for Lvl_01_Slum (user 2026-11-13: "do a light pass on the alley", then "Yes, place them").

Before it, the alley (S5) had only the three plywood rooms' bulbs: nothing lit the covered alley itself or the open alley up to the bodega
door. Four lights, all from fittings the level already uses, all static point lights (no spot light, so no fill is needed), pools with
dark between them (the layout calls F5's alley "Dim"):
  1. a bulb on a rusty wall arm over H4's back door, beside it, where you come into the alley (the street's door bulb);
  2. a bare bulb hanging from the lean-to between the second and third plywood rooms (the rooms' own bulb);
  3. a fluorescent tube halfway up the open alley, on its east compound wall (the street's tube, cool white);
  4. a bulb on a rusty wall arm over the bodega's door (the street's door bulb).
Every fitting copies its template's component settings in the map (collision, shadow: the bulbs don't shadow their own light, 2026-11-09,
lightmap type, materials, cull distance); every light copies its template's and gets the colour below.

Faces from analysis/alley_faces_ue.py (2026-11-13): H4's back wall faces the alley at UE y 400 (its trim proud to 407 at z 351-367, so
the arm stays under it); the lean-to's underside falls from 395 cm at x -622 to 335 at x -1500; the open alley's east compound wall faces
it at y 2330, 350 cm tall, ground at 0; the bodega's south wall faces it at x 1050, solid over its door (y 1975-2275) from 258 cm.

Writes Saved/LinearSlums/alley_lights.json for the bridge.
Run: "C:/Users/kevin/AppData/Local/Programs/Python/Python311/python.exe" -I Tools/LevelGen/analysis/alley_lights.py"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "Saved", "LinearSlums", "alley_lights.json")
BULB = "/Game/AsiaSlum/FBX/SM_Light_A_002"
CUBE = "/Game/LevelPrototyping/Meshes/SM_Cube"
TUBE, GLOW = "/Game/Megapack/Meshes/Favela/SM_StreetLamp_05", "/Game/Megapack/Meshes/Favela/SM_StreetLamp_06"
COL_BULB, COL_ROOM, COL_TUBE = [1.0, 0.72, 0.44], [1.0, 0.702, 0.42], [0.859, 1.0, 0.902]
T_DOOR, T_ROOM, T_TUBE = "Bulb_M26h1b_N0_0_1", "Bulb_PLY_PR1_00", "Tube_M22h6_S1_0_0"      # templates in the map (by label)
items = []


def mesh(label, asset, pos, rot, scale, tmpl):
    items.append({"label": label, "kind": "mesh", "asset": asset, "pos": [round(v, 2) for v in pos], "rot": rot,
                  "scale": [round(v, 4) for v in scale], "template": tmpl})


def light(label, pos, tmpl, colour):
    items.append({"label": label, "kind": "PointLight", "pos": [round(v, 2) for v in pos], "rot": [0, 0, 0], "scale": [1, 1, 1],
                  "template": tmpl, "colour": colour})


def wall_bulb(name, x, y, top, out, yaw):
    """The street's door bulb (scale 0.7, its light 124 x 0.7 below the fitting's top) on an arm from 1 cm inside the wall to the fitting.
    out: the wall's outward normal in the plan (UE x, y), unit."""
    k = 0.7
    mesh("Bulb_" + name, BULB, (x, y, top), [0, yaw, 0], (k, k, k), T_DOOR)
    wx, wy = x - out[0] * 27.0, y - out[1] * 27.0           # 1 cm inside the wall face, the fitting 26 cm out
    x0, x1 = sorted((wx, x))
    y0, y1 = sorted((wy, y))
    mesh("Bulb_%s_Arm" % name, CUBE, (x0 - 1.1, y0 - 1.1, top - 1.1), [0, 0, 0], ((x1 - x0 + 2.2) / 100.0, (y1 - y0 + 2.2) / 100.0, 0.022),
         T_DOOR + "_Arm")
    light("Light_Bulb_" + name, (x, y, top - 124.0 * k), "Light_" + T_DOOR, COL_BULB)


# 1. Over H4's back door: wall face y 400 (normal +y), beside the door (jambs x -832.5..-722.5), under the trim (z 351).
wall_bulb("CA1_H4Door", -680.0, 426.0, 340.0, (0.0, 1.0), 23.0)
# 2. Hanging from the lean-to between the second and third plywood rooms (the partition at y 1399): its underside at x -830 is
#    395 - (830 - 622) * 60 / 878 = 380.8. The rooms' bulb: scale 0.45, its light 59.8 below.
under = 395.0 - (830.0 - 622.0) * 60.0 / 878.0
mesh("Bulb_CA1_Hang", BULB, (-830.0, 1420.0, under - 0.8), [0, 211.0, 0], (0.45, 0.45, 0.45), T_ROOM)
light("Light_Bulb_CA1_Hang", (-830.0, 1420.0, under - 0.8 - 59.8), "Light_" + T_ROOM, COL_ROOM)
# 3. The street's tube (street.py `_tube`) on the east compound wall, face y 2330, normal -y; run along -x so the fitting's axes have the
#    template's handedness (X run, Y down, Z out): rotation (0, 180, 90). Base 1 cm off the wall at z 300, clear of the tank stand
#    (x -450..-300) and the crates on the west side.
k, x_, y_, z_ = 0.504, 210.0, 2329.0, 300.0
run, down, out = (-1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, -1.0, 0.0)
mesh("Tube_CA2_E", TUBE, (x_, y_, z_), [0, 180.0, 90.0], (k, k, k), T_TUBE)
mesh("Tube_CA2_E_Glow", GLOW, tuple((x_, y_, z_)[i] + run[i] * 6.7 * k + down[i] * 11.9 * k + out[i] * 7.9 * k for i in range(3)),
     [0, 180.0, 90.0], (k, k, k), T_TUBE + "_Glow")
light("Light_Tube_CA2_E", (x_ + run[0] * 60.0, y_ + out[1] * 20.0, z_ - 8.0), "Light_" + T_TUBE, COL_TUBE)
# 4. Over the bodega's door: wall face x 1050 (normal -x), off the door's middle (y 2125) towards its south jamb.
wall_bulb("CA2_BodDoor", 1024.0, 2200.0, 360.0, (-1.0, 0.0), 127.0)

json.dump({"items": items, "tag": "S5", "folder": "Slums/Lights"}, open(OUT, "w"), indent=1)
for it in items:
    print(it["label"].ljust(26), it["kind"].ljust(10), it["pos"], it["scale"])
