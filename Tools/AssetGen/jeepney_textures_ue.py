"""Headless. The jeepney's textures (jeepney_textures_bl.py, one set per UV set of jeepney_uv_bl.py) and its
materials on M_VehiclePaint, so it reads like the VehicleVarietyPack cars and recolours like them. Under
/Game/ThirdPerson/Vehicles/Jeepney:
- Textures/T_Jeepney_<Set>_D (sRGB), _ORM (masks: R AO, G roughness, B metallic), _N (normal map, DirectX as baked)
  for the sets Body (2048), Trim (2048) and Interior (1024), and T_Jeepney_Body_PaintMask (masks, R = paint, 1024).
- Materials/MI_Jeepney_Paint_Stock (Body slot): M_VehiclePaint on the Body set, the stock paint (PaintAmount 0: the
  texture's own colour), PaintRef from jeepney_tex.json, no emissive. A paint variant is a copy with PaintAmount 1
  and its own PaintColor (vehiclepaint_palette.py has the cars' colours), named MI_Jeepney_Paint_<Colour>.
- Materials/MI_Jeepney_Trim (Metal and Dark slots) on the Trim set, MI_Jeepney_Cabin (Interior slot) on the
  Interior set; never recoloured (PaintAmount 0). Glass keeps MI_Jeepney_Glass.
- Materials/M_Jeepney_Stainless + MI_Jeepney_Stainless (Stainless slot: the pipes, jeepney_uv_bl.py): plain metal, no
  texture (user: "isolate those parts, we will use material mettalic on them"); Color, Metallic, Roughness.
New assets only by default: the textures, and an instance that doesn't exist yet. Anything that exists is kept, so
the editor can stay open.
JEEPNEY_TEX_REPLACE=1 reimports the textures in place (editor closed, or the textures not loaded in it).
JEEPNEY_TEX_APPLY=1 also points the existing instances at their sets, reimports SM_Jeepney in place from
SM_Jeepney_Wheels.fbx (jeepney_wheels_bl.py: the pickup's wheels in; UV0 the texture UV, UV1 the lightmap; another FBX
in Saved/AssetGen/import/jeepney_tex with JEEPNEY_MESH_FBX) and puts the instances on its slots, the pack's
M_Pickup_Under on Wheels; collision and
lightmap as jeepney_import_ue.py sets them. It changes SM_Jeepney, which Lvl_01_Slum places: the editor must be
closed.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\jeepney_textures_ue.py"""
import json
import os
import sys

import unreal

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AnimAuthoring", "lib"))
import uelib  # noqa: E402

TAG = "JEEPNEY"
ROOT = "/Game/ThirdPerson/Vehicles/Jeepney"
MATS, TEX = ROOT + "/Materials", ROOT + "/Textures"
MASTER = "/Game/ThirdPerson/Vehicles/VehiclePaint/Materials/M_VehiclePaint"
SRC = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "import", "jeepney_tex")
SPEC = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "import", "jeepney", "jeepney.json")
METAL = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/Metal"
LOD_SCREEN = [1.0, 0.45, 0.22, 0.1]   # as jeepney_import_ue.py
LIGHTMAP_RES = 128
C = unreal.TextureCompressionSettings
# name: (compression, sRGB, max size or 0, LOD group)
SET_NAMES = ["Body", "Trim", "Interior"]
KINDS = {"D": (C.TC_DEFAULT, True, unreal.TextureGroup.TEXTUREGROUP_WORLD),
         "ORM": (C.TC_MASKS, False, unreal.TextureGroup.TEXTUREGROUP_WORLD),
         "N": (C.TC_NORMALMAP, False, unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP),
         "PaintMask": (C.TC_MASKS, False, unreal.TextureGroup.TEXTUREGROUP_WORLD)}
