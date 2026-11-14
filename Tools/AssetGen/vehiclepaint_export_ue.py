"""Headless, read-only (the editor can stay open). Exports the VehicleVarietyPack body textures that
vehiclepaint_masks_bl.py builds paint masks from, as PNG in Saved/AssetGen/export/vehiclepack/: each painted body
material's diffuse, ORM and emissive (BODIES). Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\vehiclepaint_export_ue.py"""
import os
import sys

import unreal

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AnimAuthoring", "lib"))
import uelib  # noqa: E402

TAG = "VEHPAINT"
PACK = "/Game/VehicleVarietyPack"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "export", "vehiclepack")

# Body material: its (diffuse, ORM, emissive or None), as the pack's materials sample them (the hatchback uses its _0 set).
BODIES = {
    "Hatchback": ("TX_Hatchback_Diffuse_0", "TX_Hatchback_ORM_0", "TX_Hatchback_EMM_0"),
    "Pickup": ("TX_Pickup_Diffuse", "TX_Pickup_ORM", "TX_Pickup_EMM"),
    "SUV": ("TX_SUV_Main_Diffuse", "TX_SUV_Main_ORM", "TX_SUV_Main_Emissive"),
    "SportsCar": ("TX_SportsCar_Exterior_Diffuse", "TX_SportsCar_Exterior_ORM", "TX_Sportscar_Exterior_Emissive"),
    "BoxTruckCab": ("TX_Truck_Exterior_Diffuse", "TX_Truck_Exterior_ORM", "TX_Truck_Exterior_EMM"),
    "BoxTruckBox": ("TX_Truck_Box_Diffuse", "TX_Truck_Box_ORM", None),
}


def body(info):
    os.makedirs(OUT, exist_ok=True)
    by_name = {p.split(".")[-1]: p.split(".")[0] for p in unreal.EditorAssetLibrary.list_assets(PACK, recursive=True)}
    for key, names in BODIES.items():
        for name in names:
            if name is None:
                continue
            if name not in by_name:
                info["errors"].append("%s: no %s" % (key, name))
                continue
            path = os.path.join(OUT, name + ".png")
            info.setdefault("textures", {})[name] = by_name[name]
            if os.path.exists(path):
                continue
            task = unreal.AssetExportTask()
            task.object = unreal.load_asset(by_name[name])
            task.filename = path
            task.automated = True
            task.prompt = False
            task.replace_identical = True
            ok = bool(unreal.Exporter.run_asset_export_task(task))
            info.setdefault("exported", {})[name] = ok
            uelib.log(TAG, "%s %s" % (name, "exported" if ok else "FAILED"))


uelib.run(TAG, os.path.join(OUT, "vehiclepaint_export.json"), body)
