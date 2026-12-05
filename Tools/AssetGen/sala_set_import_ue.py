"""Headless, new assets only: the wooden sala set built by ArtSource/3d Models/ClaudeMade/SalaSet/scripts/sala_textures.py +
sala_build.py, into /Game/ThirdPerson/Props/ClaudeMade/SalaSet/: SM_SalaSofa, SM_SalaChair, SM_SalaTable, T_SalaWood_*/T_SalaFabric_*,
M_SalaWood (Wood surface) and M_SalaFabric (Cloth surface, vector "Tint" multiplies the print) with instances
MI_SalaFabric_Rose (as painted, the default), _Green and _Blue.
Pivot on the floor, centred; the front faces +Y. Collision and LODs through the bridge after.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\sala_set_import_ue.py"""
import os

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models", "ClaudeMade", "SalaSet")
DEST = "/Game/ThirdPerson/Props/ClaudeMade/SalaSet"
PHYS = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/"
MESHES = ["SalaSofa", "SalaChair", "SalaTable"]
TINTS = {"Rose": (1.0, 1.0, 1.0), "Green": (0.78, 0.95, 0.80), "Blue": (0.78, 0.86, 1.0)}
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty


def say(msg):
    unreal.log_warning("[SALA] " + msg)


def import_file(src, folder, name, options=None):
    task = unreal.AssetImportTask()
    for k, v in (("filename", src), ("destination_path", folder), ("destination_name", name), ("automated", True),
                 ("save", False), ("replace_existing", False)):
        task.set_editor_property(k, v)
    if options:
        task.set_editor_property("options", options)
    tools.import_asset_tasks([task])
    return unreal.load_asset(folder + "/" + name)


def texture(base, suffix):
    name = "T_%s_%s" % (base, suffix)
    path = DEST + "/Textures/" + name
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    t = import_file(os.path.join(SRC, name + ".png"), DEST + "/Textures", name)
    if suffix == "N":
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        t.set_editor_property("srgb", False)
        t.set_editor_property("flip_green_channel", False)
    elif suffix == "ORM":
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        t.set_editor_property("srgb", False)
    eal.save_loaded_asset(t)
    say(name + " imported")
    return t


def material(name, base, phys, tint=False):
    path = DEST + "/Materials/" + name
    if eal.does_asset_exist(path):
        say(name + " exists, kept"); return unreal.load_asset(path)
    m = tools.create_asset(name, DEST + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("phys_material", unreal.load_asset(PHYS + phys))
    d = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -800, -200)
    d.set_editor_property("texture", texture(base, "D"))
    if tint:
        t = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -800, -420)
        t.set_editor_property("parameter_name", "Tint")
        t.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -400, -250)
        mel.connect_material_expressions(d, "RGB", mul, "A")
        mel.connect_material_expressions(t, "", mul, "B")
        mel.connect_material_property(mul, "", MP.MP_BASE_COLOR)
    else:
        mel.connect_material_property(d, "RGB", MP.MP_BASE_COLOR)
    n = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -800, 100)
    n.set_editor_property("texture", texture(base, "N"))
    n.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_property(n, "RGB", MP.MP_NORMAL)
    o = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -800, 400)
    o.set_editor_property("texture", texture(base, "ORM"))
    o.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_property(o, "R", MP.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(o, "G", MP.MP_ROUGHNESS)
    mel.connect_material_property(o, "B", MP.MP_METALLIC)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    say(name + " made")
    return m


for f in (DEST, DEST + "/Textures", DEST + "/Materials"):
    if not eal.does_directory_exist(f):
        eal.make_directory(f)
wood = material("M_SalaWood", "SalaWood", "Wood")
fabric = material("M_SalaFabric", "SalaFabric", "Cloth", tint=True)
mis = {}
for k, rgb in TINTS.items():
    name = "MI_SalaFabric_" + k
    path = DEST + "/Materials/" + name
    if eal.does_asset_exist(path):
        mis[k] = unreal.load_asset(path); continue
    mi = tools.create_asset(name, DEST + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, fabric)
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1))
    eal.save_loaded_asset(mi)
    mis[k] = mi
    say(name + " made")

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
    sd.set_editor_property("auto_generate_collision", False)
    sd.set_editor_property("generate_lightmap_u_vs", True)
    sd.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    try:
        sd.set_editor_property("build_nanite", False)
    except Exception:
        pass
    m = import_file(os.path.join(SRC, "SM_%s.fbx" % name), DEST, "SM_" + name, ui)
    for i, s in enumerate(m.static_materials):
        m.set_material(i, mis["Rose"] if str(s.material_slot_name).startswith("Fabric") else wood)
    m.set_editor_property("light_map_resolution", 64)
    eal.save_loaded_asset(m)
    b = m.get_bounding_box()
    say("SM_%s imported: bounds %s..%s cm, tris %d, slots %s" % (
        name, [round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)],
        m.get_num_triangles(0), [(str(s.material_slot_name), s.material_interface.get_name()) for s in m.static_materials]))
