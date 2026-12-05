"""Headless, new assets only: the reduced QAPoliceStation meshes (ArtSource/3d Models/ClaudeMade/Reduced/QAPoliceStation/
reduced/SM_<name>_Lite.fbx, made by scripts/qa_reduce.py) into /Game/ThirdPerson/Props/ClaudeMade/Reduced/QAPoliceStation/.
The pack's own assets are never touched: each Lite mesh takes the pack mesh's materials slot for slot, so it keeps the
pack's textures. The FBX carries the pack's UCX hull, so collision comes in with it (auto_generate_collision must be True or
UE 5.8 drops the UCX too). Normals are imported (copied from the pack's LOD0 in Blender; the phones use 40-degree smoothing).
Lower LODs through the bridge after (StaticMeshTools.generate_lods).
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\qa_lite_import_ue.py"""
import os

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models",
                   "ClaudeMade", "Reduced", "QAPoliceStation", "reduced")
DEST = "/Game/ThirdPerson/Props/ClaudeMade/Reduced/QAPoliceStation"
PACK = "/Game/QAPoliceStation/Meshes/"
# FBX base name, pack mesh, Lite asset name
ROWS = [("SM_Armchair", "Props/SM_Armchair", "SM_Armchair_Lite"),
        ("SM_ArmchairB", "Props/SM_ArmchairB", "SM_ArmchairB_Lite"),
        ("SM_Sofa", "Props/SM_Sofa", "SM_Sofa_Lite"),
        ("SM_InformationBoard_01", "Props/SM_InformationBoard_01", "SM_InformationBoard_01_Lite"),
        ("SM_InformationBoard_05_InformationBoard_05_LOD0", "Props/SM_InformationBoard_05_InformationBoard_05_LOD0",
         "SM_InformationBoard_05_Lite"),
        ("SM_Phone", "Props/SM_Phone", "SM_Phone_Lite"),
        ("SM_PhoneA", "Props/SM_PhoneA", "SM_PhoneA_Lite"),
        ("SM_PhoneB", "Props/SM_PhoneB", "SM_PhoneB_Lite"),
        ("SM_PhoneC", "Props/SM_PhoneC", "SM_PhoneC_Lite"),
        ("SM_BlindsVertical", "Modules/SM_BlindsVertical", "SM_BlindsVertical_Lite"),
        ("SM_BlindsVertical_closed", "Modules/SM_BlindsVertical_closed", "SM_BlindsVertical_closed_Lite"),
        ("SM_RadioSets", "Props/SM_RadioSets", "SM_RadioSets_Lite"),
        ("SM_FanHead", "Props/SM_FanHead", "SM_FanHead_Lite")]
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def say(msg):
    unreal.log_warning("[QALITE] " + msg)


if not eal.does_directory_exist(DEST):
    eal.make_directory(DEST)
for fbx, pack, name in ROWS:
    path = DEST + "/" + name
    if eal.does_asset_exist(path):
        say("%s exists, kept" % name); continue
    src = unreal.load_asset(PACK + pack)
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    sd = ui.get_editor_property("static_mesh_import_data")
    sd.set_editor_property("combine_meshes", True)
    sd.set_editor_property("auto_generate_collision", True)
    sd.set_editor_property("one_convex_hull_per_ucx", True)
    sd.set_editor_property("generate_lightmap_u_vs", True)
    sd.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    try:
        sd.set_editor_property("build_nanite", False)
    except Exception:
        pass
    task = unreal.AssetImportTask()
    for k, v in (("filename", os.path.join(SRC, fbx + "_Lite.fbx")), ("destination_path", DEST),
                 ("destination_name", name), ("automated", True), ("save", False), ("replace_existing", False),
                 ("options", ui)):
        task.set_editor_property(k, v)
    tools.import_asset_tasks([task])
    m = unreal.load_asset(path)
    if not m:
        say("ERROR %s did not import" % name); continue
    mats = [s.material_interface for s in src.static_materials]
    for i in range(len(m.static_materials)):
        if i < len(mats):
            m.set_material(i, mats[i])
    m.set_editor_property("light_map_resolution", src.get_editor_property("light_map_resolution"))
    eal.save_loaded_asset(m)
    b = m.get_bounding_box()
    say("%s: tris %d (pack %d), size %s cm, slots %s" % (
        name, m.get_num_triangles(0), src.get_num_triangles(0),
        [round(v, 1) for v in (b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)],
        [s.material_interface.get_name() if s.material_interface else None for s in m.static_materials]))
say("DONE")
