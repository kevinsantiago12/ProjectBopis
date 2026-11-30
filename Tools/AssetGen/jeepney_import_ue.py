"""Headless. New assets only (anything that exists is kept, unless a switch below says so). Brings in our jeepney,
made by jeepney_clean_bl.py from the Fab source FBX, under /Game/ThirdPerson/Vehicles/Jeepney. The Fab import
(/Game/Fab/Pinoy_Jeep_DYIP_) isn't touched.

- SM_Jeepney: one mesh, LOD0-LOD3 from the FBX's LOD group, slots Body, Metal, Interior, Dark, Glass. Screen sizes
  LOD_SCREEN, set by the import itself (auto_compute_lod_distances off, lod_distance0-3; FbxStaticMeshImport.cpp
  applies them after the build); they can't be read back headless. The same import UI's minimum_lod_number would set
  Minimum LOD, which Python can't otherwise reach. Its own normals, no Nanite. UV0 points each face at its palette cell; UV1 ("LightMapUV") is the
  lightmap, made in Blender, so UE doesn't generate one (light_map_coordinate_index 1, resolution LIGHTMAP_RES).
  Simple collision: the boxes in jeepney.json, CTF_USE_SIMPLE_AS_COMPLEX, Metal surface.
- T_Jeepney_Palette: 64 px, the source's flat colours, 4 x 4 px a cell. Uncompressed (BC1 would shift the colours),
  no mips, nearest filtering.
- M_Jeepney (opaque, one-sided as the Fab import): base colour from the palette through UV0; Roughness, Metallic and
  Specular per instance. M_Jeepney_Glass: translucent, two-sided, surface lit.
- MI_Jeepney_Body / _Metal / _Interior / _Dark / _Glass on the five slots. A paint variant is a copy of
  MI_Jeepney_Body with its own Palette texture (the Body cells are listed in jeepney.json, body_cells).

Run with the editor closed if anything here already exists in it; new assets only is fine with it open.
JEEPNEY_REIMPORT_MESH=1 reimports SM_Jeepney in place (placed jeepneys keep it) and reapplies slots and collision.
JEEPNEY_REBUILD_MESH=1 deletes SM_Jeepney and imports it fresh (all the import options apply); only while nothing
places it and the open editor hasn't loaded it.
JEEPNEY_REPLACE_PALETTE=1 reimports the palette texture in place.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\jeepney_import_ue.py"""
import json
import os
import sys

import unreal

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AnimAuthoring", "lib"))
import uelib  # noqa: E402

TAG = "JEEPNEY"
ROOT = "/Game/ThirdPerson/Vehicles/Jeepney"
MATS, TEX = ROOT + "/Materials", ROOT + "/Textures"
SRC = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "import", "jeepney")
METAL = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/Metal"
GLASS = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/Glass"
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
LOD_SCREEN = [1.0, 0.45, 0.22, 0.1]   # LOD0-3; a 6 m jeepney fills half the screen height at about 7 m
LIGHTMAP_RES = 128
# instance: (parent, scalar parameters). The opaque slots keep the source's look: not metallic, mid rough. The
# Metal slot's Metallic is the knob for stainless/chrome (the Fab thumbnail's look, not in the source files).
INSTANCES = {
    "Body": ("M_Jeepney", {"Roughness": 0.45, "Metallic": 0.0, "Specular": 0.5}),
    "Metal": ("M_Jeepney", {"Roughness": 0.35, "Metallic": 0.0, "Specular": 0.5}),
    "Interior": ("M_Jeepney", {"Roughness": 0.75, "Metallic": 0.0, "Specular": 0.4}),
    "Dark": ("M_Jeepney", {"Roughness": 0.85, "Metallic": 0.0, "Specular": 0.4}),
    "Glass": ("M_Jeepney_Glass", {"Opacity": 0.3, "Roughness": 0.05, "Specular": 0.5}),
}


