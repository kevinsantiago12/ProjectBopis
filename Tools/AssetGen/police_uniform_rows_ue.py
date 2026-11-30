"""Headless. Adds the PNP uniform to the Character Customizer: new rows PNP_Shirt_01B, PNP_Pants_01, PNP_Cap_01 in
ApparelPack_01's `+` apparel tables (male and female), each a copy of CC's police row with one colour option, "PNP", that
uses the instances from police_uniform_ue.py. Then DT_Outfits_PH_M -> Police_Officer wears them (short sleeves only,
PNP_Cap_01 in place of Officer_Hat_01). CC's own rows are left as they are. Re-running replaces the PNP rows.

A dry run by default: the tables are changed in memory, re-exported and checked (every other row unchanged, the new rows
pointing at the PNP instances), and nothing is saved. POLICE_ROWS_SAVE=1 saves them. Saving needs the editor CLOSED:
it has these tables loaded and would keep (and could save back) its own copies.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\police_uniform_rows_ue.py"""
import copy
import json
import os

import unreal

SAVE = os.environ.get("POLICE_ROWS_SAVE", "") == "1"
AP = "/Game/CharacterCustomizer/Characters/CCMH/Apparel/ApparelPack_01"
PNP = "/Game/Characters/CC/Apparel/Police"
NO_PRINT = "/Game/CharacterCustomizer/Base_Materials/Textures/T_Transparent.T_Transparent"
OUTFITS = "/Game/Characters/CC/Presets/DT_Outfits_PH_M"
# must match police_uniform_ue.py (a colour option's Main Tint / Tint R/G/B / Print overwrite the instance's own)
SHIRT_TINT = (0.95, 0.66, 0.58)
NAVY = (0.025, 0.03, 0.07)
WHITE = (1.0, 1.0, 1.0)


def colour(c):
    return {"R": c[0], "G": c[1], "B": c[2], "A": 1}


def slot(mi, main, r=WHITE, g=WHITE, b=WHITE):
    return {"Material Override": "/Script/Engine.MaterialInstanceConstant'%s/%s.%s'" % (PNP, mi, mi),
            "Main Tint": colour(main), "Tint R": colour(r), "Tint G": colour(g), "Tint B": colour(b), "Print": NO_PRINT}


GREY_F, VISOR, GOLD = (0.046875, 0.046875, 0.046875), (0.041667, 0.041667, 0.041667), (0.526042, 0.391512, 0.106432)
# table, CC's row it copies, new row, slot list (slot 0 only: the belt and the cap badge keep the mesh's own)
ROWS = [
    (AP + "/DT_Apparel_M_UpperBody+", "Police_Shirt_01B", "PNP_Shirt_01B", [slot("MI_PNP_Shirt_01", SHIRT_TINT)]),
    (AP + "/DT_Apparel_F_UpperBody+", "Police_Shirt_01B", "PNP_Shirt_01B", [slot("MI_PNP_Shirt_01", SHIRT_TINT)]),
    (AP + "/DT_Apparel_M_LowerBody+", "Police_Pants_01", "PNP_Pants_01", [slot("MI_PNP_Trousers_M", NAVY)]),
    (AP + "/DT_Apparel_F_LowerBody+", "Police_Pants_01", "PNP_Pants_01", [slot("MI_PNP_Trousers_F", NAVY, r=GREY_F)]),
    (AP + "/DT_Apparel_M_Headwear+", "Officer_Hat_01", "PNP_Cap_01", [slot("MI_PNP_Cap_01", NAVY, r=VISOR, g=GOLD)]),
    (AP + "/DT_Apparel_F_Headwear+", "Officer_Hat_01", "PNP_Cap_01", [slot("MI_PNP_Cap_01", NAVY, r=VISOR, g=GOLD)]),
]
ok = True


def say(msg):
    unreal.log_warning("[POLICE] " + msg)


def rows_of(dt):
    return json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))


def refill(dt, rows):
    """Replace the table's rows, then check every row came back as given (the new ones by the instance they name)."""
    global ok
    before = {r["Name"]: r for r in rows}
    unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(dt, json.dumps(rows))
    after = {r["Name"]: r for r in rows_of(dt)}
    if set(after) != set(before):
        say("  FAIL row names differ: lost %s, extra %s" % (sorted(set(before) - set(after)), sorted(set(after) - set(before))))
        ok = False
    return before, after


saved = []
for table, src, new, slots in ROWS:
    dt = unreal.load_asset(table)
    rows = rows_of(dt)
    original = [r for r in rows if r["Name"] != new]
    base = next((r for r in original if r["Name"] == src), None)
    if base is None:
        say("FAIL %s has no row %s" % (table, src))
        ok = False
        continue
    row = copy.deepcopy(base)
    row["Name"] = new
    icon = base["Material Definitions"][-1]["Icon"]   # the shirt's Light thumbnail, the trousers' and the cap's own
    row["Material Definitions"] = [{"Label": "PNP", "Material Collection": slots, "Icon": icon}]
    before, after = refill(dt, original + [row])
    same = all(after.get(r["Name"]) == r for r in original)
    got = after.get(new, {})
    md = got.get("Material Definitions", [{}])[0].get("Material Collection", [{}])
    mo = md[0].get("Material Override", "") if md else ""
    good = same and ("MI_PNP_" in mo) and got.get("Mesh") == base["Mesh"]
    ok = ok and good
    say("%s %s: %d rows -> %d, CC rows unchanged %s, %s override %s, tint %s" %
        ("ok  " if good else "FAIL", table.split("/")[-1], len(original), len(after), same, new, mo.split(".")[-1].rstrip("'"),
         md[0].get("Main Tint") if md else None))
    saved.append(dt)

dt = unreal.load_asset(OUTFITS)
rows = rows_of(dt)
for r in rows:
    if r["Name"] == "Police_Officer":
        say("Police_Officer was: upper %s, lower %s, head %s" % (r["Upper Body"], r["Lower Body"], r["Head"]))
        r["Upper Body"] = ["PNP_Shirt_01B"]
        r["Lower Body"] = ["PNP_Pants_01"]
        r["Head"] = ["PNP_Cap_01" if h == "Officer_Hat_01" else h for h in r["Head"]]
before, after = refill(dt, rows)
po = after.get("Police_Officer", {})
same = all(after.get(n) == r for n, r in before.items() if n != "Police_Officer")
good = same and po.get("Upper Body") == ["PNP_Shirt_01B"] and po.get("Lower Body") == ["PNP_Pants_01"]
ok = ok and good
say("%s DT_Outfits_PH_M: other rows unchanged %s; Police_Officer now upper %s, lower %s, head %s, footwear %s" %
    ("ok  " if good else "FAIL", same, po.get("Upper Body"), po.get("Lower Body"), po.get("Head"), po.get("Footwear")))
saved.append(dt)

if not ok:
    say("NOT SAVED: a check failed")
elif SAVE:
    for t in saved:
        unreal.EditorAssetLibrary.save_loaded_asset(t, only_if_is_dirty=False)
        say("saved " + t.get_path_name())
else:
    say("dry run: all checks passed, nothing saved (POLICE_ROWS_SAVE=1 to save, editor closed)")
