"""Headless check (2026-12-04) of BP_FoldingDoor's fold logic in a throwaway map (nothing saved): for several widths
and open amounts, the panel count, the span the panels reach, and where the handle sits.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\foldingdoor_test_ue.py"""
import traceback
import unreal


def say(msg):
    unreal.log_warning("[FOLDTEST] " + msg)


try:
    unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/ThirdPerson/Doors/FoldingDoor/BP_FoldingDoor")
    for width in (240.0, 300.0):
        for amt in (0.0, 0.5, 1.0):
            a = unreal.EditorLevelLibrary.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0))
            a.set_editor_property("Width", width); a.set_editor_property("OpenAmount", amt)
            a.call_method("UpdateFold")
            comps = {c.get_name(): c for c in a.get_components_by_class(unreal.SceneComponent)}
            p = comps["Panels"]
            n = p.get_instance_count()
            xs = [p.get_instance_transform(i, False).translation.x for i in range(n)]
            ys = [p.get_instance_transform(i, False).translation.y for i in range(n)]
            yaws = [round(p.get_instance_transform(i, False).rotation.rotator().yaw, 1) for i in range(min(n, 3))]
            say("width %.0f open %.1f: %d panels, hinges x %.1f..%.1f, y %.1f..%.1f, yaw %s, handle x %.1f, track scale %.2f" % (
                width, amt, n, min(xs), max(xs), min(ys), max(ys), yaws,
                comps["Handle"].get_editor_property("relative_location").x,
                comps["Track"].get_editor_property("relative_scale3d").x))
            a.destroy_actor()
except Exception:
    say("ERROR " + traceback.format_exc())
