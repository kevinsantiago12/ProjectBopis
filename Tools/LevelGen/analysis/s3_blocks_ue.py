"""Read-only, headless: box-shaped pieces in and around Lvl_01_Slum's yard (S3) whose labels don't come from the generator, to find the
user's car placeholders (2026-11-14: "I have some placeholder blocks in S3, they are supposed to be car placeholders"), and every
placed vehicle mesh. Nothing is saved.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\s3_blocks_ue.py
Writes Saved/LinearSlums/s3_blocks.json."""
import json
import os
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "s3_blocks.json")
BOXES = ("SM_Cube", "Cube", "Shape_Cube", "SM_Cube_Chamfer")


def say(msg):
    unreal.log_warning("[S3] " + msg)


try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    out = {"blocks": [], "vehicles": []}
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor):
        m = a.static_mesh_component.static_mesh
        if not m:
            continue
        tags = [str(t) for t in a.tags]
        c, e = a.get_actor_bounds(False)
        t = a.get_actor_transform()
        r = t.rotation.rotator()
        d = {"label": a.get_actor_label(), "name": a.get_name(), "mesh": m.get_path_name(), "tags": tags, "folder": str(a.get_folder_path()),
             "pos": [round(t.translation.x, 1), round(t.translation.y, 1), round(t.translation.z, 1)], "rot": [round(r.pitch, 2), round(r.yaw, 2), round(r.roll, 2)],
             "scale": [round(t.scale3d.x, 3), round(t.scale3d.y, 3), round(t.scale3d.z, 3)],
             "centre": [round(c.x, 1), round(c.y, 1), round(c.z, 1)], "size": [round(2 * e.x, 1), round(2 * e.y, 1), round(2 * e.z, 1)],
             "mats": [x.get_path_name() if x else None for x in a.static_mesh_component.get_editor_property("override_materials")]}
        if "Vehicle" in m.get_path_name() or "Motorcab" in m.get_path_name() or "Tricycle" in m.get_path_name():
            out["vehicles"].append(d)
        elif m.get_name() in BOXES and ("S3" in tags or not any(x.startswith("S") and len(x) == 2 for x in tags)):
            out["blocks"].append(d)
    json.dump(out, open(OUT, "w"), indent=0)
    say("%d blocks, %d vehicles -> %s" % (len(out["blocks"]), len(out["vehicles"]), OUT))
except Exception:
    say("ERROR " + traceback.format_exc())