TEXTURES = ["T_Jeepney_%s_%s" % (s, k) for s in SET_NAMES for k in ("D", "ORM", "N")] + ["T_Jeepney_Body_PaintMask"]
INSTANCES = {"MI_Jeepney_Paint_Stock": "Body", "MI_Jeepney_Trim": "Trim", "MI_Jeepney_Cabin": "Interior"}
SLOT_MI = {"Body": "MI_Jeepney_Paint_Stock", "Metal": "MI_Jeepney_Trim", "Dark": "MI_Jeepney_Trim",
           "Interior": "MI_Jeepney_Cabin", "Glass": "MI_Jeepney_Glass", "Stainless": "MI_Jeepney_Stainless",
           "Wheels": "/Game/VehicleVarietyPack/Materials/Pickup/M_Pickup_Under"}   # the pickup's wheels, its material
MESH_FBX = os.environ.get("JEEPNEY_MESH_FBX", "SM_Jeepney_Wheels.fbx")
STAINLESS = {"Color": (0.6, 0.6, 0.59), "Metallic": 1.0, "Roughness": 0.3}   # stainless (linear); 0.22 read black in shade
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
REPLACE = os.environ.get("JEEPNEY_TEX_REPLACE") == "1"
APPLY = os.environ.get("JEEPNEY_TEX_APPLY") == "1"


def say(msg):
    uelib.log(TAG, msg)


def import_texture(name, info):
    path = TEX + "/" + name
    if eal.does_asset_exist(path) and not REPLACE:
        say("%s exists, kept" % name)
        return unreal.load_asset(path)
    task = unreal.AssetImportTask()
    task.filename = os.path.join(SRC, name + ".png")
    task.destination_path = TEX
    task.destination_name = name
    task.automated = True
    task.save = False
    task.replace_existing = True   # in place: whatever points at it keeps pointing at it
    tools.import_asset_tasks([task])
    t = unreal.load_asset(path)
    comp, srgb, group = KINDS[name.rsplit("_", 1)[1]]
    t.set_editor_property("compression_settings", comp)
    t.set_editor_property("srgb", srgb)
    t.set_editor_property("lod_group", group)
    if comp == C.TC_NORMALMAP:
        t.set_editor_property("flip_green_channel", False)   # baked DirectX already
    eal.save_loaded_asset(t)
    info.setdefault("textures", []).append(name)
    return t


def instance(name, set_name, tex, ref, stock, info):
    path = MATS + "/" + name
    if eal.does_asset_exist(path) and not APPLY:
        say("%s exists, kept (JEEPNEY_TEX_APPLY=1 points it at the %s set)" % (name, set_name))
        return unreal.load_asset(path)
    if eal.does_asset_exist(path):
        mi = unreal.load_asset(path)
    else:
        mi = tools.create_asset(name, MATS, unreal.MaterialInstanceConstant,
                                unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, unreal.load_asset(MASTER))
    for param, key in (("BaseColor", "T_Jeepney_%s_D" % set_name), ("ORM", "T_Jeepney_%s_ORM" % set_name),
                       ("Normal", "T_Jeepney_%s_N" % set_name), ("PaintMask", "T_Jeepney_Body_PaintMask")):
        mel.set_material_instance_texture_parameter_value(mi, param, tex[key])
    mel.set_material_instance_static_switch_parameter_value(mi, "UseEmissive", False)
    mel.set_material_instance_scalar_parameter_value(mi, "PaintRef", ref)
    mel.set_material_instance_vector_parameter_value(mi, "PaintColor", unreal.LinearColor(stock[0], stock[1],
                                                                                          stock[2], 1))
    mel.set_material_instance_scalar_parameter_value(mi, "PaintAmount", 0.0)
    eal.save_loaded_asset(mi)
    info.setdefault("instances", []).append(name)
    return mi


