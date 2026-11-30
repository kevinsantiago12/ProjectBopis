"""Headless. BP_Jeepney (/Game/ThirdPerson/Vehicles/Jeepney/BP_Jeepney): SM_Jeepney with the route lettered on either
side (user: "next I need text on either side for the route. Do it on the BP"; placement: "Cream window band").
- Components: DefaultSceneRoot > Body (SM_Jeepney) > RouteLeft, RouteRight (TextRender).
- The text sits on the cream band's long stripe (jeepney_uv_bl.py's LOD0, sampled: 15 cm tall from just behind the door,
  x -1.6 to 0 m, sloping down ~4 degrees to the front), centred on it, ROUTE_SIZE cm letters, dark, tilted with the stripe,
  ~2 cm off the panel (the band reaches 86.5 cm out; at 85.9 the text was inside it).
- The text is blank: route names are the user's to give (no invented places). On a placed jeepney, set Route (category
  Jeepney, instance editable, Text): the construction script puts it on RouteLeft and RouteRight. The variable and the
  construction script were added through the editor bridge (user: "I need to be able to just set it in blueprint, not in
  the material"; "Yes, use the bridge"), not by this script: a fresh build here would lack them.
New asset only (kept if it exists, so the editor can stay open); JEEPNEY_BP_UPDATE=1 sets the text components'
placement again in place (editor closed, or the Blueprint not open in it).
With JEEPNEY_BP_RENDER=1 and -Render: a throwaway map, the Blueprint placed, ROUTE_SAMPLE put on both sides in memory (nothing saved), to
Saved/AssetGen/preview/jeepney/ue_route_<left|right>.png.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\jeepney_bp_ue.py [-Render]"""
import math
import os
import sys

import unreal

ROOT = "/Game/ThirdPerson/Vehicles/Jeepney"
BP = ROOT + "/BP_Jeepney"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "preview", "jeepney")
ROUTE_SIZE = 9.0                          # cm: letter height (the stripe is 15)
ROUTE_COLOUR = unreal.Color(26, 28, 30, 255)   # sRGB: near-black lettering on cream
# side: (location cm, yaw): UE's -Y is the jeepney's left (the spare's side); the text faces out
STRIPE_X, STRIPE_Z, PANEL_Y, SLOPE_DEG = -80.0, 118.0, 88.0, 4.3   # the band is out to 86.5 cm: 85.9 hid the text
SIDES = {"RouteLeft": (unreal.Vector(STRIPE_X, -PANEL_Y, STRIPE_Z), -90.0, SLOPE_DEG),
         "RouteRight": (unreal.Vector(STRIPE_X, PANEL_Y, STRIPE_Z), 90.0, -SLOPE_DEG)}
ROUTE_SAMPLE = "ROUTE TEXT - SAMPLE"     # the check render only, never saved
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
render = os.environ.get("JEEPNEY_BP_RENDER") == "1"   # with RunUnreal.ps1 -Render (rendering on)


def say(msg):
    unreal.log_warning("[JEEPNEY] " + msg)


def add(bp, parent, cls, name):
    h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=parent, new_class=cls,
                                                                 blueprint_context=bp))
    if not fail.is_empty():
        raise RuntimeError("add %s: %s" % (name, fail))
    sds.rename_subobject(h, unreal.Text(name))
    return h, sdl.get_object(sdl.get_data(h))


def place(t, loc, yaw, roll):
    t.set_editor_property("world_size", ROUTE_SIZE)
    t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    t.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    t.set_editor_property("text_render_color", ROUTE_COLOUR)
    t.set_editor_property("relative_location", loc)
    t.set_editor_property("relative_rotation", unreal.Rotator(roll, 0.0, yaw))   # (roll, pitch, yaw)
    t.set_editor_property("cast_shadow", False)


def build():
    if eal.does_asset_exist(BP):
        bp = unreal.load_asset(BP)
        if os.environ.get("JEEPNEY_BP_UPDATE") != "1":
            say("BP_Jeepney exists, kept")
            return bp
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):   # in place: the components' placement again
            o = sdl.get_object(sdl.get_data(h))
            if isinstance(o, unreal.TextRenderComponent) and o.get_name().startswith(tuple(SIDES)):
                name = next(n for n in SIDES if o.get_name().startswith(n))
                place(o, *SIDES[name])
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp)
        say("BP_Jeepney updated in place")
        return bp
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.Actor)
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_Jeepney", ROOT, unreal.Blueprint, f)
    root = sds.k2_gather_subobject_data_for_blueprint(bp)[0]
    h_body, body = add(bp, root, unreal.StaticMeshComponent, "Body")
    body.set_editor_property("static_mesh", unreal.load_asset(ROOT + "/SM_Jeepney"))
    for name, (loc, yaw, roll) in SIDES.items():
        _, t = add(bp, h_body, unreal.TextRenderComponent, name)
        t.set_editor_property("text", unreal.Text(""))
        place(t, loc, yaw, roll)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    say("BP_Jeepney made: Body (SM_Jeepney), %s" % list(SIDES))
    return bp


unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncTextureCompilation 0")
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncStaticMeshCompilation 0")
bp = build()

if render:
    os.makedirs(OUT, exist_ok=True)
    unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ell = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    mesh = unreal.load_asset(ROOT + "/SM_Jeepney")
    for s in mesh.get_editor_property("static_materials"):   # full mips: a commandlet never streams them in
        mi = s.material_interface
        if isinstance(mi, unreal.MaterialInstance):
            for pv in mi.get_editor_property("texture_parameter_values") or []:
                if pv.parameter_value:
                    pv.parameter_value.set_editor_property("never_stream", True)
        unreal.MaterialEditingLibrary.get_statistics(mi)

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
    # the Route field (the construction script fills both sides), set on the class default in memory only
    unreal.get_default_object(bp.generated_class()).set_editor_property("Route", unreal.Text(ROUTE_SAMPLE))
    actor = ell.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0))
    for t in actor.get_components_by_class(unreal.TextRenderComponent):
        say("%s at %s rot %s text '%s' size %s" % (t.get_name(), t.get_world_location(), t.get_world_rotation(),
                                                  t.get_editor_property("text"), t.get_editor_property("world_size")))
    rt = unreal.RenderingLibrary.create_render_target2d(world, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cam = ell.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
    c = cam.capture_component2d
    c.set_editor_property("texture_target", rt)
    c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    pp = c.get_editor_property("post_process_settings")
    pp.set_editor_property("override_auto_exposure_method", True)
    pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    pp.set_editor_property("override_auto_exposure_bias", True)
    pp.set_editor_property("auto_exposure_bias", 10.0)
    c.set_editor_property("post_process_settings", pp)
    c.set_editor_property("post_process_blend_weight", 1.0)
    c.set_editor_property("fov_angle", 45)
    for name, yaw, dist in (("left", -90, 520), ("right", 90, 520), ("left_far", -70, 1100)):
        t = unreal.Vector(-40, 0, 120)
        y = math.radians(yaw)
        loc = unreal.Vector(t.x + dist * math.cos(y), t.y + dist * math.sin(y), t.z + 30)
        cam.set_actor_location_and_rotation(loc, unreal.MathLibrary.make_rot_from_x(t - loc), False, False)
        for _ in range(4):
            c.capture_scene()
        unreal.RenderingLibrary.export_render_target(world, rt, OUT, "ue_route_%s.png" % name)
    say("rendered ue_route_*.png")
