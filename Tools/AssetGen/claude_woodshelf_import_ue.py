"""Headless, new assets only: the two Claude-made Filipino wooden shelves built by ArtSource/3d Models/ClaudeMade/WoodShelf/
scripts/wood_shelves.py (SM_Shelf_Estante, _WallShelf; the paminggalan was dropped for the dish rack) into /Game/ThirdPerson/Props/ClaudeMade/WoodShelf/.
Material: the shared MI_CM_Wood (ClaudeMade/Shared/Materials). The estante stands on the floor, back on the wall;
the wall shelf hangs, its pivot on the wall at its underside.
Run: .\Tools\AnimAuthoring\RunUnreal.ps1 .\Tools\AssetGen\claude_woodshelf_import_ue.py"""
import os

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models",
                   "ClaudeMade", "WoodShelf")
DEST = "/Game/ThirdPerson/Props/ClaudeMade/WoodShelf"
MATS = "/Game/ThirdPerson/Props/ClaudeMade/Shared/Materials/MI_CM_"
KINDS = ["Estante", "WallShelf"]
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def say(msg):
    unreal.log_warning("[CLAUDEWOODSHELF] " + msg)


if not eal.does_directory_exist(DEST):
    eal.make_directory(DEST)
for kind in KINDS:
    name = "SM_Shelf_" + kind
    path = DEST + "/" + name
    if eal.does_asset_exist(path):
        say("%s exists, kept" % name)
    else:
        ui = unreal.FbxImportUI()
        ui.set_editor_property("import_mesh", True)
        ui.set_editor_property("import_as_skeletal", False)
        ui.set_editor_property("import_materials", False)
        ui.set_editor_property("import_textures", False)
        sd = ui.get_editor_property("static_mesh_import_data")
        sd.set_editor_property("combine_meshes", True)
        sd.set_editor_property("auto_generate_collision", True)      # also gates the UCX import
        sd.set_editor_property("one_convex_hull_per_ucx", True)
        sd.set_editor_property("generate_lightmap_u_vs", True)
        sd.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        sd.set_editor_property("vertex_color_import_option", unreal.VertexColorImportOption.REPLACE)
        try:
            sd.set_editor_property("build_nanite", False)
        except Exception:
            pass
        task = unreal.AssetImportTask()
        for k, v in (("filename", os.path.join(SRC, name + ".fbx")), ("destination_path", DEST), ("destination_name", name),
                     ("automated", True), ("save", False), ("replace_existing", False), ("options", ui)):
            task.set_editor_property(k, v)
        tools.import_asset_tasks([task])
        m = unreal.load_asset(path)
        if m is None:
            say("%s FAILED to import" % name); continue
        for i, s in enumerate(m.static_materials):
            m.set_material(i, unreal.load_asset(MATS + str(s.material_slot_name)))
        m.set_editor_property("light_map_resolution", 128)
        eal.save_loaded_asset(m)
        b = m.get_bounding_box()
        say("%s imported: bounds %s..%s cm, tris %d, slots %s" % (
            name, [round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)],
            m.get_num_triangles(0), [(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None)
                                     for s in m.static_materials]))
say("DONE")