def build_stainless(info):
    """M_Jeepney_Stainless (opaque, Color / Metallic / Roughness parameters) and MI_Jeepney_Stainless; kept if they
    exist"""
    mpath, ipath = MATS + "/M_Jeepney_Stainless", MATS + "/MI_Jeepney_Stainless"
    if eal.does_asset_exist(mpath):
        m = unreal.load_asset(mpath)
    else:
        m = tools.create_asset("M_Jeepney_Stainless", MATS, unreal.Material, unreal.MaterialFactoryNew())
        col = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, -100)
        col.set_editor_property("parameter_name", "Color")
        col.set_editor_property("default_value", unreal.LinearColor(*STAINLESS["Color"], 1))
        P = unreal.MaterialProperty
        ok = [mel.connect_material_property(col, "", P.MP_BASE_COLOR)]
        for k, (name, prop, y) in enumerate((("Metallic", P.MP_METALLIC, 100), ("Roughness", P.MP_ROUGHNESS, 200))):
            sp = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, y)
            sp.set_editor_property("parameter_name", name)
            sp.set_editor_property("default_value", STAINLESS[name])
            ok.append(mel.connect_material_property(sp, "", prop))
        if not all(ok):
            info["errors"].append("M_Jeepney_Stainless connections %s" % ok)
        phys = unreal.load_asset(METAL)
        if phys:
            m.set_editor_property("phys_material", phys)
        mel.recompile_material(m)
        eal.save_loaded_asset(m)
        info.setdefault("instances", []).append("M_Jeepney_Stainless")
    if eal.does_asset_exist(ipath):
        mi = unreal.load_asset(ipath)
        if APPLY:   # the instance carries the values (the master's defaults stay as first made)
            c = STAINLESS["Color"]
            mel.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(c[0], c[1], c[2], 1))
            for k in ("Metallic", "Roughness"):
                mel.set_material_instance_scalar_parameter_value(mi, k, STAINLESS[k])
            eal.save_loaded_asset(mi)
        return mi
    mi = tools.create_asset("MI_Jeepney_Stainless", MATS, unreal.MaterialInstanceConstant,
                            unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, m)
    eal.save_loaded_asset(mi)
    info.setdefault("instances", []).append("MI_Jeepney_Stainless")
    return mi


def reimport_mesh(info):
    path = ROOT + "/SM_Jeepney"
    ad = unreal.load_asset(path).get_editor_property("asset_import_data")
    for prop, val in (("generate_lightmap_u_vs", False), ("auto_generate_collision", False),
                      ("import_mesh_lods", True)):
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
    ui.set_editor_property("auto_compute_lod_distances", False)
    for i, s in enumerate(LOD_SCREEN):
        ui.set_editor_property("lod_distance%d" % i, s)
    ui.set_editor_property("lod_number", len(LOD_SCREEN))
    d = ui.get_editor_property("static_mesh_import_data")
    d.set_editor_property("combine_meshes", True)
    d.set_editor_property("import_mesh_lods", True)
    d.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    d.set_editor_property("auto_generate_collision", False)
    d.set_editor_property("generate_lightmap_u_vs", False)
    d.set_editor_property("import_uniform_scale", 1.0)
    uelib.attempt(info, "nanite_off", lambda: d.set_editor_property("build_nanite", False))
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.join(SRC, MESH_FBX))
    task.set_editor_property("destination_path", ROOT)
    task.set_editor_property("destination_name", "SM_Jeepney")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", False)
    task.set_editor_property("options", ui)
    tools.import_asset_tasks([task])
    return unreal.load_asset(path)


