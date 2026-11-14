"""Headless, new assets only (anything that exists is kept, so the editor can stay open). Colour variants for the
VehicleVarietyPack bodies, as material instances, under /Game/ThirdPerson/Vehicles/VehiclePaint. The pack itself is
left as it is.

- Textures/T_<Body>_PaintMask: the paint masks from vehiclepaint_masks_bl.py (R = paint), 2048.
- Materials/M_VehiclePaint: the pack's body material (diffuse, ORM: R AO, G roughness, B metallic; normal; emissive x
  intensity) plus a recolour. PaintColor is the new paint (linear); the texture's own brightness, max(R,G,B) /
  PaintRef, keeps the dirt, scratches and shading. PaintAmount 0 = the pack's colour. PaintMetallic with
  PaintMetallicAmount 1 makes the paint metallic (Silver). EmissiveIntensity lights the lamps (0 = off, as the pack's
  own); UseEmissive is off where a body has no emissive texture (the truck's box). Metal surface.
- Materials/<Vehicle>/MI_<Body>_Paint_<Colour>: one per colour in PALETTE (vehiclepaint_palette.py; not the one a
  body already has), plus
  _Stock (the pack's colour, PaintAmount 0). On a placed vehicle, put one on its body slot (the box truck has two: the
  cab, M_Truck_Body, and the box, M_Truck_Box). For a new colour, duplicate an instance and change PaintColor.
With the editor closed (they change assets it may have loaded): VEHPAINT_REPLACE_MASKS=1 reimports the masks in
place; VEHPAINT_UPDATE_COLOURS=1 sets the existing instances' colours from PALETTE again.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\vehiclepaint_import_ue.py"""
import json
import os
import sys

import unreal

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AnimAuthoring", "lib"))
import uelib  # noqa: E402

TAG = "VEHPAINT"
PACK = "/Game/VehicleVarietyPack"
ROOT = "/Game/ThirdPerson/Vehicles/VehiclePaint"
MATS, TEX = ROOT + "/Materials", ROOT + "/Textures"
SRC = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "import", "vehiclepaint")
MASTER = "M_VehiclePaint"
METAL = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/Metal"
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

# Body (mask name): (instance prefix, folder, diffuse, ORM, normal, emissive or None), as the pack's body materials
# sample them (the hatchback's body uses its _0 set).
BODIES = {
    "Hatchback": ("Hatchback", "Hatchback", "TX_Hatchback_Diffuse_0", "TX_Hatchback_ORM_0", "TX_Hatchback_Normal_0",
                  "TX_Hatchback_EMM_0"),
    "Pickup": ("Pickup", "Pickup", "TX_Pickup_Diffuse", "TX_Pickup_ORM", "TX_Pickup_Normal", "TX_Pickup_EMM"),
    "SUV": ("SUV", "SUV", "TX_SUV_Main_Diffuse", "TX_SUV_Main_ORM", "TX_SUV_Main_Normal", "TX_SUV_Main_Emissive"),
    "SportsCar": ("SportsCar", "SportsCar", "TX_SportsCar_Exterior_Diffuse", "TX_SportsCar_Exterior_ORM",
                  "TX_SportsCar_Exterior_Normal", "TX_Sportscar_Exterior_Emissive"),
    "BoxTruckCab": ("BoxTruck_Cab", "BoxTruck", "TX_Truck_Exterior_Diffuse", "TX_Truck_Exterior_ORM",
                    "TX_Truck_Exterior_Normal", "TX_Truck_Exterior_EMM"),
    "BoxTruckBox": ("BoxTruck_Box", "BoxTruck", "TX_Truck_Box_Diffuse", "TX_Truck_Box_ORM", "TX_Truck_Box_Normal",
                    None),
}
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from vehiclepaint_palette import PALETTE, SKIP  # noqa: E402

COLOR_CODE = """
float v = max(BC.r, max(BC.g, BC.b));
float3 c = PaintColor * clamp(v / max(PaintRef, 0.001), 0, 2.5);
return lerp(BC, c, saturate(Mask * PaintAmount));"""
METAL_CODE = "return lerp(M, PaintMetallic, saturate(Mask * PaintAmount * PaintMetallicAmount));"


def say(msg):
    uelib.log(TAG, msg)


