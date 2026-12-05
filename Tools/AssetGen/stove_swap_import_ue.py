"""Headless, new asset only: the retopologized gas stove (ArtSource/3d Models/GasStove/Retopo/, made by stove_retopo.py and
paint_out_branding_retopo.py) as /Game/ThirdPerson/Props/GasStove/SM_GasStove_R with M_GasStove. The swap onto SM_GasStove
(references, collision, LODs, the three textures inside M_GasStove) is done in the open editor through the bridge.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\stove_swap_import_ue.py"""
import os

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                   "ArtSource", "3d Models", "GasStove", "Retopo", "SM_GasStove.fbx")
DEST, NAME = "/Game/ThirdPerson/Props/GasStove", "SM_GasStove_R"
eal = unreal.EditorAssetLibrary


def say(msg):
    unreal.log_warning("[STOVE] " + msg)


if eal.does_asset_exist(DEST + "/" + NAME):
    say(NAME + " exists, kept")
else:
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    sd = ui.get_editor_property("static_mesh_import_data")
    sd.set_editor_property("combine_meshes", True)
    sd.set_editor_property("auto_generate_collision", False)
    sd.set_editor_property("generate_lightmap_u_vs", True)
    try:
        sd.set_editor_property("build_nanite", False)
    except Exception:
        pass
    task = unreal.AssetImportTask()
    for k, v in (("filename", SRC), ("destination_path", DEST), ("destination_name", NAME), ("automated", True),
                 ("save", False), ("replace_existing", False), ("options", ui)):
        task.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = unreal.load_asset(DEST + "/" + NAME)
    mesh.set_material(0, unreal.load_asset(DEST + "/Materials/M_GasStove"))
    mesh.set_editor_property("light_map_resolution", 64)
    eal.save_loaded_asset(mesh)
    b = mesh.get_bounding_box()
    say("%s imported: bounds %s..%s cm, tris %d, slots %d" % (
        NAME, [round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)],
        mesh.get_num_triangles(0), len(mesh.static_materials)))
