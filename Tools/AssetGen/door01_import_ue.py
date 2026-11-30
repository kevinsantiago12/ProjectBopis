"""Headless, new assets only (2026-11-15): the windowless copy of Favela's SM_Door_01 (door01_solid_bl.py) into
/Game/ThirdPerson/Doors/: SM_Door_01_Solid (box collision, no Nanite), T_Door_01_Solid_BC / _N / _ORM, and MI_Door_01_Solid on the
original's parent (M_Bricks_01) with the original's parameter names and Wood surface. The pack's door is not touched. Existing assets
are kept. Checks the mesh came in at the original's size and place.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\door01_import_ue.py"""
import os
import traceback

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "AssetGen", "door01")
DEST = "/Game/ThirdPerson/Doors"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary


def say(msg):
    unreal.log_warning("[DOOR01] " + msg)


REPLACE = os.environ.get("DOOR01_REPLACE") == "1"      # reimport our own copies in place (after door01_solid_bl.py changed them)


def import_file(filename, name, options=None):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.join(SRC, filename))
    task.set_editor_property("destination_path", DEST)
    task.set_editor_property("destination_name", name)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", False)
    task.set_editor_property("replace_existing", REPLACE)
    if options:
        task.set_editor_property("options", options)
    tools.import_asset_tasks([task])
    return unreal.load_asset(DEST + "/" + name)


try:
    if not eal.does_directory_exist(DEST):
        eal.make_directory(DEST)
    tex = {}
    for name, kind in (("T_Door_01_Solid_BC", "bc"), ("T_Door_01_Solid_N", "n"), ("T_Door_01_Solid_ORM", "orm")):
        if eal.does_asset_exist(DEST + "/" + name) and not REPLACE:
            tex[kind] = unreal.load_asset(DEST + "/" + name)
            say(name + " exists, kept")
            continue
        t = import_file(name + ".png", name)
        if kind == "n":
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            t.set_editor_property("srgb", False)
            t.set_editor_property("flip_green_channel", False)      # exported from Unreal: already its convention
        elif kind == "orm":
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
            t.set_editor_property("srgb", False)
        else:
            t.set_editor_property("srgb", True)
        eal.save_loaded_asset(t)
        tex[kind] = t
        say(name + " imported")
    mi_path = DEST + "/MI_Door_01_Solid"
    if eal.does_asset_exist(mi_path):
        mi = unreal.load_asset(mi_path)
        say("MI_Door_01_Solid exists, kept")
    else:
        mi = tools.create_asset("MI_Door_01_Solid", DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, unreal.load_asset("/Game/Megapack/Material/Favela/M_Bricks_01"))
        for pname, kind in (("Base Color", "bc"), ("Normal Map", "n"), ("AO Roughness Metallic", "orm")):
            mel.set_material_instance_texture_parameter_value(mi, pname, tex[kind])
        mi.set_editor_property("phys_material", unreal.load_asset("/Game/ImpactsVFXVol1/Materials/Physical_Materials/Wood"))
        mi.set_editor_property("override_phys_material", True)
        eal.save_loaded_asset(mi)
        say("MI_Door_01_Solid made")
    mesh_path = DEST + "/SM_Door_01_Solid"
    if eal.does_asset_exist(mesh_path) and not REPLACE:
        mesh = unreal.load_asset(mesh_path)
        say("SM_Door_01_Solid exists, kept")
    else:
        ui = unreal.FbxImportUI()
        ui.set_editor_property("import_mesh", True)
        ui.set_editor_property("import_as_skeletal", False)
        ui.set_editor_property("import_materials", False)
        ui.set_editor_property("import_textures", False)
        d = ui.get_editor_property("static_mesh_import_data")
        d.set_editor_property("combine_meshes", True)
        d.set_editor_property("auto_generate_collision", False)
        d.set_editor_property("generate_lightmap_u_vs", True)
        d.set_editor_property("import_uniform_scale", 1.0)
        try:
            d.set_editor_property("build_nanite", False)
        except Exception:
            pass
        mesh = import_file("SM_Door_01_Solid.fbx", "SM_Door_01_Solid", ui)
        mesh.set_material(0, mi)
        unreal.EditorStaticMeshLibrary.remove_collisions(mesh)
        unreal.EditorStaticMeshLibrary.add_simple_collisions(mesh, unreal.ScriptingCollisionShapeType.BOX)
        eal.save_loaded_asset(mesh)
        say("SM_Door_01_Solid imported")
    b = mesh.get_bounding_box()
    o = unreal.load_asset("/Game/Megapack/Meshes/Favela/SM_Door_01").get_bounding_box()
    say("bounds new %s %s / original %s %s" % ([round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)],
                                             [round(v, 1) for v in (o.min.x, o.min.y, o.min.z)], [round(v, 1) for v in (o.max.x, o.max.y, o.max.z)]))
    say("slots %s, tris %d, lightmap uv %d" % ([s.material_interface.get_name() if s.material_interface else None for s in mesh.static_materials],
                                              mesh.get_num_triangles(0), mesh.get_editor_property("light_map_coordinate_index")))
except Exception:
    say("ERROR " + traceback.format_exc())
