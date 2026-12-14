"""Offline: writes the job that turns a slum house's ground-floor front into a gated patio (user 2026-12-10: "the pattern
with the bottom floor with a "patio gate", try to apply it yo LVL 1", "push the front wall in deeper and make the "patio"").
Pattern: LESSONS.md, *House patterns from the user's photos*. Lvl_01_Slum is hand-edited, so this never rebuilds: it reads
the map's dump (analysis/dump_map_ue.py, DUMP_MAPS=/Game/ThirdPerson/Lvl_01_Slum) and lists, for one face, which actors
move back, which go, and the few new pieces. patio_apply_ue.py (a bridge script body) applies it.

What it does to a face (tiles <house>_<side>0_<a>_*):
  - moves the ground-floor wall tiles and everything on them (window, grille, sill, vents, posters) D cm inward;
  - makes one plain tile a door tile with a picture door, and drops a poster that would cross the door;
  - adds the patio's two side walls, its soffit, and at the lot line a low wall with a cap, open at the gate end;
  - pulls the house's dark core back so the wall has room.
The bands, trims, corner columns and downpipe at the lot line stay: the upper floor still stands on them.

Run: py -3 Tools/LevelGen/patio_job.py M28h3 S 0 [cage] [add]     (cage: grilles on the low wall; add: only the gate and cage, for a patio already built)"""
import json
import zlib
import math
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "LevelGen", "doors"))
import door_pool  # noqa: E402

DUMP = os.path.join(ROOT, "Saved", "LevelGen", "dump_Lvl_01_Slum.json")
M = "/Game/ThirdPerson/BackAlleys/Materials/"
FV = "/Game/Megapack/Meshes/Favela/"
ON_WALL = ("Slums/Blocks", "Slums/Sills", "Slums/Vents", "Slums/Posters", "Slums/Patches", "Slums/Meters", "Slums/WaterMeters",
           "Slums/Decals", "Slums/Graffiti", "Slums/Peel", "Slums/Shutters", "Slums/Signs", "Slums/WallACs", "Slums/Awnings")


# "also have variable color for the new grille" (user 2026-12-10): a patio's cage and gate share one paint, picked per house
STEELS = ["Green", "Grey", "Oxide", "Blue", "Yellow"]


