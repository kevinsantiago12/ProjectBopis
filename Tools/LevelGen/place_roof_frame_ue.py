"""Headless, edits Lvl_01_Slum (2026-12-05): puts the timber frame from Saved/LinearSlums/s3_roof_frame.json (analysis/s3_roof_frame.py)
under the yard's garage roof and stops its posts under the beams (user: "There is nothing holding those sheet metals", "like this
image except wood"). Only with the map closed in the editor. Pieces already there by label are skipped, so it can run twice.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\place_roof_frame_ue.py"""
import json
import os
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
# ROOF_PLAN: the plan's file name in Saved/LinearSlums (2026-12-06: s5_roof_frame.json, the covered alley's, from analysis/s5_roof_frame.py)
PLAN = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", os.environ.get("ROOF_PLAN", "s3_roof_frame.json"))


def say(msg):
    unreal.log_warning("[ROOFFRAME] " + msg)


try:
    plan = json.load(open(PLAN))
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    by_label = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor):
        by_label.setdefault(a.get_actor_label(), []).append(a)
    added = 0
    for p in plan["add"]:
        if p["label"] in by_label:
            continue
        mesh = unreal.load_asset(p["asset"])
        # spawn_actor_from_object returns None headless (ue_place.py): the class, then its mesh
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*p["loc"]), unreal.Rotator(roll=p["rot"][2], pitch=p["rot"][0], yaw=p["rot"][1]))
        a.static_mesh_component.set_static_mesh(mesh)
        a.set_actor_label(p["label"])
        a.set_actor_scale3d(unreal.Vector(*p["scale"]))
        a.set_folder_path(plan["folder"])
        a.tags = [plan["tag"]]
        for i, mi in enumerate(p.get("mats") or ()):
            a.static_mesh_component.set_material(i, unreal.load_asset(mi))
        added += 1
    posts = []
    for lab, top in plan["posts"].items():
        h = by_label.get(lab, [])
        if len(h) != 1:
            say("post %s found %d" % (lab, len(h)))
            continue
        a = h[0]
        s = a.get_actor_scale3d()
        z0 = a.get_actor_location().z
        a.set_actor_scale3d(unreal.Vector(s.x, s.y, (top - z0) / 100.0))
        c, e = a.get_actor_bounds(False)
        posts.append([lab, round(c.z + e.z, 1)])
    ok = unreal.EditorLoadingAndSavingUtils.save_map(world, MAP)
    say("added %d, posts %s, saved %s" % (added, posts, ok))
    for lab in [p["label"] for p in plan["add"] if p["label"].endswith(("Rafter0", "Beam0", "Beam1", "Purlin2", "Block0"))]:
        h = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor) if a.get_actor_label() == lab]
        if h:
            c, e = h[0].get_actor_bounds(False)
            say("%s bounds %s %s" % (lab, [round(v, 1) for v in (c.x - e.x, c.y - e.y, c.z - e.z)], [round(v, 1) for v in (c.x + e.x, c.y + e.y, c.z + e.z)]))
except Exception:
    say("ERROR " + traceback.format_exc())
