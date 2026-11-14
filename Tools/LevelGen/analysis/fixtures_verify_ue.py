"""Read-only, headless: loads the saved Lvl_01_Slum fresh and lists every light fixture Blueprint placed in it, with the actor's transform
and its parts' settings as they come back after the construction script, so analysis/fixture_swap.py's plan can be checked against
what was really saved. Nothing is saved.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\fixtures_verify_ue.py
Writes Saved/LinearSlums/fixtures_verify.json."""
import json
import os
import traceback

import unreal

MAP = "/Game/ThirdPerson/Lvl_01_Slum"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "LinearSlums", "fixtures_verify.json")


def say(msg):
    unreal.log_warning("[FIXVERIFY] " + msg)


try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        cls = a.get_class().get_name()
        if not cls.startswith("BP_Light_"):
            continue
        t = a.get_actor_transform()
        d = {"label": a.get_actor_label(), "class": cls, "folder": str(a.get_folder_path()), "tags": [str(x) for x in a.tags],
             "pos": [round(t.translation.x, 2), round(t.translation.y, 2), round(t.translation.z, 2)],
             "yaw": round(t.rotation.rotator().yaw, 3), "scale": round(t.scale3d.x, 5), "comps": {}}
        for c in a.get_components_by_class(unreal.SceneComponent):
            n = c.get_name()
            if isinstance(c, unreal.StaticMeshComponent):
                d["comps"][n] = {"CastShadow": bool(c.get_editor_property("cast_shadow")), "LightmapType": str(c.get_editor_property("lightmap_type")),
                                 "LDMaxDrawDistance": round(c.get_editor_property("ld_max_draw_distance"), 1),
                                 "visible": bool(c.get_editor_property("visible")), "hidden_game": bool(c.get_editor_property("hidden_in_game"))}
            elif isinstance(c, unreal.LightComponent):
                col = c.get_editor_property("light_color")
                e = {"Intensity": round(c.get_editor_property("intensity"), 3), "AttenuationRadius": round(c.get_editor_property("attenuation_radius"), 1),
                     "SourceRadius": round(c.get_editor_property("source_radius"), 2), "Mobility": str(c.get_editor_property("mobility")),
                     "colour": [col.r, col.g, col.b], "CastShadows": bool(c.get_editor_property("cast_shadows"))}
                if isinstance(c, unreal.PointLightComponent):
                    e["SourceLength"] = round(c.get_editor_property("source_length"), 1)
                if isinstance(c, unreal.SpotLightComponent):
                    e["OuterConeAngle"] = round(c.get_editor_property("outer_cone_angle"), 2)
                p = c.get_world_location()
                e["world"] = [round(p.x, 1), round(p.y, 1), round(p.z, 1)]
                d["comps"][n] = e
        out.append(d)
    json.dump(out, open(OUT, "w"), indent=0)
    say("%d fixture actors -> %s" % (len(out), OUT))
except Exception:
    say("ERROR " + traceback.format_exc())
