"""Headless. New assets only unless a switch below says so (anything that exists is kept). Brings in the cleaned
motorcab (motorcab_clean_bl.py, motorcab_textures_bl.py) under /Game/ThirdPerson/Vehicles/Motorcab:

- SM_Motorcab: one mesh, slot 0 Bike, slot 1 Cab, 2 BikeSpokes, 3 CabSpokes (the spoke wheels' discs), its own
  normals, no Nanite. Simple collision (10 boxes, simple as complex) and lightmap UVs generated into UV1
  (light_map_coordinate_index 1, 64), both from motorcab_collision_ue.py's apply(), after every mesh import.
  LODs (LODS) are asked for, but set_lods returns -1 in a commandlet (with -Render too): set them in the editor.
- Textures: Bike and Cab BC/N/ORM (4096 source, 2048 in game), the Cab's NoNumber set, the paint masks, the bike's
  emissive. Normals are glTF's (OpenGL), so their green is flipped. The masks' B is the base colour's alpha.
- M_Motorcab: opaque and two-sided. The Fab import used glTF's BLEND materials, which are translucent: no depth
  sorting within the mesh, so back faces drew over front ones, which looked like broken normals.
  Recolour: PaintMask R and G pick paint A and B. PaintA/PaintB is the paint's colour (linear); the texture's own
  brightness, max(R,G,B) / RefA or RefB, keeps the grime, scratches and shading. AmountA/AmountB 0 = the texture as is.
  Rust, primer and stickers aren't in the masks, so they stay. Opacity mask: PaintMask B, used only by instances that
  override the blend mode to Masked: MI_Motorcab_<Bike|Cab>_Spokes (SPOKES), on the spoke slots, so the rest of the
  cab stays opaque.
  Nose text (static switch UseNoseText, on in the Cab instances that use the NoNumber set): a 4-digit body number and a
  town line painted on the sidecar's nose from T_Motorcab_Text (motorcab_text_bl.py), where the Fab texture had
  "0953 Maasin City" (NOSE below). Each placed cab sets its own in Details > Custom Primitive Data Defaults:
  BodyNumber (1-9999, shown with leading zeros) and Town (1 = the first line of motorcab_towns.txt). 0 picks one from
  where the cab stands; -1 leaves that line off. The paint shows the grime under it and breaks where the body paint
  does (rust, scratches). TextColor and TextRoughness per instance.
- MI_Motorcab_Cab_<Variant> and MI_Motorcab_Bike_<Variant> (VARIANTS below). The mesh defaults to Cab_Blue (the
  original colours, no number) and Bike_Red.

Run these with the editor closed: they change assets the editor would have loaded.
MOTORCAB_REPLACE_TEXTURES=<name,name> reimports those textures in place (what uses them keeps them). With
T_Motorcab_Text in it (after a new town list), the Cab instances' TextTowns count is updated in place too.
MOTORCAB_REIMPORT_MESH=1 reimports SM_Motorcab in place from SM_Motorcab.fbx (placed cabs keep it); its slots are
pointed at the default instances again.
Set MOTORCAB_REBUILD_MATERIALS=1 to delete and rebuild M_Motorcab and its instances, e.g. after changing the master or
VARIANTS; the mesh is pointed at the new defaults. Only while no placed cab overrides a material: the overrides would
be left empty.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\motorcab_import_ue.py"""
import json
import os
import sys

import unreal

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AnimAuthoring", "lib"))
import uelib  # noqa: E402
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import motorcab_collision_ue as collision  # noqa: E402

TAG = "MOTORCAB"
ROOT = "/Game/ThirdPerson/Vehicles/Motorcab"
MATS, TEX = ROOT + "/Materials", ROOT + "/Textures"
SRC = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "import", "motorcab")
MASTER = "M_Motorcab"
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
METAL = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/Metal"

# Reference brightness of each paint, median max(R,G,B) in linear, and its median colour (motorcab_textures_bl.py).
REF = {"Cab": (0.1912, 0.2122), "Bike": (0.7379, 1.0)}
CAB_BLUE, CAB_RED, BIKE_RED = (0.0021, 0.0578, 0.1912), (0.2122, 0.0015, 0.0015), (0.7379, 0.0497, 0.0497)

