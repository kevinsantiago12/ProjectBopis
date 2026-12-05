"""Headless, editor closed: replaces the Tripo PC set with the Blender-fixed versions (2026-12-05, "the tripo has a bunch of
deformities, can you fix those in blender?" / "only for the PC set"). Same asset paths, so placed copies keep working.
  SM_CRTMonitor, SM_PCTower, SM_Keyboard  <- ArtSource/3d Models/<Name>/SM_<Name>_ue.fbx (pcset_geo_fix.py, then pcset_ucx.py
                                             adds a 32-vert UCX hull, since the commandlet can't make hulls)
  T_PCTower_*, T_CRTMonitor_*, T_Keyboard_* <- ArtSource/3d Models/<Name>/ (the tower's front-panel plate, the monitor's
                                             flat buttons and the keyboard's keycaps are painted into free corners of their atlases)
Each mesh keeps its material; LODs 50 / 25 % are set here.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\pcset_reimport_ue.py"""
import os
import traceback

import unreal

ART = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models")
ROOT = "/Game/ThirdPerson/Props"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def say(msg):
    unreal.log_warning("[PCSET] " + msg)


def import_file(src, folder, name, options=None):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", src)
    task.set_editor_property("destination_path", folder)
    task.set_editor_property("destination_name", name)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", False)
    task.set_editor_property("replace_existing", True)
    if options:
        task.set_editor_property("options", options)
    tools.import_asset_tasks([task])
    return unreal.load_asset(folder + "/" + name)


def textures(name):
    folder = ROOT + "/" + name + "/Textures"
    for s in ("D", "N", "ORM"):
        n = "T_%s_%s" % (name, s)
        t = import_file(os.path.join(ART, name, n + ".png"), folder, n)
        if s == "N":
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            t.set_editor_property("srgb", False)
            t.set_editor_property("flip_green_channel", False)
        elif s == "ORM":
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
            t.set_editor_property("srgb", False)
        else:
            t.set_editor_property("srgb", True)
        eal.save_loaded_asset(t, False)
        say(n + " replaced")


def mesh(name):
    folder = ROOT + "/" + name
    path = folder + "/SM_" + name
    mat = unreal.load_asset(path).get_material(0)
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    sd = ui.get_editor_property("static_mesh_import_data")
    sd.set_editor_property("combine_meshes", True)
    sd.set_editor_property("auto_generate_collision", True)          # keeps the UCX hull (UE 5.8 drops it otherwise)
    sd.set_editor_property("generate_lightmap_u_vs", True)
    sd.set_editor_property("import_uniform_scale", 1.0)
    try:
        sd.set_editor_property("build_nanite", False)
    except Exception:
        pass
    m = import_file(os.path.join(ART, name, "SM_%s_ue.fbx" % name), folder, "SM_" + name, ui)
    m.set_material(0, mat)
    m.set_editor_property("light_map_resolution", 64)
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem) or unreal.EditorStaticMeshLibrary  # no subsystem in the commandlet
    opts = unreal.EditorScriptingMeshReductionOptions() if sms is unreal.EditorStaticMeshLibrary else unreal.StaticMeshReductionOptions()
    opts.set_editor_property("auto_compute_lod_screen_size", True)
    lods = []
    for pct in (1.0, 0.5, 0.25):
        s = unreal.EditorScriptingMeshReductionSettings() if sms is unreal.EditorStaticMeshLibrary else unreal.StaticMeshReductionSettings()
        s.set_editor_property("percent_triangles", pct)
        lods.append(s)
    opts.set_editor_property("reduction_settings", lods)
    try:
        sms.set_lods(m, opts)
    except Exception:
        say("LODs failed for %s: %s" % (name, traceback.format_exc()))
    eal.save_loaded_asset(m, False)
    b = m.get_bounding_box()
    hulls = len(m.get_editor_property("body_setup").get_editor_property("agg_geom").get_editor_property("convex_elems"))
    say("SM_%s replaced: tris %s, hulls %d, material %s, size %s cm" % (
        name, [m.get_num_triangles(i) for i in range(m.get_num_lods())], hulls, m.get_material(0).get_name(),
        [round(v, 1) for v in (b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)]))


try:
    textures("PCTower"); textures("CRTMonitor"); textures("Keyboard")
except Exception:
    say("ERROR textures " + traceback.format_exc())
for n in ("CRTMonitor", "PCTower", "Keyboard"):
    try:
        mesh(n)
    except Exception:
        say("ERROR %s %s" % (n, traceback.format_exc()))
