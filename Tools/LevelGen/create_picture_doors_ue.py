"""Headless: imports the picture doors and their colour masks and makes M_BackAlleys_PictureDoor plus one instance per
combination in doors/door_pool.py. New assets only, so the open editor can stay open.

User 2026-12-10: "replace the doors that are not interactable to be textures of a door or door behind a grille, use color maps
to make color variations of the grille and door"; of the pictures, "Yes, use them". The pictures are the image generator's,
unedited; the masks are made beside them by doors/make_door_masks.py (R = where the paint is).

The material, on one plane: door picture tinted through its mask; the grille picture (its own alpha) tinted through its mask and
laid over it, with its shadow thrown on the door. Each picture is cut to the part that holds the piece (DoorCrop, GrilleCrop).

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\create_picture_doors_ue.py"""
import os
import sys

import unreal

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "doors"))
import door_pool as dp  # noqa: E402

TEX = "/Game/ThirdPerson/BackAlleys/Textures"
MATS = "/Game/ThirdPerson/BackAlleys/Materials"
PHYS = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/"
MAT = "M_BackAlleys_PictureDoor"
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
E = unreal


def say(msg):
    unreal.log_warning("[PDOOR] " + msg)


def import_tex(src, name, mask):
    path = TEX + "/" + name
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    task = unreal.AssetImportTask()
    task.filename, task.destination_path, task.destination_name = src, TEX, name
    task.automated, task.save, task.replace_existing = True, False, False
    tools.import_asset_tasks([task])
    tex = unreal.load_asset(path)
    if mask:
        tex.set_editor_property("srgb", False)
        # stays TC_Default: the material samples it as Linear Color (TC_MASKS needs the Masks sampler and fails to compile)
    tex.set_editor_property("power_of_two_mode", unreal.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO)
    tex.set_editor_property("max_texture_size", 1024)
    eal.save_loaded_asset(tex)
    say("%s imported" % name)
    return tex


def tex_name(stem, mask=False):
    kind, key = stem.split("_")[0], stem.split("_")[1]
    return "T_BackAlleys_PDoor_%s%s_%s" % ("Grille" if kind == "grille" else "", key.capitalize(), "M" if mask else "BC")


texs = {}
for stem in [v[0] for v in dp.DOORS.values()] + list(dp.GRILLES.values()):
    texs[stem] = (import_tex(os.path.join(dp.SRC, stem + ".png"), tex_name(stem), False),
                  import_tex(os.path.join(dp.SRC, "derived", stem + "_M.png"), tex_name(stem, True), True))

bad = []


def node(m, cls, x, y, **props):
    n = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        n.set_editor_property(k, v)
    return n


def link(a, out, b, inp):
    if not mel.connect_material_expressions(a, out, b, inp):
        bad.append("%s.%s -> %s.%s" % (a.get_name(), out, b.get_name(), inp))