# name: (texture set, PaintA or None, PaintB or None), colours linear. None leaves that paint as textured.
VARIANTS = {
    "Cab": {
        "Numbered": ("", None, None),        # the Fab texture as it came: blue, "0953 Maasin City"
        "Blue": ("_NoNumber", None, None),   # the same colours, no number
        "Green": ("_NoNumber", (0.015, 0.15, 0.035), None),
        "Maroon": ("_NoNumber", (0.17, 0.008, 0.012), None),
        "Yellow": ("_NoNumber", (0.55, 0.36, 0.02), (0.015, 0.015, 0.015)),   # with a black frame
        "White": ("_NoNumber", (0.52, 0.52, 0.48), None),
    },
    "Bike": {
        "Red": ("", None, None),
        "Black": ("", (0.012, 0.012, 0.014), None),
        "Blue": ("", (0.02, 0.09, 0.42), None),
    },
}
DEFAULT = {"Bike": "Red", "Cab": "Blue"}
# The spoke wheels' discs (mesh slots BikeSpokes, CabSpokes): masked by the base colour's alpha (PaintMask B), not
# repainted, the same on every colour variant.
SPOKES = {"Bike": "", "Cab": "_NoNumber"}

# Where the Fab texture's "0953 Maasin City" sat on the nose (4096 px, measured from its white ink): the number's
# centre, its reading direction (towards -V and a little -U: the stencil was laid 6 degrees off the UV axes, which
# squares it up on the curved nose; the UVs are mirrored, so up is +U), its cap height, and the town line's cap centre
# (along reading, along up from the number's centre) and cap height.
NOSE = {"origin": (2317.0, 3346.7), "reading": (-0.1040, -0.9946), "number_c": (3.4, 0.35), "number_cap": 98.0,
        "town_c": (-6.6, -77.8), "town_cap": 32.0}
TEXT_COLOUR = {"White": (0.02, 0.02, 0.025), "Yellow": (0.015, 0.015, 0.015)}   # else the Fab paint's off-white
TEXT_WHITE = (0.479, 0.4735, 0.4735)
LODS = [(1.0, 1.0), (0.5, 0.35), (0.25, 0.15)]   # (share of triangles, screen size)


def say(msg):
    uelib.log(TAG, msg)


def import_texture(name, kind, info):
    path = TEX + "/" + name
    replace = name in os.environ.get("MOTORCAB_REPLACE_TEXTURES", "").split(",")
    if eal.does_asset_exist(path) and not replace:
        say("%s exists, kept" % name)
        return unreal.load_asset(path)
    task = unreal.AssetImportTask()
    task.filename = os.path.join(SRC, name + ".png")
    task.destination_path = TEX
    task.destination_name = name
    task.automated = True
    task.save = False
    task.replace_existing = True   # in place: what uses it keeps pointing at it
    tools.import_asset_tasks([task])
    if replace:
        say("%s reimported in place" % name)
    tex = unreal.load_asset(path)
    if kind == "N":
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("flip_green_channel", True)
    elif kind in ("ORM", "Mask", "Text"):
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("srgb", False)
    tex.set_editor_property("max_texture_size", {"E": 512, "Mask": 2048, "Text": 1024}.get(kind, 2048))
    eal.save_loaded_asset(tex)
    info.setdefault("textures", {})[name] = "%s srgb %s" % (tex.get_editor_property("compression_settings"),
                                                            tex.get_editor_property("srgb"))
    return tex


def sampler_for(tex):
    cs = tex.get_editor_property("compression_settings")
    if cs == unreal.TextureCompressionSettings.TC_NORMALMAP:
        return unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL
    if cs == unreal.TextureCompressionSettings.TC_MASKS:   # anything else on a Masks texture won't compile
        return unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
    if not tex.get_editor_property("srgb"):
        return unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
    return unreal.MaterialSamplerType.SAMPLERTYPE_COLOR


def custom_input(name):
    ci = unreal.CustomInput()
    ci.set_editor_property("input_name", name)
    return ci


COLOR_CODE = """
float v = max(BC.r, max(BC.g, BC.b));
float3 a = PaintA * clamp(v / max(RefA, 0.001), 0, 2.5);
float3 b = PaintB * clamp(v / max(RefB, 0.001), 0, 2.5);
float3 c = lerp(BC, a, saturate(Mask.r * AmountA));
return lerp(c, b, saturate(Mask.g * AmountB));"""

