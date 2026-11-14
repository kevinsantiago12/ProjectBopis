"""Headless, edits Lvl_01_Slum (2026-11-13): removes one of the two street lamps that stood on one spot (Lamp_M28h5_E1_0_0, Static, and
Lamp_M28h5_E1_0_1, Stationary; found in the fixture swap), on the user's say: "Yes, remove one". Keeps the Stationary one (it lights
moving characters, not just the bake). Only with the map closed in the open editor (a headless save of a map the editor holds fails).

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\lamp_unstack_ue.py"""
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
DROP, KEEP = "Lamp_M28h5_E1_0_0", "Lamp_M28h5_E1_0_1"


def say(msg):
    unreal.log_warning("[UNSTACK] " + msg)


try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    found = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if a.get_actor_label() in (DROP, KEEP) and a.get_class().get_name().startswith("BP_Light_StreetLamp"):
            found.setdefault(a.get_actor_label(), []).append(a)
    if sorted(found) != sorted([DROP, KEEP]) or any(len(v) != 1 for v in found.values()):
        say("ABORT: found %s" % {k: len(v) for k, v in found.items()})
    else:
        d, k = found[DROP][0], found[KEEP][0]
        md = str(d.get_component_by_class(unreal.SpotLightComponent).get_editor_property("mobility"))
        mk = str(k.get_component_by_class(unreal.SpotLightComponent).get_editor_property("mobility"))
        gap = (d.get_actor_location() - k.get_actor_location()).length()
        say("%s %s, %s %s, %.1f cm apart" % (DROP, md, KEEP, mk, gap))
        if "STATIC" not in md or "STATIONARY" not in mk or gap > 1.0:
            say("ABORT: not the stacked pair expected")
        else:
            d.destroy_actor()
            ok = unreal.EditorLoadingAndSavingUtils.save_map(world, MAP)
            left = [a.get_actor_label() for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor) if a.get_actor_label() in (DROP, KEEP)]
            say("removed %s; saved %s; left %s" % (DROP, ok, left))
except Exception:
    say("ERROR " + traceback.format_exc())
