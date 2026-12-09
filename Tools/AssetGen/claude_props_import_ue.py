"""Headless, new assets only: the Claude-made props built by ArtSource/3d Models/ClaudeMade/Props/scripts/cm_textures.py +
cm_props.py, into /Game/ThirdPerson/Props/ClaudeMade/.
  Shared/Textures   T_CM_<Family>_D/_N/_ORM (Plastic, Clay, Alu, Iron, Tin, Wood, Weave, Banig)
  Shared/Materials  M_CM_Prop    texture params D/N/ORM, vector Tint, soot from the vertex colour (R = 1 clean, 0 sooted),
                                 scalar SootAmount (0 turns it off)
                    M_CM_Liquid  flat vector Color + scalar Roughness (water, oil, vinegar, ash, coal)
                    MI_CM_<slot> one per FBX material slot (Clay, Plastic_Blue, Liquid_Oil, ...), each with its surface
  <Name>/SM_<Name>  one folder per prop; lids (SM_<Name>_Lid) sit in their pot's folder on the same pivot
  OfficeTech/SM_<Name> the 2002 office set (FaxMachine, Typewriter; the PC set went 2026-12-07) from ClaudeMade/OfficeTech (SETS):
                 slots Casing_Beige (Plastic textures, Electronics surface), Plastic_Beige/_BeigeDark/_Black, Screen
                 (M_CM_Screen: Color, Roughness, Specular, GlowColor x Glow, Glass surface); UCX collision comes in with them
Collision (props) and LODs through the bridge after, except PROPS_UCX (UCX from the FBX) and PROPS_LOD (auto LODs here).
  PlasticDrawer/   SM_PlasticDrawer (closed, one piece) and the openable set: _Body, _DrawerBig, _DrawerSmall (pivots
                   at the drawer front, bottom centre; a drawer slides out along +Y)
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\claude_props_import_ue.py"""
import os

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models",
                   "ClaudeMade", "Props")
DEST = "/Game/ThirdPerson/Props/ClaudeMade"
SHARED = DEST + "/Shared"
PHYS = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/"
PROPS = ["Batya", "Banga", "Palayok", "Palayok_Lid", "Kaldero", "Kaldero_Lid", "Kawali", "FishballWok", "ClayKalan",
         "Gasera", "Pandakot", "SqueezeBottle", "SauceTub", "SkewerCup", "Bilao", "BanigRolled", "IhawGrill",
         "PlasticDrawer", "PlasticDrawer_Body", "PlasticDrawer_DrawerBig", "PlasticDrawer_DrawerSmall", "Tabo", "Timba"]
# props whose FBX carry UCX boxes (kept), and props that get auto LODs (screen size per LOD, triangle share per LOD)
PROPS_UCX = {"PlasticDrawer", "PlasticDrawer_Body", "PlasticDrawer_DrawerBig", "PlasticDrawer_DrawerSmall", "Tabo", "Timba"}
PROPS_LOD = {"PlasticDrawer": [(1.0, 1.0), (0.35, 0.45), (0.15, 0.2)], "PlasticDrawer_Body": [(1.0, 1.0), (0.35, 0.5)],
             "PlasticDrawer_DrawerBig": [(1.0, 1.0), (0.25, 0.5)], "PlasticDrawer_DrawerSmall": [(1.0, 1.0), (0.2, 0.5)],
             "Tabo": [(1.0, 1.0), (0.2, 0.5), (0.08, 0.25)], "Timba": [(1.0, 1.0), (0.3, 0.5), (0.12, 0.25)]}
LOD_GROUP = {"Tabo": "SmallProp", "Timba": "SmallProp"}      # headless LOD group (default LargeProp)
# CLAUDEMADE_ONLY=Tabo,Timba: only those props (and no SETS). A full run re-applies LOD groups to meshes that exist.
ONLY = [s for s in os.environ.get("CLAUDEMADE_ONLY", "").split(",") if s]
# other ClaudeMade sets, (ArtSource folder under ClaudeMade, Content folder under DEST, names). Their FBX carry UCX boxes
# (a piece without them, the mouse, gets UE's auto box).
SETS = [("OfficeTech", "OfficeTech", ["FaxMachine", "Typewriter"])]   # the PC set was removed 2026-12-07 (a bought asset replaces it)
FAMILY_PHYS = {"Plastic": "Plastic", "Clay": "Clay", "Alu": "Metal", "Iron": "Metal", "Tin": "Metal", "Wood": "Wood",
               "Weave": "Wood", "Banig": "Cloth", "Casing": "Electronics", "Painted": "Metal", "Basket": "Plastic"}
