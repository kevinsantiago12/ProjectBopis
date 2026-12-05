"""Headless, new assets only (2026-12-04): the walis tingting card broom (ArtSource/3d Models/Walis_TingTing/Cards,
built by walis_cards.py from the user's Tripo model) into /Game/ThirdPerson/Props/WalisTingTing/:
  SM_WalisTingTing         126 tris, 6 cross cards + handle cap, UCX convex collision from the FBX, no Nanite
  Textures/T_WalisTingTing_D (RGB colour, A cut-out), _N (DirectX already), _ORM (AO, rough, metal)
  Materials/M_WalisTingTing  Masked, Two Sided, Wood surface
The FBX's UCX_ hull does NOT come through this import (0 convex elems, no warning). Collision was built afterwards in
the open editor through the bridge: StaticMeshTools.generate_convex_collisions(hull_count=1, max_hull_verts=24), then
saved (the headless EditorStaticMeshLibrary collision calls return -1 in the commandlet). Do the same after any re-run.
Existing assets are kept. Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\walis_import_ue.py"""
import os
import traceback

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                   "ArtSource", "3d Models", "Walis_TingTing", "Cards")
DEST = "/Game/ThirdPerson/Props/WalisTingTing"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
WOOD = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/Wood"


def say(msg):
    unreal.log_warning("[WALIS] " + msg)


def import_file(filename, folder, name, options=None):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.join(SRC, filename))
    task.set_editor_property("destination_path", folder)
    task.set_editor_property("destination_name", name)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", False)
    task.set_editor_property("replace_existing", False)
    if options:
        task.set_editor_property("options", options)
    tools.import_asset_tasks([task])
    return unreal.load_asset(folder + "/" + name)


try:
    for f in (DEST, DEST + "/Textures", DEST + "/Materials"):
        if not eal.does_directory_exist(f):
            eal.make_directory(f)

    tex = {}
    for src, name, kind in (("T_WalisTingTing_Cards_BaseColor.png", "T_WalisTingTing_D", "d"),
                            ("T_WalisTingTing_Cards_Normal.png", "T_WalisTingTing_N", "n"),
                            ("T_WalisTingTing_Cards_ORM.png", "T_WalisTingTing_ORM", "orm")):
        path = DEST + "/Textures/" + name
        if eal.does_asset_exist(path):
            tex[kind] = unreal.load_asset(path); say(name + " exists, kept"); continue
        t = import_file(src, DEST + "/Textures", name)
        if kind == "n":
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            t.set_editor_property("srgb", False)
            t.set_editor_property("flip_green_channel", False)       # baked in DirectX convention already
        elif kind == "orm":
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
            t.set_editor_property("srgb", False)
        else:
            t.set_editor_property("srgb", True)
        eal.save_loaded_asset(t)
        tex[kind] = t
        say(name + " imported")

    mat_path = DEST + "/Materials/M_WalisTingTing"
    if eal.does_asset_exist(mat_path):
        mat = unreal.load_asset(mat_path); say("M_WalisTingTing exists, kept")
    else:
        mat = tools.create_asset("M_WalisTingTing", DEST + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
        mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        mat.set_editor_property("two_sided", True)
        mat.set_editor_property("opacity_mask_clip_value", 0.4)
        mat.set_editor_property("phys_material", unreal.load_asset(WOOD))
        d = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -500, -200)
        d.set_editor_property("texture", tex["d"])
        mel.connect_material_property(d, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
        mel.connect_material_property(d, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
        n = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -500, 100)
        n.set_editor_property("texture", tex["n"])
        n.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        mel.connect_material_property(n, "RGB", unreal.MaterialProperty.MP_NORMAL)
        o = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -500, 400)
        o.set_editor_property("texture", tex["orm"])
        o.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
        mel.connect_material_property(o, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
        mel.connect_material_property(o, "G", unreal.MaterialProperty.MP_ROUGHNESS)
        mel.connect_material_property(o, "B", unreal.MaterialProperty.MP_METALLIC)
        mel.recompile_material(mat)
        eal.save_loaded_asset(mat)
        say("M_WalisTingTing made")

    mesh_path = DEST + "/SM_WalisTingTing"
    if eal.does_asset_exist(mesh_path):
        mesh = unreal.load_asset(mesh_path); say("SM_WalisTingTing exists, kept")
    else:
        ui = unreal.FbxImportUI()
        ui.set_editor_property("import_mesh", True)
        ui.set_editor_property("import_as_skeletal", False)
        ui.set_editor_property("import_materials", False)
        ui.set_editor_property("import_textures", False)
        sd = ui.get_editor_property("static_mesh_import_data")
        sd.set_editor_property("combine_meshes", True)
        sd.set_editor_property("auto_generate_collision", False)   # the FBX carries UCX_ collision
        sd.set_editor_property("generate_lightmap_u_vs", True)
        sd.set_editor_property("import_uniform_scale", 1.0)
        try:
            sd.set_editor_property("build_nanite", False)
        except Exception:
            pass
        mesh = import_file("SM_WalisTingTing_Cards.fbx", DEST, "SM_WalisTingTing", ui)
        mesh.set_material(0, mat)
        mesh.set_editor_property("light_map_resolution", 32)
        eal.save_loaded_asset(mesh)
        say("SM_WalisTingTing imported")

    b = mesh.get_bounding_box()
    body = mesh.get_editor_property("body_setup")
    hulls = len(body.get_editor_property("agg_geom").get_editor_property("convex_elems")) if body else -1
    say("bounds min %s max %s (cm)" % ([round(v, 1) for v in (b.min.x, b.min.y, b.min.z)],
                                       [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)]))
    say("tris %d, slots %s, convex hulls %d, nanite %s" % (
        mesh.get_num_triangles(0),
        [s.material_interface.get_name() if s.material_interface else None for s in mesh.static_materials],
        hulls, mesh.get_editor_property("nanite_settings").get_editor_property("enabled")))
except Exception:
    say("ERROR " + traceback.format_exc())
