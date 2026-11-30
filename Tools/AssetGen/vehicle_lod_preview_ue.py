"""Headless with -Render, read-only: each car at LOD0-LOD3, one render per LOD from the same camera, at the distances a
player sees parked cars from. To Saved/AssetGen/preview/vehiclelod/<Car>_<dist>m_LOD<n>.png; vehicle_lod_sheet.ps1
puts each car's four side by side. Uses the paint instances the cars in Lvl_01_Slum use. Throwaway map, saves nothing.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\vehicle_lod_preview_ue.py -Render"""
import math
import os

import unreal

PACK = "/Game/VehicleVarietyPack/Meshes"
MATS = "/Game/ThirdPerson/Vehicles/VehiclePaint/Materials"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "preview", "vehiclelod")
CARS = {   # mesh: [(paint slot, instance)], as in Lvl_01_Slum for Volume 1
    "SM_Hatchback": [(0, "Hatchback/MI_Hatchback_Paint_Maroon")],
    "SM_Pickup": [(0, "Pickup/MI_Pickup_Paint_White")],
    "SM_SUV": [(2, "SUV/MI_SUV_Paint_Black")],
    # Volume 2: LODs generated in the editor (StaticMeshTools.generate_lods), checked here
    "/Game/VehicleVarietyVol2/Meshes/SM_Sedan_01a": [(0, "Sedan/MI_Sedan_Paint_Silver")],
    "/Game/VehicleVarietyVol2/Meshes/SM_SUV_01a": [(3, "SUV2/MI_SUV2_Body_Paint_White"),
                                                   (2, "SUV2/MI_SUV2_Trim_Paint_White")],
}
ONLY = [s for s in os.environ.get("VEHLOD_ONLY", "").split(",") if s]   # e.g. "SM_Sedan_01a,SM_SUV_01a"
DISTS = [float(d) for d in os.environ.get("VEHLOD_DISTS", "5,12").split(",")]   # metres, camera to car centre
FOV = 75.0
EXPOSURE = 10.0


def say(msg):
    unreal.log_warning("[VEHLODPREV] " + msg)


os.makedirs(OUT, exist_ok=True)
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncTextureCompilation 0")
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncStaticMeshCompilation 0")
unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ell = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def light(pitch, yaw, intensity):
    a = ell.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.Rotator(0, pitch, yaw))
    lc = a.get_component_by_class(unreal.DirectionalLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity", intensity)


light(-45, -130, 6.0)
light(-20, 60, 2.5)
light(-25, -40, 2.0)
light(-80, 0, 1.5)
sky = ell.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
sc = sky.get_component_by_class(unreal.SkyLightComponent)
sc.set_mobility(unreal.ComponentMobility.MOVABLE)
sc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
sc.set_editor_property("cubemap", unreal.load_asset("/Engine/MapTemplates/Sky/DaylightAmbientCubemap"))
sc.set_editor_property("intensity", 1.5)
sc.recapture_sky()
floor = ell.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
floor.set_actor_scale3d(unreal.Vector(60, 60, 1))

rt = unreal.RenderingLibrary.create_render_target2d(world, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cam = ell.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
c = cam.capture_component2d
c.set_editor_property("texture_target", rt)
c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
pp = c.get_editor_property("post_process_settings")
pp.set_editor_property("override_auto_exposure_method", True)
pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property("override_auto_exposure_bias", True)
pp.set_editor_property("auto_exposure_bias", EXPOSURE)
c.set_editor_property("post_process_settings", pp)
c.set_editor_property("post_process_blend_weight", 1.0)
c.set_editor_property("fov_angle", FOV)

tris = {}


def full_mips(m):   # a commandlet never streams textures in
    texs = list(unreal.MaterialEditingLibrary.get_material_used_textures(m) or [])
    while isinstance(m, unreal.MaterialInstance):
        texs += [p.parameter_value for p in m.get_editor_property("texture_parameter_values") or [] if p.parameter_value]
        m = m.get_editor_property("parent")
    for t in texs:
        t.set_editor_property("never_stream", True)


for mesh_name, paints in CARS.items():
    if ONLY and mesh_name.split("/")[-1] not in ONLY:
        continue
    mesh = unreal.load_asset(mesh_name if mesh_name.startswith("/Game/") else PACK + "/" + mesh_name)
    mesh_name = mesh.get_name()
    tris[mesh_name[3:]] = [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())]
    for s in mesh.get_editor_property("static_materials"):
        if s.material_interface:
            full_mips(s.material_interface)
    mis = [(slot, unreal.load_asset(MATS + "/" + rel)) for slot, rel in paints]
    for _, mi in mis:
        full_mips(mi)
        unreal.MaterialEditingLibrary.get_statistics(mi)
    b = mesh.get_bounding_box()
    say("%s: %d verts at LOD0" % (mesh_name, unreal.EditorStaticMeshLibrary.get_number_verts(mesh, 0)))
    a = ell.spawn_actor_from_class(unreal.StaticMeshActor,
                                   unreal.Vector(-(b.min.x + b.max.x) / 2, -(b.min.y + b.max.y) / 2, -b.min.z))
    smc = a.static_mesh_component
    smc.set_mobility(unreal.ComponentMobility.MOVABLE)
    smc.set_static_mesh(mesh)
    for slot, mi in mis:
        smc.set_material(slot, mi)
    centre = unreal.Vector(0, 0, (b.max.z - b.min.z) * 0.4)
    for dist in DISTS:
        y, p = math.radians(35), math.radians(12)   # front three-quarter, a little above eye level
        loc = unreal.Vector(centre.x + dist * 100 * math.cos(p) * math.cos(y),
                            centre.y + dist * 100 * math.cos(p) * math.sin(y), 170.0)
        look = centre - loc
        rot = unreal.MathLibrary.make_rot_from_x(look)
        cam.set_actor_location_and_rotation(loc, rot, False, False)
        for lod in range(min(4, mesh.get_num_lods())):
            smc.set_forced_lod_model(lod + 1)
            for _ in range(4):
                c.capture_scene()
            name = "%s_%dm_LOD%d.png" % (mesh_name[3:], int(dist), lod)
            unreal.RenderingLibrary.export_render_target(world, rt, OUT, name)
            say("%s  (%d tris)" % (name, mesh.get_num_triangles(lod)))
    ell.destroy_actor(a)

import json  # noqa: E402  (for vehicle_lod_sheet.ps1's labels)
old = {}
if os.path.exists(os.path.join(OUT, "tris.json")):
    old = json.load(open(os.path.join(OUT, "tris.json")))
old.update(tris)
json.dump(old, open(os.path.join(OUT, "tris.json"), "w"), indent=1)
