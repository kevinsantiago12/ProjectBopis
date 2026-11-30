"""Headless, new assets only (2026-11-29): the materials for the story levels' shells (build_shells_ue.py).
User 2026-11-29: "Can you start shells for each level? only rooms, no obstacles, or stairs, just the rooms, although pick
appropriate texture if you can?"

The shells are scaled SM_Cubes, whose 0-1 UVs stretch any pack material. So M_Shell_World samples its texture from world
position, picking the plane by the face's normal: x, y on floors and ceilings, (y or x), z on walls. One material serves
a slab, a wall and a mass alike. Instances set the texture, its size (Tile: cm per repeat), a tint and how much of the
texture shows (TexAmount 0: the flat tint, as the water). M_Shell_Glass is a plain translucent pane.

The pack textures are copied, untouched, into /Game/ThirdPerson/Shells/Textures, so nothing we make depends on a pack's
folders (user 2026-11-03, as create_chb_material_ue.py). Each instance carries its physical surface.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\create_shell_materials_ue.py"""
import unreal

ROOT = "/Game/ThirdPerson/Shells"
MATS, TEX = ROOT + "/Materials", ROOT + "/Textures"
PHYS = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/"
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
P = unreal.MaterialProperty

# name: (base colour texture, normal texture or None, cm per repeat, tint, texture amount, roughness, surface)
INST = {
    "Concrete":     ("/Game/Megapack/Textures/Favela/T_Concrete_01_BC", "/Game/Megapack/Textures/Favela/T_Concrete_01_N", 300, (1, 1, 1), 1, 0.9, "Concrete"),
    "ConcreteDark": ("/Game/Megapack/Textures/Favela/T_MainRoad_01_BC", "/Game/Megapack/Textures/Favela/T_MainRoad_01_N", 400, (1, 1, 1), 1, 0.9, "Concrete"),
    "Asphalt":      ("/Game/Megapack/Textures/Yakohama/T_Asphalt_BC", "/Game/Megapack/Textures/Yakohama/T_Asphalt_N", 400, (1, 1, 1), 1, 0.85, "Asphalt"),
    "Checker":      ("/Game/AsiaSlum/Textures/Interior/T_RoomFloor_A_001_D", "/Game/AsiaSlum/Textures/Interior/T_RoomFloor_A_001_N", 160, (1, 1, 1), 1, 0.6, "Tile"),
    "WoodPlank":    ("/Game/AsiaSlum/Textures/Interior/T_RoomFloor_A_002_D", "/Game/AsiaSlum/Textures/Interior/T_RoomFloor_A_002_N", 120, (1, 1, 1), 1, 0.7, "Wood"),
    "Parquet":      ("/Game/Megapack/Textures/Yakohama/T_FloorParquet_01_BC", "/Game/Megapack/Textures/Yakohama/T_FloorParquet_01_N", 200, (1, 1, 1), 1, 0.5, "Wood"),
    "TileBeige":    ("/Game/Megapack/Textures/Yakohama/T_Tile_07_BC", "/Game/Megapack/Textures/Yakohama/T_Tile_07_N", 120, (1, 1, 1), 1, 0.35, "Tile"),
    "TileGrey":     ("/Game/AsiaSlum/Textures/Interior/T_Tile_A_004_D", "/Game/AsiaSlum/Textures/Interior/T_Tile_A_004_N", 180, (1, 1, 1), 1, 0.5, "Tile"),
    "TileWhite":    ("/Game/Megapack/Textures/Yakohama/T_Tile_08_BC", "/Game/Megapack/Textures/Yakohama/T_Tile_08_N", 150, (1, 1, 1), 1, 0.4, "Tile"),
    "TileOld":      ("/Game/Megapack/Textures/Favela/T_TileOld_01_BC", "/Game/Megapack/Textures/Favela/T_TileOld_01_N", 160, (1, 1, 1), 1, 0.6, "Tile"),
    "PlasterWhite": ("/Game/Megapack/Textures/Yakohama/T_Stucco_04_BC", "/Game/Megapack/Textures/Yakohama/T_Stucco_04_N", 300, (1, 1, 1), 1, 0.85, "Plaster"),
    "PlasterGrey":  ("/Game/Megapack/Textures/Yakohama/T_Stucco_01_BC", "/Game/Megapack/Textures/Yakohama/T_Stucco_01_N", 300, (1, 1, 1), 1, 0.9, "Concrete"),
    "PlasterBeige": ("/Game/Megapack/Textures/Yakohama/T_Stucco_03_BC", "/Game/Megapack/Textures/Yakohama/T_Stucco_03_N", 300, (1, 1, 1), 1, 0.85, "Plaster"),
    "Damask":       ("/Game/AsiaSlum/Textures/Interior/T_InnerWall_A_001_D", "/Game/AsiaSlum/Textures/Interior/T_InnerWall_A_001_N", 150, (1, 1, 1), 1, 0.7, "Plaster"),
    "Grate":        ("/Game/Megapack/Textures/Yakohama/T_MetalGrid_02_BC", "/Game/Megapack/Textures/Yakohama/T_MetalGrid_02_N", 100, (1, 1, 1), 1, 0.5, "Metal"),
    "SteelDeck":    ("/Game/Megapack/Textures/Favela/T_Concrete_01_BC", "/Game/Megapack/Textures/Favela/T_Concrete_01_N", 300, (0.55, 0.27, 0.18), 0.6, 0.6, "Metal"),
    "SteelHull":    ("/Game/Megapack/Textures/Yakohama/T_Stucco_01_BC", "/Game/Megapack/Textures/Yakohama/T_Stucco_01_N", 300, (0.62, 0.66, 0.68), 0.7, 0.55, "Metal"),
    "Tin":          ("/Game/Megapack/Textures/Yakohama/T_Wall_05_BC", "/Game/Megapack/Textures/Yakohama/T_Wall_05_N", 120, (0.55, 0.56, 0.57), 1, 0.5, "Metal"),
    "Grass":        ("/Game/Megapack/Textures/MiddleEast/T_FieldGrass_01_D", None, 400, (0.6, 0.9, 0.45), 1, 0.95, "Grass"),   # tinted: the dry field grass read brown on a lawn
    "Water":        ("/Game/Megapack/Textures/Favela/T_Concrete_01_BC", None, 300, (0.035, 0.06, 0.06), 0, 0.05, "Water"),
}
GLASS = {"Glass": ((0.55, 0.7, 0.75), 0.22)}


