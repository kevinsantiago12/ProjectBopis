"""Headless, read-only: the vehicles placed in a level and what they cost. Per placed car: mesh, LODs and where they
switch, materials and blend modes, mobility, shadows, collision, lightmap, draw distance. Plus the sun and sky the
cars are lit by. To Saved/AssetGen/vehicles_in_level.txt.

Fine with the editor open (saves nothing); reads the map as saved on disk. VEHLEVEL_MAP picks another map.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\vehicles_in_level_ue.py"""
import math
import os

import unreal

MAP = os.environ.get("VEHLEVEL_MAP", "/Game/ThirdPerson/Lvl_01_Slum")
DIRS = ("/Game/VehicleVarietyPack/", "/Game/ThirdPerson/Vehicles/")
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "vehicles_in_level.txt")
FOV = 90.0     # horizontal, 16:9, for turning LOD screen sizes into distances
lines = []


def out(s=""):
    lines.append(s)


def prop(o, name, default="?"):
    try:
        return o.get_editor_property(name)
    except Exception:
        return default


def enum(v):
    return str(v).split(".")[-1].split(":")[0].strip("<> ")


def blend_of(m):
    try:
        base = m.get_base_material()
        b = enum(base.get_editor_property("blend_mode"))
        if isinstance(m, unreal.MaterialInstance):
            o = m.get_editor_property("base_property_overrides")
            if prop(o, "override_blend_mode", False):
                b = enum(o.get_editor_property("blend_mode")) + " (override)"
        two = base.get_editor_property("two_sided")
        return b + (", two-sided" if two else "")
    except Exception as e:
        return "? (%s)" % e


def screen_sizes(mesh):
    try:
        s = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_lod_screen_sizes(mesh)
        if s and any(x > 0 for x in s):
            return list(s)
    except Exception:
        pass
    try:
        s = unreal.EditorStaticMeshLibrary.get_lod_screen_sizes(mesh)
        if s and any(x > 0 for x in s):
            return list(s)
    except Exception:
        pass
    return None


def uv_channels(mesh):
    try:
        return mesh.get_static_mesh_description(0).get_num_uv_element_channels()
    except Exception as e:
        return "? (%s)" % e


def collision_of(mesh):
    bs = prop(mesh, "body_setup", None)
    if not bs:
        return "no body setup"
    flag = enum(prop(bs, "collision_trace_flag"))
    agg = prop(bs, "agg_geom", None)
    parts = []
    if agg is not None:
        for k in ("box_elems", "sphere_elems", "sphyl_elems", "convex_elems"):
            n = len(prop(agg, k, []) or [])
            if n:
                parts.append("%d %s" % (n, k.split("_")[0]))
        verts = 0
        for c in prop(agg, "convex_elems", []) or []:
            verts += len(prop(c, "vertex_data", []) or [])
        if verts:
            parts.append("%d convex verts" % verts)
    return "trace flag %s; simple: %s; collision LOD %s" % (
        flag, ", ".join(parts) or "none", prop(mesh, "lod_for_collision"))


unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncTextureCompilation 0")
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncStaticMeshCompilation 0")
proj = 1.0 / math.tan(math.radians(FOV / 2))
screen_mult = max(0.5 * proj, 0.5 * proj * 16 / 9)
if os.environ.get("VEHLEVEL_LODS") == "1":
    # LOD screen sizes need -Render, and loading the whole map with -Render crashes the commandlet (ShowFlags
    # IsInGameThread assert), so this mode reads only the meshes the level uses
    for path in os.environ.get("VEHLEVEL_MESHES", "").split(","):
        m = unreal.load_asset(path)
        ss = screen_sizes(m)
        r = m.get_bounds().sphere_radius
        unreal.log_warning("[VEHLOD] %s radius %.0f: %s" % (m.get_name(), r, ", ".join(
            "LOD%d %.3f (%.1f m)" % (i, s, 2 * screen_mult * r / s / 100) for i, s in enumerate(ss or []) if s > 0)
            or "unreadable"))
        try:
            unreal.log_warning("[VEHLOD]   auto %s, min LOD per platform %s" % (
                m.is_lod_screen_size_auto_computed(), m.get_minimum_lod_for_platforms()))
        except Exception as e:
            unreal.log_warning("[VEHLOD]   auto/min LOD failed: %s" % e)
        try:
            sms = m.get_editor_property("source_models")
            unreal.log_warning("[VEHLOD]   source model screen sizes: %s" % [
                round(s.get_editor_property("screen_size").get_editor_property("default"), 4) for s in sms])
        except Exception as e:
            unreal.log_warning("[VEHLOD]   source_models failed: %s" % e)
    raise SystemExit
