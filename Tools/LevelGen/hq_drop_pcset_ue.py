"""One-off (2026-12-07). User: "remove the pc set from the project, I will buy an actual asset for that", then "Clear them" (the desks
in Lvl_06_HQ). Removes every actor in Lvl_06_HQ whose static mesh is one of the 2002 computer set (the Tripo CRT monitor, tower and
keyboard, the ClaudeMade mouse), saves the map, and touches nothing else. The desks stay, bare, until the bought set goes on them.
Headless, so the open editor keeps its own level:  .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\hq_drop_pcset_ue.py
(the editor must not have Lvl_06_HQ open). Logs [PCSET] lines."""
import unreal

MAP = "/Game/ThirdPerson/Lvl_06_HQ"
GONE = {"/Game/ThirdPerson/Props/CRTMonitor/SM_CRTMonitor", "/Game/ThirdPerson/Props/PCTower/SM_PCTower",
        "/Game/ThirdPerson/Props/Keyboard/SM_Keyboard", "/Game/ThirdPerson/Props/ClaudeMade/OfficeTech/SM_Mouse",
        "/Game/ThirdPerson/Props/ClaudeMade/OfficeTech/SM_CRTMonitor", "/Game/ThirdPerson/Props/ClaudeMade/OfficeTech/SM_PCTower",
        "/Game/ThirdPerson/Props/ClaudeMade/OfficeTech/SM_Keyboard"}


def say(m):
    unreal.log_warning("[PCSET] " + m)


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if not les.load_level(MAP):
    say("could not load " + MAP)
else:
    count, left = {}, 0
    for a in eas.get_all_level_actors():
        hit = None
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m = c.get_editor_property("static_mesh")
            if m and m.get_path_name().split(".")[0] in GONE:
                hit = m.get_name()
                break
        if hit:
            count[hit] = count.get(hit, 0) + 1
            a.destroy_actor()
    for a in eas.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m = c.get_editor_property("static_mesh")
            if m and m.get_path_name().split(".")[0] in GONE:
                left += 1
    say("removed %s, left %d" % (count, left))
    say("saved: %s" % les.save_current_level())
