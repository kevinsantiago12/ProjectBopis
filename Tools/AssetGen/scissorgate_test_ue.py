"""Headless check (2026-12-04) of BP_ScissorGate's fold logic in a throwaway map (nothing saved): for several widths and
open amounts, bar and strap counts, bar spread, strap pitch and heights, latch and track.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\scissorgate_test_ue.py"""
import traceback
import unreal


def say(msg):
    unreal.log_warning("[GATETEST] " + msg)


try:
    unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/ThirdPerson/Doors/ScissorGate/BP_ScissorGate")
    for width in (240.0, 300.0):
        for amt in (0.0, 0.5, 1.0):
            a = unreal.EditorLevelLibrary.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0))
            a.set_editor_property("Width", width); a.set_editor_property("OpenAmount", amt)
            a.call_method("UpdateGate")
            c = {x.get_name(): x for x in a.get_components_by_class(unreal.SceneComponent)}
            b, s = c["Bars"], c["Straps"]
            bx = [b.get_instance_transform(i, False).translation.x for i in range(b.get_instance_count())]
            st = [s.get_instance_transform(i, False) for i in range(s.get_instance_count())]
            say("width %.0f open %.1f: %d bars x %.1f..%.1f | %d straps, pitch %.1f/%.1f, z %.1f..%.1f | latch x %.1f, track %.2f" % (
                width, amt, len(bx), min(bx), max(bx), len(st), st[0].rotation.rotator().pitch, st[1].rotation.rotator().pitch,
                min(t.translation.z for t in st), max(t.translation.z for t in st),
                c["Latch"].get_editor_property("relative_location").x, c["TrackTop"].get_editor_property("relative_scale3d").x))
            a.destroy_actor()
except Exception:
    say("ERROR " + traceback.format_exc())