TEXFAM = {"Casing": "Plastic", "Painted": "Plastic"}          # slot families that borrow another family's textures (PC and monitor shells)
TINT = {"Blue": (0.16, 0.38, 0.75), "Red": (0.72, 0.12, 0.08), "White": (0.9, 0.88, 0.82), "Green": (0.2, 0.55, 0.25),
        "Beige": (0.74, 0.68, 0.54), "BeigeDark": (0.64, 0.59, 0.47), "Black": (0.05, 0.05, 0.05), "Olive": (0.3, 0.33, 0.25),
        "Putty": (0.8, 0.79, 0.75), "Teal": (0.16, 0.66, 0.64), "Brass": (0.8, 0.58, 0.26)}          # match cm_render.TINT
LIQ = {"Water": ((0.06, 0.07, 0.06), 0.05, "Water"), "Oil": ((0.55, 0.35, 0.06), 0.05, "Water"),
       "Vinegar": ((0.12, 0.07, 0.03), 0.06, "Water"), "Ash": ((0.35, 0.34, 0.32), 0.95, "Dirt"),
       "Coal": ((0.03, 0.03, 0.03), 0.8, "Rock")}
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty


def say(msg):
    unreal.log_warning("[CLAUDEMADE] " + msg)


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


def master_prop():
    path = SHARED + "/Materials/M_CM_Prop"
    if eal.does_asset_exist(path):
        say("M_CM_Prop exists, kept"); return unreal.load_asset(path)
    m = tools.create_asset("M_CM_Prop", SHARED + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    T2 = unreal.MaterialExpressionTextureSampleParameter2D
    d = expr(m, T2, -1200, -300, parameter_name="D", texture=texture("Plastic", "D"))
    n = expr(m, T2, -1200, 200, parameter_name="N", texture=texture("Plastic", "N"),
             sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    o = expr(m, T2, -1200, 500, parameter_name="ORM", texture=texture("Plastic", "ORM"),
             sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    tint = expr(m, unreal.MaterialExpressionVectorParameter, -1200, -520, parameter_name="Tint",
                default_value=unreal.LinearColor(1, 1, 1, 1))
    mul = expr(m, unreal.MaterialExpressionMultiply, -900, -350)
    mel.connect_material_expressions(d, "RGB", mul, "A"); mel.connect_material_expressions(tint, "", mul, "B")
    # soot weight = (1 - VertexColor.R) * SootAmount
    vc = expr(m, unreal.MaterialExpressionVertexColor, -1200, -80)
    inv = expr(m, unreal.MaterialExpressionOneMinus, -1000, -80)
    mel.connect_material_expressions(vc, "R", inv, "")
    amt = expr(m, unreal.MaterialExpressionScalarParameter, -1000, 20, parameter_name="SootAmount", default_value=1.0)
    w = expr(m, unreal.MaterialExpressionMultiply, -850, -60)
    mel.connect_material_expressions(inv, "", w, "A"); mel.connect_material_expressions(amt, "", w, "B")
    sc = expr(m, unreal.MaterialExpressionVectorParameter, -900, -560, parameter_name="SootColor",
              default_value=unreal.LinearColor(0.03, 0.025, 0.02, 1))
    base = expr(m, unreal.MaterialExpressionLinearInterpolate, -600, -350)
    mel.connect_material_expressions(mul, "", base, "A"); mel.connect_material_expressions(sc, "", base, "B")
    mel.connect_material_expressions(w, "", base, "Alpha")
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    # soot is dry and dull: roughness up, metal off
    rough = expr(m, unreal.MaterialExpressionLinearInterpolate, -600, 450, const_b=0.9)
    mel.connect_material_expressions(o, "G", rough, "A"); mel.connect_material_expressions(w, "", rough, "Alpha")
    mel.connect_material_property(rough, "", MP.MP_ROUGHNESS)
    metal = expr(m, unreal.MaterialExpressionLinearInterpolate, -600, 600, const_b=0.0)
    mel.connect_material_expressions(o, "B", metal, "A"); mel.connect_material_expressions(w, "", metal, "Alpha")
    mel.connect_material_property(metal, "", MP.MP_METALLIC)
    mel.connect_material_property(o, "R", MP.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(n, "RGB", MP.MP_NORMAL)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    say("M_CM_Prop made")
    return m


def master_liquid():
    path = SHARED + "/Materials/M_CM_Liquid"
    if eal.does_asset_exist(path):
        say("M_CM_Liquid exists, kept"); return unreal.load_asset(path)
    m = tools.create_asset("M_CM_Liquid", SHARED + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    col = expr(m, unreal.MaterialExpressionVectorParameter, -500, -100, parameter_name="Color",
               default_value=unreal.LinearColor(0.1, 0.1, 0.1, 1))
    r = expr(m, unreal.MaterialExpressionScalarParameter, -500, 150, parameter_name="Roughness", default_value=0.1)
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    say("M_CM_Liquid made")
    return m


def master_screen():
    """CRT glass: dark, glossy; Glow (0 = off) times GlowColor lights it."""
    path = SHARED + "/Materials/M_CM_Screen"
    if eal.does_asset_exist(path):
        say("M_CM_Screen exists, kept"); return unreal.load_asset(path)
    m = tools.create_asset("M_CM_Screen", SHARED + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    col = expr(m, unreal.MaterialExpressionVectorParameter, -600, -200, parameter_name="Color",
               default_value=unreal.LinearColor(0.018, 0.024, 0.022, 1))
    r = expr(m, unreal.MaterialExpressionScalarParameter, -600, 0, parameter_name="Roughness", default_value=0.08)
    sp = expr(m, unreal.MaterialExpressionScalarParameter, -600, 100, parameter_name="Specular", default_value=0.7)
    gc = expr(m, unreal.MaterialExpressionVectorParameter, -800, 250, parameter_name="GlowColor",
              default_value=unreal.LinearColor(0.35, 0.45, 0.6, 1))
    g = expr(m, unreal.MaterialExpressionScalarParameter, -800, 450, parameter_name="Glow", default_value=0.0)
    mul = expr(m, unreal.MaterialExpressionMultiply, -500, 300)
    mel.connect_material_expressions(gc, "", mul, "A"); mel.connect_material_expressions(g, "", mul, "B")
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.connect_material_property(sp, "", MP.MP_SPECULAR)
    mel.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    say("M_CM_Screen made")
    return m


def instance(slot, prop, liquid):
    name = "MI_CM_" + slot
    path = SHARED + "/Materials/" + name
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    fam, _, inst = slot.partition("_")
    if fam == "Screen":
        mi = tools.create_asset(name, SHARED + "/Materials", unreal.MaterialInstanceConstant,
                                unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, master_screen())
        mi.set_editor_property("phys_material", unreal.load_asset(PHYS + "Glass"))
        eal.save_loaded_asset(mi)
        say("%s made (Glass)" % name)
        return mi
    mi = tools.create_asset(name, SHARED + "/Materials", unreal.MaterialInstanceConstant,
                            unreal.MaterialInstanceConstantFactoryNew())
    if fam == "Liquid":
        rgb, r, phys = LIQ[inst]
        mel.set_material_instance_parent(mi, liquid)
        mel.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1))
        mel.set_material_instance_scalar_parameter_value(mi, "Roughness", r)
    else:
        phys = FAMILY_PHYS[fam]
        mel.set_material_instance_parent(mi, prop)
        for s in ("D", "N", "ORM"):
            mel.set_material_instance_texture_parameter_value(mi, s, texture(TEXFAM.get(fam, fam), s))
        if inst in TINT:
            rgb = TINT[inst]
            mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1))
    try:
        mi.set_editor_property("phys_material", unreal.load_asset(PHYS + phys))
    except Exception as e:
        say("%s: phys material not set (%s)" % (name, e))
    eal.save_loaded_asset(mi)
    say("%s made (%s)" % (name, phys))
    return mi


for f in (DEST, SHARED, SHARED + "/Textures", SHARED + "/Materials"):
    if not eal.does_directory_exist(f):
        eal.make_directory(f)
prop, liquid = master_prop(), master_liquid()

def import_mesh(src_dir, folder, name, ucx):
    path = folder + "/SM_" + name
    if eal.does_asset_exist(path):
        say("SM_%s exists, kept" % name); return
    if not eal.does_directory_exist(folder):
        eal.make_directory(folder)
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    sd = ui.get_editor_property("static_mesh_import_data")
    sd.set_editor_property("combine_meshes", True)
    sd.set_editor_property("auto_generate_collision", ucx)          # True keeps the FBX's UCX (False drops them too)
    sd.set_editor_property("one_convex_hull_per_ucx", True)
    sd.set_editor_property("generate_lightmap_u_vs", True)
    sd.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    sd.set_editor_property("vertex_color_import_option", unreal.VertexColorImportOption.REPLACE)
    try:
        sd.set_editor_property("build_nanite", False)
    except Exception:
        pass
    m = import_file(os.path.join(src_dir, "SM_%s.fbx" % name), folder, "SM_" + name, ui)
    for i, s in enumerate(m.static_materials):
        m.set_material(i, instance(str(s.material_slot_name), prop, liquid))
    m.set_editor_property("light_map_resolution", 64)
    eal.save_loaded_asset(m)
    b = m.get_bounding_box()
    say("SM_%s imported: bounds %s..%s cm, tris %d, slots %s" % (
        name, [round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)],
        m.get_num_triangles(0), [(str(s.material_slot_name), s.material_interface.get_name()) for s in m.static_materials]))


def set_lods(path, lods):
    """Auto LODs by reduction, only on a mesh that has one LOD (re-runs leave hand-set LODs alone). Headless there is no
    StaticMeshEditorSubsystem (and the old library only forwards to it), so there the mesh takes the LargeProp LOD group,
    whose reduction LODs UE builds itself; the explicit shares in PROPS_LOD then apply only in the editor."""
    m = unreal.load_asset(path)
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    if not sms:
        if m.get_num_lods() > 1:
            say("%s: LODs kept" % m.get_name()); return
        group = LOD_GROUP.get(m.get_name()[3:], "LargeProp")
        try:
            m.set_lod_group(group, True)
        except Exception as e:
            say("%s: no LOD group (%s), LODs left for the editor" % (m.get_name(), e)); return
        eal.save_loaded_asset(m)
        say("%s: %s LOD group, %d LODs, tris %s" % (m.get_name(), group, m.get_num_lods(),
                                                         [m.get_num_triangles(i) for i in range(m.get_num_lods())]))
        return
    if sms.get_lod_count(m) > 1:
        say("%s: LODs kept" % m.get_name()); return
    opts = unreal.StaticMeshReductionOptions()
    opts.set_editor_property("auto_compute_lod_screen_size", False)
    sets = []
    for screen, share in lods:
        s = unreal.StaticMeshReductionSettings()
        s.set_editor_property("percent_triangles", share); s.set_editor_property("screen_size", screen)
        sets.append(s)
    opts.set_editor_property("reduction_settings", sets)
    n = sms.set_lods(m, opts)
    eal.save_loaded_asset(m)
    say("%s: %d LODs, tris %s, collision convex %d" % (m.get_name(), n, [m.get_num_triangles(i) for i in range(n)],
                                                      sms.get_convex_collision_count(m)))


for name in PROPS:
    if ONLY and name not in ONLY:
        continue
    import_mesh(SRC, DEST + "/" + name.split("_")[0], name, name in PROPS_UCX)
    if name in PROPS_LOD:
        set_lods(DEST + "/" + name.split("_")[0] + "/SM_" + name, PROPS_LOD[name])
for art, content, names in ([] if ONLY else SETS):
    for name in names:
        import_mesh(os.path.join(os.path.dirname(SRC), art), DEST + "/" + content, name, True)
say("DONE")