# Nose text coverage. Frame: the number's centre (UV) and reading direction; s, t are UV distances along reading and
# up. Number/Town: (s, t of the line's centre, UV per atlas px). Atlas px from there: Digits (x of cell 0, pitch,
# advance, cap centre y), Towns (y of row 0, row height, cap centre in a row, count), Info (atlas w, h, digit cell half
# height, town slot width). Gradients come from the continuous coordinates, outside the branches, so cell edges
# don't drop to the smallest mip. Pos: the cab's position, frac(/1 km), for the seed.
NOSE_CODE = """
float2 R = Frame.zw;
float2 U = float2(-R.y, R.x);
float2 p = UV - Frame.xy;
float s = dot(p, R);
float t = dot(p, U);
uint3 q = (uint3)(int3)floor(Pos * (100000.0 / 37.0));
uint h = (q.x * 73856093u) ^ (q.y * 19349663u) ^ (q.z * 83492791u);
h ^= h >> 16; h *= 0x7feb352du; h ^= h >> 15; h *= 0x846ca68bu; h ^= h >> 16;
float2 inv = 1.0 / Info.xy;
float aN = (s - Number.x) / Number.z + 2.0 * Digits.z;
float bN = (t - Number.y) / Number.z;
float2 gN = float2(aN, -bN) * inv;
float2 dxN = ddx(gN);
float2 dyN = ddy(gN);
float aT = (s - Town.x) / Town.z;
float bT = (t - Town.y) / Town.z;
float2 gT = float2(aT, -bT) * inv;
float2 dxT = ddx(gT);
float2 dyT = ddy(gT);
float cover = 0;
int n = (int)round(BodyNumber);
if (n == 0) n = 1 + (int)(h % 9999u);
int k = (int)floor(aN / Digits.z);
if (n > 0 && k >= 0 && k < 4 && abs(bN) < Info.z)
{
    uint pw = k == 0 ? 1000u : (k == 1 ? 100u : (k == 2 ? 10u : 1u));
    float d = (float)(((uint)n / pw) % 10u);
    float2 uv = float2(Digits.x + d * Digits.y + (aN - k * Digits.z), Digits.w - bN) * inv;
    cover = Texture2DSampleGrad(Tex, TexSampler, uv, dxN, dyN).r;
}
int count = (int)round(Towns.w);
int tn = (int)round(TownIndex);
if (tn == 0 && count > 0) tn = 1 + (int)((h / 9999u) % (uint)count);
if (tn > 0 && tn <= count && abs(aT) < Info.w * 0.5 && abs(bT) < Towns.y * 0.5)
{
    int slot = tn - 1;
    float2 c = float2((slot % 2) * Info.w + Info.w * 0.5, Towns.x + (slot / 2) * Towns.y + Towns.z);
    float2 uv = float2(c.x + aT, c.y - bT) * inv;
    cover = max(cover, Texture2DSampleGrad(Tex, TexSampler, uv, dxT, dyT).r);
}
return cover * saturate(Paint * 1.5);"""

# The text's paint keeps the grime of the paint under it (its brightness against RefA, never brighter).
TEXT_PAINT_CODE = """
float v = max(BC.r, max(BC.g, BC.b));
float g = clamp(v / max(RefA, 0.001), 0.25, 1.0);
return lerp(C, TextColor * g, Cover);"""


def text_layout():
    with open(os.path.join(SRC, "motorcab_text.json"), encoding="utf-8") as f:
        j = json.load(f)
    d, t = j["digits"], j["towns"]
    ox, oy = NOSE["origin"]
    kn = NOSE["number_cap"] / 4096.0 / d["cap"]
    kt = NOSE["town_cap"] / 4096.0 / t["cap"]
    return {
        "TextFrame": (ox / 4096.0, oy / 4096.0, NOSE["reading"][0], NOSE["reading"][1]),
        "TextNumber": (NOSE["number_c"][0] / 4096.0, NOSE["number_c"][1] / 4096.0, kn, 0.0),
        "TextTown": (NOSE["town_c"][0] / 4096.0, NOSE["town_c"][1] / 4096.0, kt, 0.0),
        "TextDigits": (d["x0"], d["pitch"], d["adv"], d["cap_c"]),
        "TextTowns": (t["y0"], t["row_h"], t["cap_c"], float(len(t["names"]))),
        "TextInfo": (j["size"][0], j["size"][1], d["half_h"], t["slot_w"]),
    }


