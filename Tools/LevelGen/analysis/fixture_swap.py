"""Offline: swaps Lvl_01_Slum's loose light fixtures (a fitting mesh, its arm or glow, its light and fill as separate actors) for the
fixture Blueprints (create_light_fixtures_ue.py), in the outliner folder Slums/Lighting (user 2026-11-13: "swap it throughout the level,
put those new BPs in a lighting folder").

From Saved/LinearSlums/fixtures_dump.json (analysis/fixtures_dump_ue.py). Each fixture keeps its look exactly: the Blueprint actor sits
at the fixture's mount (wall face, ceiling point or lamp mount, +X out of the wall / along the arm), and every part of it is set, on that
instance, to the original piece's world transform and settings (fitting scale and yaw, shadows, lightmap type, cull distance; the light's
place, brightness, reach, source size and length, colour, mobility, shadows, cones). The placed lamps vary in scale and some are
Stationary; the room bulbs hang at different lengths and reach 6.5 or 9 m.

  wall bulb    SM_Light_A_002 with an _Arm        -> BP_Light_WallBulb
  hanging bulb SM_Light_A_002 without             -> BP_Light_HangingBulb
  tube         SM_StreetLamp_05 (+ _Glow)         -> BP_Light_WallTube (a tube without a glow gets its Glow hidden)
  lamp         SM_StreetLamp_02 (+ _Fill or _Fill2) -> BP_Light_StreetLamp
Lights with no fitting left are not touched.

Writes Saved/LinearSlums/fixture_swap_<n>.json (batches of 30) for the bridge.
Run: "C:/Users/kevin/AppData/Local/Programs/Python/Python311/python.exe" -I Tools/LevelGen/analysis/fixture_swap.py"""
import json
import math
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SRC = os.path.join(ROOT, "Saved", "LinearSlums", "fixtures_dump.json")
OUT = os.path.join(ROOT, "Saved", "LinearSlums", "fixture_swap_%d.json")
BPS = "/Game/ThirdPerson/Blueprints/Lights/"
FOLDER = "Slums/Lighting"
BATCH = 30


# ---- UE rotations (FRotationMatrix / FMatrix::Rotator) ------------------------------------------------------------------------------
def axes(rot):
    p, y, r = (math.radians(a) for a in rot)
    SP, CP, SY, CY, SR, CR = math.sin(p), math.cos(p), math.sin(y), math.cos(y), math.sin(r), math.cos(r)
    X = (CP * CY, CP * SY, SP)
    Y = (SR * SP * CY - CR * SY, SR * SP * SY + CR * CY, -SR * CP)
    Z = (-(CR * SP * CY + SR * SY), CY * SR - CR * SP * SY, CR * CP)
    return X, Y, Z


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def rotator(X, Y, Z):
    pitch = math.degrees(math.atan2(X[2], math.hypot(X[0], X[1])))
    yaw = math.degrees(math.atan2(X[1], X[0]))
    _, SY_, _ = axes((pitch, yaw, 0.0))
    roll = math.degrees(math.atan2(dot(Z, SY_), dot(Y, SY_)))
    return [round(pitch, 4), round(yaw, 4), round(roll, 4)]


def rel(actor_pos, actor_yaw, pos, rot):
    """A piece's transform relative to an actor at actor_pos turned actor_yaw (no pitch, roll or scale)."""
    AX, AY, AZ = axes((0.0, actor_yaw, 0.0))
    d = [pos[i] - actor_pos[i] for i in range(3)]
    loc = [round(dot(d, AX), 3), round(dot(d, AY), 3), round(dot(d, AZ), 3)]
    X, Y, Z = axes(rot)
    to_local = lambda v: (dot(v, AX), dot(v, AY), dot(v, AZ))
    return loc, rotator(to_local(X), to_local(Y), to_local(Z))


