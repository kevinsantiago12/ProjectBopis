"""Headless, new assets only (2026-12-04): the scripted folding steel shop door (ArtSource/3d Models/FoldingDoor,
make_folding_door.py) into /Game/ThirdPerson/Doors/FoldingDoor/:
  SM_FoldingDoor_Panel / _Track / _Handle   parts, box collision, no Nanite
  M_FoldingDoor_Paint  (Color parameter, painted steel, Metal surface)   M_FoldingDoor_Steel
  BP_FoldingDoor       root + Track, Panels (instanced), Handle. Its fold logic (UpdateFold, construction script)
                       is written afterwards through the bridge graph DSL.
Existing assets are kept. Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\foldingdoor_import_ue.py"""
import os
import traceback

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models", "FoldingDoor")
DEST = "/Game/ThirdPerson/Doors/FoldingDoor"
METAL = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/Metal"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary


def say(msg):
    unreal.log_warning("[FOLDDOOR] " + msg)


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
    mats = {"paint": material("M_FoldingDoor_Paint", (0.32, 0.62, 0.02, 1), 0.3, 0.0, True),
            "steel": material("M_FoldingDoor_Steel", (0.35, 0.35, 0.36, 1), 0.45, 1.0, False)}
    panel = mesh("SM_FoldingDoor_Panel.fbx", "SM_FoldingDoor_Panel", mats)
    track = mesh("SM_FoldingDoor_Track.fbx", "SM_FoldingDoor_Track", mats)
    handle = mesh("SM_FoldingDoor_Handle.fbx", "SM_FoldingDoor_Handle", mats)

    bp_path = DEST + "/BP_FoldingDoor"
    if eal.does_asset_exist(bp_path):
        say("BP_FoldingDoor exists, kept")
    else:
        f = unreal.BlueprintFactory(); f.set_editor_property("parent_class", unreal.Actor)
        bp = tools.create_asset("BP_FoldingDoor", DEST, unreal.Blueprint, f)
        handles = sds.k2_gather_subobject_data_for_blueprint(bp)
        root = next(h for h in handles if isinstance(lib.get_object(lib.get_data(h)), unreal.SceneComponent))
        c = add(bp, root, unreal.StaticMeshComponent, "Track"); c.set_editor_property("static_mesh", track)
        c = add(bp, root, unreal.InstancedStaticMeshComponent, "Panels"); c.set_editor_property("static_mesh", panel)
        c = add(bp, root, unreal.StaticMeshComponent, "Handle"); c.set_editor_property("static_mesh", handle)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp)
        say("BP_FoldingDoor saved (%d components)" % (len(sds.k2_gather_subobject_data_for_blueprint(bp)) // 2))
except Exception:
    say("ERROR " + traceback.format_exc())