def build_master(tex, info):
    path = MATS + "/" + MASTER
    if eal.does_asset_exist(path):
        say("%s exists, kept" % MASTER)
        return unreal.load_asset(path)
    m = tools.create_asset(MASTER, MATS, unreal.Material, unreal.MaterialFactoryNew())

    def node(cls, x, y):
        return mel.create_material_expression(m, cls, x, y)

    def link(src, out_name, dst, in_name):
        if not mel.connect_material_expressions(src, out_name, dst, in_name):
            info["errors"].append("connect failed: %s.%s -> %s" % (src.get_name(), out_name, in_name))

    def scalar(name, val, y):
        s = node(unreal.MaterialExpressionScalarParameter, -1400, y)
        s.set_editor_property("parameter_name", name)
        s.set_editor_property("default_value", val)
        return s

    def vector(name, val, y):
        p = node(unreal.MaterialExpressionVectorParameter, -1400, y)
        p.set_editor_property("parameter_name", name)
        p.set_editor_property("default_value", unreal.LinearColor(val[0], val[1], val[2], 1))
        return p

    def sample(name, t, y):
        s = node(unreal.MaterialExpressionTextureSampleParameter2D, -1000, y)
        s.set_editor_property("parameter_name", name)
        s.set_editor_property("texture", t)
        s.set_editor_property("sampler_type", sampler_for(t))
        return s

    bc = sample("BaseColor", tex["T_Motorcab_Cab_BC_NoNumber"], -600)
    mask = sample("PaintMask", tex["T_Motorcab_Cab_Mask_NoNumber"], -300)
    orm = sample("ORM", tex["T_Motorcab_Cab_ORM_NoNumber"], 0)
    nrm = sample("Normal", tex["T_Motorcab_Cab_N_NoNumber"], 300)
    emi = sample("Emissive", tex["T_Motorcab_Bike_E"], 600)
    pa, pb = vector("PaintA", CAB_BLUE, -900), vector("PaintB", CAB_RED, -750)
    aa, ab = scalar("AmountA", 0.0, -600), scalar("AmountB", 0.0, -500)
    ra, rb = scalar("RefA", REF["Cab"][0], -400), scalar("RefB", REF["Cab"][1], -300)
    es = scalar("EmissiveStrength", 0.0, 700)

    col = node(unreal.MaterialExpressionCustom, -500, -500)
    col.set_editor_property("code", COLOR_CODE)
    col.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    col.set_editor_property("description", "Recolour")
    names = ["BC", "Mask", "PaintA", "PaintB", "AmountA", "AmountB", "RefA", "RefB"]
    col.set_editor_property("inputs", [custom_input(n) for n in names])
    for src, n in zip((bc, mask, pa, pb, aa, ab, ra, rb), names):
        link(src, "RGB" if src in (bc, mask) else "", col, n)

    # The glb's emissive (head and tail lamps): off unless UseEmissive, so the cab doesn't pay for the sampler.
    sw = node(unreal.MaterialExpressionStaticSwitchParameter, -300, 600)
    sw.set_editor_property("parameter_name", "UseEmissive")
    sw.set_editor_property("default_value", False)
    mul = node(unreal.MaterialExpressionMultiply, -600, 600)
    link(emi, "RGB", mul, "A")
    link(es, "", mul, "B")
    zero = node(unreal.MaterialExpressionConstant, -600, 750)
    link(mul, "", sw, "True")
    link(zero, "", sw, "False")

    # Nose text (UseNoseText): BodyNumber and Town come from each placed cab's custom primitive data, 0 and 1.
    def cpd(name, index, top, y):
        s = scalar(name, 0.0, y)
        s.set_editor_property("use_custom_primitive_data", True)
        s.set_editor_property("primitive_data_index", index)
        s.set_editor_property("slider_min", -1.0)
        s.set_editor_property("slider_max", top)
        return s

    def vector4(name, val, y):
        p = node(unreal.MaterialExpressionVectorParameter, -1400, y)
        p.set_editor_property("parameter_name", name)
        p.set_editor_property("default_value", unreal.LinearColor(*val))
        return p

    layout = text_layout()
    info["text_layout"] = layout
    num, town = cpd("BodyNumber", 0, 9999.0, 1000), cpd("Town", 1, 26.0, 1100)
    lay = {name: vector4(name, val, 1200 + 100 * i) for i, (name, val) in enumerate(layout.items())}
    atlas = node(unreal.MaterialExpressionTextureObjectParameter, -1000, 1000)
    atlas.set_editor_property("parameter_name", "TextAtlas")
    atlas.set_editor_property("texture", tex["T_Motorcab_Text"])
    atlas.set_editor_property("sampler_type", sampler_for(tex["T_Motorcab_Text"]))
    uv = node(unreal.MaterialExpressionTextureCoordinate, -1000, 900)
    pos = node(unreal.MaterialExpressionObjectPositionWS, -1400, 900)
    km = node(unreal.MaterialExpressionDivide, -1200, 900)
    km.set_editor_property("const_b", 100000.0)
    link(pos, "", km, "A")
    fr = node(unreal.MaterialExpressionFrac, -1100, 900)   # small numbers for the custom node, not world LWC
    link(km, "", fr, "")
    nose = node(unreal.MaterialExpressionCustom, -500, 1000)
    nose.set_editor_property("code", NOSE_CODE)
    nose.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    nose.set_editor_property("description", "NoseText")
    pairs = [("UV", uv, ""), ("Pos", fr, ""), ("BodyNumber", num, ""), ("TownIndex", town, ""),
             ("Frame", lay["TextFrame"], "RGBA"), ("Number", lay["TextNumber"], "RGBA"),
             ("Town", lay["TextTown"], "RGBA"), ("Digits", lay["TextDigits"], "RGBA"),
             ("Towns", lay["TextTowns"], "RGBA"), ("Info", lay["TextInfo"], "RGBA"), ("Paint", mask, "R"),
             ("Tex", atlas, "")]
    nose.set_editor_property("inputs", [custom_input(n) for n, _, _ in pairs])
    for n, src, out in pairs:
        link(src, out, nose, n)

    tcol = vector("TextColor", TEXT_WHITE, 1900)
    trough = scalar("TextRoughness", 0.08, 2000)
    paint = node(unreal.MaterialExpressionCustom, -200, 200)
    paint.set_editor_property("code", TEXT_PAINT_CODE)
    paint.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    paint.set_editor_property("description", "TextPaint")
    tp = [("C", col, ""), ("BC", bc, "RGB"), ("RefA", ra, ""), ("Cover", nose, ""), ("TextColor", tcol, "")]
    paint.set_editor_property("inputs", [custom_input(n) for n, _, _ in tp])
    for n, src, out in tp:
        link(src, out, paint, n)
    rough = node(unreal.MaterialExpressionLinearInterpolate, -200, 400)
    link(orm, "G", rough, "A")
    link(trough, "", rough, "B")
    link(nose, "", rough, "Alpha")
    sw_col = node(unreal.MaterialExpressionStaticSwitchParameter, 0, 0)
    sw_rough = node(unreal.MaterialExpressionStaticSwitchParameter, 0, 300)
    for s, on, off, out in ((sw_col, paint, col, ""), (sw_rough, rough, orm, "G")):
        s.set_editor_property("parameter_name", "UseNoseText")
        s.set_editor_property("default_value", False)
        link(on, "", s, "True")
        link(off, out, s, "False")

    P = unreal.MaterialProperty
    ok = [mel.connect_material_property(sw_col, "", P.MP_BASE_COLOR),
          mel.connect_material_property(sw_rough, "", P.MP_ROUGHNESS),   # glTF packing: G roughness, B metallic
          mel.connect_material_property(orm, "B", P.MP_METALLIC),
          mel.connect_material_property(nrm, "RGB", P.MP_NORMAL),
          mel.connect_material_property(sw, "", P.MP_EMISSIVE_COLOR),
          # the base colour's alpha; used only where an instance overrides the blend mode to Masked (the spokes)
          mel.connect_material_property(mask, "B", P.MP_OPACITY_MASK)]
    if not all(ok):
        info["errors"].append("output connections: %s" % ok)
    m.set_editor_property("two_sided", True)
    m.set_editor_property("opacity_mask_clip_value", 0.5)
    phys = unreal.load_asset(METAL)
    if phys:
        m.set_editor_property("phys_material", phys)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    say("%s saved" % MASTER)
    return m


