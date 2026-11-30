"""Read-only, headless (2026-11-15; user: "I need a truck box in that yard, but the gate and awning is too low. So I need a gate on the
yard's back wall. I also added gate assets, use those and replace the existing ones you are using"):
  - every GatesPack mesh: size, pivot, material slots, triangles;
  - every gate piece placed in Lvl_01_Slum (label or mesh with "Gate", or a shutter): mesh, place, size, section, folder;
  - the pieces around the yard (S3): its compound walls, the garage roof, posts, the ground, with world bounds.
Nothing is saved. Writes Saved/LinearSlums/gates_yard.json.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\gates_yard_ue.py"""
import json
import os
import re
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "gates_yard.json")
YARD = (-2700.0, -2150.0, -900.0, -50.0)      # UE x0, y0, x1, y1: the yard (layout x 60-78, y 70.5-85.5) and a margin


def say(msg):
    unreal.log_warning("[GATES] " + msg)


def info(a):
    m = a.static_mesh_component.static_mesh
    c, e = a.get_actor_bounds(False)
    t = a.get_actor_transform()
    r = t.rotation.rotator()
    return {"label": a.get_actor_label(), "name": a.get_name(), "mesh": m.get_path_name() if m else None, "tags": [str(x) for x in a.tags],
            "folder": str(a.get_folder_path()), "pos": [round(t.translation.x, 1), round(t.translation.y, 1), round(t.translation.z, 1)],
            "rot": [round(r.pitch, 2), round(r.yaw, 2), round(r.roll, 2)], "scale": [round(t.scale3d.x, 3), round(t.scale3d.y, 3), round(t.scale3d.z, 3)],
            "lo": [round(c.x - e.x, 1), round(c.y - e.y, 1), round(c.z - e.z, 1)], "hi": [round(c.x + e.x, 1), round(c.y + e.y, 1), round(c.z + e.z, 1)],
            "mats": [x.get_path_name().split(".")[-1] if x else None for x in a.static_mesh_component.get_editor_property("override_materials")],
            "coll": str(a.static_mesh_component.get_collision_profile_name())}


try:
    out = {"pack": {}, "placed_gates": [], "yard": []}
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for ad in ar.get_assets_by_path("/Game/GatesPack", recursive=True):
        if str(ad.asset_class_path.asset_name) != "StaticMesh":
            continue
        m = unreal.load_asset(str(ad.package_name))
        b = m.get_bounding_box()
        out["pack"][str(ad.package_name)] = {"min": [round(b.min.x, 1), round(b.min.y, 1), round(b.min.z, 1)],
                                             "size": [round(b.max.x - b.min.x, 1), round(b.max.y - b.min.y, 1), round(b.max.z - b.min.z, 1)],
                                             "slots": [s.material_interface.get_name() if s.material_interface else None for s in m.static_materials],
                                             "tris": m.get_num_triangles(0), "collision": m.get_editor_property("body_setup") is not None}
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor):
        m = a.static_mesh_component.static_mesh
        if not m:
            continue
        lab, mn = a.get_actor_label(), m.get_name()
        if re.search(r"gate", lab, re.I) or re.search(r"gate", mn, re.I):
            out["placed_gates"].append(info(a))
        c, e = a.get_actor_bounds(False)
        if c.x + e.x > YARD[0] and c.x - e.x < YARD[2] and c.y + e.y > YARD[1] and c.y - e.y < YARD[3] and \
                re.search(r"(CompoundWall|GarageRoof|Ground_|YardWall|Wall_|Gate|Post|LANE|Lane|Roof)", lab):
            out["yard"].append(info(a))
    json.dump(out, open(OUT, "w"), indent=0)
    say("%d pack meshes, %d placed gate pieces, %d yard pieces -> %s" % (len(out["pack"]), len(out["placed_gates"]), len(out["yard"]), OUT))
except Exception:
    say("ERROR " + traceback.format_exc())