def say(msg):
    unreal.log_warning("[SHELLMAT] " + msg)


def custom_input(name):
    ci = unreal.CustomInput()
    ci.set_editor_property("input_name", name)
    return ci


def tex_copy(src):
    """Our own copy of a pack texture, unedited."""
    if src is None:
        return None
    dst = TEX + "/" + src.split("/")[-1]
    if not eal.does_asset_exist(dst):
        if eal.duplicate_asset(src, dst) is None:
            say("COPY FAILED %s" % src)
            return None
    return unreal.load_asset(dst)


def scalar(m, name, val, x, y):
    s = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
    s.set_editor_property("parameter_name", name)
    s.set_editor_property("default_value", val)
    return s


def make_world():
    path = MATS + "/M_Shell_World"
    if eal.does_asset_exist(path):
        say("M_Shell_World exists, kept")
        return unreal.load_asset(path)
    m = tools.create_asset("M_Shell_World", MATS, unreal.Material, unreal.MaterialFactoryNew())
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1600, 0)
    nrm = mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -1600, 120)
    tile = scalar(m, "Tile", 300.0, -1600, 240)
    uv = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -1200, 0)
    uv.set_editor_property("code", "float3 n = abs(N);\n"
                                   "float2 p = n.z > 0.7 ? WP.xy : (n.x > n.y ? float2(WP.y, -WP.z) : float2(WP.x, -WP.z));\n"
                                   "return p / Tile;")
    uv.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT2)
    uv.set_editor_property("description", "Shell_WorldUV")
    uv.set_editor_property("inputs", [custom_input("WP"), custom_input("N"), custom_input("Tile")])
    ok = [mel.connect_material_expressions(wp, "", uv, "WP"), mel.connect_material_expressions(nrm, "", uv, "N"),
          mel.connect_material_expressions(tile, "", uv, "Tile")]
    bc = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -800, 0)
    bc.set_editor_property("parameter_name", "BaseColor")
    bc.set_editor_property("texture", unreal.load_asset("/Engine/EngineResources/DefaultTexture"))
    bc.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    nm = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -800, 350)
    nm.set_editor_property("parameter_name", "Normal")
    nm.set_editor_property("texture", unreal.load_asset("/Engine/EngineMaterials/FlatNormal"))
    nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    ok += [mel.connect_material_expressions(uv, "", bc, "UVs"), mel.connect_material_expressions(uv, "", nm, "UVs")]
    tint = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -800, 200)
    tint.set_editor_property("parameter_name", "Tint")
    tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    amt = scalar(m, "TexAmount", 1.0, -800, 280)
    col = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -400, 0)
    col.set_editor_property("code", "return lerp(float3(1, 1, 1), Tex, Amount) * Tint;")
    col.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    col.set_editor_property("description", "Shell_Colour")
    col.set_editor_property("inputs", [custom_input("Tex"), custom_input("Tint"), custom_input("Amount")])
    ok += [mel.connect_material_expressions(bc, "RGB", col, "Tex"), mel.connect_material_expressions(tint, "", col, "Tint"),
           mel.connect_material_expressions(amt, "", col, "Amount")]
    rough = scalar(m, "Roughness", 0.85, -400, 300)
    ok += [mel.connect_material_property(col, "", P.MP_BASE_COLOR), mel.connect_material_property(nm, "RGB", P.MP_NORMAL),
           mel.connect_material_property(rough, "", P.MP_ROUGHNESS)]
    say("M_Shell_World connections: %s" % ok)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def make_glass():
    path = MATS + "/M_Shell_Glass"
    if eal.does_asset_exist(path):
        say("M_Shell_Glass exists, kept")
        return unreal.load_asset(path)
    m = tools.create_asset("M_Shell_Glass", MATS, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    tint = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 0)
    tint.set_editor_property("parameter_name", "Tint")
    tint.set_editor_property("default_value", unreal.LinearColor(0.55, 0.7, 0.75, 1))
    op = scalar(m, "Opacity", 0.22, -500, 200)
    rough = scalar(m, "Roughness", 0.05, -500, 300)
    ok = [mel.connect_material_property(tint, "", P.MP_BASE_COLOR), mel.connect_material_property(op, "", P.MP_OPACITY),
          mel.connect_material_property(rough, "", P.MP_ROUGHNESS)]
    say("M_Shell_Glass connections: %s" % ok)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def instance(name, parent, surface):
    path = MATS + "/MI_Shell_" + name
    if eal.does_asset_exist(path):
        say("MI_Shell_%s exists, kept" % name)
        return None
    mi = tools.create_asset("MI_Shell_" + name, MATS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    ph = unreal.load_asset(PHYS + surface)
    mi.set_editor_property("phys_material", ph)
    mi.set_editor_property("override_phys_material", True)     # without the flag the instance reports its parent's (LESSONS)
    return mi


world, glass = make_world(), make_glass()
for name, (bc, nm, tile, tint, amt, rough, surface) in INST.items():
    mi = instance(name, world, surface)
    if mi is None:
        continue
    t_bc, t_n = tex_copy(bc), tex_copy(nm)
    if t_bc:
        mel.set_material_instance_texture_parameter_value(mi, "BaseColor", t_bc)
    if t_n:
        mel.set_material_instance_texture_parameter_value(mi, "Normal", t_n)
    mel.set_material_instance_scalar_parameter_value(mi, "Tile", float(tile))
    mel.set_material_instance_scalar_parameter_value(mi, "TexAmount", float(amt))
    mel.set_material_instance_scalar_parameter_value(mi, "Roughness", float(rough))
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(tint[0], tint[1], tint[2], 1))
    eal.save_loaded_asset(mi)
    say("MI_Shell_%s saved (%s)" % (name, bc.split("/")[-1]))
for name, (tint, op) in GLASS.items():
    mi = instance(name, glass, "Glass")
    if mi is None:
        continue
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(tint[0], tint[1], tint[2], 1))
    mel.set_material_instance_scalar_parameter_value(mi, "Opacity", float(op))
    eal.save_loaded_asset(mi)
    say("MI_Shell_%s saved" % name)
for a in eal.list_assets(TEX, recursive=False):
    eal.save_asset(a, only_if_is_dirty=True)
say("done")
