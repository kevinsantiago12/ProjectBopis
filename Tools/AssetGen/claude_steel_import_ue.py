"""Headless, new assets only: the Claude-made steel kit built by ArtSource/3d Models/ClaudeMade/SteelKit/scripts/
steel_textures.py + steel_kit.py, into /Game/ThirdPerson/Props/ClaudeMade/SteelKit/ (meshes) and
/Game/ThirdPerson/Props/ClaudeMade/Shared/ (textures and materials, beside the props' ones).
  M_CM_Steel    painted steel: texture params D/N/ORM, vector Tint applied where D alpha is paint (chips stay rust),
                rust grime from the vertex colour (R = 1 clean), SootAmount / SootColor
  M_CM_Grating  masked, two-sided bar grating: D alpha is the opacity mask
  MI_CM_Steel_Grey / _Yellow / _Green / _Blue / _Oxide, MI_CM_Grating (all Metal)
Collision comes in with the FBX as UCX_ boxes (one hull each); the ladder top and the cage have none on purpose.
LODs through the bridge after.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\claude_steel_import_ue.py"""
import os

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models",
                   "ClaudeMade", "SteelKit")
DEST = "/Game/ThirdPerson/Props/ClaudeMade/SteelKit"
SHARED = "/Game/ThirdPerson/Props/ClaudeMade/Shared"
PHYS = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/Metal"
MESHES = ["SteelLadder_1m", "SteelLadder_0_5m", "SteelLadder_Top", "SteelLadder_Cage",
          "SteelStair_1m", "SteelStair_2m", "SteelStair_3m", "SteelStair_Ship",
          "SteelCatwalk_3m", "SteelCatwalk_3m_OneRail", "SteelCatwalk_1m", "SteelCatwalk_1m_OneRail",
          "SteelCatwalk_1m_End", "SteelCatwalk_Corner", "SteelCatwalk_Post", "GratingPanel_1x1"]
PAINT = {"Grey": (0.42, 0.44, 0.45), "Yellow": (0.85, 0.6, 0.05), "Green": (0.2, 0.42, 0.25),
         "Blue": (0.16, 0.3, 0.55), "Oxide": (0.42, 0.12, 0.07)}
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty



def say(msg):
    unreal.log_warning("[CLAUDESTEEL] " + msg)


def import_file(src, folder, name, options=None):
    task = unreal.AssetImportTask()
    for k, v in (("filename", src), ("destination_path", folder), ("destination_name", name), ("automated", True),
                 ("save", False), ("replace_existing", False)):
        task.set_editor_property(k, v)
    if options:
        task.set_editor_property("options", options)
    tools.import_asset_tasks([task])
    return unreal.load_asset(folder + "/" + name)


def texture(fam, suffix):
    name = "T_CM_%s_%s" % (fam, suffix)
    path = SHARED + "/Textures/" + name
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    t = import_file(os.path.join(SRC, "Textures", name + ".png"), SHARED + "/Textures", name)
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


