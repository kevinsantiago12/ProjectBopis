"""Headless, new assets only: the Claude-made steel pipe rail for the bodega, built by ArtSource/3d Models/ClaudeMade/Banister/
scripts/pipe_rail.py, into /Game/ThirdPerson/Props/ClaudeMade/Banister/: SM_PipeRail_KitFlight, _KitFlightHead, _Level_2m,
_Level_1m, _Level_0_5m, _Post. Material MI_CM_Steel_Grey (shared, ClaudeMade/Shared/Materials); repaint with _Yellow / _Green /
_Oxide / _Blue. Fitted to the bodega stair in Lvl_01_Slum (kit flight SM_Stair_A_002 at 0.5278 x 0.6097 x 0.8703); placement
rules in the builder's docstring.
Run: .\Tools\AnimAuthoring\RunUnreal.ps1 .\Tools\AssetGen\claude_piperail_import_ue.py"""
import os

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models",
                   "ClaudeMade", "Banister")
DEST = "/Game/ThirdPerson/Props/ClaudeMade/Banister"
MATS = "/Game/ThirdPerson/Props/ClaudeMade/Shared/Materials/MI_CM_"
MESHES = ["PipeRail_KitFlight", "PipeRail_KitFlightHead", "PipeRail_Level_2m", "PipeRail_Level_1m", "PipeRail_Level_0_5m",
          "PipeRail_Post"]
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def say(msg):
    unreal.log_warning("[CLAUDEPIPERAIL] " + msg)


if not eal.does_directory_exist(DEST):
    eal.make_directory(DEST)
for name in MESHES:
    path = DEST + "/SM_" + name
    if eal.does_asset_exist(path):
        say("SM_%s exists, kept" % name); continue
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
    for k, v in (("filename", os.path.join(SRC, "SM_%s.fbx" % name)), ("destination_path", DEST),
                 ("destination_name", "SM_" + name), ("automated", True), ("save", False), ("replace_existing", False),
                 ("options", ui)):
        task.set_editor_property(k, v)
    tools.import_asset_tasks([task])
    m = unreal.load_asset(path)
    if m is None:
        say("SM_%s FAILED to import" % name); continue
    for i, s in enumerate(m.static_materials):
        m.set_material(i, unreal.load_asset(MATS + str(s.material_slot_name)))
    m.set_editor_property("light_map_resolution", 64)
    eal.save_loaded_asset(m)
    b = m.get_bounding_box()
    body = m.get_editor_property("body_setup")
    hulls = len(body.get_editor_property("agg_geom").get_editor_property("convex_elems")) if body else -1
    say("SM_%s imported: bounds %s..%s cm, tris %d, hulls %d, slots %s" % (
        name, [round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)],
        m.get_num_triangles(0), hulls,
        [(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None)
         for s in m.static_materials]))
say("DONE")
