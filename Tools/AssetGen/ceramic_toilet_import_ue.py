"""Headless, new assets only: the flushless (pour-flush) toilet bowl built by ArtSource/3d Models/ClaudeMade/ToiletBowl/scripts/
toilet_build.py + toilet_textures.py, into /Game/ThirdPerson/Props/ClaudeMade/ToiletBowl/ as SM_ToiletBowl, T_ToiletBowl_D/N/ORM,
M_ToiletBowl (ceramic, Tile surface) and M_ToiletBowl_Water (flat murky water in the trap, Water surface).
Pivot on the floor, centred, on the wall plane; the bowl stands out along +Y. Collision and LODs through the bridge after.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\ceramic_toilet_import_ue.py   (a name starting with t breaks the runner)"""
import os

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models", "ClaudeMade", "ToiletBowl")
DEST = "/Game/ThirdPerson/Props/ClaudeMade/ToiletBowl"
PHYS = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty


def say(msg):
    unreal.log_warning("[TOILET] " + msg)


def import_file(src, folder, name, options=None):
    task = unreal.AssetImportTask()
    for k, v in (("filename", src), ("destination_path", folder), ("destination_name", name), ("automated", True),
                 ("save", False), ("replace_existing", False)):
        task.set_editor_property(k, v)
    if options:
        task.set_editor_property("options", options)
    tools.import_asset_tasks([task])
    return unreal.load_asset(folder + "/" + name)


for f in (DEST, DEST + "/Textures", DEST + "/Materials"):
    if not eal.does_directory_exist(f):
        eal.make_directory(f)
tex = {}
for suffix in ("D", "N", "ORM"):
    name = "T_ToiletBowl_" + suffix
    path = DEST + "/Textures/" + name
    if eal.does_asset_exist(path):
        tex[suffix] = unreal.load_asset(path); continue
    t = import_file(os.path.join(SRC, name + ".png"), DEST + "/Textures", name)
    if suffix == "N":
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        t.set_editor_property("srgb", False)
        t.set_editor_property("flip_green_channel", False)
    elif suffix == "ORM":
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        t.set_editor_property("srgb", False)
    eal.save_loaded_asset(t)
    tex[suffix] = t
    say(name + " imported")


def material(name, phys):
    path = DEST + "/Materials/" + name
    if eal.does_asset_exist(path):
        return unreal.load_asset(path), False
    m = tools.create_asset(name, DEST + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("phys_material", unreal.load_asset(PHYS + phys))
    return m, True


cer, new = material("M_ToiletBowl", "Tile")
if new:
    d = mel.create_material_expression(cer, unreal.MaterialExpressionTextureSample, -500, -200)
    d.set_editor_property("texture", tex["D"])
    mel.connect_material_property(d, "RGB", MP.MP_BASE_COLOR)
    n = mel.create_material_expression(cer, unreal.MaterialExpressionTextureSample, -500, 100)
    n.set_editor_property("texture", tex["N"])
    n.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_property(n, "RGB", MP.MP_NORMAL)
    o = mel.create_material_expression(cer, unreal.MaterialExpressionTextureSample, -500, 400)
    o.set_editor_property("texture", tex["ORM"])
    o.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_property(o, "R", MP.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(o, "G", MP.MP_ROUGHNESS)
    mel.connect_material_property(o, "B", MP.MP_METALLIC)
    mel.recompile_material(cer)
    eal.save_loaded_asset(cer)
    say("M_ToiletBowl made")

wat, new = material("M_ToiletBowl_Water", "Water")
if new:
    c = mel.create_material_expression(wat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.20, 0.19, 0.15, 1))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(wat, unreal.MaterialExpressionConstant, -400, 200)
    r.set_editor_property("r", 0.03)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(wat)
    eal.save_loaded_asset(wat)
    say("M_ToiletBowl_Water made")

if eal.does_asset_exist(DEST + "/SM_ToiletBowl"):
    say("SM_ToiletBowl exists, kept")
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
    sd.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    try:
        sd.set_editor_property("build_nanite", False)
    except Exception:
        pass
    m = import_file(os.path.join(SRC, "SM_ToiletBowl.fbx"), DEST, "SM_ToiletBowl", ui)
    for i, s in enumerate(m.static_materials):
        m.set_material(i, wat if str(s.material_slot_name).startswith("Water") else cer)
    m.set_editor_property("light_map_resolution", 64)
    eal.save_loaded_asset(m)
    b = m.get_bounding_box()
    say("SM_ToiletBowl imported: bounds %s..%s cm, tris %d, slots %s" % (
        [round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)],
        m.get_num_triangles(0), [(str(s.material_slot_name), s.material_interface.get_name()) for s in m.static_materials]))
