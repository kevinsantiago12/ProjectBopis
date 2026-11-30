"""Read-only, headless: the VehicleVarietyPack cars' and the motorcab's mesh sizes, their paint instances, and the player's height, to
place vehicles at the right scale against the player (user 2026-11-14: "replace those with the vehicle pack assets ... the square ones,
replace with the tricycle", "pick correct scale relative to the player"). Nothing is saved.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\vehicle_sizes_ue.py
Writes Saved/LinearSlums/vehicle_sizes.json."""
import json
import os
import traceback

import unreal

OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "vehicle_sizes.json")
MESHES = ["/Game/VehicleVarietyPack/Meshes/SM_" + n for n in ("Hatchback", "Pickup", "SUV", "SportsCar", "Truck_Box")] + \
         ["/Game/ThirdPerson/Vehicles/Motorcab/SM_Motorcab"]
PLAYER = "/Game/ThirdPerson/Blueprints/CC/BP_Player_CC"


def say(msg):
    unreal.log_warning("[VEH] " + msg)


try:
    out = {"meshes": {}, "paint": [], "player": {}}
    for p in MESHES:
        m = unreal.load_asset(p)
        if not m:
            continue
        b = m.get_bounding_box()
        out["meshes"][p.rsplit("/", 1)[1]] = {"min": [round(b.min.x, 1), round(b.min.y, 1), round(b.min.z, 1)],
                                             "max": [round(b.max.x, 1), round(b.max.y, 1), round(b.max.z, 1)],
                                             "slots": [str(s.material_slot_name) + "=" + (s.material_interface.get_name() if s.material_interface else "None")
                                                       for s in m.static_materials]}
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for path in ("/Game/ThirdPerson/Vehicles/VehiclePaint/Materials", "/Game/ThirdPerson/Vehicles/Motorcab"):
        for ad in ar.get_assets_by_path(path, recursive=True):
            if str(ad.asset_class_path.asset_name) == "MaterialInstanceConstant":
                out["paint"].append(str(ad.package_name))
    bp = unreal.load_asset(PLAYER)
    cdo = unreal.get_default_object(bp.generated_class())
    cap = cdo.get_component_by_class(unreal.CapsuleComponent)
    out["player"] = {"capsule_half_height": cap.get_unscaled_capsule_half_height() if cap else None, "capsule_radius": cap.get_unscaled_capsule_radius() if cap else None}
    json.dump(out, open(OUT, "w"), indent=1)
    say("done")
except Exception:
    say("ERROR " + traceback.format_exc())