def sampler_for(tex):
    cs = tex.get_editor_property("compression_settings")
    if cs == unreal.TextureCompressionSettings.TC_NORMALMAP:
        return unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL
    if cs == unreal.TextureCompressionSettings.TC_MASKS:
        return unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
    if not tex.get_editor_property("srgb"):
        return unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
    return unreal.MaterialSamplerType.SAMPLERTYPE_COLOR


def import_mask(body):
    name = "T_%s_PaintMask" % body
    path = TEX + "/" + name
    replace = os.environ.get("VEHPAINT_REPLACE_MASKS") == "1"
    if eal.does_asset_exist(path) and not replace:
        say("%s exists, kept" % name)
        return unreal.load_asset(path)
    task = unreal.AssetImportTask()
    task.filename = os.path.join(SRC, name + ".png")
    task.destination_path = TEX
    task.destination_name = name
    task.automated = True
    task.save = False
    task.replace_existing = True   # in place: the instances keep pointing at it
    tools.import_asset_tasks([task])
    if replace:
        say("%s reimported in place" % name)
    tex = unreal.load_asset(path)
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property("srgb", False)
    tex.set_editor_property("max_texture_size", 2048)
    eal.save_loaded_asset(tex)
    return tex


def custom_input(name):
    ci = unreal.CustomInput()
    ci.set_editor_property("input_name", name)
    return ci


def build_master(tex, mask, info):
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

    def sample(name, t, y):
        s = node(unreal.MaterialExpressionTextureSampleParameter2D, -1000, y)
        s.set_editor_property("parameter_name", name)
        s.set_editor_property("texture", t)
        s.set_editor_property("sampler_type", sampler_for(t))
        return s

    def custom(code, desc, out_type, names, srcs, x, y):
        c = node(unreal.MaterialExpressionCustom, x, y)
        c.set_editor_property("code", code)
        c.set_editor_property("output_type", out_type)
        c.set_editor_property("description", desc)
        c.set_editor_property("inputs", [custom_input(n) for n in names])
        for n, (src, out) in zip(names, srcs):
            link(src, out, c, n)
        return c

    bc = sample("BaseColor", tex["diffuse"], -600)
    pm = sample("PaintMask", mask, -300)
    orm = sample("ORM", tex["orm"], 0)
    nrm = sample("Normal", tex["normal"], 300)
    emi = sample("Emissive", tex["emissive"], 600)
    pc = node(unreal.MaterialExpressionVectorParameter, -1400, -900)
    pc.set_editor_property("parameter_name", "PaintColor")
    pc.set_editor_property("default_value", unreal.LinearColor(0.01, 0.025, 0.12, 1))
    amount, ref = scalar("PaintAmount", 0.0, -750), scalar("PaintRef", 0.5, -650)
    pmet, pmeta = scalar("PaintMetallic", 0.0, -100), scalar("PaintMetallicAmount", 0.0, 0)
    ei = scalar("EmissiveIntensity", 0.0, 700)

    col = custom(COLOR_CODE, "Recolour", unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                 ["BC", "Mask", "PaintColor", "PaintRef", "PaintAmount"],
                 [(bc, "RGB"), (pm, "R"), (pc, ""), (ref, ""), (amount, "")], -500, -500)
    met = custom(METAL_CODE, "PaintMetallic", unreal.CustomMaterialOutputType.CMOT_FLOAT1,
                 ["M", "Mask", "PaintMetallic", "PaintAmount", "PaintMetallicAmount"],
                 [(orm, "B"), (pm, "R"), (pmet, ""), (amount, ""), (pmeta, "")], -500, 0)
    mul = node(unreal.MaterialExpressionMultiply, -600, 600)
    link(emi, "RGB", mul, "A")
    link(ei, "", mul, "B")
    sw = node(unreal.MaterialExpressionStaticSwitchParameter, -300, 600)
    sw.set_editor_property("parameter_name", "UseEmissive")
    sw.set_editor_property("default_value", True)
    zero = node(unreal.MaterialExpressionConstant, -600, 750)
    link(mul, "", sw, "True")
    link(zero, "", sw, "False")

    P = unreal.MaterialProperty
    ok = [mel.connect_material_property(col, "", P.MP_BASE_COLOR),
          mel.connect_material_property(met, "", P.MP_METALLIC),
          mel.connect_material_property(orm, "G", P.MP_ROUGHNESS),
          mel.connect_material_property(orm, "R", P.MP_AMBIENT_OCCLUSION),
          mel.connect_material_property(nrm, "RGB", P.MP_NORMAL),
          mel.connect_material_property(sw, "", P.MP_EMISSIVE_COLOR)]
    if not all(ok):
        info["errors"].append("output connections: %s" % ok)
    phys = unreal.load_asset(METAL)
    if phys:
        m.set_editor_property("phys_material", phys)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    say("%s saved" % MASTER)
    return m


