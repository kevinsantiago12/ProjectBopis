"""Headless: puts a story level's generated dressing plan into its shell map (2026-12-14, Mission 2). User: "Do the same process
from Level 1 to do the dressing on the level".

A shell (build_shells_ue.py) is the entered buildings as boxes, with blank backdrop blocks where the layout is built up and
flat slabs for the outdoor ground. The generator's plan for the level (gen_level.py <level>, e.g. levels/linear_restaurant.py)
is Level 1's street houses, street, dressing, ground dirt, litter and props for that same layout. This script:
  1. removes the shell's backdrop blocks and its outdoor ground slabs (the plan's houses and street stand there instead);
  2. removes whatever an earlier run of this script placed (tag GenDress), so it can be run again;
  3. places the plan, turned from the generator's frame (X = -ly, Y = lx, origin 0,0) to the shell's (X = lx, Y = ly): a quarter
     turn, X' = Y, Y' = -X, yaw - 90. Every piece is tagged GenDress and its section, S<n>, in the plan's folders;
  4. saves the map, and writes <plan folder>/dress_report.json.
Pieces the visibility cull removed (dress_cull_ue.py: <plan folder>/culled.json, by label and place) are not placed again; set
DRESS_KEEP_CULL=0 to place everything (then run the cull's analysis and dress_cull_ue.py again).
Nothing else in the map is touched: the shell's rooms, walls, floors, roofs, sky and player start stay.

Run with the map NOT open in the editor (a headless save fails on a map the editor has loaded):
    $env:DRESS_LEVEL = 'linear_restaurant'; .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\dress_shell_ue.py
DRESS_DRY=1 reports what it would do and saves nothing. Back the .umap up first.
Once the user has started working in the map by hand, run it again only on their say: it replaces every GenDress piece.
"""
import glob
import importlib.util
import json
import math
import os
import sys

import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
HERE = os.path.join(ROOT, "Tools", "LevelGen")
sys.path.insert(0, HERE)
import ue_place  # noqa: E402

LEVEL_NAME = os.environ.get("DRESS_LEVEL", "linear_restaurant")
SHELL_KEY = os.environ.get("DRESS_SHELL", "restaurant")
DRY = os.environ.get("DRESS_DRY", "") == "1"
TAG = "GenDress"

_spec = importlib.util.spec_from_file_location("level_" + LEVEL_NAME, os.path.join(HERE, "levels", LEVEL_NAME + ".py"))
LEVEL = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LEVEL)
PLAN_DIR = os.path.join(ROOT, *LEVEL.OUT.split("/"))
SHELL = os.path.join(ROOT, "Saved", "Shells", SHELL_KEY, "plan.json")
LAYOUT = os.path.join(ROOT, LEVEL.LAYOUT)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
setp = ue_place.setp


def log(s):
    unreal.log_warning("[DRESS] " + s)


def shell_out():
    """Labels of the shell pieces the plan replaces: every backdrop block, and each ground slab that lies under outdoor ground."""
    lay = json.load(open(LAYOUT, encoding="utf-8"))
    out_areas = [a for a in lay["areas"] if a["f"] == 0 and a["kind"] != "room"]
    labels = []
    for p in json.load(open(SHELL, encoding="utf-8"))["pieces"]:
        if p["kind"] == "Backdrop":
            labels.append(p["label"])
        elif p["kind"] == "Ground":
            x0, y0 = p["loc"][0] / 100.0, p["loc"][1] / 100.0
            x1, y1 = x0 + p["scale"][0], y0 + p["scale"][1]
            cover = sum(max(0.0, min(x1, a["x1"]) - max(x0, a["x0"])) * max(0.0, min(y1, a["y1"]) - max(y0, a["y0"])) for a in out_areas)
            if cover > 0.99 * (x1 - x0) * (y1 - y0):
                labels.append(p["label"])
    return set(labels)


def turned(p):
    """A plan piece in the shell's frame."""
    q = dict(p)
    X, Y, Z = p["loc"]
    q["loc"] = [Y, -X, Z]
    q["rot"] = [p["rot"][0], p["rot"][1] - 90.0, p["rot"][2]]
    return q


def extras(a, p):
    """What ue_place doesn't set: a loose prop's physics, a monobloc piece's colour seed, the tags."""
    tags = [unreal.Name(TAG)]
    if p.get("sec"):
        tags.append(unreal.Name("S%d" % p["sec"]))
    a.set_editor_property("tags", tags)
    comp = a.get_component_by_class(unreal.StaticMeshComponent) if isinstance(a, unreal.StaticMeshActor) else None
    if comp is None:
        return
    if p.get("seed") is not None:
        comp.set_default_custom_primitive_data_float(0, float(p["seed"]))
    if p.get("physics") or p.get("weld_to"):
        # As the bridge placers do (place_plan_ue.py): movable, asleep until hit, out of the nav mesh, no overlap events; a welded piece
        # (a bucket's lid, a pot's plant) doesn't simulate, it rides its parent.
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        setp(comp, "generate_overlap_events", False)
        setp(comp, "can_ever_affect_navigation", False)
        setp(comp, "use_default_collision", False)
        if not p.get("nocoll"):
            comp.set_collision_profile_name("PhysicsActor")
        if p.get("physics"):
            bi = comp.get_editor_property("body_instance")
            ok = True
            for k, v in (("simulate_physics", True), ("start_awake", False), ("override_mass", True), ("mass_in_kg_override", float(p["physics"]))):
                try:
                    bi.set_editor_property(k, v)
                except Exception:      # noqa: BLE001
                    ok = False
            if p.get("cap"):
                for k, v in (("override_max_depenetration_velocity", True), ("max_depenetration_velocity", float(p["cap"][0])),
                             ("override_max_angular_velocity", True), ("max_angular_velocity", float(p["cap"][1]))):
                    try:
                        bi.set_editor_property(k, v)
                    except Exception:      # noqa: BLE001
                        ok = False
            setp(comp, "body_instance", bi)
            if not ok:
                n_extra["physics props set through calls"] += 1
                comp.set_simulate_physics(True)
                comp.set_mass_override_in_kg(unreal.Name(), float(p["physics"]), True)
            n_extra["physical"] += 1


