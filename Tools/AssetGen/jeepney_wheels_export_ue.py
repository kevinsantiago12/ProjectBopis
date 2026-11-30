"""Headless, read-only. The VehicleVarietyPack's SM_Pickup (LOD0, no collision) to
Saved/AssetGen/import/jeepney_tex/SM_Pickup.fbx, for jeepney_wheels_bl.py to take its wheel from (user: "take the wheel
from the pickup, scale it the same size as the jeepney tires and spare, and use that instead").
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\jeepney_wheels_export_ue.py"""
import os

import unreal

OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "import", "jeepney_tex")
os.makedirs(OUT, exist_ok=True)
m = unreal.load_asset("/Game/VehicleVarietyPack/Meshes/SM_Pickup")
t = unreal.AssetExportTask()
t.object = m
t.filename = os.path.join(OUT, "SM_Pickup.fbx")
t.automated = True
t.prompt = False
t.replace_identical = True
o = unreal.FbxExportOption()
o.level_of_detail = False
o.collision = False
t.options = o
ok = unreal.Exporter.run_asset_export_task(t)
unreal.log_warning("[JEEPNEY] SM_Pickup exported %s: %s; slots %s" % (ok, t.filename, [
    (str(s.material_slot_name), s.material_interface.get_path_name() if s.material_interface else None)
    for s in m.get_editor_property("static_materials")]))