def make_instance(master, part, variant, spec, tex, info):
    name = "MI_Motorcab_%s_%s" % (part, variant)
    path = MATS + "/" + name
    if eal.does_asset_exist(path):
        say("%s exists, kept" % name)
        return unreal.load_asset(path)
    suffix, paint_a, paint_b = spec
    mi = tools.create_asset(name, MATS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, master)
    sets = {"BaseColor": "T_Motorcab_%s_BC%s" % (part, suffix), "ORM": "T_Motorcab_%s_ORM%s" % (part, suffix),
            "Normal": "T_Motorcab_%s_N%s" % (part, suffix), "PaintMask": "T_Motorcab_%s_Mask%s" % (part, suffix)}
    if part == "Bike":
        sets["Emissive"] = "T_Motorcab_Bike_E"
    for param, t in sets.items():
        mel.set_material_instance_texture_parameter_value(mi, param, tex[t])
    mel.set_material_instance_scalar_parameter_value(mi, "RefA", REF[part][0])
    mel.set_material_instance_scalar_parameter_value(mi, "RefB", REF[part][1])
    base_a = BIKE_RED if part == "Bike" else CAB_BLUE
    for key, paint, base in (("A", paint_a, base_a), ("B", paint_b, CAB_RED)):
        c = paint or base
        mel.set_material_instance_vector_parameter_value(mi, "Paint" + key, unreal.LinearColor(c[0], c[1], c[2], 1))
        mel.set_material_instance_scalar_parameter_value(mi, "Amount" + key, 1.0 if paint else 0.0)
    eal.save_loaded_asset(mi)
    info.setdefault("instances", []).append(name)
    return mi


