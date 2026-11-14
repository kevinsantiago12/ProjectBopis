"""Offline: compares the fixture Blueprints as saved (fixtures_verify.json, from analysis/fixtures_verify_ue.py) with the swap plan
(fixture_swap_*.json) and with the loose fixtures they replaced (fixtures_dump.json): actor place, scale, folder and tags; each part's
settings; and how far each light (and fill) moved from the original light.

Run: "C:/Users/kevin/AppData/Local/Programs/Python/Python311/python.exe" -I Tools/LevelGen/analysis/fixtures_compare.py"""
import glob
import json
import math
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
D = os.path.join(ROOT, "Saved", "LinearSlums")
got = {x["label"]: x for x in json.load(open(os.path.join(D, "fixtures_verify.json")))}
plan = {it["label"]: it for f in sorted(glob.glob(os.path.join(D, "fixture_swap_*.json"))) for it in json.load(open(f))["items"]}
orig = {x["label"]: x for x in json.load(open(os.path.join(D, "fixtures_dump.json")))["lights"]}
bad, moves = [], []
for lab, g in sorted(got.items()):
    p = plan.get(lab)
    if not p:
        bad.append((lab, "not in the plan"))
        continue
    if max(abs(g["pos"][i] - p["pos"][i]) for i in range(3)) > 0.05 or abs(((g["yaw"] - p["yaw"] + 180) % 360) - 180) > 0.01 \
            or abs(g["scale"] - p["scale"]) > 1e-4:
        bad.append((lab, "actor", g["pos"], g["yaw"], g["scale"], p["pos"], p["yaw"], p["scale"]))
    if g["folder"] != "Slums/Lighting" or sorted(g["tags"]) != sorted(p["tags"]):
        bad.append((lab, "folder/tags", g["folder"], g["tags"]))
    for cn, want in p["comps"].items():
        have = g["comps"].get(cn)
        if have is None:
            bad.append((lab, cn, "missing"))
            continue
        for k, w in want.items():
            if k in ("OverrideMaterials",):
                continue
            if k == "bVisible":
                if have["visible"] != w:
                    bad.append((lab, cn, k, have["visible"]))
                continue
            if k == "bHiddenInGame":
                continue
            if k == "LightColor":
                hv = [c / 255.0 for c in have["colour"]]
                if max(abs(hv[i] - w[c]) for i, c in enumerate("rgb")) > 0.01:
                    bad.append((lab, cn, k, have["colour"], w))
                continue
            if k == "Mobility":
                if w.upper() not in have[k]:
                    bad.append((lab, cn, k, have[k], w))
                continue
            if k == "LightmapType":
                if ("VOLUMETRIC" in have[k]) != (w == "ForceVolumetric"):
                    bad.append((lab, cn, k, have[k], w))
                continue
            hv = have.get(k)
            if isinstance(w, bool):
                if hv != w:
                    bad.append((lab, cn, k, hv, w))
            elif hv is None or abs(float(hv) - float(w)) > 0.05:
                bad.append((lab, cn, k, hv, w))
    for cn, suf in (("Light", ""), ("Fill", "_Fill")):
        if cn in g["comps"] and cn in p["comps"]:
            o = orig.get("Light_" + lab + suf) or next((orig[r[1]] for r in p["remove"] if r[1] in orig and ("Fill" in r[1]) == (cn == "Fill")), None)
            if o:
                moves.append((round(math.dist(o["pos"], g["comps"][cn]["world"]), 1), lab, cn))
print("checked:", len(got), " problems:", len(bad))
for b in bad[:30]:
    print("  ", b)
moves.sort(reverse=True)
print("light moved from the original (cm), worst:", moves[:6])
print("lights within 3 cm:", sum(1 for m in moves if m[0] <= 3.0), "of", len(moves))
