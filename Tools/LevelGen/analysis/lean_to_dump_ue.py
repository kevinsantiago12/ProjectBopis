"""Read-only, headless (2026-12-06; user: "also apply the awning fix", the timber frame of the yard's garage roof on the covered alley's
lean-to in S5): every StaticMeshActor whose label starts with LEAN_TO (default CoveredAlley), and everything within 60 cm under its
sheets' low edge that could carry a beam (walls, posts). Nothing is saved. Writes Saved/LinearSlums/lean_to_<label>.json.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\lean_to_dump_ue.py"""
import json
import os
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
LABEL = os.environ.get("LEAN_TO", "CoveredAlley")
OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "lean_to_%s.json" % LABEL)


def say(msg):
    unreal.log_warning("[LEANTO] " + msg)


def rec(a):
    m = a.static_mesh_component.static_mesh
    c, e = a.get_actor_bounds(False)
    t = a.get_actor_transform()
    r = t.rotation.rotator()
    return {"label": a.get_actor_label(), "mesh": m.get_name() if m else None, "tags": [str(x) for x in a.tags],
            "folder": str(a.get_folder_path()),
            "pos": [round(t.translation.x, 1), round(t.translation.y, 1), round(t.translation.z, 1)],
            "rot": [round(r.pitch, 2), round(r.yaw, 2), round(r.roll, 2)],
            "scale": [round(t.scale3d.x, 4), round(t.scale3d.y, 4), round(t.scale3d.z, 4)],
            "lo": [round(c.x - e.x, 1), round(c.y - e.y, 1), round(c.z - e.z, 1)], "hi": [round(c.x + e.x, 1), round(c.y + e.y, 1), round(c.z + e.z, 1)]}


try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    allm = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor)
    mine = [rec(a) for a in allm if a.get_actor_label().startswith(LABEL)]
    out = {"roof": mine, "under": []}
    if mine:
        lo = [min(p["lo"][i] for p in mine) for i in range(3)]
        hi = [max(p["hi"][i] for p in mine) for i in range(3)]
        out["box"] = [lo, hi]
        for a in allm:
            if a.get_actor_label().startswith(LABEL):
                continue
            d = rec(a)
            if d["lo"][0] < hi[0] + 30 and d["hi"][0] > lo[0] - 30 and d["lo"][1] < hi[1] + 30 and d["hi"][1] > lo[1] - 30 \
                    and d["hi"][2] > lo[2] - 120 and d["lo"][2] < hi[2]:
                out["under"].append(d)
    json.dump(out, open(OUT, "w"), indent=0)
    say("%d roof pieces, %d near, box %s -> %s" % (len(mine), len(out["under"]), out.get("box"), OUT))
except Exception:
    say("ERROR " + traceback.format_exc())
