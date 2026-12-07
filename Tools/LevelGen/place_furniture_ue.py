"""Headless, edits Lvl_01_Slum (2026-12-07; user: "Im thinking more of populating the interior"): places the furniture in a plan from
Saved/LinearSlums/<FURN_PLAN> (written by an analysis/furnish_*.py) and removes the placeholders it names. Only with the map closed in
the editor. Static meshes go in as StaticMeshActors, Blueprints as their class. Pieces already there by label are skipped, so it can run
twice; a placeholder is removed only if its label and mesh both match (name a placed piece in "remove" too to move it). After placing, lists every other actor whose bounds overlap a
new piece (floors, walls and lights it should only touch show up too: read the numbers).

Run: $env:FURN_PLAN='furnish_h1_office.json'; .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\place_furniture_ue.py"""
import json
import os
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
PLAN = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", os.environ.get("FURN_PLAN", "furnish_h1_office.json"))


def say(msg):
    unreal.log_warning("[FURNISH] " + msg)


def box(a):
    c, e = a.get_actor_bounds(False)
    return [c.x - e.x, c.y - e.y, c.z - e.z], [c.x + e.x, c.y + e.y, c.z + e.z]


try:
    plan = json.load(open(PLAN))
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
    by_label = {}
    for a in actors:
        by_label.setdefault(a.get_actor_label(), []).append(a)
    removed = []
    for r in plan.get("remove", []):
        for a in by_label.get(r["label"], []):
            m = a.static_mesh_component.static_mesh if isinstance(a, unreal.StaticMeshActor) else None
            if m and m.get_name() == r["mesh"]:
                eas.destroy_actor(a)
                removed.append(r["label"])
        if r["label"] in removed:
            by_label.pop(r["label"], None)          # a piece being re-placed (removed, then in "add" again)
    new = []
    for p in plan["add"]:
        if p["label"] in by_label:
            say("skip %s (there)" % p["label"])
            continue
        asset = unreal.load_asset(p["asset"])
        loc = unreal.Vector(*p["loc"])
        rot = unreal.Rotator(roll=p["rot"][2], pitch=p["rot"][0], yaw=p["rot"][1])
        if isinstance(asset, unreal.Blueprint):
            a = eas.spawn_actor_from_class(asset.generated_class(), loc, rot)
        else:
            # spawn_actor_from_object returns None headless (ue_place.py): the class, then its mesh
            a = eas.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
            a.static_mesh_component.set_static_mesh(asset)
        a.set_actor_label(p["label"])
        a.set_actor_scale3d(unreal.Vector(*p["scale"]))
        a.set_folder_path(plan["folder"])
        a.tags = [plan["tag"]]
        new.append(a)
    ok = unreal.EditorLoadingAndSavingUtils.save_map(world, MAP)
    say("removed %s, added %d, saved %s" % (removed, len(new), ok))
    others = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor) if a not in new]
    for a in new:
        lo, hi = box(a)
        say("%s %s %s" % (a.get_actor_label(), [round(v, 1) for v in lo], [round(v, 1) for v in hi]))
        for o in others:
            try:
                olo, ohi = box(o)
            except Exception:
                continue
            if ohi[0] - olo[0] > 5000 or ohi[1] - olo[1] > 5000:
                continue
            if all(lo[i] < ohi[i] - 0.5 and hi[i] > olo[i] + 0.5 for i in range(3)):
                say("   overlaps %s %s %s" % (o.get_actor_label(), [round(v, 1) for v in olo], [round(v, 1) for v in ohi]))
except Exception:
    say("ERROR " + traceback.format_exc())
