"""Read-only, headless: every light fixture in Lvl_01_Slum as loose actors (the fitting mesh, its arm or glow, its light and fill), with
the settings a swap to the fixture Blueprints has to keep (user 2026-11-13: "swap it throughout the level, put those new BPs in a
lighting folder"). Nothing is saved.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\fixtures_dump_ue.py
Writes Saved/LinearSlums/fixtures_dump.json."""
import json
import os
import re
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "fixtures_dump.json")
FITTINGS = ("SM_Light_A_002", "SM_StreetLamp_02", "SM_StreetLamp_05", "SM_StreetLamp_06")


def say(msg):
    unreal.log_warning("[FIXDUMP] " + msg)


def xf(a):
    t = a.get_actor_transform()
    r = t.rotation.rotator()
    return ([round(t.translation.x, 3), round(t.translation.y, 3), round(t.translation.z, 3)], [round(r.pitch, 3), round(r.yaw, 3), round(r.roll, 3)],
            [round(t.scale3d.x, 5), round(t.scale3d.y, 5), round(t.scale3d.z, 5)])


def base(a):
    pos, rot, sc = xf(a)
    return {"label": a.get_actor_label(), "name": a.get_name(), "tags": [str(t) for t in a.tags], "folder": str(a.get_folder_path()),
            "pos": pos, "rot": rot, "scale": sc}


try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    meshes, lights = [], []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor):
        c = a.static_mesh_component
        m = c.static_mesh
        lab = a.get_actor_label()
        if not m or not (m.get_name() in FITTINGS or lab.endswith("_Arm")):
            continue
        d = base(a)
        d.update({"mesh": m.get_name(), "mats": [x.get_path_name() if x else None for x in c.get_editor_property("override_materials")],
                  "cast_shadow": bool(c.get_editor_property("cast_shadow")), "lightmap_type": str(c.get_editor_property("lightmap_type")),
                  "max_draw": round(c.get_editor_property("ld_max_draw_distance"), 1), "coll": str(c.get_collision_profile_name()),
                  "hidden": bool(a.is_hidden_ed()), "hidden_game": bool(a.get_editor_property("hidden"))})
        meshes.append(d)
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Light):
        c = a.get_component_by_class(unreal.LightComponent)
        if not c or isinstance(a, unreal.DirectionalLight):
            continue
        d = base(a)
        col = c.get_editor_property("light_color")
        d.update({"class": a.get_class().get_name(), "mobility": str(c.get_editor_property("mobility")).split(".")[-1].split(":")[0],
                  "intensity": c.get_editor_property("intensity"), "units": str(c.get_editor_property("intensity_units")),
                  "colour": [col.r, col.g, col.b], "shadows": bool(c.get_editor_property("cast_shadows")),
                  "radius": c.get_editor_property("attenuation_radius"), "source": c.get_editor_property("source_radius"),
                  "length": c.get_editor_property("source_length"), "visible": bool(c.get_editor_property("visible"))})
        if isinstance(c, unreal.SpotLightComponent):
            d.update({"inner": c.get_editor_property("inner_cone_angle"), "outer": c.get_editor_property("outer_cone_angle")})
        lights.append(d)
    json.dump({"meshes": meshes, "lights": lights}, open(OUT, "w"), indent=0)
    say("%d meshes, %d lights -> %s" % (len(meshes), len(lights), OUT))
except Exception:
    say("ERROR " + traceback.format_exc())
