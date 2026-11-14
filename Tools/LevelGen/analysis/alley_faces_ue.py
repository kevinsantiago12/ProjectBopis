"""Read-only, headless: the pieces around Lvl_01_Slum's covered alley and the open alley to the bodega (S5), with their world bounds, so
lights can be fixed to real wall faces and roof undersides (user 2026-11-13: "do a light pass on the alley"). Nothing is saved.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\alley_faces_ue.py
Writes Saved/LinearSlums/alley_faces.json."""
import json
import os
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "alley_faces.json")
BOX = (-1600.0, 300.0, 1150.0, 2500.0)      # UE x0, y0, x1, y1: the covered alley, the plywood rooms, the open alley to the bodega


def say(msg):
    unreal.log_warning("[ALLEY] " + msg)


try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor):
        c, e = a.get_actor_bounds(False)
        lo = (c.x - e.x, c.y - e.y, c.z - e.z)
        hi = (c.x + e.x, c.y + e.y, c.z + e.z)
        if hi[0] < BOX[0] or lo[0] > BOX[2] or hi[1] < BOX[1] or lo[1] > BOX[3]:
            continue
        m = a.static_mesh_component.static_mesh
        out.append({"label": a.get_actor_label(), "name": a.get_name(), "mesh": m.get_name() if m else None,
                    "tags": [str(t) for t in a.tags], "lo": [round(v, 1) for v in lo], "hi": [round(v, 1) for v in hi],
                    "coll": str(a.static_mesh_component.get_collision_profile_name())})
    json.dump(out, open(OUT, "w"), indent=0)
    say("%d pieces -> %s" % (len(out), OUT))
except Exception:
    say("ERROR " + traceback.format_exc())