def make_instance(master, body, spec, tex, mask, ref, colour_name, colour, metallic, stock, info):
    prefix, folder = spec[0], spec[1]
    name = "MI_%s_Paint_%s" % (prefix, colour_name)
    dest = "%s/%s" % (MATS, folder)
    if eal.does_asset_exist(dest + "/" + name):
        if os.environ.get("VEHPAINT_UPDATE_COLOURS") == "1" and not stock:   # PALETTE changed: in place
            mi = unreal.load_asset(dest + "/" + name)
            mel.set_material_instance_vector_parameter_value(mi, "PaintColor", unreal.LinearColor(
                colour[0], colour[1], colour[2], 1))
            mel.set_material_instance_scalar_parameter_value(mi, "PaintMetallic", metallic or 0.0)
            mel.set_material_instance_scalar_parameter_value(mi, "PaintMetallicAmount", 1.0 if metallic else 0.0)
            eal.save_loaded_asset(mi)
            info.setdefault("updated", []).append(name)
        else:
            say("%s exists, kept" % name)
        return
    mi = tools.create_asset(name, dest, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, master)
    for param, t in (("BaseColor", tex["diffuse"]), ("ORM", tex["orm"]), ("Normal", tex["normal"]),
                     ("PaintMask", mask)):
        mel.set_material_instance_texture_parameter_value(mi, param, t)
    if tex["emissive"] is not None:
        mel.set_material_instance_texture_parameter_value(mi, "Emissive", tex["emissive"])
    else:
        mel.set_material_instance_static_switch_parameter_value(mi, "UseEmissive", False)
    mel.set_material_instance_scalar_parameter_value(mi, "PaintRef", ref)
    mel.set_material_instance_vector_parameter_value(mi, "PaintColor", unreal.LinearColor(colour[0], colour[1],
                                                                                            colour[2], 1))
    mel.set_material_instance_scalar_parameter_value(mi, "PaintAmount", 0.0 if stock else 1.0)
    if metallic is not None:
        mel.set_material_instance_scalar_parameter_value(mi, "PaintMetallic", metallic)
        mel.set_material_instance_scalar_parameter_value(mi, "PaintMetallicAmount", 1.0)
    eal.save_loaded_asset(mi)
    info.setdefault("instances", []).append("%s/%s" % (folder, name))


def body(info):
    with open(os.path.join(SRC, "vehiclepaint.json")) as f:
        masks = json.load(f)
    by_name = {p.split(".")[-1]: p.split(".")[0] for p in eal.list_assets(PACK, recursive=True)}

    def load(name):
        if name is None:
            return None
        if name not in by_name:
            info["errors"].append("no %s in the pack" % name)
            return None
        return unreal.load_asset(by_name[name])

    sets = {}
    for b, spec in BODIES.items():
        sets[b] = {"diffuse": load(spec[2]), "orm": load(spec[3]), "normal": load(spec[4]), "emissive": load(spec[5])}
    mask_tex = {b: import_mask(b) for b in BODIES}
    master = build_master(sets["Hatchback"], mask_tex["Hatchback"], info)
    for b, spec in BODIES.items():
        ref = masks[b]["ref"]
        make_instance(master, b, spec, sets[b], mask_tex[b], ref, "Stock", masks[b]["colour"], None, True, info)
        for cname, (colour, metallic) in PALETTE.items():
            if cname in SKIP.get(b, ()):
                continue
            make_instance(master, b, spec, sets[b], mask_tex[b], ref, cname, colour, metallic, False, info)
    say("%d instances" % len(info.get("instances", [])))


os.makedirs(SRC, exist_ok=True)
uelib.run(TAG, os.path.join(SRC, "vehiclepaint_import_ue.json"), body)
