"""Headless, read-only: the VehicleVarietyPack Volume 2 painted materials' diffuse and colour mask as PNG, for
vehiclepaint2_calib_bl.py to measure the paint's brightness under the mask. Run against the staging project (or
Bopis once the pack is in); to <that project>/Saved/AssetGen/export/vehiclepack2/.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\vehiclepaint2_export_ue.py -Project <stage>.uproject"""
import os

import unreal

PACK = "/Game/VehicleVarietyVol2"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "export", "vehiclepack2")
PAINTED = ["Materials/Sedan/Mi_Sedan_Body_01a", "Materials/SUV/MI_SUV_Body_01a", "Materials/SUV/MI_SUV_Pieces_01a"]

os.makedirs(OUT, exist_ok=True)
for rel in PAINTED:
    mi = unreal.load_asset(PACK + "/" + rel)
    for p in mi.get_editor_property("texture_parameter_values") or []:
        if str(p.parameter_info.name) not in ("02 - Diffuse Texture", "03b - Colour Mask"):
            continue
        t = p.parameter_value
        path = os.path.join(OUT, t.get_name() + ".png")
        task = unreal.AssetExportTask()
        task.object = t
        task.filename = path
        task.automated = True
        task.prompt = False
        task.replace_identical = True
        ok = unreal.Exporter.run_asset_export_task(task)
        unreal.log_warning("[VEHPAINT2] %s %s: %s %s" % (mi.get_name(), p.parameter_info.name, t.get_name(),
                                                         "exported" if ok else "FAILED"))
