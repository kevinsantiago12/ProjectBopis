"""Headless, new assets only: the modular tiled kitchen counter (lababo), built by ArtSource/3d Models/ClaudeMade/KitchenCounter/scripts/
counter_textures.py + counter_build.py, into /Game/ThirdPerson/Props/ClaudeMade/KitchenCounter/.
  Meshes  SM_KitchenCounter_Sink / _Plain / _Open (100 cm), _Pier (10 cm, between sections) and _PierEndL / _PierEndR
          (10 cm, the ends of a run). Pivot at the back-left-bottom corner, length
          along +X, the counter runs out along +Y from a wall at Y = 0. Place piers at both ends and between sections.
  Slots   Tile, Concrete, Steel, Cloth, Plastic (by slot name; a mesh only has the slots it uses).
  Tile    M_KitchenCounter_Tile multiplies the glazed tiles (not the grout) by vector "Tint"; MI_KitchenCounter_Tile_White
          (default on the meshes), _Mint and _Blue.
Collision and LODs are made afterwards in the open editor through the bridge. Existing assets are kept; with the environment
variable COUNTER_REPLACE=1 an existing mesh is imported beside it as SM_*_R instead, to swap in through the bridge (delete the
old, move _R onto its name).
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\kitchen_counter_import_ue.py"""
import os
import traceback

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models", "ClaudeMade", "KitchenCounter")
DEST = "/Game/ThirdPerson/Props/ClaudeMade/KitchenCounter"
PHYS = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/"
MESHES = ["Sink", "Plain", "Open", "Pier", "PierEndL", "PierEndR"]
REPLACE = os.environ.get("COUNTER_REPLACE") == "1"   # import changed meshes as SM_*_R, to swap in through the bridge
TEXSETS = {"Tile": ("KitchenTile", "Tile"), "Concrete": ("KitchenConcrete", "Concrete"),
           "Steel": ("KitchenSteel", "Metal"), "Cloth": ("KitchenCloth", "Cloth")}
TINTS = {"White": (1.0, 1.0, 1.0), "Mint": (0.80, 0.96, 0.86), "Blue": (0.80, 0.89, 1.0)}
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty


def say(msg):
    unreal.log_warning("[COUNTER] " + msg)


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
        t.set_editor_property("flip_green_channel", False)          # written in DirectX convention
    elif suffix == "ORM":
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        t.set_editor_property("srgb", False)
    else:
        t.set_editor_property("srgb", True)
    eal.save_loaded_asset(t)
    say(name + " imported")
    return t


def new_material(name, phys):
    path = DEST + "/Materials/" + name
    if eal.does_asset_exist(path):
        say(name + " exists, kept"); return unreal.load_asset(path), False
    m = tools.create_asset(name, DEST + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("phys_material", unreal.load_asset(PHYS + phys))
    return m, True


def textured(slot):
    base, phys = TEXSETS[slot]
    name = "M_KitchenCounter_" + slot
    m, new = new_material(name, phys)
    if not new:
        return m
    d = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -900, -200)
    d.set_editor_property("texture", texture(base, "D"))
    if slot == "Tile":                                 # tint the glaze only: lerp(D, D * Tint, D.A)
        tint = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -900, -450)
        tint.set_editor_property("parameter_name", "Tint")
        tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -550, -350)
        mel.connect_material_expressions(d, "RGB", mul, "A")
        mel.connect_material_expressions(tint, "", mul, "B")
        lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -300, -250)
        mel.connect_material_expressions(d, "RGB", lerp, "A")
        mel.connect_material_expressions(mul, "", lerp, "B")
        mel.connect_material_expressions(d, "A", lerp, "Alpha")
        mel.connect_material_property(lerp, "", MP.MP_BASE_COLOR)
    else:
        mel.connect_material_property(d, "RGB", MP.MP_BASE_COLOR)
    n = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -900, 100)
    n.set_editor_property("texture", texture(base, "N"))
    n.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_property(n, "RGB", MP.MP_NORMAL)
    o = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -900, 400)
    o.set_editor_property("texture", texture(base, "ORM"))
    o.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_property(o, "R", MP.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(o, "G", MP.MP_ROUGHNESS)
    mel.connect_material_property(o, "B", MP.MP_METALLIC)
    if slot == "Cloth":
        m.set_editor_property("two_sided", True)       # the curtain is a single sheet
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    say(name + " made")
    return m


def plastic():
    m, new = new_material("M_KitchenCounter_Plastic", "Plastic")
    if new:
        c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
        c.set_editor_property("constant", unreal.LinearColor(0.16, 0.16, 0.15, 1))
        mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
        r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
        r.set_editor_property("r", 0.55)
        mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
        mel.recompile_material(m)
        eal.save_loaded_asset(m)
        say("M_KitchenCounter_Plastic made")
    return m


def tile_instances(parent):
    out = {}
    for k, rgb in TINTS.items():
        name = "MI_KitchenCounter_Tile_" + k
        path = DEST + "/Materials/" + name
        if eal.does_asset_exist(path):
            out[k] = unreal.load_asset(path); continue
        mi = tools.create_asset(name, DEST + "/Materials", unreal.MaterialInstanceConstant,
                                unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, parent)
        mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1))
        eal.save_loaded_asset(mi)
        out[k] = mi
        say(name + " made")
    return out


def mesh(piece, mats):
    src_name = name = "SM_KitchenCounter_" + piece
    if REPLACE and eal.does_asset_exist(DEST + "/" + name):
        name += "_R"
    path = DEST + "/" + name
    if eal.does_asset_exist(path):
        say(name + " exists, kept"); return
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    sd = ui.get_editor_property("static_mesh_import_data")
    sd.set_editor_property("combine_meshes", True)
    sd.set_editor_property("auto_generate_collision", False)
    sd.set_editor_property("generate_lightmap_u_vs", True)
    sd.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)   # rounded corners
    try:
        sd.set_editor_property("build_nanite", False)
    except Exception:
        pass
    m = import_file(os.path.join(SRC, src_name + ".fbx"), DEST, name, ui)
    slots = []
    for i, s in enumerate(m.static_materials):
        sn = str(s.material_slot_name)
        key = next((k for k in mats if sn.startswith(k)), None)
        if key:
            m.set_material(i, mats[key])
        slots.append("%s=%s" % (sn, mats[key].get_name() if key else "?"))
    m.set_editor_property("light_map_resolution", 64)
    eal.save_loaded_asset(m)
    b = m.get_bounding_box()
    say("%s imported: bounds %s..%s cm, tris %d, slots %s" % (
        name, [round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)],
        m.get_num_triangles(0), slots))


try:
    for f in (DEST, DEST + "/Textures", DEST + "/Materials"):
        if not eal.does_directory_exist(f):
            eal.make_directory(f)
    mats = {k: textured(k) for k in TEXSETS}
    mats["Tile"] = tile_instances(mats["Tile"])["White"]
    mats["Plastic"] = plastic()
    for piece in MESHES:
        mesh(piece, mats)
except Exception:
    say("ERROR " + traceback.format_exc())