def expr(m, cls, x, y, **props):
    e = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def samplers(m, fam):
    T2 = unreal.MaterialExpressionTextureSampleParameter2D
    d = expr(m, T2, -1300, -300, parameter_name="D", texture=texture(fam, "D"))
    n = expr(m, T2, -1300, 200, parameter_name="N", texture=texture(fam, "N"),
             sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    o = expr(m, T2, -1300, 500, parameter_name="ORM", texture=texture(fam, "ORM"),
             sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_property(n, "RGB", MP.MP_NORMAL)
    mel.connect_material_property(o, "R", MP.MP_AMBIENT_OCCLUSION)
    return d, o


def grime(m, base, o):
    """Lerp base colour toward SootColor by (1 - VertexColor.R) * SootAmount; rust is rough and not metal."""
    vc = expr(m, unreal.MaterialExpressionVertexColor, -1300, -80)
    inv = expr(m, unreal.MaterialExpressionOneMinus, -1100, -80)
    mel.connect_material_expressions(vc, "R", inv, "")
    amt = expr(m, unreal.MaterialExpressionScalarParameter, -1100, 20, parameter_name="SootAmount", default_value=1.0)
    w = expr(m, unreal.MaterialExpressionMultiply, -950, -60)
    mel.connect_material_expressions(inv, "", w, "A"); mel.connect_material_expressions(amt, "", w, "B")
    sc = expr(m, unreal.MaterialExpressionVectorParameter, -800, -560, parameter_name="SootColor",
              default_value=unreal.LinearColor(0.09, 0.04, 0.02, 1))
    col = expr(m, unreal.MaterialExpressionLinearInterpolate, -450, -350)
    mel.connect_material_expressions(base, "", col, "A"); mel.connect_material_expressions(sc, "", col, "B")
    mel.connect_material_expressions(w, "", col, "Alpha")
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    rough = expr(m, unreal.MaterialExpressionLinearInterpolate, -450, 450, const_b=0.85)
    mel.connect_material_expressions(o, "G", rough, "A"); mel.connect_material_expressions(w, "", rough, "Alpha")
    mel.connect_material_property(rough, "", MP.MP_ROUGHNESS)
    metal = expr(m, unreal.MaterialExpressionLinearInterpolate, -450, 600, const_b=0.0)
    mel.connect_material_expressions(o, "B", metal, "A"); mel.connect_material_expressions(w, "", metal, "Alpha")
    mel.connect_material_property(metal, "", MP.MP_METALLIC)


def master_steel():
    path = SHARED + "/Materials/M_CM_Steel"
    if eal.does_asset_exist(path):
        say("M_CM_Steel exists, kept"); return unreal.load_asset(path)
    m = tools.create_asset("M_CM_Steel", SHARED + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("phys_material", unreal.load_asset(PHYS))
    d, o = samplers(m, "Steel")
    tint = expr(m, unreal.MaterialExpressionVectorParameter, -1300, -520, parameter_name="Tint",
                default_value=unreal.LinearColor(1, 1, 1, 1))
    mul = expr(m, unreal.MaterialExpressionMultiply, -1000, -420)
    mel.connect_material_expressions(d, "RGB", mul, "A"); mel.connect_material_expressions(tint, "", mul, "B")
    painted = expr(m, unreal.MaterialExpressionLinearInterpolate, -750, -350)    # tint the paint, not the chips
    mel.connect_material_expressions(d, "RGB", painted, "A"); mel.connect_material_expressions(mul, "", painted, "B")
    mel.connect_material_expressions(d, "A", painted, "Alpha")
    grime(m, painted, o)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    say("M_CM_Steel made")
    return m


def master_grating():
    path = SHARED + "/Materials/M_CM_Grating"
    if eal.does_asset_exist(path):
        say("M_CM_Grating exists, kept"); return unreal.load_asset(path)
    m = tools.create_asset("M_CM_Grating", SHARED + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("phys_material", unreal.load_asset(PHYS))
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property("two_sided", True)
    d, o = samplers(m, "Grating")
    mel.connect_material_property(d, "A", MP.MP_OPACITY_MASK)
    mel.connect_material_property(d, "RGB", MP.MP_BASE_COLOR)
    mel.connect_material_property(o, "G", MP.MP_ROUGHNESS)
    mel.connect_material_property(o, "B", MP.MP_METALLIC)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    say("M_CM_Grating made")
    return m


def instance(name, parent, tint=None):
    path = SHARED + "/Materials/" + name
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    mi = tools.create_asset(name, SHARED + "/Materials", unreal.MaterialInstanceConstant,
                            unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    if tint:
        mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(tint[0], tint[1], tint[2], 1))
    mi.set_editor_property("phys_material", unreal.load_asset(PHYS))
    eal.save_loaded_asset(mi)
    say(name + " made")
    return mi


for f in (DEST, SHARED, SHARED + "/Textures", SHARED + "/Materials"):
    if not eal.does_directory_exist(f):
        eal.make_directory(f)
steel, grate = master_steel(), master_grating()
mis = {"Steel_" + k: instance("MI_CM_Steel_" + k, steel, rgb) for k, rgb in PAINT.items()}
mis["Grating"] = instance("MI_CM_Grating", grate)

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
    sd.set_editor_property("auto_generate_collision", True)      # also gates the UCX import; Top and Cage get theirs removed after
    sd.set_editor_property("one_convex_hull_per_ucx", True)
    sd.set_editor_property("generate_lightmap_u_vs", True)
    sd.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    sd.set_editor_property("vertex_color_import_option", unreal.VertexColorImportOption.REPLACE)
    try:
        sd.set_editor_property("build_nanite", False)
    except Exception:
        pass
    m = import_file(os.path.join(SRC, "SM_%s.fbx" % name), DEST, "SM_" + name, ui)
    for i, s in enumerate(m.static_materials):
        m.set_material(i, mis[str(s.material_slot_name)])
    m.set_editor_property("light_map_resolution", 64)
    eal.save_loaded_asset(m)
    b = m.get_bounding_box()
    say("SM_%s imported: bounds %s..%s cm, tris %d, slots %s" % (
        name, [round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)],
        m.get_num_triangles(0),
        [(str(s.material_slot_name), s.material_interface.get_name()) for s in m.static_materials]))
say("DONE")