def check(actor_pos, actor_yaw, loc, rrot, pos, rot):
    """Recompose and compare with the original: world position and the three axes."""
    AX, AY, AZ = axes((0.0, actor_yaw, 0.0))
    w = [actor_pos[i] + AX[i] * loc[0] + AY[i] * loc[1] + AZ[i] * loc[2] for i in range(3)]
    err = max(abs(w[i] - pos[i]) for i in range(3))
    for a, b in zip(axes(rrot), axes(rot)):
        wa = tuple(AX[i] * a[0] + AY[i] * a[1] + AZ[i] * a[2] for i in range(3))
        err = max(err, max(abs(wa[i] - b[i]) for i in range(3)) * 100.0)
    return err


# ---- groups -------------------------------------------------------------------------------------------------------------------------
d = json.load(open(SRC))
M = {m["label"]: m for m in d["meshes"]}
L = {l["label"]: l for l in d["lights"]}
groups, used = [], set()
for m in d["meshes"]:
    if m["mesh"] not in ("SM_Light_A_002", "SM_StreetLamp_02", "SM_StreetLamp_05"):
        continue
    lab = m["label"]
    g = {"fit": m, "arm": M.get(lab + "_Arm"), "glow": M.get(lab + "_Glow"), "light": L.get("Light_" + lab), "fill": None}
    groups.append(g)
    used.update(x["label"] for x in g.values() if x)
# A lamp's fill is the point light 25 cm under its spot, whatever it's called: three are named after the next lamp ("..._Fill2").
fills = [l for l in d["lights"] if "Fill" in l["label"] and l["label"] not in used]
for g in groups:
    s = g["light"]
    if g["fit"]["mesh"] != "SM_StreetLamp_02" or not s:
        continue
    near = [l for l in fills if l["label"] not in used and math.hypot(l["pos"][0] - s["pos"][0], l["pos"][1] - s["pos"][1]) < 3.0
            and 20.0 < s["pos"][2] - l["pos"][2] < 30.0]
    near.sort(key=lambda l: (l["label"] != s["label"] + "_Fill", l["label"]))      # its own name first
    if near:
        g["fill"] = near[0]
        used.add(near[0]["label"])
untouched = [l["label"] for l in d["lights"] if l["label"] not in used]
stacked = [(a["fit"]["label"], b["fit"]["label"]) for i, a in enumerate(groups) for b in groups[i + 1:]
           if all(abs(a["fit"]["pos"][k] - b["fit"]["pos"][k]) < 1.0 for k in range(3))]


def mesh_vals(p):
    return {"CastShadow": p["cast_shadow"], "LightmapType": "ForceVolumetric" if "VOLUMETRIC" in p["lightmap_type"] else "Default",
            "LDMaxDrawDistance": p["max_draw"]}


def light_vals(l):
    v = {"Intensity": l["intensity"], "AttenuationRadius": l["radius"], "SourceRadius": l["source"], "SourceLength": l["length"],
         "LightColor": {"r": l["colour"][0] / 255.0, "g": l["colour"][1] / 255.0, "b": l["colour"][2] / 255.0, "a": 1.0},
         "Mobility": l["mobility"].capitalize(), "CastShadows": l["shadows"]}
    if "outer" in l:
        v.update({"InnerConeAngle": l["inner"], "OuterConeAngle": l["outer"]})
    return v


