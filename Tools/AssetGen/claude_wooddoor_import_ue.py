"""Headless, new assets only: the three Claude-made wooden door leaves built by ArtSource/3d Models/ClaudeMade/WoodDoor/scripts/
wood_doors.py (SM_Door_Wood_Panel, _FlushVent, _Plank) into /Game/ThirdPerson/Props/ClaudeMade/WoodDoor/, and a swinging door for
each: BP_SwingDoor_CM_Wood_<Kind>, a child of BP_SwingDoor in /Game/ThirdPerson/Blueprints/SwingDoors/ with only the leaf mesh
changed (as the other variants). Handles are on the leaves' +X edge, so LeafQuarterTurns stays 0.
Materials: the shared MI_CM_Wood, MI_CM_Alu_Brass, MI_CM_Iron (ClaudeMade/Shared/Materials).
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\claude_wooddoor_import_ue.py"""
import os

import unreal

SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models",
                   "ClaudeMade", "WoodDoor")
DEST = "/Game/ThirdPerson/Props/ClaudeMade/WoodDoor"
MATS = "/Game/ThirdPerson/Props/ClaudeMade/Shared/Materials/MI_CM_"
BPDIR = "/Game/ThirdPerson/Blueprints/SwingDoors"
PARENT = "/Game/ThirdPerson/Blueprints/BP_SwingDoor"
KINDS = ["Panel", "FlushVent", "Plank"]
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def say(msg):
    unreal.log_warning("[CLAUDEWOODDOOR] " + msg)


if not eal.does_directory_exist(DEST):
    eal.make_directory(DEST)
for kind in KINDS:
    name = "SM_Door_Wood_" + kind
    path = DEST + "/" + name
    if eal.does_asset_exist(path):
        say("%s exists, kept" % name)
    else:
        ui = unreal.FbxImportUI()
        ui.set_editor_property("import_mesh", True)
        ui.set_editor_property("import_as_skeletal", False)
        ui.set_editor_property("import_materials", False)
        ui.set_editor_property("import_textures", False)
        sd = ui.get_editor_property("static_mesh_import_data")
        sd.set_editor_property("combine_meshes", True)
        sd.set_editor_property("auto_generate_collision", True)      # also gates the UCX import
        sd.set_editor_property("one_convex_hull_per_ucx", True)
        sd.set_editor_property("generate_lightmap_u_vs", True)
        sd.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        sd.set_editor_property("vertex_color_import_option", unreal.VertexColorImportOption.REPLACE)
        try:
            sd.set_editor_property("build_nanite", False)
        except Exception:
            pass
        task = unreal.AssetImportTask()
        for k, v in (("filename", os.path.join(SRC, name + ".fbx")), ("destination_path", DEST), ("destination_name", name),
                     ("automated", True), ("save", False), ("replace_existing", False), ("options", ui)):
            task.set_editor_property(k, v)
        tools.import_asset_tasks([task])
        m = unreal.load_asset(path)
        if m is None:
            say("%s FAILED to import" % name); continue
        for i, s in enumerate(m.static_materials):
            m.set_material(i, unreal.load_asset(MATS + str(s.material_slot_name)))
        m.set_editor_property("light_map_resolution", 128)
        eal.save_loaded_asset(m)
        b = m.get_bounding_box()
        say("%s imported: bounds %s..%s cm, tris %d, slots %s" % (
            name, [round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)],
            m.get_num_triangles(0), [(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None)
                                     for s in m.static_materials]))
    mesh = unreal.load_asset(path)
    bp_name = "BP_SwingDoor_CM_Wood_" + kind
    bp_path = BPDIR + "/" + bp_name
    if eal.does_asset_exist(bp_path):
        say("%s exists, kept" % bp_name); continue
    fac = unreal.BlueprintFactory()
    fac.set_editor_property("parent_class", unreal.load_asset(PARENT).generated_class())
    bp = tools.create_asset(bp_name, BPDIR, unreal.Blueprint, fac)
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    done = False
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        d = lib.get_data(h)
        if str(lib.get_variable_name(d)) == "Leaf":
            comp = lib.get_object_for_blueprint(d, bp)
            comp.set_editor_property("static_mesh", mesh)
            done = True
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    leaf = cdo.get_editor_property("leaf") if done else None
    say("%s made, leaf set %s, reads back %s" % (bp_name, done, leaf.get_editor_property("static_mesh").get_name()
                                                 if leaf and leaf.get_editor_property("static_mesh") else None))
say("DONE")
