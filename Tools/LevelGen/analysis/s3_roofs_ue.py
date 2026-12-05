"""Read-only, headless (2026-12-05; user: "you know the currogated roof areas on S3. There is nothing holding those sheet metals",
"like this image except wood"): every corrugated sheet in Lvl_01_Slum tagged S3 or lying over the yard, every post/beam near them,
and the wooden beam meshes' sizes, so a timber frame (beams on the posts, rafters, purlins) can be fitted under the sheets.
Nothing is saved. Writes Saved/LinearSlums/s3_roofs.json.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\s3_roofs_ue.py"""
import json
import os
import re
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "s3_roofs.json")
BEAMS = ["/Game/Megapack/Meshes/MiddleEast/SM_wooden_beams_0%d" % i for i in range(1, 6)]


def say(msg):
    unreal.log_warning("[S3ROOF] " + msg)


try:
    out = {"sheets": [], "supports": [], "beams": {}}
    for p in BEAMS:
        m = unreal.load_asset(p)
        if m:
            b = m.get_bounding_box()
            out["beams"][p] = {"min": [round(b.min.x, 1), round(b.min.y, 1), round(b.min.z, 1)], "max": [round(b.max.x, 1), round(b.max.y, 1), round(b.max.z, 1)],
                               "slots": [s.material_interface.get_path_name() if s.material_interface else None for s in m.static_materials]}
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor):
        m = a.static_mesh_component.static_mesh
        if not m:
            continue
        tags = [str(t) for t in a.tags]
        c, e = a.get_actor_bounds(False)
        t = a.get_actor_transform()
        r = t.rotation.rotator()
        d = {"label": a.get_actor_label(), "name": a.get_name(), "mesh": m.get_name(), "tags": tags, "folder": str(a.get_folder_path()),
             "pos": [round(t.translation.x, 1), round(t.translation.y, 1), round(t.translation.z, 1)],
             "rot": [round(r.pitch, 2), round(r.yaw, 2), round(r.roll, 2)], "scale": [round(t.scale3d.x, 4), round(t.scale3d.y, 4), round(t.scale3d.z, 4)],
             "lo": [round(c.x - e.x, 1), round(c.y - e.y, 1), round(c.z - e.z, 1)], "hi": [round(c.x + e.x, 1), round(c.y + e.y, 1), round(c.z + e.z, 1)],
             "mats": [x.get_path_name().split(".")[-1] if x else None for x in a.static_mesh_component.get_editor_property("override_materials")]}
        in_yard = -2700 < c.x < -900 and -2150 < c.y < 0
        if "MetalPlate" in m.get_name() or "Corrug" in m.get_name():
            if "S3" in tags or in_yard:
                out["sheets"].append(d)
        elif in_yard and re.search(r"(Post|Beam|Rafter|Purlin|Fascia|wooden_beams|Column)", d["label"] + d["mesh"]):
            out["supports"].append(d)
    json.dump(out, open(OUT, "w"), indent=0)
    say("%d sheets, %d supports -> %s" % (len(out["sheets"]), len(out["supports"]), OUT))
except Exception:
    say("ERROR " + traceback.format_exc())
