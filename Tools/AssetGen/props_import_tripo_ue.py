"""Headless, new assets only: Tripo props after their Blender game-ready pass (ArtSource/3d Models/<Folder>/, built by
prop_stage1.py + prop_stage2.py) into /Game/ThirdPerson/Props/<Folder>/ as SM_ + Textures/T_*_D/_N/_ORM + Materials/M_
(opaque, ORM wired, the listed surface). Existing assets are kept, so adding a row to PROPS and re-running imports only it.
Collision and lower LODs are made afterwards in the open editor through the bridge (StaticMeshTools.generate_convex_collisions
and generate_lods): the headless collision calls don't work in the commandlet. Nanite stays off (project has it disabled).
Hand edits after import (2026-12-04, through the bridge): M_GasStove roughness = Lerp(ORM.G, 1, scalar param "Dullness" = 0.3)
to take the edge off Tripo's mirror chrome; T_GasStove_N was replaced with the branding-free map (paint_out_branding.py
runs on both _D and _N before import).
Later the same day SM_GasStove and its three textures were replaced, under the same names, by Tripo's retopologized stove
(ArtSource/3d Models/GasStove/Retopo/, imported by stove_swap_import_ue.py and swapped in through the bridge). M_GasStove and
its Dullness were kept. This script's GasStove row would now import the old files: leave the existing assets in place.
A row may carry a 4th item, extras: "meshes" = more SM_<name><suffix>.fbx sharing the prop's material (taho bucket lids),
"sockets" = (name, (x, y, z) cm, (pitch, yaw, roll) deg) added to the main mesh when it's first imported. Taho buckets: each
lid shares its body's pivot, so the closed bucket is both at one transform (socket "Lid"); "LidHang" is the lid hung by its
wire eye on the body's wall hook (pose worked out in ArtSource/3d Models/TahoBuckets/scripts/taho_finish.py).
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\props_import_tripo_ue.py   (not tripo_...: a name starting with t breaks the runner)"""
import os
import traceback

import unreal

ART = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models")
ROOT = "/Game/ThirdPerson/Props"
PHYS = "/Game/ImpactsVFXVol1/Materials/Physical_Materials/"
# folder in ArtSource and Content, base name (SM_<name>, T_<name>), surface
PROPS = [
    ("GasStove", "GasStove", "Metal"),
    ("FishballCart", "FishballCart", "Metal"),
    ("TahoBuckets", "TahoBucketBig", "Metal", {"meshes": ["_Lid"], "sockets": [
        ("Lid", (0, 0, 0), (0, 0, 0)), ("LidHang", (-16.46, 0, 12.77), (-90, 0, 0))]}),
    ("TahoBuckets", "TahoBucketSmall", "Metal", {"meshes": ["_Lid"], "sockets": [
        ("Lid", (0, 0, 0), (0, 0, 0)), ("LidHang", (-9.64, 0, 7.60), (-90, 0, 0))]}),
    # first prop made end to end through Tools/AssetGen/Tripo.ps1 (text, then lowpoly 3000 quads), game-ready pass by
    # ArtSource/3d Models/retopo_pass.py (45 cm tall). Faces +X.
    ("SantoNino", "SantoNino", "Plaster"),
    # 2002 office set (2026-12-05, "use tripo3d, remake the monitor pc and keyboard"): text, then lowpoly 1500 / 1000 / 1500
    # quads, retopo_pass.py with yaw -90 (Tripo put the fronts on +X), then PCTower/office_tripo_fix.py (metal off, tower
    # recoloured to the monitor's beige). Fronts face +Y. Replace the ClaudeMade OfficeTech versions of the same names.
    # Since replaced by the Blender-fixed meshes (PCTower/pcset_geo_fix.py, then Tools/AssetGen/pcset_reimport_ue.py, which
    # adds their hulls): these rows keep existing assets, so leave those in place rather than re-importing from here.
    ("CRTMonitor", "CRTMonitor", "Electronics"),
    ("PCTower", "PCTower", "Electronics"),
    ("Keyboard", "Keyboard", "Plastic"),
]
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary


def say(msg):
    unreal.log_warning("[TRIPO] " + msg)


def import_file(src, folder, name, options=None):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", src)
    task.set_editor_property("destination_path", folder)
    task.set_editor_property("destination_name", name)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", False)
    task.set_editor_property("replace_existing", False)
    if options:
        task.set_editor_property("options", options)
    tools.import_asset_tasks([task])
    return unreal.load_asset(folder + "/" + name)