def import_mesh(info):
    path = ROOT + "/SM_Motorcab"
    reimport = os.environ.get("MOTORCAB_REIMPORT_MESH") == "1"
    if eal.does_asset_exist(path) and not reimport:
        say("SM_Motorcab exists, kept")
        return unreal.load_asset(path), False
    if reimport:
        say("SM_Motorcab reimported in place")
        # a reimport over the asset follows the import options stored on it, not the task's: set them first
        ad = unreal.load_asset(path).get_editor_property("asset_import_data")
        for prop, val in (("generate_lightmap_u_vs", True), ("auto_generate_collision", False)):
            uelib.attempt(info, "stored_" + prop, lambda: ad.set_editor_property(prop, val))
    uelib.use_legacy_fbx_import()
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("automated_import_should_detect_type", False)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    d = ui.get_editor_property("static_mesh_import_data")
    d.set_editor_property("combine_meshes", True)
    d.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    d.set_editor_property("auto_generate_collision", False)
    d.set_editor_property("generate_lightmap_u_vs", True)   # into UV1; the texture UVs overlap and mirror
    d.set_editor_property("import_uniform_scale", 1.0)
    uelib.attempt(info, "nanite_off", lambda: d.set_editor_property("build_nanite", False))
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.join(SRC, "SM_Motorcab.fbx"))
    task.set_editor_property("destination_path", ROOT)
    task.set_editor_property("destination_name", "SM_Motorcab")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)   # in place: placed cabs keep pointing at it
    task.set_editor_property("save", False)
    task.set_editor_property("options", ui)
    tools.import_asset_tasks([task])
    return unreal.load_asset(path), True


