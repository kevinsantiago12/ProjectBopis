"""Read-only, headless (2026-11-15): before a gate goes into Lvl_01_Slum's yard back wall (UE y -220..-200, x -2300..-1604) and a box
truck parks inside it: every actor whose bounds touch the gate's span or the truck's spot, and the collision the new meshes carry
(GateJ, GateH, the box truck). Nothing is saved. Writes Saved/LinearSlums/backgate_check.json.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\backgate_check_ue.py"""
import json
import os
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "backgate_check.json")
# Revised the same day (user: "Remove the SUV and fill the position with the Truck"): the gate at x -1790..-1094, the truck on the SUV's spot.
BOXES = {"gate": (-1800.0, -260.0, 0.0, -1084.0, -150.0, 360.0), "truck": (-1605.0, -1006.0, 0.0, -1279.0, -254.0, 330.0),
         "lane_gate_S3": (-2110.0, -2040.0, 0.0, -1640.0, -1960.0, 300.0), "lane_gate_S1": (-2110.0, -3840.0, 0.0, -1640.0, -3760.0, 300.0)}
MESHES = ["/Game/GatesPack/Models/Merged/SM_GateJ_Closed", "/Game/GatesPack/Models/Merged/SM_GateH_Closed", "/Game/VehicleVarietyPack/Meshes/SM_Truck_Box"]


def say(msg):
    unreal.log_warning("[BACKGATE] " + msg)


try:
    out = {"hits": {k: [] for k in BOXES}, "collision": {}}
    for p in MESHES:
        m = unreal.load_asset(p)
        bs = m.get_editor_property("body_setup")
        ag = bs.get_editor_property("agg_geom") if bs else None
        out["collision"][p.rsplit("/", 1)[1]] = {
            "boxes": len(ag.get_editor_property("box_elems")) if ag else 0, "convex": len(ag.get_editor_property("convex_elems")) if ag else 0,
            "spheres": len(ag.get_editor_property("sphere_elems")) if ag else 0, "capsules": len(ag.get_editor_property("sphyl_elems")) if ag else 0,
            "trace": str(bs.get_editor_property("collision_trace_flag")) if bs else None}
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        try:
            c, e = a.get_actor_bounds(False)
        except Exception:
            continue
        if e.x > 5000 or e.y > 5000:
            continue
        lo, hi = (c.x - e.x, c.y - e.y, c.z - e.z), (c.x + e.x, c.y + e.y, c.z + e.z)
        for k, b in BOXES.items():
            if hi[0] > b[0] and lo[0] < b[3] and hi[1] > b[1] and lo[1] < b[4] and hi[2] > b[2] and lo[2] < b[5]:
                out["hits"][k].append({"label": a.get_actor_label(), "name": a.get_name(), "class": a.get_class().get_name(),
                                       "lo": [round(v, 1) for v in lo], "hi": [round(v, 1) for v in hi], "tags": [str(t) for t in a.tags]})
    json.dump(out, open(OUT, "w"), indent=0)
    say("done " + json.dumps({k: len(v) for k, v in out["hits"].items()}))
except Exception:
    say("ERROR " + traceback.format_exc())