def collision(mesh, boxes, info):
    """as jeepney_import_ue.py"""
    bs = mesh.get_editor_property("body_setup")
    agg = bs.get_editor_property("agg_geom")
    elems = []
    for name, x0, x1, y0, y1, z0, z1 in boxes:
        b = unreal.KBoxElem()
        b.set_editor_property("center", unreal.Vector((x0 + x1) / 2.0, -(y0 + y1) / 2.0, (z0 + z1) / 2.0))
        b.set_editor_property("rotation", unreal.Rotator(0, 0, 0))
        b.set_editor_property("x", float(x1 - x0))
        b.set_editor_property("y", float(y1 - y0))
        b.set_editor_property("z", float(z1 - z0))
        uelib.attempt(info, "name_" + name, lambda: b.set_editor_property("name", name.replace(" ", "_")))
        elems.append(b)
    agg.set_editor_property("box_elems", elems)
    agg.set_editor_property("convex_elems", [])
    agg.set_editor_property("sphyl_elems", [])
    agg.set_editor_property("sphere_elems", [])
    bs.set_editor_property("agg_geom", agg)
    bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
    phys = unreal.load_asset(METAL)
    if phys:
        bs.set_editor_property("phys_material", phys)
    info["collision"] = {"boxes": len(elems), "trace": str(bs.get_editor_property("collision_trace_flag"))}


def memory_mb(t):
    """the texture's GPU size with mips, from its size and compression (BC1 0.5 B/px, BC5 and BC7 1 B/px)"""
    w, h = t.blueprint_get_size_x(), t.blueprint_get_size_y()
    cap = t.get_editor_property("max_texture_size")
    if cap:
        while max(w, h) > cap:
            w, h = w // 2, h // 2
    comp = t.get_editor_property("compression_settings")
    bpp = 1.0 if comp in (C.TC_NORMALMAP, C.TC_BC7) else 0.5
    return round(w * h * bpp * 4 / 3 / 2 ** 20, 2)


def body(info):
    with open(os.path.join(SRC, "jeepney_tex.json")) as f:
        tex_spec = json.load(f)
    tex = {n: import_texture(n, info) for n in TEXTURES}
    info["texture_mb"] = {n: memory_mb(t) for n, t in tex.items()}
    info["texture_mb_total"] = round(sum(info["texture_mb"].values()), 2)
    ref, stock = tex_spec["paint_ref"], tex_spec["stock_paint_linear"]
    mis = {n: instance(n, s, tex, ref, stock, info) for n, s in INSTANCES.items()}
    mis["MI_Jeepney_Glass"] = unreal.load_asset(MATS + "/MI_Jeepney_Glass")
    mis["MI_Jeepney_Stainless"] = build_stainless(info)
    mis[SLOT_MI["Wheels"]] = unreal.load_asset(SLOT_MI["Wheels"])
    say("textures %s MB (total %s); PaintRef %s" % (info["texture_mb"], info["texture_mb_total"], ref))
    if not APPLY:
        return
    with open(SPEC) as f:
        spec = json.load(f)
    mesh = reimport_mesh(info)
    slots = [str(s.material_slot_name) for s in mesh.get_editor_property("static_materials")]
    for i, s in enumerate(slots):
        if s in SLOT_MI:
            mesh.set_material(i, mis[SLOT_MI[s]])
        else:
            info["errors"].append("unknown slot %s" % s)
    collision(mesh, spec["boxes_cm"], info)
    mesh.set_editor_property("light_map_resolution", LIGHTMAP_RES)
    mesh.set_editor_property("light_map_coordinate_index", 1)
    eal.save_loaded_asset(mesh)
    info["slots"] = slots
    info["lods"] = [[mesh.get_num_triangles(i), mesh.get_num_vertices(i)] for i in range(mesh.get_num_lods())]
    info["materials"] = [uelib.path_of(s.material_interface) for s in mesh.get_editor_property("static_materials")]
    info["lightmap"] = [mesh.get_editor_property("light_map_coordinate_index"),
                        mesh.get_editor_property("light_map_resolution")]
    say("SM_Jeepney reimported: LODs %s, slots %s, lightmap %s, collision %s" % (
        info["lods"], slots, info["lightmap"], info.get("collision")))


os.makedirs(SRC, exist_ok=True)
uelib.run(TAG, os.path.join(SRC, "jeepney_textures_ue.json"), body)
