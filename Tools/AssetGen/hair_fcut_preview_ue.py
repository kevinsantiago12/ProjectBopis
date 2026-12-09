"""Headless with -Render, saves nothing (a throwaway map). The Filipino cut on the CC male head, as the game draws it:
the head's skin with T_FilipinoCut_AO as its hair map (HairShadow_0, which the customizer sets from the row's
Baked Groom Map) and SK_FilipinoCut with MI_Hair_Long, a black-brown tint (FCUT_TINT=r,g,b: a light one shows
the shape against the black background; a backdrop mesh didn't render headless). FCUT_COMPARE=1 renders Side_Part_01 too.
To Saved/AssetGen/preview/hair/ue_<cut>_<lod>_<shot>.png.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\hair_fcut_preview_ue.py -Render"""
import math
import os

import unreal

OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "preview", "hair")
CC = "/Game/CharacterCustomizer/Characters/CCMH"
HEAD = CC + "/Meshes/CCMH_Head_Male"
CUTS = {"fcut": ("/Game/Characters/CC/Hair/FilipinoCut/SK_FilipinoCut", "/Game/Characters/CC/Hair/FilipinoCut/T_FilipinoCut_AO")}
if os.environ.get("FCUT_COMPARE") == "1":
    CUTS["sidepart"] = (CC + "/Hair/Hairstyles/Side_Part_01/Side_Part_01", CC + "/Hair/Hairstyles/Side_Part_01/T_SidePart_01_AO")
LODS = [int(x) for x in os.environ.get("FCUT_LODS", "0,2").split(",")]
TINT = unreal.LinearColor(*[float(x) for x in os.environ.get("FCUT_TINT", "0.035,0.024,0.017").split(",")], 1.0)
EXPOSURE = 10.0
SHOTS = [("front", 0, 2), ("q34", 40, 8), ("side", 90, 4), ("back34", 145, 12), ("back", 180, 6), ("top", 10, 62)]
DIST, FOV = 62.0, 30.0


def say(msg):
    unreal.log_warning("[FCUTPREV] " + msg)


def textures_of(mat, out):
    while mat is not None:
        if isinstance(mat, unreal.MaterialInstance):
            for t in mat.get_editor_property("texture_parameter_values"):
                v = t.get_editor_property("parameter_value")
                if v:
                    out.add(v)
            mat = mat.get_editor_property("parent")
        else:
            try:
                for v in unreal.MaterialEditingLibrary.get_used_textures(mat):
                    out.add(v)
            except Exception:
                pass
            mat = None


def set_mesh(comp, mesh):
    try:
        comp.set_skeletal_mesh_asset(mesh)
    except Exception:
        comp.set_skinned_asset_and_update(mesh)


def main():
    os.makedirs(OUT, exist_ok=True)
    for cvar in ("Editor.AsyncTextureCompilation 0", "Editor.AsyncSkeletalMeshCompilation 0", "Editor.AsyncStaticMeshCompilation 0", "r.VT.MaxUploadsPerFrame 1000"):
        unreal.SystemLibrary.execute_console_command(None, cvar)
    head = unreal.load_asset(HEAD)
    mats, texs = set(), set()
    for m in head.get_editor_property("materials"):
        if m.material_interface:
            mats.add(m.material_interface)
    hair_mi = unreal.load_asset(CC + "/Hair/Materials/MI_Hair_Long")
    mats.add(hair_mi)
    for mi in mats:
        textures_of(mi, texs)
    for _, (mp, tp) in CUTS.items():
        texs.add(unreal.load_asset(tp))
    for t in texs:
        try:
            t.set_editor_property("never_stream", True)
        except Exception:
            pass
    for mi in mats:
        unreal.MaterialEditingLibrary.get_statistics(mi)

    unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ell = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    def light(pitch, yaw, intensity):
        a = ell.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.Rotator(0, pitch, yaw))
        c = a.get_component_by_class(unreal.DirectionalLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_editor_property("intensity", intensity)

    light(-40, -150, 5.0)
    light(-15, 150, 2.0)
    light(-25, 0, 2.5)
    cm = unreal.load_asset("/Engine/MapTemplates/Sky/DaylightAmbientCubemap")
    if cm:
        sky = ell.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
        sc = sky.get_component_by_class(unreal.SkyLightComponent)
        sc.set_mobility(unreal.ComponentMobility.MOVABLE)
        sc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
        sc.set_editor_property("cubemap", cm)
        sc.set_editor_property("intensity", 1.0)
        sc.recapture_sky()

    # the face looks down +X (as in the expression renders)
    ha = ell.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, -90))
    hc = ha.skeletal_mesh_component
    set_mesh(hc, head)
    skin = unreal.MaterialInstanceDynamic.cast(hc.create_dynamic_material_instance(0)) if False else hc.create_dynamic_material_instance(0)
    xa = ell.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, -90))
    xc = xa.skeletal_mesh_component
    target = hc.get_socket_location("head")
    target = unreal.Vector(target.x, target.y, target.z + 8.0)

    rt = unreal.RenderingLibrary.create_render_target2d(world, 640, 640, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cam = ell.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
    c = cam.capture_component2d
    c.set_editor_property("texture_target", rt)
    c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    c.set_editor_property("fov_angle", FOV)
    pp = c.get_editor_property("post_process_settings")
    pp.set_editor_property("override_auto_exposure_method", True)
    pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    pp.set_editor_property("override_auto_exposure_bias", True)
    pp.set_editor_property("auto_exposure_bias", EXPOSURE)
    c.set_editor_property("post_process_settings", pp)
    c.set_editor_property("post_process_blend_weight", 1.0)

    for cut, (mp, tp) in CUTS.items():
        mesh = unreal.load_asset(mp)
        set_mesh(xc, mesh)
        for i in range(len(mesh.get_editor_property("materials"))):
            d = xc.create_dynamic_material_instance(i)
            d.set_vector_parameter_value("Hair Tint", TINT)
        skin.set_texture_parameter_value("HairShadow_0", unreal.load_asset(tp))
        for lod in LODS:
            hc.set_editor_property("forced_lod_model", 1)
            xc.set_editor_property("forced_lod_model", lod + 1)
            for shot, yaw, pitch in SHOTS:
                y, p = math.radians(yaw), math.radians(pitch)
                loc = unreal.Vector(target.x + DIST * math.cos(p) * math.cos(y), target.y + DIST * math.cos(p) * math.sin(y),
                                    target.z + DIST * math.sin(p))
                cam.set_actor_location_and_rotation(loc, unreal.Rotator(0, -pitch, yaw + 180), False, False)
                for _ in range(6):
                    c.capture_scene()
                unreal.RenderingLibrary.export_render_target(world, rt, OUT, "ue_%s_lod%d_%s.png" % (cut, lod, shot))
            say("%s lod%d rendered" % (cut, lod))
    say("done")


try:
    main()
except Exception:
    import traceback
    say("ERROR " + traceback.format_exc())