def say(msg):
    uelib.log(TAG, msg)


def import_palette(info):
    name = "T_Jeepney_Palette"
    path = TEX + "/" + name
    replace = os.environ.get("JEEPNEY_REPLACE_PALETTE") == "1"
    if eal.does_asset_exist(path) and not replace:
        say("%s exists, kept" % name)
        return unreal.load_asset(path)
    task = unreal.AssetImportTask()
    task.filename = os.path.join(SRC, name + ".png")
    task.destination_path = TEX
    task.destination_name = name
    task.automated = True
    task.save = False
    task.replace_existing = True
    tools.import_asset_tasks([task])
    t = unreal.load_asset(path)
    t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    t.set_editor_property("srgb", True)
    t.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    t.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
    t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    t.set_editor_property("never_stream", True)
    eal.save_loaded_asset(t)
    info["palette"] = "%dx%d" % (t.blueprint_get_size_x(), t.blueprint_get_size_y())
    return t


def new_material(name, info):
    path = MATS + "/" + name
    if eal.does_asset_exist(path):
        say("%s exists, kept" % name)
        return None, unreal.load_asset(path)
    return tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew()), None


def graph(m, info):
    def node(cls, x, y):
        return mel.create_material_expression(m, cls, x, y)

    def scalar(name, val, y):
        s = node(unreal.MaterialExpressionScalarParameter, -600, y)
        s.set_editor_property("parameter_name", name)
        s.set_editor_property("default_value", val)
        return s

    def out(src, prop, name=""):
        if not mel.connect_material_property(src, name, prop):
            info["errors"].append("%s: %s not connected" % (m.get_name(), prop))
    return node, scalar, out


def build_opaque(palette, info):
    m, kept = new_material("M_Jeepney", info)
    if kept:
        return kept
    node, scalar, out = graph(m, info)
    P = unreal.MaterialProperty
    s = node(unreal.MaterialExpressionTextureSampleParameter2D, -600, -300)
    s.set_editor_property("parameter_name", "Palette")
    s.set_editor_property("texture", palette)
    s.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    out(s, P.MP_BASE_COLOR, "RGB")
    out(scalar("Roughness", 0.5, 0), P.MP_ROUGHNESS)
    out(scalar("Metallic", 0.0, 100), P.MP_METALLIC)
    out(scalar("Specular", 0.5, 200), P.MP_SPECULAR)
    phys = unreal.load_asset(METAL)
    if phys:
        m.set_editor_property("phys_material", phys)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    say("M_Jeepney saved")
    return m