def build(m):
    d0, g0 = texs["door_flush_0"], texs["grille_diamond_0"]
    C, L = unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
    uv = node(m, E.MaterialExpressionTextureCoordinate, -2200, 0)

    def cropped(name, y, default):
        """uv mapped into the crop (u0, v0, u1, v1) held in a vector parameter's R, G, B, A."""
        p = node(m, E.MaterialExpressionVectorParameter, -2200, y, parameter_name=name, default_value=unreal.LinearColor(*default))
        lo = node(m, E.MaterialExpressionAppendVector, -1950, y)
        link(p, "R", lo, "A"); link(p, "G", lo, "B")
        hi = node(m, E.MaterialExpressionAppendVector, -1950, y + 120)
        link(p, "B", hi, "A"); link(p, "A", hi, "B")
        lerp = node(m, E.MaterialExpressionLinearInterpolate, -1750, y)
        link(lo, "", lerp, "A"); link(hi, "", lerp, "B"); link(uv, "", lerp, "Alpha")
        return lerp

    def sample(name, tex, kind, x, y, uvs):
        s = node(m, E.MaterialExpressionTextureSampleParameter2D, x, y, parameter_name=name, texture=tex, sampler_type=kind)
        link(uvs, "", s, "UVs")
        return s

    def tinted(pic, mask, tint_name, default, y):
        t = node(m, E.MaterialExpressionVectorParameter, -1300, y + 300, parameter_name=tint_name, default_value=unreal.LinearColor(*default))
        gain = node(m, E.MaterialExpressionConstant, -1300, y + 480, r=dp.GAIN)
        mul = node(m, E.MaterialExpressionMultiply, -1050, y + 300)
        link(t, "RGB", mul, "A"); link(gain, "", mul, "B")
        mul2 = node(m, E.MaterialExpressionMultiply, -850, y + 200)
        link(pic, "RGB", mul2, "A"); link(mul, "", mul2, "B")
        sat = node(m, E.MaterialExpressionSaturate, -700, y + 200)
        link(mul2, "", sat, "")
        out = node(m, E.MaterialExpressionLinearInterpolate, -500, y)
        link(pic, "RGB", out, "A"); link(sat, "", out, "B"); link(mask, "R", out, "Alpha")
        return out

    duv = cropped("DoorCrop", 0, (0.167, 0.0, 0.832, 1.0))
    guv = cropped("GrilleCrop", 900, (0.137, 0.01, 0.858, 0.988))
    door = tinted(sample("Door", d0[0], C, -1500, 0, duv), sample("DoorMask", d0[1], L, -1500, 250, duv), "DoorTint", (0.36, 0.55, 0.42, 1), 0)
    gpic = sample("Grille", g0[0], C, -1500, 900, guv)
    grille = tinted(gpic, sample("GrilleMask", g0[1], L, -1500, 1150, guv), "GrilleTint", (0.9, 0.9, 0.86, 1), 900)
    on = node(m, E.MaterialExpressionScalarParameter, -1300, 1750, parameter_name="GrilleOn", default_value=0.0)
    alpha = node(m, E.MaterialExpressionMultiply, -900, 1650)
    link(gpic, "A", alpha, "A"); link(on, "", alpha, "B")
    # the grille's shadow on the door: its alpha read a little up and to the left (the same texture, a second sample)
    off = node(m, E.MaterialExpressionConstant2Vector, -1950, 1500, r=-0.012, g=-0.009)
    suv = node(m, E.MaterialExpressionAdd, -1750, 1500)
    link(guv, "", suv, "A"); link(off, "", suv, "B")
    obj = node(m, E.MaterialExpressionTextureObjectParameter, -1750, 1700, parameter_name="GrilleShadow", texture=g0[0])
    sh = node(m, E.MaterialExpressionTextureSample, -1500, 1500, sampler_type=C)
    link(obj, "", sh, "Tex"); link(suv, "", sh, "UVs")
    depth = node(m, E.MaterialExpressionScalarParameter, -1300, 1950, parameter_name="ShadowDepth", default_value=0.45)
    sm = node(m, E.MaterialExpressionMultiply, -1100, 1500)
    link(sh, "A", sm, "A"); link(on, "", sm, "B")
    sm2 = node(m, E.MaterialExpressionMultiply, -900, 1500)
    link(sm, "", sm2, "A"); link(depth, "", sm2, "B")
    inv = node(m, E.MaterialExpressionOneMinus, -700, 1500)
    link(sm2, "", inv, "")
    shaded = node(m, E.MaterialExpressionMultiply, -300, 300)
    link(door, "", shaded, "A"); link(inv, "", shaded, "B")
    final = node(m, E.MaterialExpressionLinearInterpolate, -100, 600)
    link(shaded, "", final, "A"); link(grille, "", final, "B"); link(alpha, "", final, "Alpha")
    rough = node(m, E.MaterialExpressionScalarParameter, -100, 900, parameter_name="Roughness", default_value=0.75)
    P = unreal.MaterialProperty
    if not (mel.connect_material_property(final, "", P.MP_BASE_COLOR) and mel.connect_material_property(rough, "", P.MP_ROUGHNESS)):
        bad.append("outputs")


if eal.does_asset_exist(MATS + "/" + MAT):
    say("%s exists, kept" % MAT)
    parent = unreal.load_asset(MATS + "/" + MAT)
else:
    parent = tools.create_asset(MAT, MATS, unreal.Material, unreal.MaterialFactoryNew())
    build(parent)
    if bad:
        say("CONNECTIONS FAILED: %s" % bad)
    mel.recompile_material(parent)
    eal.save_loaded_asset(parent)
    say("%s saved, %d expressions" % (MAT, mel.get_num_material_expressions(parent)))

made = 0
for e in ([] if bad else dp.ALL):
    if eal.does_asset_exist(MATS + "/" + e["name"]):
        continue
    stem, phys, rough = dp.DOORS[e["door"]]
    mi = tools.create_asset(e["name"], MATS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    T, V, S = (mel.set_material_instance_texture_parameter_value, mel.set_material_instance_vector_parameter_value,
               mel.set_material_instance_scalar_parameter_value)
    T(mi, "Door", texs[stem][0]); T(mi, "DoorMask", texs[stem][1])
    V(mi, "DoorCrop", unreal.LinearColor(*dp.INFO["pictures"][stem]["crop"]))
    V(mi, "DoorTint", unreal.LinearColor(*(dp.DOOR_TINTS[e["tint"]] + [1.0])))
    S(mi, "Roughness", rough)
    if e["grille"]:
        g = dp.GRILLES[e["grille"]]
        T(mi, "Grille", texs[g][0]); T(mi, "GrilleMask", texs[g][1]); T(mi, "GrilleShadow", texs[g][0])
        V(mi, "GrilleCrop", unreal.LinearColor(*dp.INFO["pictures"][g]["crop"]))
        V(mi, "GrilleTint", unreal.LinearColor(*(dp.GRILLE_TINTS[e["gtint"]] + [1.0])))
        S(mi, "GrilleOn", 1.0)
    mi.set_editor_property("phys_material", unreal.load_asset(PHYS + phys))
    mi.set_editor_property("override_phys_material", True)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    made += 1
say("%d instances made (%d in the pool)" % (made, len(dp.ALL)))
