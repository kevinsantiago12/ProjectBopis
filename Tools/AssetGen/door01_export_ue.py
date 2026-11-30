"""Headless, read-only (2026-11-15): exports Favela's SM_Door_01 (FBX, LOD0, no collision) and every texture of its door material
(MI_Door_01) to Saved/AssetGen/door01/, with the material's parent and parameters, for a copy of the door without its window
(user: "SM_Door_01 has a window, can you use blender to remove it and just make it flat, then fix the texture so that it fits the door",
"make it a copy of the door"). The pack's assets are not touched.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\door01_export_ue.py"""
import json
import os
import traceback

import unreal

OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "AssetGen", "door01")
os.makedirs(OUT, exist_ok=True)
MESH = "/Game/Megapack/Meshes/Favela/SM_Door_01"
mel = unreal.MaterialEditingLibrary


def say(msg):
    unreal.log_warning("[DOOR01] " + msg)


def export(obj, filename, options=None):
    task = unreal.AssetExportTask()
    task.object = obj
    task.filename = filename
    task.automated = True
    task.prompt = False
    task.replace_identical = True
    if options:
        task.options = options
    return unreal.Exporter.run_asset_export_task(task)


try:
    mesh = unreal.load_asset(MESH)
    opts = unreal.FbxExportOption()
    opts.collision = False
    opts.level_of_detail = False
    info = {"fbx": export(mesh, os.path.join(OUT, "SM_Door_01.fbx"), opts), "slots": [], "materials": {}}
    for sm in mesh.static_materials:
        mat = sm.material_interface
        info["slots"].append([str(sm.material_slot_name), mat.get_path_name() if mat else None])
        if not isinstance(mat, unreal.MaterialInstance):
            continue
        d = {"parent": mat.get_editor_property("parent").get_path_name(), "textures": {}, "scalars": {}, "vectors": {}}
        for n in mel.get_texture_parameter_names(mat):
            t = mel.get_material_instance_texture_parameter_value(mat, n)
            if t:
                png = os.path.join(OUT, t.get_name() + ".png")
                d["textures"][str(n)] = [t.get_path_name(), t.blueprint_get_size_x(), t.blueprint_get_size_y(), str(t.get_editor_property("compression_settings")),
                                         bool(t.get_editor_property("srgb")), export(t, png)]
        for n in mel.get_scalar_parameter_names(mat):
            d["scalars"][str(n)] = mel.get_material_instance_scalar_parameter_value(mat, n)
        for n in mel.get_vector_parameter_names(mat):
            c = mel.get_material_instance_vector_parameter_value(mat, n)
            d["vectors"][str(n)] = [c.r, c.g, c.b, c.a]
        pm = mat.get_editor_property("phys_material")
        d["phys"] = pm.get_path_name() if pm else None
        info["materials"][mat.get_name()] = d
    b = mesh.get_bounding_box()
    info["bounds"] = [[b.min.x, b.min.y, b.min.z], [b.max.x, b.max.y, b.max.z]]
    json.dump(info, open(os.path.join(OUT, "door01_info.json"), "w"), indent=1)
    say("done")
except Exception:
    say("ERROR " + traceback.format_exc())
