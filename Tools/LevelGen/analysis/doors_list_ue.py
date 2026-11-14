"""Read-only, headless: the swing doors in Lvl_01_Slum (label, Blueprint class, section, transform, leaf size), and each swing-door
Blueprint variant's leaf mesh and materials, for swapping a door's type (user 2026-11-14: "Replace the H4 doors with one without windows
on the door"). Nothing is saved.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\doors_list_ue.py
Writes Saved/LinearSlums/doors_list.json."""
import json
import os
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "doors_list.json")
VARIANTS = "/Game/ThirdPerson/Blueprints/SwingDoors"


def say(msg):
    unreal.log_warning("[DOORS] " + msg)


def props(o, names):
    d = {}
    for n in names:
        try:
            v = o.get_editor_property(n)
            d[n] = v.get_path_name() if hasattr(v, "get_path_name") else (round(v, 2) if isinstance(v, float) else v)
        except Exception:
            pass
    return d


try:
    out = {"variants": {}, "doors": []}
    for ad in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(VARIANTS, recursive=False):
        bp = unreal.load_asset(str(ad.package_name))
        cdo = unreal.get_default_object(bp.generated_class())
        meshes = [c for c in cdo.get_components_by_class(unreal.StaticMeshComponent)] if hasattr(cdo, "get_components_by_class") else []
        d = props(cdo, ["leaf_mesh", "leaf_quarter_turns", "close_sound", "open_sound"])
        out["variants"][str(ad.asset_name)] = d
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        cls = a.get_class().get_name()
        if "SwingDoor" not in cls:
            continue
        t = a.get_actor_transform()
        r = t.rotation.rotator()
        d = {"label": a.get_actor_label(), "name": a.get_name(), "class": cls, "tags": [str(x) for x in a.tags], "folder": str(a.get_folder_path()),
             "pos": [round(t.translation.x, 2), round(t.translation.y, 2), round(t.translation.z, 2)], "rot": [round(r.pitch, 2), round(r.yaw, 2), round(r.roll, 2)],
             "scale": [round(t.scale3d.x, 3), round(t.scale3d.y, 3), round(t.scale3d.z, 3)]}
        d.update(props(a, ["leaf_width", "leaf_height", "floor_gap", "hinge_on_left", "leaf_mesh", "leaf_quarter_turns", "open_angle"]))
        out["doors"].append(d)
    json.dump(out, open(OUT, "w"), indent=1, default=str)
    say("%d variants, %d doors -> %s" % (len(out["variants"]), len(out["doors"]), OUT))
except Exception:
    say("ERROR " + traceback.format_exc())
