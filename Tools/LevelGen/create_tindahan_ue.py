"""Headless, new assets only: the tindahan (sari-sari store) window picture and its material. User 2026-12-10: "also tindahan store
front. One on this level", "use a texture for the storefront itself"; the generated picture approved ("Yes, use it").
T_BackAlleys_Tindahan_Window (ArtSource/Generated/2026-12-10/tindahan_window_0.png, unedited) and MI_BackAlleys_Tindahan_Window,
an instance of the poster paper material with the tears and sun-fade off, so it takes the posters' brightness cap and grime.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\create_tindahan_ue.py"""
import os

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "Generated", "2026-12-10", "tindahan_window_0.png")
TEX, MATS = "/Game/ThirdPerson/BackAlleys/Textures", "/Game/ThirdPerson/BackAlleys/Materials"
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def say(msg):
    unreal.log_warning("[TINDAHAN] " + msg)


tpath = TEX + "/T_BackAlleys_Tindahan_Window"
if not eal.does_asset_exist(tpath):
    task = unreal.AssetImportTask()
    for k, v in (("filename", SRC), ("destination_path", TEX), ("destination_name", "T_BackAlleys_Tindahan_Window"), ("automated", True),
                 ("save", True), ("replace_existing", False)):
        task.set_editor_property(k, v)
    tools.import_asset_tasks([task])
tex = unreal.load_asset(tpath)
say("texture %s" % (tex.get_name() if tex else "FAILED"))
name = "MI_BackAlleys_Tindahan_Window"
if tex and not eal.does_asset_exist(MATS + "/" + name):
    mi = tools.create_asset(name, MATS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", unreal.load_asset(MATS + "/M_BackAlleys_PosterPaper"))
    mel.set_material_instance_texture_parameter_value(mi, "Poster", tex)
    for k, v in (("Tear", 0.0), ("Fade", 0.0), ("Dirt", 0.3), ("EdgeGain", 200.0)):
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    say(name + " saved")
say("DONE")