def main(house, side, a, D=180.0, cage=False, add_only=False, tag="S1"):
    acts = json.load(open(DUMP, encoding="utf-8"))["actors"]
    pre = "%s_%s0_%s_" % (house, side, a)
    tiles = sorted([r for r in acts if re.fullmatch(re.escape(pre) + r"\d+", r["label"])], key=lambda r: r["label"])
    assert tiles, "no tiles " + pre
    yaw = tiles[0]["xf"][4]
    c, s = round(math.cos(math.radians(yaw))), round(math.sin(math.radians(yaw)))
    r_, n_ = (c, s), (-s, c)                       # the run, and the outward normal
    inw = (-n_[0], -n_[1])
    z0 = tiles[0]["xf"][2]
    O = tiles[0]["xf"][:2]
    dot = lambda p, v: p[0] * v[0] + p[1] * v[1]
    lens = [t["xf"][6] * (112.5 if "Tile_03" in t["comps"][0]["mesh"] else 225.0) for t in tiles]
    L = sum(lens)
    face_n = dot(O, n_)
    mat = (tiles[0]["comps"][0].get("overrides") or tiles[0]["comps"][0]["mats"])[0].split(".")[0]
    mesh_dir = tiles[0]["comps"][0]["mesh"].rsplit("/", 1)[0] + "/"
    P = lambda run, inn, z: [round(O[0] + r_[0] * run + inw[0] * inn, 1), round(O[1] + r_[1] * run + inw[1] * inn, 1), round(z, 1)]
    yaw_in = math.degrees(math.atan2(inw[1], inw[0]))
    yaw_out = math.degrees(math.atan2(n_[1], n_[0]))

    move, remove, props, spawn = [], [], [], []
    # what rides the wall: within the face's run, on its plane (a hand's depth either side), below the storey line
    door_tile = next((i for i, t in enumerate(tiles) if "WallDoor" in t["comps"][0]["mesh"]), None)
    plain = [i for i, t in enumerate(tiles) if "Wall_Tile_0" in t["comps"][0]["mesh"] and "Tile_03" not in t["comps"][0]["mesh"]
             or "Tile_Blue" in t["comps"][0]["mesh"]]
    new_door = None
    if door_tile is None and plain:
        new_door = plain[-1]
    at_door = door_tile if door_tile is not None else (new_door if new_door is not None else len(tiles) - 1)
    gate_end = 1 if at_door >= len(tiles) / 2.0 else 0          # the gate stands in front of the door
    starts = [sum(lens[:i]) for i in range(len(tiles))]
    if new_door is not None:
        sx = tiles[new_door]["xf"][6]
        d0, d1 = starts[new_door] + 59.7 * sx, starts[new_door] + 177.0 * sx
    for r in acts:
        if not r["comps"] or r["folder"] not in ON_WALL:
            continue
        x, y, z = r["xf"][:3]
        run, off = dot((x - O[0], y - O[1]), r_), dot((x, y), n_) - face_n
        if not (-5 <= run <= L + 5 and -45 <= off <= 45 and z0 - 5 <= z < z0 + 299):
            continue
        lab = r["label"]
        if re.search(r"_(Band|Trim\d+)$", lab) or lab.startswith(("Column_", "Patio_")):
            continue
        if not (lab.startswith(pre) or re.search(r"_%s_%s0_%s_" % (re.escape(house), side, a), lab) or lab.startswith("Sill_" + pre)):
            print("  near the face but not its own, left alone:", lab, r["folder"])
            continue
        half = abs(r["xf"][6]) * 50 if "Plane" in (r["comps"][0].get("mesh") or "") else 0
        if new_door is not None and r["folder"] in ("Slums/Posters", "Slums/Graffiti", "Slums/Patches") and run + half > d0 and run - half < d1:
            remove.append(r["actor"]); print("  across the new door, removed:", lab)
            continue
        if r["folder"] in ("Slums/Posters", "Slums/Graffiti"):
            # User 2026-12-10: "no posters inside the patio". It's somebody's own wall, behind their gate.
            remove.append(r["actor"]); print("  poster inside the patio, removed:", lab)
            continue
        if r["folder"] == "Slums/Awnings" or re.search(r"_Awn\d*$", lab):
            # User 2026-12-10: "if the window is in the patio, dont put an awning". The floor above is its roof.
            remove.append(r["actor"]); print("  awning under the patio's own roof, removed:", lab)
            continue
        xf = list(r["xf"]); xf[0] += inw[0] * D; xf[1] += inw[1] * D
        move.append(dict(actor=r["actor"], xf=xf, comp=r["comps"][0]["comp"]))
        print("  moves:", lab)
    if new_door is not None:
        t = tiles[new_door]
        props.append(dict(comp=t["actor"] + "." + t["comps"][0]["comp"], values={"StaticMesh": {"refPath": mesh_dir + "SM_WallDoor_01.SM_WallDoor_01"}}))
        e = door_pool.BARE[(len(house) * 7 + int(a) + ord(side)) % len(door_pool.BARE)]
        spawn.append(dict(label=pre + "%d_Door" % new_door, asset="/Engine/BasicShapes/Plane", loc=P(starts[new_door] + 111 * sx, D + 2.0, z0 + 109),
                          rot=[0, yaw, 90], scale=[-1.10 * sx, 2.18, 1], mats=[M + e["name"]]))
    # the patio's side walls, facing in
    wall = dict(asset=mesh_dir + "SM_Wall_Tile_03", scale=[D / 112.5, 1, 1], mats=[mat, mat])
    spawn.append(dict(label="Patio_%s_Side0" % house, loc=P(0, 0, z0), rot=[0, yaw_in, 0], **wall))
    spawn.append(dict(label="Patio_%s_Side1" % house, loc=P(L, D, z0), rot=[0, yaw_out, 0], **wall))
    # its soffit: the underside of the floor above
    spawn.append(dict(label="Patio_%s_Soffit" % house, asset="/Engine/BasicShapes/Plane", loc=P(L / 2, D / 2, z0 + 299.5), rot=[0, yaw, 180],
                      scale=[L / 100, D / 100, 1], mats=[M + "MI_BackAlleys_Concrete"], nocoll=True))
    # the low wall at the lot line, between the corner columns, open at the gate end; a capping stone on top
    GATE, COL = 100.0, 12.0
    w0, w1 = (COL, L - COL - GATE) if gate_end else (COL + GATE, L - COL)
    spawn.append(dict(label="Patio_%s_LowWall" % house, asset=mesh_dir + "SM_Wall_14", loc=P(w0, 0, z0), rot=[0, yaw_in, 0],
                      scale=[1, (w1 - w0) / 200.0, 1], mats=[mat]))
    spawn.append(dict(label="Patio_%s_Cap" % house, asset=mesh_dir + "SM_MainBorder_04", loc=P(w0 - 2, 10, z0 + 106 + 7.5), rot=[0, yaw, 0],
                      scale=[(w1 - w0 + 4) / 150.0, 1.1, 1], mats=[]))
    # "have all of it have gates and half have grilles" (user 2026-12-10). The gate: an AsiaSlum barred door, the pack's own
    # steel (bounds x -114.2..1.8, z 5.2..240.5, outer face +Y), fitted to the opening; waist-high on an open patio, to the
    # slab on a caged one. The cage: the scroll window grille, side by side on the cap up to the slab.
    extra = []
    g0 = (L - COL - GATE) if gate_end else COL
    # User 2026-12-10: "the gate it too stretched vertically, need to be same size as the normal doors roughly"; slabs above and
    # below "does not work for me"; "do option 1": the Claude-made scroll gate, in the cage's own steel. Caged: a door-height
    # leaf with a grille transom to the slab (SM_PatioGate_Scroll_Full, 1.00 x 2.98 m). Open: the low gate (1.00 x 1.20 m).
    steel = "/Game/ThirdPerson/Props/ClaudeMade/Shared/Materials/MI_CM_Steel_" + STEELS[zlib.crc32(("13" + house).encode()) % len(STEELS)]
    extra.append(dict(label="Patio_%s_Gate" % house, asset="/Game/ThirdPerson/Props/ClaudeMade/WindowGrille/SM_PatioGate_Scroll_" + ("Full" if cage else "Low"),
                      loc=P(g0 + GATE / 2, 12, z0), rot=[0, yaw, 0], scale=[GATE / 100.0, 1.0, 1.0], mats=[steel]))
    if cage:
        n = max(1, round((w1 - w0) / 115.0))
        pw = (w1 - w0) / n
        for i in range(n):
            extra.append(dict(label="Patio_%s_Cage%d" % (house, i), asset="/Game/ThirdPerson/Props/ClaudeMade/WindowGrille/SM_WindowGrille_Scroll_Window",
                              loc=P(w0 + pw * (i + 0.5), 12, z0 + 121.5), rot=[0, yaw, 0], scale=[pw / 120.0, 1.0, (299.5 - 121.5) / 140.0], mats=[steel]))
    spawn += extra
    for sp in spawn:
        sp["folder"], sp["tag"] = "Slums/Blocks", tag
    if add_only:
        move, remove, props, spawn = [], [], [], extra
    # the dark core behind: give the wall room
    core = next((r for r in acts if r["label"] == "Core_" + house), None)
    if core and not add_only:
        x, y, z, _, _, _, sx_, sy_, sz_ = core["xf"]
        lo = [x, y]; hi = [x + sx_ * 100, y + sy_ * 100]
        ax = 0 if inw[0] else 1
        need = dot(O, inw) + D + 20                      # the wall's back face, along inward
        if inw[ax] > 0 and lo[ax] < need:
            lo[ax] = need
        elif inw[ax] < 0 and -hi[ax] < need:
            hi[ax] = -need
        xf = [round(lo[0], 1), round(lo[1], 1), z, 0, 0, 0, round((hi[0] - lo[0]) / 100, 3), round((hi[1] - lo[1]) / 100, 3), sz_]
        if xf != core["xf"]:
            move.append(dict(actor=core["actor"], xf=xf)); print("  core pulled back:", core["xf"], "->", xf)
    out = os.path.join(ROOT, "Saved", "LinearSlums", "patio_%s.json" % house)
    json.dump(dict(house=house, move=move, remove=remove, props=props, spawn=spawn), open(out, "w"), indent=1)
    print("%s: face %.0f cm, %d move, %d removed, %d new -> %s" % (house, L, len(move), len(remove), len(spawn), out))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[2], 180.0, cage="cage" in a, add_only="add" in a)
