"""Headless (2026-11-15; user, of SM_Door_01_Solid on the swing doors: "the enemies and bullets pass through it"). Reads the collision of
the original Favela SM_Door_01 and of our copy; with DOOR01_FIX=1, gives the copy the original's collision setup (its simple shapes and
trace flag) and saves it. Our copy only; the pack's door is read, never changed.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\door01_collision_ue.py"""
import os
import traceback

import unreal

ORIG, COPY = "/Game/Megapack/Meshes/Favela/SM_Door_01", "/Game/ThirdPerson/Doors/SM_Door_01_Solid"


def say(msg):
    unreal.log_warning("[DOORCOLL] " + msg)


def describe(m):
    bs = m.get_editor_property("body_setup")
    if not bs:
        return "no body setup"
    ag = bs.get_editor_property("agg_geom")
    boxes = ag.get_editor_property("box_elems")
    return "boxes %d %s, convex %d, spheres %d, capsules %d, trace %s, complex %s" % (
        len(boxes), [(round(b.get_editor_property("x"), 1), round(b.get_editor_property("y"), 1), round(b.get_editor_property("z"), 1),
                      [round(c, 1) for c in (b.get_editor_property("center").x, b.get_editor_property("center").y, b.get_editor_property("center").z)])
                     for b in boxes],
        len(ag.get_editor_property("convex_elems")), len(ag.get_editor_property("sphere_elems")), len(ag.get_editor_property("sphyl_elems")),
        bs.get_editor_property("collision_trace_flag"), m.get_editor_property("complex_collision_mesh"))


try:
    o, c = unreal.load_asset(ORIG), unreal.load_asset(COPY)
    say("original: " + describe(o))
    say("copy before: " + describe(c))
    if os.environ.get("DOOR01_FIX") == "1":
        sml = unreal.EditorStaticMeshLibrary
        sml.remove_collisions(c)
        n = sml.add_simple_collisions(c, unreal.ScriptingCollisionShapeType.BOX)
        say("add_simple_collisions -> %s" % n)
        if not c.get_editor_property("body_setup") or not len(c.get_editor_property("body_setup").get_editor_property("agg_geom").get_editor_property("box_elems")):
            # fall back: copy the original's body setup elements
            bs, obs = c.get_editor_property("body_setup"), o.get_editor_property("body_setup")
            bs.set_editor_property("agg_geom", obs.get_editor_property("agg_geom"))
            bs.set_editor_property("collision_trace_flag", obs.get_editor_property("collision_trace_flag"))
            say("copied the original's collision")
        unreal.EditorAssetLibrary.save_loaded_asset(c)
        say("copy after: " + describe(c))
except Exception:
    say("ERROR " + traceback.format_exc())
