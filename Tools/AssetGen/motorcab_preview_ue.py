"""Headless with -Render. Renders SM_Motorcab in every variant in a throwaway map (nothing in it is saved) to
Saved/AssetGen/preview/motorcab/ue_<shot>.png, then the nose text close up (NOSE_SHOTS, with set BodyNumber/Town).
MOTORCAB_SHOTS=<prefix> renders only the shots whose name starts with it. Also gives SM_Motorcab its LODs if it has only one (that needs
rendering, so motorcab_import_ue.py can't) and saves the mesh.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\motorcab_preview_ue.py -Render"""
import math
import os

import unreal

ROOT = "/Game/ThirdPerson/Vehicles/Motorcab"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "preview", "motorcab")
EXPOSURE = 10.0
LODS = [(1.0, 1.0), (0.5, 0.35), (0.25, 0.15)]
SHOTS = [  # (file, cab variant, bike variant, camera yaw around the cab, pitch, distance cm, fov)
    ("blue_front34", "Blue", "Red", 40, 12, 520, 45),
    ("numbered_front34", "Numbered", "Red", 40, 12, 520, 45),
    ("blue_rear34", "Blue", "Red", -140, 14, 520, 45),
    ("blue_left", "Blue", "Red", -95, 5, 520, 45),
    ("green", "Green", "Black", 40, 12, 520, 45),
    ("maroon", "Maroon", "Red", 40, 12, 520, 45),
    ("yellow", "Yellow", "Blue", 40, 12, 520, 45),
    ("white", "White", "Black", 40, 12, 520, 45),
    ("roof_top", "Blue", "Red", 180, 70, 420, 45),
    ("green_nose", "Green", "Black", 15, 8, 280, 40),
    ("white_nose", "White", "Black", 15, 8, 280, 40),
]
# Nose text: (file, cab variant, bike variant, yaw, pitch, distance, fov, BodyNumber, Town), aimed at the sidecar's
# nose. 0 = picked from the position, -1 = off.
NOSE_TARGET = unreal.Vector(40, 20, 65)
NOSE_SHOTS = [
    ("text_numbered", "Numbered", "Red", 10, 5, 200, 35, 0, 0),
    ("text_blue_0953", "Blue", "Red", 10, 5, 200, 35, 953, 1),
    ("text_blue_auto", "Blue", "Red", 10, 5, 200, 35, 0, 0),
    ("text_white_4127", "White", "Black", 10, 5, 200, 35, 4127, 1),
    ("text_yellow_noTown", "Yellow", "Blue", 10, 5, 200, 35, 2286, -1),
    ("text_green_front34", "Green", "Black", 40, 12, 520, 45, 718, 1),
]
# The spoke wheels, side on (file, cab, bike, yaw, pitch, distance, fov, target): the gaps should show what's behind.
WHEEL_SHOTS = [
    ("wheel_sidecar", "Blue", "Red", 90, 5, 170, 40, unreal.Vector(-67, 69, 26)),
    ("wheel_bike", "Blue", "Red", -90, 5, 400, 45, unreal.Vector(8, -42, 40)),
    ("wheel_front34", "Blue", "Red", -50, 10, 300, 40, unreal.Vector(80, -42, 33)),
    ("wheel_bike_front_inner", "Blue", "Red", 50, 10, 230, 40, unreal.Vector(80, -42, 33)),
    ("wheel_bike_rear_inner", "Blue", "Red", 160, 10, 230, 40, unreal.Vector(-64, -42, 33)),
    ("wheel_sidecar_inner", "Blue", "Red", -150, 15, 230, 40, unreal.Vector(-67, 69, 26)),
]


def say(msg):
    unreal.log_warning("[MOTORCAB] " + msg)


os.makedirs(OUT, exist_ok=True)
# Before anything loads a texture (the mesh pulls in its instances' textures): a commandlet never ticks, so a texture
# that starts compiling asynchronously stays an empty placeholder ("contains no miplevels") for the whole run.
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncTextureCompilation 0")
mesh = unreal.load_asset(ROOT + "/SM_Motorcab")
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
if mesh.get_num_lods() == 1:
    o = unreal.StaticMeshReductionOptions()
    o.set_editor_property("auto_compute_lod_screen_size", False)
    rs = []
    for share, size in LODS:
        r = unreal.StaticMeshReductionSettings()
        r.set_editor_property("percent_triangles", share)
        r.set_editor_property("screen_size", size)
        rs.append(r)
    o.set_editor_property("reduction_settings", rs)
    n = sms.set_lods(mesh, o) if sms else unreal.EditorStaticMeshLibrary.set_lods(mesh, o)
    say("set_lods -> %s" % n)
    if n < 0:   # it refuses in a commandlet; the engine's LargeProp LOD group builds reduced LODs instead
        try:
            mesh.set_lod_group("LargeProp", True)
            say("LOD group LargeProp set")
        except Exception as e:
            say("set_lod_group failed: %s" % e)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