def body(info):
    if os.environ.get("MOTORCAB_REBUILD_MATERIALS") == "1" and eal.does_directory_exist(MATS):
        say("rebuilding materials: deleted %s: %s" % (MATS, eal.delete_directory(MATS)))
    tex = {}
    for part in ("Bike", "Cab"):
        for kind in ("BC", "N", "ORM", "Mask"):
            name = "T_Motorcab_%s_%s" % (part, kind)
            tex[name] = import_texture(name, kind, info)
    for kind in ("BC", "N", "ORM", "Mask"):
        name = "T_Motorcab_Cab_%s_NoNumber" % kind
        tex[name] = import_texture(name, kind, info)
    tex["T_Motorcab_Bike_E"] = import_texture("T_Motorcab_Bike_E", "E", info)
    new_atlas = not eal.does_asset_exist(TEX + "/T_Motorcab_Text") or \
        "T_Motorcab_Text" in os.environ.get("MOTORCAB_REPLACE_TEXTURES", "").split(",")
    tex["T_Motorcab_Text"] = import_texture("T_Motorcab_Text", "Text", info)

    master = build_master(tex, info)
    mis = {}
    for part, variants in VARIANTS.items():
        for variant, spec in variants.items():
            mis[(part, variant)] = make_instance(master, part, variant, spec, tex, info)
    for v in VARIANTS["Bike"]:   # the bike's lamps can be lit from its instances (EmissiveStrength, off by default)
        mel.set_material_instance_static_switch_parameter_value(mis[("Bike", v)], "UseEmissive", True)
        mel.set_material_instance_scalar_parameter_value(mis[("Bike", v)], "EmissiveStrength", 0.0)
        eal.save_loaded_asset(mis[("Bike", v)])
    towns = text_layout()["TextTowns"]
    for v, (suffix, _, _) in VARIANTS["Cab"].items():   # the nose text, where the number was painted out
        if suffix != "_NoNumber":
            continue
        mi = mis[("Cab", v)]
        if new_atlas:   # the town count goes with the atlas; the instances carry it, so a new list needs no rebuild
            mel.set_material_instance_vector_parameter_value(mi, "TextTowns", unreal.LinearColor(*towns))
        if mel.get_material_instance_static_switch_parameter_value(mi, "UseNoseText"):
            if new_atlas:
                eal.save_loaded_asset(mi)
            continue
        mel.set_material_instance_static_switch_parameter_value(mi, "UseNoseText", True)
        c = TEXT_COLOUR.get(v, TEXT_WHITE)
        mel.set_material_instance_vector_parameter_value(mi, "TextColor", unreal.LinearColor(c[0], c[1], c[2], 1))
        eal.save_loaded_asset(mi)
    for part, suffix in SPOKES.items():   # masked, from the master's opacity mask (PaintMask B)
        fresh_mi = not eal.does_asset_exist(MATS + "/MI_Motorcab_%s_Spokes" % part)
        mi = make_instance(master, part, "Spokes", (suffix, None, None), tex, info)
        mis[(part, "Spokes")] = mi
        if fresh_mi:
            ov = mi.get_editor_property("base_property_overrides")
            ov.set_editor_property("override_blend_mode", True)
            ov.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
            ov.set_editor_property("override_opacity_mask_clip_value", True)
            ov.set_editor_property("opacity_mask_clip_value", 0.5)
            mi.set_editor_property("base_property_overrides", ov)
            mel.update_material_instance(mi)
            eal.save_loaded_asset(mi)

    mesh, fresh = import_mesh(info)
    if mesh is None:
        info["errors"].append("SM_Motorcab didn't import")
        return
    slots = [str(s.material_slot_name) for s in mesh.get_editor_property("static_materials")]
    info["slots"] = slots
    if fresh or any(s.material_interface is None or s.material_interface.get_path_name().startswith("/Engine")
                    for s in mesh.get_editor_property("static_materials")):
        for i, s in enumerate(slots):
            part = "Bike" if "bike" in s.lower() else "Cab"
            mesh.set_material(i, mis[(part, "Spokes" if "spokes" in s.lower() else DEFAULT[part])])
        eal.save_loaded_asset(mesh)
    if fresh:
        collision.apply(mesh, info.setdefault("collision", {}))   # boxes, not complex as simple (2026-11-15)

        def lods():
            o = unreal.EditorScriptingMeshReductionOptions()
            o.set_editor_property("auto_compute_lod_screen_size", False)
            rs = []
            for share, size in LODS:
                r = unreal.EditorScriptingMeshReductionSettings()
                r.set_editor_property("percent_triangles", share)
                r.set_editor_property("screen_size", size)
                rs.append(r)
            o.set_editor_property("reduction_settings", rs)
            return unreal.EditorStaticMeshLibrary.set_lods(mesh, o)
        uelib.attempt(info, "lods_set", lods)
        eal.save_loaded_asset(mesh)
    b = mesh.get_bounding_box()
    info["bounds_cm"] = [uelib.vec(b.min), uelib.vec(b.max)]
    uelib.attempt(info, "lod_verts", lambda: [unreal.EditorStaticMeshLibrary.get_number_verts(mesh, i)
                                             for i in range(mesh.get_num_lods())])
    uelib.attempt(info, "materials", lambda: [uelib.path_of(s.material_interface)
                                              for s in mesh.get_editor_property("static_materials")])
    say("SM_Motorcab: slots %s, bounds %s" % (slots, info["bounds_cm"]))


os.makedirs(SRC, exist_ok=True)
uelib.run(TAG, os.path.join(SRC, "motorcab_import_ue.json"), body)
