"""Headless, read-only: eye-level captures of Lvl_06_HQ's office pass (office_hq_ue.py), to check it without the editor.
Opens the map, adds a camera and a shadowless point light at it (inside, the sun doesn't reach and the sky light isn't
captured: LESSONS, Shells), shoots, and never saves. Writes Saved/LevelGen/office_hq_shots/<name>.png.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\office_hq_shots_ue.py -Render"""
import math
import os

import unreal

OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "LevelGen", "office_hq_shots")
os.makedirs(OUT, exist_ok=True)
STOREY = 380.0
# name, sheet, from (m), to (m)
SHOTS = [("4_his_office", 4, (32.5, 48.5), (23, 36)), ("4_reception_lounge", 4, (46.5, 31.8), (36, 46)),
         ("4_boardroom", 4, (59.5, 48.5), (50, 33)), ("4_assistants", 4, (66.5, 48.5), (63, 32)),
         ("3_campaign_floor", 3, (59, 48.5), (25, 32)), ("3_print_room", 3, (61.8, 48.5), (66, 32)),
         ("2_meeting", 2, (39, 39), (31, 32)), ("2_function_hall", 2, (47, 48.5), (22, 42)),
         ("2_press_room", 2, (49, 49), (66, 42)), ("2_pantry", 2, (59, 39.2), (67, 32)),
         ("1_east_offices", 1, (61, 49), (66, 32)), ("1_west_offices", 1, (27, 49), (21, 32)),
         ("0_lobby", 0, (44, 49.2), (44, 30)), ("0_security", 0, (31.5, 49), (20.5, 41)),
         ("0_mail_room", 0, (31.5, 31.5), (20.5, 38)), ("0_canteen", 0, (56.8, 49.2), (67, 43)),
         ("-1_car_park", -1, (20, 52), (60, 24))]

unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncTextureCompilation 0")
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncStaticMeshCompilation 0")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/ThirdPerson/Lvl_06_HQ")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

# compile every material the level uses, so the captures don't show the default material
mats = set()
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        for m in c.get_materials():
            if m:
                mats.add(m)
for m in mats:
    try:
        unreal.MaterialEditingLibrary.get_statistics(m)
    except Exception:  # noqa: BLE001
        pass
unreal.SystemLibrary.execute_console_command(world, "Editor.AsyncTextureCompilationFinishAll")
unreal.log_warning("[SHOTS] %d materials compiled" % len(mats))

rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cam = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
c = cam.capture_component2d
c.set_editor_property("texture_target", rt)
c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property("fov_angle", 80.0)
pp = c.get_editor_property("post_process_settings")
pp.set_editor_property("override_auto_exposure_method", True)
pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property("override_auto_exposure_bias", True)
pp.set_editor_property("auto_exposure_bias", 5.5)
c.set_editor_property("post_process_settings", pp)
c.set_editor_property("post_process_blend_weight", 1.0)


def lamp(loc):
    a = eas.spawn_actor_from_class(unreal.PointLight, loc)
    lc = a.point_light_component
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity", 60000.0)
    lc.set_editor_property("attenuation_radius", 4500.0)
    lc.set_editor_property("cast_shadows", False)
    return a


for name, f, frm, to in SHOTS:
    z = f * STOREY + 170.0
    loc = unreal.Vector(frm[0] * 100, frm[1] * 100, z)
    tgt = unreal.Vector(to[0] * 100, to[1] * 100, f * STOREY + 80.0)
    lights = [lamp(loc), lamp(unreal.Vector((loc.x + tgt.x) / 2, (loc.y + tgt.y) / 2, f * STOREY + 300.0))]
    cam.set_actor_location_and_rotation(loc, unreal.MathLibrary.find_look_at_rotation(loc, tgt), False, False)
    for _ in range(2):              # the first capture after a jump can have stale occlusion (LESSONS)
        for _ in range(3):
            c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, OUT, name + ".png")
    for a in lights:
        a.destroy_actor()
    unreal.log_warning("[SHOTS] %s" % name)
unreal.log_warning("[SHOTS] done (map not saved)")