plan, worst = [], 0.0
for g in groups:
    f = g["fit"]
    fp, fr = f["pos"], f["rot"]
    if f["mesh"] == "SM_Light_A_002" and g["arm"]:
        bp = "BP_Light_WallBulb"
        a = g["arm"]                                    # unrotated box, pivot at its min corner: find its wall end
        lo = a["pos"]
        hi = [lo[i] + a["scale"][i] * 100.0 for i in range(3)]
        ends = [(lo[0], (lo[1] + hi[1]) / 2), (hi[0], (lo[1] + hi[1]) / 2)] if a["scale"][0] > a["scale"][1] else \
            [((lo[0] + hi[0]) / 2, lo[1]), ((lo[0] + hi[0]) / 2, hi[1])]
        wall = max(ends, key=lambda e: math.hypot(e[0] - fp[0], e[1] - fp[1]))
        yaw = math.degrees(math.atan2(fp[1] - wall[1], fp[0] - wall[0]))
        ox, oy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        apos = [fp[0] - ox * 26.0, fp[1] - oy * 26.0, fp[2]]
    elif f["mesh"] == "SM_Light_A_002":
        bp, yaw, apos = "BP_Light_HangingBulb", fr[1], list(fp)
    elif f["mesh"] == "SM_StreetLamp_05":
        bp = "BP_Light_WallTube"
        run, _, out = axes(fr)                              # built by axes: X along the wall, Y down, Z out
        yaw = math.degrees(math.atan2(out[1], out[0]))
        apos = [fp[i] + run[i] * 60.0 * (f["scale"][0] / 0.504) - out[i] * 1.0 for i in range(3)]
    else:
        bp, yaw, apos = "BP_Light_StreetLamp", fr[1] + 180.0, list(fp)
    yaw = (yaw + 180.0) % 360.0 - 180.0
    sec = next((t for t in f["tags"] if len(t) == 2 and t[0] == "S"), "")
    # A part's own transform can't be set on a Blueprint instance through the bridge (it snaps back to the Blueprint's), so a fixture's
    # size is the actor's scale over the Blueprint's fitting: lamps exactly; room bulbs 0.7 / 0.45, their light ending 2 cm lower than
    # the 90.8 cm they had (two odd drops, 102 and 114 cm, become 93). The wall bulbs' fittings lose their random turn.
    sc = f["scale"][0] / {"BP_Light_HangingBulb": 0.45, "BP_Light_StreetLamp": 0.67}.get(bp, f["scale"][0])
    item = {"bp": BPS + bp, "label": f["label"], "tags": f["tags"], "sec": sec, "pos": [round(v, 3) for v in apos], "yaw": round(yaw, 4),
            "scale": round(sc, 5), "comps": {}, "remove": [[x["name"], x["label"]] for x in g.values() if x]}
    parts = [("Fitting", f, "mesh"), ("Arm", g["arm"], "mesh"), ("Glow", g["glow"], "mesh"), ("Light", g["light"], "light"), ("Fill", g["fill"], "light")]
    for comp, p, kind in parts:
        if comp == "Glow" and bp == "BP_Light_WallTube" and not p:
            item["comps"]["Glow"] = {"bVisible": False, "bHiddenInGame": True}
            continue
        if not p:
            continue
        loc, rr = rel(apos, yaw, p["pos"], p["rot"])
        worst = max(worst, check(apos, yaw, loc, rr, p["pos"], p["rot"]))
        item.setdefault("rel", {})[comp] = [loc, rr]          # for the record and the check: where the original stood in the actor's frame
        vals = dict(mesh_vals(p) if kind == "mesh" else light_vals(p))
        if kind == "mesh" and p["mats"]:
            vals["OverrideMaterials"] = [{"refPath": m_} for m_ in p["mats"] if m_]
        item["comps"][comp] = vals
    missing = [c for c, p, _ in parts if not p and not (c == "Glow" and bp == "BP_Light_WallTube")
               and (c, bp) in (("Arm", "BP_Light_WallBulb"), ("Light", bp), ("Fill", "BP_Light_StreetLamp"))]
    if missing:
        item["warn"] = "no original for " + ", ".join(missing)
    plan.append(item)

for i in range(0, len(plan), BATCH):
    json.dump({"folder": FOLDER, "items": plan[i:i + BATCH]}, open(OUT % (i // BATCH), "w"), indent=0)
from collections import Counter
print("fixtures:", len(plan), Counter(p["bp"].rsplit("/", 1)[1] for p in plan))
print("batches:", (len(plan) + BATCH - 1) // BATCH, " worst recompose error (cm, axes x100):", round(worst, 4))
print("warnings:", [(p["label"], p["warn"]) for p in plan if "warn" in p])
print("hidden glows:", [p["label"] for p in plan if p["comps"].get("Glow", {}).get("bVisible") is False])
print("lights left alone:", untouched)
print("fixtures stacked on one spot (kept, for the user):", stacked)
print("pieces removed:", sum(len(p["remove"]) for p in plan))
