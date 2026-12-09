"""Headless with -Render, read-only (the editor can stay open). The CC hair we build new haircuts from:
the short men's cuts and the male head as FBX, their textures as PNG, and an audit (skeleton, slots, material
parameters, LODs, the hairstyle data tables) to Saved/AssetGen/hair/hair_export.json.
Existing files are kept (delete one to export it again).
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\hair_export_ue.py -Render"""
import os
import sys

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tools", "AnimAuthoring", "lib"))
import uelib  # noqa: E402

TAG = "HAIR"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "hair")
CC = "/Game/CharacterCustomizer/Characters/CCMH"
HS = CC + "/Hair/Hairstyles"
MESHES = {
    "Short_01": HS + "/Short_01/Short_01",
    "Side_Part_01": HS + "/Side_Part_01/Side_Part_01",
    "Side_Part_02_M": HS + "/Side_Part_02/Side_Part_02_M",
    "Head_Male": CC + "/Meshes/CCMH_Head_Male",
}
TEX_DIRS = [CC + "/Hair/Textures", HS + "/Short_01", HS + "/Side_Part_01", HS + "/Side_Part_02", HS + "/Buzzcut"]
TABLES = [CC + "/Hair/DT_Hair_Hairstyles", "/Game/CharacterCustomizer/CharacterCustomizer_Core/Hair/DT_Hair_Empty"]
STRUCTS = ["/Game/CharacterCustomizer/CharacterCustomizer_Core/Hair/Hair_Data",
           "/Game/CharacterCustomizer/CharacterCustomizer_Core/Hair/Hair_Type"]
MATS = [CC + "/Hair/Materials/M_Hair_CCMH", CC + "/Hair/Materials/M_Haircap", CC + "/Hair/Materials/MI_Hair_Strands"]


def mat_info(m):
    d = {"path": uelib.path_of(m), "class": m.get_class().get_name() if m else None}
    if isinstance(m, unreal.MaterialInstance):
        uelib.attempt(d, "parent", lambda: uelib.path_of(m.get_editor_property("parent")))
        mel = unreal.MaterialEditingLibrary
        uelib.attempt(d, "scalars", lambda: {str(n): mel.get_material_instance_scalar_parameter_value(m, n)
                                             for n in mel.get_scalar_parameter_names(m)})
        uelib.attempt(d, "vectors", lambda: {str(n): str(mel.get_material_instance_vector_parameter_value(m, n))
                                             for n in mel.get_vector_parameter_names(m)})
        uelib.attempt(d, "textures", lambda: {str(n): uelib.path_of(
            mel.get_material_instance_texture_parameter_value(m, n)) for n in mel.get_texture_parameter_names(m)})
        uelib.attempt(d, "switches", lambda: {str(n): mel.get_material_instance_static_switch_parameter_value(m, n)
                                              for n in mel.get_static_switch_parameter_names(m)})
    elif isinstance(m, unreal.Material):
        mel = unreal.MaterialEditingLibrary
        for k in ("blend_mode", "shading_model", "two_sided"):
            uelib.attempt(d, k, lambda k=k: str(m.get_editor_property(k)))
        uelib.attempt(d, "scalars", lambda: [str(n) for n in mel.get_scalar_parameter_names(m)])
        uelib.attempt(d, "vectors", lambda: [str(n) for n in mel.get_vector_parameter_names(m)])
        uelib.attempt(d, "textures", lambda: {str(n): uelib.path_of(mel.get_material_default_texture_parameter_value(m, n))
                                              for n in mel.get_texture_parameter_names(m)})
        uelib.attempt(d, "switches", lambda: [str(n) for n in mel.get_static_switch_parameter_names(m)])
    return d


def mesh_info(sm):
    d = {}
    uelib.attempt(d, "skeleton", lambda: uelib.path_of(sm.get_editor_property("skeleton")))
    uelib.attempt(d, "physics", lambda: uelib.path_of(sm.get_editor_property("physics_asset")))
    uelib.attempt(d, "postprocess_abp", lambda: uelib.path_of(sm.get_editor_property("post_process_anim_blueprint")))
    uelib.attempt(d, "bounds", lambda: str(sm.get_bounds()))
    uelib.attempt(d, "slots", lambda: [{"slot": str(s.material_slot_name), "mat": mat_info(s.material_interface)}
                                       for s in sm.get_editor_property("materials")])
    ss = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    uelib.attempt(d, "lods", lambda: [{"verts": ss.get_num_verts(sm, i), "sections": ss.get_num_sections(sm, i)
                                       if hasattr(ss, "get_num_sections") else None} for i in range(ss.get_lod_count(sm))])
    uelib.attempt(d, "morphs", lambda: [str(n) for n in sm.get_all_morph_target_names()])
    uelib.attempt(d, "bones", lambda: [str(sm.get_editor_property("skeleton").get_reference_pose().get_bone_names()[i])
                                       for i in range(0)])
    return d


def body(info):
    os.makedirs(os.path.join(OUT, "fbx"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "tex"), exist_ok=True)
    info["meshes"] = {}
    for name, path in MESHES.items():
        sm = unreal.load_asset(path)
        info["meshes"][name] = mesh_info(sm) if sm else "MISSING"
        if sm:
            uelib.export_asset(sm, os.path.join(OUT, "fbx", name + ".fbx"), info)
    info["materials"] = {p: mat_info(unreal.load_asset(p)) for p in MATS}
    info["tables"] = {}
    for t in TABLES:
        dt = unreal.load_asset(t)
        d = {}
        uelib.attempt(d, "struct", lambda: uelib.path_of(dt.get_editor_property("row_struct")))
        uelib.attempt(d, "rows", lambda: [str(r) for r in unreal.DataTableFunctionLibrary.get_data_table_row_names(dt)])
        uelib.attempt(d, "json", lambda: dt.export_to_json_string() if hasattr(dt, "export_to_json_string")
                      else unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))
        uelib.attempt(d, "csv", lambda: unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))
        info["tables"][t] = d
    info["structs"] = {}
    for s in STRUCTS:
        a = unreal.load_asset(s)
        info["structs"][s] = uelib.path_of(a) + " " + (a.get_class().get_name() if a else "")
    info["textures"] = {}
    for folder in TEX_DIRS:
        for p in unreal.EditorAssetLibrary.list_assets(folder, recursive=False):
            a = unreal.load_asset(p.split(".")[0])
            if not isinstance(a, unreal.Texture2D):
                continue
            name = p.split(".")[-1]
            d = {"path": p.split(".")[0]}
            uelib.attempt(d, "size", lambda: [a.blueprint_get_size_x(), a.blueprint_get_size_y()])
            uelib.attempt(d, "srgb", lambda: a.get_editor_property("srgb"))
            uelib.attempt(d, "compression", lambda: str(a.get_editor_property("compression_settings")))
            info["textures"][name] = d
            fn = os.path.join(OUT, "tex", name + ".png")
            if os.path.exists(fn):
                continue
            task = unreal.AssetExportTask()
            task.object = a
            task.filename = fn
            task.automated = True
            task.prompt = False
            task.replace_identical = True
            d["exported"] = bool(unreal.Exporter.run_asset_export_task(task))
            uelib.log(TAG, "%s %s" % (name, d["exported"]))


uelib.run(TAG, os.path.join(OUT, "hair_export.json"), body)
