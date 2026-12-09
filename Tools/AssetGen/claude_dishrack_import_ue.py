"""Headless, new assets only: the Claude-made covered dish drainer built by ArtSource/3d Models/ClaudeMade/DishRack/scripts/
dish_rack.py (SM_DishRack, SM_DishRack_Hood, SM_DishRack_Dishes) into /Game/ThirdPerson/Props/ClaudeMade/DishRack/.
The hood is frosted clear plastic: MI_CM_Plastic_Clear on M_CM_PlasticClear (translucent, lit per pixel, two-sided: Color, Opacity,
Roughness), both made here if missing, surface Plastic. The rest are the shared MI_CM_ instances (Plastic_Blue, _White, _Green,
_Teal, Alu). Place the hood at the rack's pivot plus its hinge, (0, 2.2, 7.5) cm in the rack's UE frame, to sit closed; roll
it about its X to open.
Run: .\Tools\AnimAuthoring\RunUnreal.ps1 .\Tools\AssetGen\claude_dishrack_import_ue.py"""
import os

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models",
                   "ClaudeMade", "DishRack")
DEST = "/Game/ThirdPerson/Props/ClaudeMade/DishRack"
MATS = "/Game/ThirdPerson/Props/ClaudeMade/Shared/Materials/MI_CM_"
KINDS = ["", "_Hood", "_Dishes"]
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def say(msg):
    unreal.log_warning("[CLAUDEDISHRACK] " + msg)


MP = unreal.MaterialProperty
mel = unreal.MaterialEditingLibrary
SHMAT = "/Game/ThirdPerson/Props/ClaudeMade/Shared/Materials"
PHYS = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/"


def clear_plastic():
    """M_CM_PlasticClear (translucent master) and MI_CM_Plastic_Clear (the frosted hood)."""
    mp = SHMAT + "/M_CM_PlasticClear"
    if eal.does_asset_exist(mp):
        m = unreal.load_asset(mp)
    else:
        m = tools.create_asset("M_CM_PlasticClear", SHMAT, unreal.Material, unreal.MaterialFactoryNew())
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        m.set_editor_property("two_sided", True)
        col = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, -200)
        col.set_editor_property("parameter_name", "Color"); col.set_editor_property("default_value", unreal.LinearColor(0.8, 0.84, 0.86, 1))
        op = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 0)
        op.set_editor_property("parameter_name", "Opacity"); op.set_editor_property("default_value", 0.35)
        r = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 150)
        r.set_editor_property("parameter_name", "Roughness"); r.set_editor_property("default_value", 0.35)
        mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
        mel.connect_material_property(op, "", MP.MP_OPACITY)
        mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
        mel.recompile_material(m)
        eal.save_loaded_asset(m)
        say("M_CM_PlasticClear made")
    ip = SHMAT + "/MI_CM_Plastic_Clear"
    if not eal.does_asset_exist(ip):
        mi = tools.create_asset("MI_CM_Plastic_Clear", SHMAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, m)
        mi.set_editor_property("phys_material", unreal.load_asset(PHYS + "Plastic"))
        eal.save_loaded_asset(mi)
        say("MI_CM_Plastic_Clear made")


clear_plastic()
if not eal.does_directory_exist(DEST):
    eal.make_directory(DEST)
for kind in KINDS:
    name = "SM_DishRack" + kind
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