unreal.EditorLoadingAndSavingUtils.load_map(MAP)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
out("%s: %d actors" % (MAP, len(actors)))

meshes = {}
placed = []
for a in actors:
    for c in a.get_components_by_class(unreal.MeshComponent):
        m = None
        if isinstance(c, unreal.StaticMeshComponent):
            m = c.get_editor_property("static_mesh")
        elif isinstance(c, unreal.SkinnedMeshComponent):
            m = prop(c, "skeletal_mesh_asset", None) or prop(c, "skinned_asset", None)
        if m and m.get_path_name().startswith(DIRS):
            placed.append((a, c, m))
            meshes[m.get_path_name()] = m

out("\n== Meshes used ==")
for path, m in sorted(meshes.items()):
    n_users = sum(1 for p in placed if p[2] == m)
    if isinstance(m, unreal.StaticMesh):
        n = m.get_num_lods()
        r = m.get_bounds().sphere_radius
        ss = screen_sizes(m)
        out("%s  x%d  (%d LODs, bounds radius %.0f cm, nanite %s)" % (
            m.get_name(), n_users, n, r, m.get_editor_property("nanite_settings").get_editor_property("enabled")))
        for i in range(n):
            where = ""
            if ss and i < len(ss) and ss[i] > 0:
                d = 2 * screen_mult * r / ss[i]
                where = "  screen %.3f -> from %.1f m" % (ss[i], d / 100) if i else "  screen %.3f" % ss[i]
            out("  LOD%d %7d tris %7d verts%s" % (i, m.get_num_triangles(i), m.get_num_vertices(i), where))
        if not ss:
            out("  (LOD screen sizes not readable headless)")
        out("  auto LOD distances: %s, LOD group %s" % (prop(m, "auto_compute_lod_screen_size", "?"),
                                                      prop(m, "lod_group", "?")))
        out("  lightmap res %s, coord index %s, UV channels at LOD0 %s, min LOD %s" % (
            prop(m, "light_map_resolution"), prop(m, "light_map_coordinate_index"), uv_channels(m),
            prop(m, "min_lod")))
        out("  collision: " + collision_of(m))
        mats = m.get_editor_property("static_materials")
        out("  %d material slots:" % len(mats))
        for s in mats:
            mi = s.get_editor_property("material_interface")
            out("    %-24s %-30s %s" % (s.get_editor_property("material_slot_name"), mi.get_name() if mi else "-",
                                         blend_of(mi) if mi else ""))
    else:
        out("%s  x%d  (%s)" % (m.get_name(), n_users, type(m).__name__))