lib = sms or unreal.EditorStaticMeshLibrary
say("LODs %d, verts %s" % (mesh.get_num_lods(), [lib.get_number_verts(mesh, i) for i in range(mesh.get_num_lods())]))

unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ell = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in unreal.EditorAssetLibrary.list_assets(ROOT + "/Textures", recursive=False):
    unreal.load_asset(a).set_editor_property("never_stream", True)
# get_statistics compiles synchronously; each instance too, as the bike's UseEmissive is its own permutation and the
# capture otherwise catches them still compiling (default material)
for a in unreal.EditorAssetLibrary.list_assets(ROOT + "/Materials", recursive=False):
    unreal.MaterialEditingLibrary.get_statistics(unreal.load_asset(a))


def light(pitch, yaw, intensity):
    a = ell.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.Rotator(0, pitch, yaw))
    c = a.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity", intensity)


light(-45, -130, 6.0)
light(-20, 60, 2.5)
light(-25, -40, 2.0)
light(-80, 0, 1.5)
floor = ell.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -5))
floor.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)   # static, unbuilt: renders black
floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
floor.set_actor_scale3d(unreal.Vector(60, 60, 0.1))
for cube in ("/Engine/MapTemplates/Sky/DaylightAmbientCubemap", "/Engine/MapTemplates/Sky/SunsetAmbientCubemap"):
    cm = unreal.load_asset(cube)
    if cm:   # some fill, so the shade side isn't black
        sky = ell.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
        sc = sky.get_component_by_class(unreal.SkyLightComponent)
        sc.set_mobility(unreal.ComponentMobility.MOVABLE)
        sc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
        sc.set_editor_property("cubemap", cm)
        sc.set_editor_property("intensity", 1.0)
        sc.recapture_sky()
        say("sky light from %s" % cube)
        break

cab = ell.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
cc = cab.static_mesh_component
cc.set_mobility(unreal.ComponentMobility.MOVABLE)
cc.set_static_mesh(mesh)
cc.set_editor_property("forced_lod_model", 1)   # LOD0 always

rt = unreal.RenderingLibrary.create_render_target2d(world, 1000, 750, unreal.TextureRenderTargetFormat.RTF_RGBA8)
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

only = os.environ.get("MOTORCAB_SHOTS", "")   # e.g. "text" renders only the shots whose name starts with it
shots = [s + (unreal.Vector(0, 0, 80),) for s in SHOTS] + \
    [s[:7] + (NOSE_TARGET if s[3] < 30 else unreal.Vector(0, 0, 80), s[7], s[8]) for s in NOSE_SHOTS] + \
    [s + (0, 0) for s in WHEEL_SHOTS]
for shot in shots:
    name, cab_v, bike_v, yaw, pitch, dist, fov = shot[:7]
    if only and not name.startswith(only):
        continue
    target = shot[7]
    number, town = (shot[8], shot[9]) if len(shot) == 10 else (0, 0)
    cc.set_custom_primitive_data_float(0, number)
    cc.set_custom_primitive_data_float(1, town)
    cc.set_material(0, unreal.load_asset(ROOT + "/Materials/MI_Motorcab_Bike_" + bike_v))
    cc.set_material(1, unreal.load_asset(ROOT + "/Materials/MI_Motorcab_Cab_" + cab_v))   # 2, 3: the spokes, as set
    y, p = math.radians(yaw), math.radians(pitch)
    loc = unreal.Vector(target.x + dist * math.cos(p) * math.cos(y), target.y + dist * math.cos(p) * math.sin(y),
                        target.z + dist * math.sin(p))
    cam.set_actor_location_and_rotation(loc, unreal.Rotator(0, -pitch, yaw + 180), False, False)
    c.set_editor_property("fov_angle", fov)
    for _ in range(4):
        c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, OUT, "ue_%s.png" % name)
    say("ue_%s.png" % name)