def build_glass(info):
    m, kept = new_material("M_Jeepney_Glass", info)
    if kept:
        return kept
    node, scalar, out = graph(m, info)
    P = unreal.MaterialProperty
    c = node(unreal.MaterialExpressionVectorParameter, -600, -300)
    c.set_editor_property("parameter_name", "Color")
    c.set_editor_property("default_value", unreal.LinearColor(0.02, 0.025, 0.025, 1))
    out(c, P.MP_BASE_COLOR)
    out(scalar("Opacity", 0.3, 0), P.MP_OPACITY)
    out(scalar("Roughness", 0.05, 100), P.MP_ROUGHNESS)
    out(scalar("Specular", 0.5, 200), P.MP_SPECULAR)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    uelib.attempt(info, "glass_lighting", lambda: m.set_editor_property(
        "translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE))
    phys = unreal.load_asset(GLASS)
    if phys:
        m.set_editor_property("phys_material", phys)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    say("M_Jeepney_Glass saved")
    return m


def make_instance(slot, masters, info):
    name = "MI_Jeepney_" + slot
    path = MATS + "/" + name
    if eal.does_asset_exist(path):
        say("%s exists, kept" % name)
        return unreal.load_asset(path)
    parent, scalars = INSTANCES[slot]
    mi = tools.create_asset(name, MATS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, masters[parent])
    for k, v in scalars.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    eal.save_loaded_asset(mi)
    info.setdefault("instances", []).append(name)
    return mi


def import_mesh(info):
    path = ROOT + "/SM_Jeepney"
    if os.environ.get("JEEPNEY_REBUILD_MESH") == "1" and eal.does_asset_exist(path):
        say("SM_Jeepney deleted for a fresh import: %s" % eal.delete_asset(path))
    reimport = os.environ.get("JEEPNEY_REIMPORT_MESH") == "1"
    if eal.does_asset_exist(path) and not reimport:
        say("SM_Jeepney exists, kept")
        return unreal.load_asset(path), False
    if reimport:   # a reimport follows the options stored on the asset: set them first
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
    try:
        d.set_editor_property("import_mesh_lods", True)   # the FBX's LOD group (5.8 name)
    except Exception:
        d.set_editor_property("import_mesh_lo_ds", True)
    d.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    d.set_editor_property("auto_generate_collision", False)
    d.set_editor_property("generate_lightmap_u_vs", False)   # UV1 "LightMapUV" comes from Blender
    d.set_editor_property("import_uniform_scale", 1.0)
    uelib.attempt(info, "nanite_off", lambda: d.set_editor_property("build_nanite", False))
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.join(SRC, "SM_Jeepney.fbx"))
    task.set_editor_property("destination_path", ROOT)
    task.set_editor_property("destination_name", "SM_Jeepney")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", False)
    task.set_editor_property("options", ui)
    tools.import_asset_tasks([task])
    return unreal.load_asset(path), True


def collision(mesh, boxes, info):
    bs = mesh.get_editor_property("body_setup")
    agg = bs.get_editor_property("agg_geom")
    elems = []
    for name, x0, x1, y0, y1, z0, z1 in boxes:
        b = unreal.KBoxElem()
        # Blender's +Y (the jeepney's left) is UE's -Y: the FBX import mirrors Y back into UE's handedness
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


def body(info):
    with open(os.path.join(SRC, "jeepney.json")) as f:
        spec = json.load(f)
    palette = import_palette(info)
    masters = {"M_Jeepney": build_opaque(palette, info), "M_Jeepney_Glass": build_glass(info)}
    mis = {slot: make_instance(slot, masters, info) for slot in spec["slots"]}

    mesh, fresh = import_mesh(info)
    if mesh is None:
        info["errors"].append("SM_Jeepney didn't import")
        return
    slots = [str(s.material_slot_name) for s in mesh.get_editor_property("static_materials")]
    info["slots"] = slots
    if fresh:
        for i, s in enumerate(slots):
            if s in mis:
                mesh.set_material(i, mis[s])
            else:
                info["errors"].append("unknown slot %s" % s)
        collision(mesh, spec["boxes_cm"], info)
        mesh.set_editor_property("light_map_resolution", LIGHTMAP_RES)
        eal.save_loaded_asset(mesh)
    b = mesh.get_bounding_box()
    info["bounds_cm"] = [uelib.vec(b.min), uelib.vec(b.max)]
    info["lods"] = [[mesh.get_num_triangles(i), mesh.get_num_vertices(i)] for i in range(mesh.get_num_lods())]
    info["sections_lod0"] = mesh.get_num_sections(0)
    info["lightmap"] = [mesh.get_editor_property("light_map_coordinate_index"),
                        mesh.get_editor_property("light_map_resolution")]
    uelib.attempt(info, "nanite", lambda: mesh.get_editor_property("nanite_settings").enabled)
    uelib.attempt(info, "materials", lambda: [uelib.path_of(s.material_interface)
                                              for s in mesh.get_editor_property("static_materials")])
    say("SM_Jeepney: slots %s, LODs %s, lightmap %s, bounds %s, collision %s" % (
        slots, info["lods"], info["lightmap"], info["bounds_cm"], info.get("collision")))


uelib.run(TAG, os.path.join(SRC, "jeepney_import_ue.json"), body)
