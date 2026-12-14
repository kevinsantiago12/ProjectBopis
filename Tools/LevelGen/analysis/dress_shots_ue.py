"""Headless, read-only: captures of Lvl_02_Restaurant after dress_shell_ue.py, to check the dressing without the editor
(2026-12-14). Opens the map, shoots from the route's outdoor stretches at eye height, and never saves.
Writes Saved/LinearRestaurant/captures/<name>.png.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\dress_shots_ue.py -Render
DRESS_SHOTS=name,name limits the run; DRESS_BIAS sets the exposure bias (default 10.5: the shell's sun is 8 lux)."""
import os

import unreal

MAP = "/Game/ThirdPerson/Lvl_02_Restaurant"
OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "LinearRestaurant", "captures")
os.makedirs(OUT, exist_ok=True)
ONLY = [s for s in os.environ.get("DRESS_SHOTS", "").split(",") if s]
BIAS = float(os.environ.get("DRESS_BIAS", "10.5"))
# name, from (layout m, eye z cm), to (layout m, z cm). The shell's frame: X = lx * 100, Y = ly * 100.
SHOTS = [
    ("01_street_start", (3.0, 70.0, 170), (30.0, 69.0, 200)),
    ("02_street_restaurant", (37.5, 72.6, 170), (36.0, 60.0, 250)),
    ("03_street_east", (49.5, 70.0, 170), (20.0, 69.5, 220)),
    ("04_service_lane", (40.0, 48.0, 170), (52.0, 46.0, 170)),
    ("05_courtyard", (49.0, 50.0, 170), (55.5, 39.5, 220)),
    ("06_back_yard", (62.0, 25.2, 170), (48.5, 23.5, 180)),
    ("07_alley_first", (47.0, 23.3, 170), (33.0, 23.6, 220)),
    ("08_alley_south", (30.75, 22.2, 170), (30.75, 37.0, 220)),
    ("09_alley_long", (28.0, 35.25, 170), (15.0, 35.25, 200)),
    ("10_alley_north", (12.75, 37.0, 170), (12.75, 21.0, 230)),
    ("11_half_court", (8.6, 21.6, 170), (18.5, 13.0, 230)),
    ("12_alley_east", (20.0, 14.25, 170), (33.0, 14.5, 200)),
    ("13_workshop_roof", (58.0, 38.0, 520), (71.5, 28.0, 560)),
    ("14_side_lane", (68.2, 20.0, 170), (68.2, 6.5, 200)),
    ("15_aerial", (40.0, 96.0, 5200), (40.0, 40.0, 0)),
    ("16_aerial_alleys", (-12.0, 46.0, 3000), (26.0, 24.0, 0)),
]

unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncTextureCompilation 0")
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncStaticMeshCompilation 0")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level(MAP)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

mats = set()
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        for m in c.get_materials():
            if m:
                mats.add(m)
    if isinstance(a, unreal.DecalActor) and a.decal.get_decal_material():
        mats.add(a.decal.get_decal_material())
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
c.set_editor_property("fov_angle", 85.0)
pp = c.get_editor_property("post_process_settings")
pp.set_editor_property("override_auto_exposure_method", True)
pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property("override_auto_exposure_bias", True)
pp.set_editor_property("auto_exposure_bias", BIAS)
c.set_editor_property("post_process_settings", pp)
c.set_editor_property("post_process_blend_weight", 1.0)

# The sky light isn't captured headless (LESSONS, Shells), so shade comes out black: two shadowless fill suns, for the captures
# only (the map isn't saved), so what stands in shade can be checked.
for _yaw, _pitch, _k in ((215.0, -50.0, 2.2), (125.0, -35.0, 1.4)):
    _f = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 4000), unreal.Rotator(roll=0.0, pitch=_pitch, yaw=_yaw))
    _lc = _f.light_component
    _lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    _lc.set_editor_property("intensity", _k)
    _lc.set_editor_property("cast_shadows", False)

for name, frm, to in SHOTS:
    if ONLY and name not in ONLY:
        continue
    loc = unreal.Vector(frm[0] * 100.0, frm[1] * 100.0, frm[2])
    tgt = unreal.Vector(to[0] * 100.0, to[1] * 100.0, to[2])
    cam.set_actor_location_and_rotation(loc, unreal.MathLibrary.find_look_at_rotation(loc, tgt), False, False)
    for _ in range(6):              # the first capture after a jump can have stale occlusion (LESSONS)
        c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, OUT, name + ".png")
    unreal.log_warning("[SHOTS] %s" % name)
unreal.log_warning("[SHOTS] done (map not saved)")