out("\n== Placed ==")
for a, c, m in placed:
    loc = a.get_actor_location()
    out("\n%s  [%s]  %s" % (a.get_actor_label(), a.get_class().get_name(), m.get_name()))
    out("  at (%.0f, %.0f, %.0f) rot %.0f, scale %s, folder %s, tags %s" % (
        loc.x, loc.y, loc.z, a.get_actor_rotation().yaw, c.get_world_scale().to_tuple() if hasattr(
            c.get_world_scale(), "to_tuple") else c.get_world_scale(), a.get_folder_path(),
        [str(t) for t in a.tags]))
    out("  mobility %s, shadow %s (dynamic %s, static %s), ray tracing %s, occluder %s, decals %s" % (
        enum(prop(c, "mobility")), prop(c, "cast_shadow"), prop(c, "cast_dynamic_shadow"),
        prop(c, "cast_static_shadow"), prop(c, "visible_in_ray_tracing"), prop(c, "use_as_occluder"),
        prop(c, "receives_decals")))
    out("  collision %s, profile %s, overlap events %s, affects nav %s, simulate physics %s" % (
        enum(c.get_collision_enabled()), c.get_collision_profile_name(), prop(c, "generate_overlap_events"),
        prop(c, "can_ever_affect_navigation"), prop(c, "simulate_physics", "?")))
    out("  forced LOD %s, min LOD %s (override %s), max draw distance %s (cached %s)" % (
        prop(c, "forced_lod_model"), prop(c, "min_lod"), prop(c, "override_min_lod"),
        prop(c, "ld_max_draw_distance"), prop(c, "cached_max_draw_distance")))
    out("  lightmap override %s res %s" % (prop(c, "override_light_map_res"), prop(c, "overridden_light_map_res")))
    over = list(prop(c, "override_materials", []) or [])
    out("  material overrides: %s" % ", ".join("%d=%s" % (i, o.get_name()) for i, o in enumerate(over) if o) or "none")
    # navmesh under the car: a saved navmesh built after the car went in has a hole there
    ext = m.get_bounds().box_extent * 0.5
    rot = a.get_actor_transform().rotation
    hits = 0
    for fx, fy in ((0, 0), (0.6, 0), (-0.6, 0), (0, 0.6), (0, -0.6)):
        p = loc + rot.rotate_vector(unreal.Vector(ext.x * fx * 2, ext.y * fy * 2, 0)) + unreal.Vector(0, 0, 10)
        try:
            r = unreal.NavigationSystemV1.project_point_to_navigation(world, p, None, None,
                                                                      unreal.Vector(10, 10, 60))
            if isinstance(r, tuple):
                ok, q = (r[0], r[1]) if len(r) > 1 and isinstance(r[0], bool) else (True, r[-1])
            else:
                ok, q = r is not None and not isinstance(r, bool), r
            if ok and q is not None and math.hypot(q.x - p.x, q.y - p.y) < 15:
                hits += 1
        except Exception as e:
            out("  nav check failed: %s" % e)
            break
    beside = 0   # control: open ground 1.2 m off each side and end, where the navmesh should be
    for fx, fy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        p = loc + rot.rotate_vector(unreal.Vector(fx * (ext.x * 2 + 120), fy * (ext.y * 2 + 120), 0)) + \
            unreal.Vector(0, 0, 10)
        try:
            r = unreal.NavigationSystemV1.project_point_to_navigation(world, p, None, None, unreal.Vector(10, 10, 60))
            q = r[-1] if isinstance(r, tuple) else r
            if q is not None and not isinstance(q, bool) and math.hypot(q.x - p.x, q.y - p.y) < 15:
                beside += 1
        except Exception:
            break
    out("  navmesh under the car: %d of 5 points; beside it (control): %d of 4" % (hits, beside))
    near = []
    for b, _, mb in placed:
        if b != a:
            near.append(((b.get_actor_location() - loc).length() / 100, b.get_actor_label()))
    if near:
        d, who = min(near)
        out("  nearest other vehicle: %s at %.1f m" % (who, d))

out("\n== Lights the cars see ==")
for cls in (unreal.DirectionalLight, unreal.SkyLight):
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, cls):
        lc = a.get_component_by_class(unreal.LightComponentBase)
        s = "%s [%s] mobility %s, casts shadows %s" % (a.get_actor_label(), cls.__name__, enum(prop(lc, "mobility")),
                                                     prop(lc, "cast_shadows"))
        if isinstance(lc, unreal.DirectionalLightComponent):
            s += ", dynamic shadow distance stationary %s / movable %s, cascades %s" % (
                prop(lc, "dynamic_shadow_distance_stationary_light"), prop(lc, "dynamic_shadow_distance_movable_light"),
                prop(lc, "dynamic_shadow_cascades"))
        out(s)

out("\n(LOD screen sizes need -Render; distances assume a %d-degree horizontal FOV at 16:9)" % FOV)
out("LOD functions here: %s" % ", ".join(n for n in dir(unreal.StaticMeshEditorSubsystem) if "lod" in n.lower()))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    f.write("\n".join(lines) + "\n")
unreal.log_warning("[VEHLEVEL] wrote %s (%d lines, %d placed)" % (OUT, len(lines), len(placed)))