def do_prop(folder, name, surface, extras=None):
    extras = extras or {}
    src = os.path.join(ART, folder)
    dest = ROOT + "/" + folder
    for f in (dest, dest + "/Textures", dest + "/Materials"):
        if not eal.does_directory_exist(f):
            eal.make_directory(f)
    tex = {}
    for suffix in ("D", "N", "ORM"):
        tname = "T_%s_%s" % (name, suffix)
        path = dest + "/Textures/" + tname
        if eal.does_asset_exist(path):
            tex[suffix] = unreal.load_asset(path); say(tname + " exists, kept"); continue
        t = import_file(os.path.join(src, tname + ".png"), dest + "/Textures", tname)
        if suffix == "N":
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            t.set_editor_property("srgb", False)
            t.set_editor_property("flip_green_channel", False)       # baked in DirectX convention already
        elif suffix == "ORM":
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
            t.set_editor_property("srgb", False)
        else:
            t.set_editor_property("srgb", True)
        eal.save_loaded_asset(t)
        tex[suffix] = t
        say(tname + " imported")

    mpath = dest + "/Materials/M_" + name
    if eal.does_asset_exist(mpath):
        mat = unreal.load_asset(mpath); say("M_%s exists, kept" % name)
    else:
        mat = tools.create_asset("M_" + name, dest + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
        mat.set_editor_property("phys_material", unreal.load_asset(PHYS + surface))
        d = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -500, -200)
        d.set_editor_property("texture", tex["D"])
        mel.connect_material_property(d, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
        n = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -500, 100)
        n.set_editor_property("texture", tex["N"])
        n.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        mel.connect_material_property(n, "RGB", unreal.MaterialProperty.MP_NORMAL)
        o = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -500, 400)
        o.set_editor_property("texture", tex["ORM"])
        o.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
        mel.connect_material_property(o, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
        mel.connect_material_property(o, "G", unreal.MaterialProperty.MP_ROUGHNESS)
        mel.connect_material_property(o, "B", unreal.MaterialProperty.MP_METALLIC)
        mel.recompile_material(mat)
        eal.save_loaded_asset(mat)
        say("M_%s made (%s)" % (name, surface))

    def import_mesh(mname):
        spath = dest + "/SM_" + mname
        if eal.does_asset_exist(spath):
            say("SM_%s exists, kept" % mname); return unreal.load_asset(spath), False
        ui = unreal.FbxImportUI()
        ui.set_editor_property("import_mesh", True)
        ui.set_editor_property("import_as_skeletal", False)
        ui.set_editor_property("import_materials", False)
        ui.set_editor_property("import_textures", False)
        sd = ui.get_editor_property("static_mesh_import_data")
        sd.set_editor_property("combine_meshes", True)
        sd.set_editor_property("auto_generate_collision", False)
        sd.set_editor_property("generate_lightmap_u_vs", True)
        sd.set_editor_property("import_uniform_scale", 1.0)
        try:
            sd.set_editor_property("build_nanite", False)
        except Exception:
            pass
        mesh = import_file(os.path.join(src, "SM_%s.fbx" % mname), dest, "SM_" + mname, ui)
        mesh.set_material(0, mat)
        mesh.set_editor_property("light_map_resolution", 64)
        eal.save_loaded_asset(mesh)
        say("SM_%s imported" % mname)
        return mesh, True

    def report(mesh, mname):
        b = mesh.get_bounding_box()
        say("SM_%s bounds min %s max %s cm, tris %d, slots %s, sockets %s" % (
            mname, [round(v, 1) for v in (b.min.x, b.min.y, b.min.z)], [round(v, 1) for v in (b.max.x, b.max.y, b.max.z)],
            mesh.get_num_triangles(0), [s.material_interface.get_name() if s.material_interface else None for s in mesh.static_materials],
            [s for s in ("Lid", "LidHang") if mesh.find_socket(s)]))

    mesh, new = import_mesh(name)
    if new and extras.get("sockets"):
        for sname, loc, rot in extras["sockets"]:
            s = unreal.StaticMeshSocket(mesh)
            s.set_editor_property("socket_name", sname)
            s.set_editor_property("relative_location", unreal.Vector(*loc))
            s.set_editor_property("relative_rotation", unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]))
            mesh.add_socket(s)
        eal.save_loaded_asset(mesh)
    report(mesh, name)
    for suffix in extras.get("meshes", []):
        m2, _ = import_mesh(name + suffix)
        report(m2, name + suffix)


for row in PROPS:
    try:
        do_prop(*row)
    except Exception:
        say("ERROR %s %s" % (row[0], traceback.format_exc()))
