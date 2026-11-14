"""Read-only, headless: lists the light fixture Blueprints' components and their settings (create_light_fixtures_ue.py), and spawns
each in a scratch world to measure its parts' world bounds. Nothing is saved.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\analysis\\fixtures_check_ue.py"""
import traceback

import unreal

DEST = "/Game/ThirdPerson/Blueprints/Lights/"
NAMES = ["BP_Light_WallBulb", "BP_Light_HangingBulb", "BP_Light_WallTube", "BP_Light_StreetLamp"]
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary


def say(msg):
    unreal.log_warning("[FIXCHECK] " + msg)


def fmt(vv):
    return "(%.1f, %.1f, %.1f)" % (vv.x, vv.y, vv.z) if hasattr(vv, "x") else "(%.1f, %.1f, %.1f)" % (vv.pitch, vv.yaw, vv.roll)


try:
    for n in NAMES:
        bp = unreal.load_asset(DEST + n)
        seen = set()
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = lib.get_object(lib.get_data(h))
            if not isinstance(o, unreal.ActorComponent) or o.get_name() in seen:
                continue
            seen.add(o.get_name())
            line = "%s %s %s" % (n, o.get_name(), o.get_class().get_name())
            if isinstance(o, unreal.SceneComponent):
                line += " loc %s rot %s scale %s mob %s" % (fmt(o.get_editor_property("relative_location")), fmt(o.get_editor_property("relative_rotation")),
                                                           fmt(o.get_editor_property("relative_scale3d")), o.get_editor_property("mobility"))
            if isinstance(o, unreal.StaticMeshComponent):
                m = o.get_editor_property("static_mesh")
                line += " mesh %s mats %s shadow %s lm %s coll %s nav %s" % (m.get_name() if m else None,
                        [x.get_name() for x in o.get_editor_property("override_materials") if x], o.get_editor_property("cast_shadow"),
                        o.get_editor_property("lightmap_type"), o.get_collision_profile_name(), o.get_editor_property("can_ever_affect_navigation"))
            if isinstance(o, unreal.LightComponent):
                c = o.get_editor_property("light_color")
                line += " I %.2f %s r %.0f src %.1f col (%d,%d,%d) sh %s" % (o.get_editor_property("intensity"), o.get_editor_property("intensity_units"),
                        o.get_editor_property("attenuation_radius"), o.get_editor_property("source_radius"), c.r, c.g, c.b, o.get_editor_property("cast_shadows"))
                if isinstance(o, unreal.PointLightComponent):
                    line += " len %.0f" % o.get_editor_property("source_length")
                if isinstance(o, unreal.SpotLightComponent):
                    line += " cone %.0f/%.0f" % (o.get_editor_property("inner_cone_angle"), o.get_editor_property("outer_cone_angle"))
            say(line)
        # spawned: each part's world bounds with the actor at the origin, unrotated
        world = unreal.EditorLevelLibrary.get_editor_world()
        a = unreal.EditorLevelLibrary.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
        for c in a.get_components_by_class(unreal.SceneComponent):
            if isinstance(c, unreal.StaticMeshComponent):
                o_, e_, _r = unreal.SystemLibrary.get_component_bounds(c)
                say("%s spawned %s bounds min (%.1f, %.1f, %.1f) max (%.1f, %.1f, %.1f)" % (n, c.get_name(), o_.x - e_.x, o_.y - e_.y,
                    o_.z - e_.z, o_.x + e_.x, o_.y + e_.y, o_.z + e_.z))
            elif isinstance(c, unreal.LightComponent):
                p = c.get_world_location()
                say("%s spawned %s at (%.1f, %.1f, %.1f) forward %s" % (n, c.get_name(), p.x, p.y, p.z, fmt(c.get_forward_vector())))
        a.destroy_actor()
except Exception:
    say("ERROR " + traceback.format_exc())