n_extra = {"physical": 0, "physics props set through calls": 0, "welded": 0, "not welded": 0}


def run():
    plan = []
    for f in sorted(glob.glob(os.path.join(PLAN_DIR, LEVEL.PREFIX + "[0-9]*.json")), key=lambda s: int(os.path.basename(s)[len(LEVEL.PREFIX):-5])):
        plan += json.load(open(f))
    out_labels = shell_out()
    log("%s: %d plan pieces from %s; %d shell pieces to take out%s" % (LEVEL.MAP, len(plan), PLAN_DIR, len(out_labels), " (DRY)" if DRY else ""))
    if not les.load_level(LEVEL.MAP):
        log("ABORT: could not load " + LEVEL.MAP)
        return
    gone = {"shell backdrop": 0, "shell ground": 0, "earlier dressing": 0}
    kept = 0
    for a in list(eas.get_all_level_actors()):
        lab = a.get_actor_label()
        if any(str(t) == TAG for t in a.tags):
            gone["earlier dressing"] += 1
        elif lab in out_labels and str(a.get_folder_path()).startswith("Shell/"):
            gone["shell backdrop" if "Backdrop" in lab else "shell ground"] += 1
        else:
            kept += 1
            continue
        if not DRY:
            a.destroy_actor()
    log("taken out: %s; left alone: %d actors" % (gone, kept))
    report = {"map": LEVEL.MAP, "plan": len(plan), "taken_out": gone, "left_alone": kept, "dry": DRY}
    if DRY:
        json.dump(report, open(os.path.join(PLAN_DIR, "dress_report.json"), "w"), indent=1)
        return
    ue_place.n.update({"placed": 0, "failed": 0, "props failed": 0})
    del ue_place.fail[:]
    by_label = {}
    culled, skipped = set(), 0
    cf = os.path.join(PLAN_DIR, "culled.json")
    if os.path.exists(cf) and os.environ.get("DRESS_KEEP_CULL", "1") != "0":
        culled = set(json.load(open(cf, encoding="utf-8")).get("keys", []))
    for p in plan:
        q = turned(p)
        if culled and "%s|%d,%d,%d" % (q["label"], round(q["loc"][0]), round(q["loc"][1]), round(q["loc"][2])) in culled:
            skipped += 1
            continue
        q.setdefault("decal", False)
        try:
            a = ue_place.place(q)
            extras(a, q)
            by_label[q["label"]] = a
            ue_place.n["placed"] += 1
        except Exception as e:      # noqa: BLE001
            ue_place.n["failed"] += 1
            if len(ue_place.fail) < 40:
                ue_place.fail.append("%s: %s" % (p["label"], e))
    for p in plan:                      # a welded piece rides its parent, root to root (the parent comes first in the plan)
        if p.get("weld_to"):
            child, par = by_label.get(p["label"]), by_label.get(p["weld_to"])
            if child and par:
                child.attach_to_actor(par, unreal.Name(), unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                                      unreal.AttachmentRule.KEEP_WORLD, False)
                n_extra["welded"] += 1
            else:
                n_extra["not welded"] += 1
    n = ue_place.n
    log("placed %d, failed %d, property sets failed %d; %s; left out as unseen (culled.json): %d" % (n["placed"], n["failed"], n["props failed"], n_extra, skipped))
    for f in ue_place.fail:
        log("  " + f)
    # read back: a physical piece really simulates, a few transforms
    sim = sum(1 for p in plan if p.get("physics") and by_label.get(p["label"]) and
              by_label[p["label"]].static_mesh_component.get_editor_property("body_instance").get_editor_property("simulate_physics"))
    log("read back: %d of %d physical pieces simulate" % (sim, sum(1 for p in plan if p.get("physics"))))
    saved = les.save_current_level()
    log("saved: %s" % saved)
    report.update(left_out_unseen=skipped, placed=n["placed"], failed=n["failed"], props_failed=n["props failed"], extras=n_extra, simulate_read_back=sim,
                  fails=list(ue_place.fail), saved=bool(saved))
    json.dump(report, open(os.path.join(PLAN_DIR, "dress_report.json"), "w"), indent=1)


run()
