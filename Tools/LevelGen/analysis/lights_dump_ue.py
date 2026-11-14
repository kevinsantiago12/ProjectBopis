"""Read-only, headless: every light in Lvl_01_Slum (kind, mobility, intensity, radius, colour, shadows, section tag, label, transform), and
every light fitting mesh (bulbs, tubes, lamps), for a lighting pass (user 2026-11-13: "do a light pass on the alley"). Nothing is saved.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\lights_dump_ue.py
Writes Saved/LinearSlums/lights_dump.json."""
import json
import os
import re
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "lights_dump.json")
FITTING = re.compile(r"(Light|Lamp|Tube|Bulb|Neon|Fluor)", re.I)


def say(msg):
    unreal.log_warning("[LIGHTS] " + msg)


def sec_of(a):
    return next((str(t) for t in a.tags if re.fullmatch(r"S\d", str(t))), "")


def xf(a):
    t = a.get_actor_transform()
    r = t.rotation.rotator()
    return [round(t.translation.x, 1), round(t.translation.y, 1), round(t.translation.z, 1)], [round(r.pitch, 1), round(r.yaw, 1), round(r.roll, 1)]


try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    lights, fittings = [], []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Light):
        c = a.get_component_by_class(unreal.LightComponent)
        if not c:
            continue
        pos, rot = xf(a)
        col = c.get_editor_property("light_color")
        d = {"label": a.get_actor_label(), "name": a.get_name(), "class": a.get_class().get_name(), "sec": sec_of(a),
             "folder": str(a.get_folder_path()), "pos": pos, "rot": rot, "mobility": str(c.get_editor_property("mobility")),
             "intensity": round(c.get_editor_property("intensity"), 3), "units": str(c.get_editor_property("intensity_units")) if hasattr(c, "intensity_units") else None,
             "colour": [col.r, col.g, col.b], "shadows": bool(c.get_editor_property("cast_shadows")),
             "hidden": bool(a.is_hidden_ed()) if hasattr(a, "is_hidden_ed") else None}
        for k in ("attenuation_radius", "source_radius", "outer_cone_angle", "inner_cone_angle", "source_width", "source_height"):
            try:
                d[k] = round(c.get_editor_property(k), 2)
            except Exception:
                pass
        try:
            d["units"] = str(c.get_editor_property("intensity_units"))
        except Exception:
            pass
        lights.append(d)
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor):
        m = a.static_mesh_component.static_mesh
        if not m or not FITTING.search(m.get_name()):
            continue
        pos, rot = xf(a)
        s = a.get_actor_scale3d()
        fittings.append({"label": a.get_actor_label(), "name": a.get_name(), "mesh": m.get_path_name(), "sec": sec_of(a),
                         "folder": str(a.get_folder_path()), "pos": pos, "rot": rot, "scale": [round(s.x, 3), round(s.y, 3), round(s.z, 3)],
                         "mats": [mm.get_path_name() if mm else None for mm in a.static_mesh_component.get_editor_property("override_materials")]})
    json.dump({"lights": lights, "fittings": fittings}, open(OUT, "w"), indent=0)
    say("%d lights, %d fittings -> %s" % (len(lights), len(fittings), OUT))
except Exception:
    say("ERROR " + traceback.format_exc())
