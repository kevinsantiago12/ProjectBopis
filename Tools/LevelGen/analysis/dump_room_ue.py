"""Read-only, headless (2026-12-06; user: "Im thinking more of populating the interior", "S4, first room in in an office so put a desk
and couch in there"): every actor in Lvl_01_Slum whose bounds touch ROOM_BOX (x0,y0,z0,x1,y1,z1 in cm, env), with its class, mesh,
transform and bounds, so furniture can be fitted between the room's walls, doors and stairs. Nothing is saved.
Writes Saved/LinearSlums/room_<ROOM_NAME>.json.

Run: $env:ROOM_BOX='-1060,-2010,0,-590,-1390,400'; $env:ROOM_NAME='H1K'; .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\room_dump_ue.py"""
import json
import os
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
BOX = [float(v) for v in os.environ.get("ROOM_BOX", "-1060,-2010,0,-590,-1390,400").split(",")]
NAME = os.environ.get("ROOM_NAME", "room")
OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "room_%s.json" % NAME)


def say(msg):
    unreal.log_warning("[ROOMDUMP] " + msg)


try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        try:
            c, e = a.get_actor_bounds(False)
        except Exception:
            continue
        lo, hi = (c.x - e.x, c.y - e.y, c.z - e.z), (c.x + e.x, c.y + e.y, c.z + e.z)
        if e.x > 5000 or e.y > 5000:
            continue
        if not all(lo[i] < BOX[i + 3] and hi[i] > BOX[i] for i in range(3)):
            continue
        t = a.get_actor_transform()
        r = t.rotation.rotator()
        mesh = None
        if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
            mesh = a.static_mesh_component.static_mesh.get_path_name().split(".")[0]
        out.append({"label": a.get_actor_label(), "class": a.get_class().get_name(), "mesh": mesh, "tags": [str(x) for x in a.tags],
                    "folder": str(a.get_folder_path()),
                    "pos": [round(t.translation.x, 1), round(t.translation.y, 1), round(t.translation.z, 1)],
                    "rot": [round(r.pitch, 2), round(r.yaw, 2), round(r.roll, 2)],
                    "scale": [round(t.scale3d.x, 4), round(t.scale3d.y, 4), round(t.scale3d.z, 4)],
                    "lo": [round(v, 1) for v in lo], "hi": [round(v, 1) for v in hi]})
    json.dump(out, open(OUT, "w"), indent=0)
    say("%d actors in %s -> %s" % (len(out), BOX, OUT))
except Exception:
    say("ERROR " + traceback.format_exc())
