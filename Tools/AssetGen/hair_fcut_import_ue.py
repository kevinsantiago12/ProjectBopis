"""Headless with -Render, new assets only (the editor can stay open; delete the folder to import again).
The Filipino cut (ArtSource/3d Models/ClaudeMade/Hair/FilipinoCut, built by scripts/fc_build_bl.py) into
/Game/Characters/CC/Hair/FilipinoCut:
- SK_FilipinoCut: skeletal mesh on CCMH_Skeleton, LOD0 from the FBX, LOD1-3 from their own FBX, morph `compress`,
  slot 0 MI_Hair_Long (the material every CC cut's cards use, so the customizer's hair colour reaches it);
- T_FilipinoCut_AO: the scalp map (CC's Baked Groom Map), with T_Buzzcut_AO's texture settings.
FCUT_REPLACE=1 deletes the folder's assets and imports again. It does NOT add the row to DT_Hair_Hairstyles (the open editor has that table loaded). Reports to
Saved/AssetGen/hair/fcut_import.json, with Side_Part_01's bounds beside ours as a fit check.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\hair_fcut_import_ue.py -Render"""
import os
import sys

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tools", "AnimAuthoring", "lib"))
import uelib  # noqa: E402

TAG = "FCUT"
SRC = os.path.join(unreal.Paths.project_dir(), "ArtSource", "3d Models", "ClaudeMade", "Hair", "FilipinoCut")
DEST = "/Game/Characters/CC/Hair/FilipinoCut"
CC = "/Game/CharacterCustomizer/Characters/CCMH"
SKELETON = CC + "/Meshes/CCMH_Skeleton"
HAIR_MI = CC + "/Hair/Materials/MI_Hair_Long"
BUZZ = CC + "/Hair/Hairstyles/Buzzcut/T_Buzzcut_AO"
SIDEPART = CC + "/Hair/Hairstyles/Side_Part_01/Side_Part_01"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "hair", "fcut_import.json")
eal = unreal.EditorAssetLibrary


def run_task(src, name, options=None):
    task = unreal.AssetImportTask()
    for k, v in (("filename", src), ("destination_path", DEST), ("destination_name", name), ("automated", True),
                 ("save", False), ("replace_existing", os.environ.get("FCUT_REPLACE") == "1")):
        task.set_editor_property(k, v)
    if options:
        task.set_editor_property("options", options)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return unreal.load_asset(DEST + "/" + name)


def skel_options():
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("create_physics_asset", False)
    ui.set_editor_property("skeleton", unreal.load_asset(SKELETON))
    sd = ui.get_editor_property("skeletal_mesh_import_data")
    sd.set_editor_property("import_morph_targets", True)
    sd.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    sd.set_editor_property("use_t0_as_ref_pose", False)
    sd.set_editor_property("convert_scene", True)
    try:
        sd.set_editor_property("import_meshes_in_bone_hierarchy", True)
    except Exception:
        pass
    return ui


def mesh_report(sm, d):
    ss = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    uelib.attempt(d, "bounds", lambda: str(sm.get_bounds()))
    uelib.attempt(d, "lods", lambda: [ss.get_num_verts(sm, i) for i in range(ss.get_lod_count(sm))])
    uelib.attempt(d, "morphs", lambda: [str(n) for n in sm.get_all_morph_target_names()])
    uelib.attempt(d, "skeleton", lambda: uelib.path_of(sm.get_editor_property("skeleton")))
    uelib.attempt(d, "slots", lambda: [(str(m.material_slot_name), uelib.path_of(m.material_interface))
                                       for m in sm.get_editor_property("materials")])


def body(info):
    if eal.does_directory_exist(DEST) and eal.list_assets(DEST):
        if os.environ.get("FCUT_REPLACE") != "1":
            info["errors"].append("%s already has assets; FCUT_REPLACE=1 deletes them first" % DEST)
            return
        for a in eal.list_assets(DEST):
            eal.delete_asset(a.split(".")[0])
    # the mesh, LOD0
    sm = run_task(os.path.join(SRC, "SK_FilipinoCut.fbx"), "SK_FilipinoCut", skel_options())
    if not sm:
        info["errors"].append("mesh import failed")
        return
    # LOD1-3 from their files
    ss = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    info["lod_import"] = {}
    for lod in (1, 2, 3):
        f = os.path.join(SRC, "SK_FilipinoCut_LOD%d.fbx" % lod)
        r = None
        for fn in (lambda: ss.import_lod(sm, lod, f),
                   lambda: unreal.EditorSkeletalMeshLibrary.import_lod(sm, lod, f),
                   lambda: unreal.LODUtilities.import_lod(sm, lod, f) if hasattr(unreal, "LODUtilities") else None):
            try:
                r = fn()
                if r is not None and r != -1:
                    break
            except Exception as e:
                r = "ERR %s" % e
        info["lod_import"][lod] = str(r)
    # material
    mi = unreal.load_asset(HAIR_MI)
    mats = []
    for m in sm.get_editor_property("materials"):     # a copy: build new entries and set the whole array
        n = unreal.SkeletalMaterial()
        n.set_editor_property("material_interface", mi)
        n.set_editor_property("material_slot_name", m.get_editor_property("material_slot_name"))
        mats.append(n)
    sm.set_editor_property("materials", mats)
    # scalp map with the buzz map's settings
    tex = run_task(os.path.join(SRC, "T_FilipinoCut_AO.png"), "T_FilipinoCut_AO")
    buzz = unreal.load_asset(BUZZ)
    info["tex_settings"] = {}
    for k in ("srgb", "compression_settings", "lod_group", "virtual_texture_streaming", "mip_gen_settings",
              "never_stream", "max_texture_size", "address_x", "address_y", "filter"):
        try:
            v = buzz.get_editor_property(k)
            tex.set_editor_property(k, v)
            info["tex_settings"][k] = str(v)
        except Exception as e:
            info["tex_settings"][k] = "ERR %s" % e
    for a in (sm, tex):
        eal.save_loaded_asset(a, only_if_is_dirty=False)
    info["mesh"] = {}
    mesh_report(sm, info["mesh"])
    info["sidepart"] = {}
    mesh_report(unreal.load_asset(SIDEPART), info["sidepart"])
    info["assets"] = [str(p) for p in eal.list_assets(DEST)]
    uelib.log(TAG, "mesh %s" % info["mesh"])
    uelib.log(TAG, "sidepart %s" % info["sidepart"])
    uelib.log(TAG, "lod import %s" % info["lod_import"])


uelib.run(TAG, OUT, body)
