"""Headless, new assets only (2026-12-04): the scripted collapsible scissor gate (ArtSource/3d Models/ScissorGate,
make_scissor_gate.py) into /Game/ThirdPerson/Doors/ScissorGate/: SM_ScissorGate_Bar / _Strap / _Track / _Latch (box collision,
no Nanite), M_ScissorGate_Paint (Color parameter, Metal surface), M_ScissorGate_Steel, and BP_ScissorGate (root + Bars and
Straps instanced, TrackTop, TrackBottom, Latch). Its fold logic (UpdateGate) is written through the bridge graph DSL.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\scissorgate_import_ue.py"""
import os
import traceback

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models", "ScissorGate")
DEST = "/Game/ThirdPerson/Doors/ScissorGate"
METAL = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/Metal"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary


def say(msg):
    unreal.log_warning("[SCISSOR] " + msg)


def material(name, color, rough, metal, param):
    path = DEST + "/" + name
    if eal.does_asset_exist(path):
        say(name + " exists, kept"); return unreal.load_asset(path)
    m = tools.create_asset(name, DEST, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("phys_material", unreal.load_asset(METAL))
    if param:
        v = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -400, -100)
        v.set_editor_property("parameter_name", "Color"); v.set_editor_property("default_value", unreal.LinearColor(*color))
        mel.connect_material_property(v, "", unreal.MaterialProperty.MP_BASE_COLOR)
    else:
        v = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, -100)
        v.set_editor_property("constant", unreal.LinearColor(*color))
        mel.connect_material_property(v, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 100); r.set_editor_property("r", rough)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200); k.set_editor_property("r", metal)
    mel.connect_material_property(k, "", unreal.MaterialProperty.MP_METALLIC)
    mel.recompile_material(m); eal.save_loaded_asset(m); say(name + " made")
    return m


def mesh(fbx, name, mats):
    path = DEST + "/" + name
    if eal.does_asset_exist(path):
        say(name + " exists, kept"); return unreal.load_asset(path)
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True); ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_materials", False); ui.set_editor_property("import_textures", False)
    d = ui.get_editor_property("static_mesh_import_data")
    d.set_editor_property("combine_meshes", True); d.set_editor_property("auto_generate_collision", False)
    d.set_editor_property("generate_lightmap_u_vs", True)
    try: d.set_editor_property("build_nanite", False)
    except Exception: pass
    t = unreal.AssetImportTask()
    for k, v in (("filename", os.path.join(SRC, fbx)), ("destination_path", DEST), ("destination_name", name),
                 ("automated", True), ("save", False), ("replace_existing", False), ("options", ui)):
        t.set_editor_property(k, v)
    tools.import_asset_tasks([t])
    m = unreal.load_asset(path)
    slots = m.static_materials
    for i, s in enumerate(slots):
        nm = str(s.material_slot_name).lower()
        m.set_material(i, mats["steel"] if "steel" in nm else mats["paint"])
    unreal.EditorStaticMeshLibrary.add_simple_collisions(m, unreal.ScriptingCollisionShapeType.BOX)
    eal.save_loaded_asset(m)
    b = m.get_bounding_box()
    say("%s imported: %d tris, slots %s, bounds %s..%s" % (name, m.get_num_triangles(0), [str(s.material_slot_name) for s in slots],
        [round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)]))
    return m


def add(bp, parent, cls, name):
    params = unreal.AddNewSubobjectParams(parent_handle=parent, new_class=cls, blueprint_context=bp)
    handle, fail = sds.add_new_subobject(params)
    if not fail.is_empty():
        raise RuntimeError("add %s: %s" % (name, fail))
    sds.rename_subobject(handle, unreal.Text(name))
    return lib.get_object(lib.get_data(handle))


try:
    if not eal.does_directory_exist(DEST):
        eal.make_directory(DEST)
    mats = {"paint": material("M_ScissorGate_Paint", (0.02, 0.09, 0.04, 1), 0.35, 0.2, True),
            "steel": material("M_ScissorGate_Steel", (0.35, 0.35, 0.36, 1), 0.45, 1.0, False)}
    bar = mesh("SM_ScissorGate_Bar.fbx", "SM_ScissorGate_Bar", mats)
    strap = mesh("SM_ScissorGate_Strap.fbx", "SM_ScissorGate_Strap", mats)
    track = mesh("SM_ScissorGate_Track.fbx", "SM_ScissorGate_Track", mats)
    latch = mesh("SM_ScissorGate_Latch.fbx", "SM_ScissorGate_Latch", mats)

    bp_path = DEST + "/BP_ScissorGate"
    if eal.does_asset_exist(bp_path):
        say("BP_ScissorGate exists, kept")
    else:
        f = unreal.BlueprintFactory(); f.set_editor_property("parent_class", unreal.Actor)
        bp = tools.create_asset("BP_ScissorGate", DEST, unreal.Blueprint, f)
        handles = sds.k2_gather_subobject_data_for_blueprint(bp)
        root = next(h for h in handles if isinstance(lib.get_object(lib.get_data(h)), unreal.SceneComponent))
        for name, cls, m in (("Bars", unreal.InstancedStaticMeshComponent, bar), ("Straps", unreal.InstancedStaticMeshComponent, strap),
                             ("TrackTop", unreal.StaticMeshComponent, track), ("TrackBottom", unreal.StaticMeshComponent, track),
                             ("Latch", unreal.StaticMeshComponent, latch)):
            c = add(bp, root, cls, name); c.set_editor_property("static_mesh", m)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp)
        say("BP_ScissorGate saved (%d components)" % (len(sds.k2_gather_subobject_data_for_blueprint(bp)) // 2))
except Exception:
    say("ERROR " + traceback.format_exc())
