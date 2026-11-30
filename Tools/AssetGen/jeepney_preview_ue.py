"""Headless with -Render, saves nothing. In a throwaway map:
- before: the Fab jeepney's 24 meshes, as imported, put together at our size (scale 2.5, turned to face +X) and
  after: SM_Jeepney LOD0, from the same cameras (SHOTS), to Saved/AssetGen/preview/jeepney/ue_<before|after>_<shot>.png;
- every LOD from a front three-quarter at 7, 14 and 28 m with a gameplay FOV (ue_lod<n>_<dist>m.png);
- the collision boxes as stored on the mesh (read back, not drawn: the engine's cube and plane don't show in these
  captures, so the floor and background are black too), and line traces at it: through the open window band and
  under the chassis (should pass), into the body, roof, hood and windscreen (should hit);
- shader cost (instructions, samplers) of the Fab parent material and ours. Numbers to jeepney_preview_ue.json.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\jeepney_preview_ue.py -Render"""
import json
import math
import os

import unreal

FAB = "/Game/Fab/Pinoy_Jeep_DYIP_"
ROOT = "/Game/ThirdPerson/Vehicles/Jeepney"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "preview", "jeepney")
EXPOSURE = 10.0
SCALE = 2.5
# (name, yaw, pitch, distance cm, fov, target): UE axes, front +X, the jeepney's left is -Y
SHOTS = [
    ("front34", 35, 12, 1150, 45, (0, 0, 105)),
    ("rear34", 215, 12, 1150, 45, (0, 0, 105)),
    ("right", 90, 4, 1100, 45, (0, 0, 105)),
    ("left", -90, 4, 1100, 45, (0, 0, 105)),
    ("front", 0, 5, 950, 45, (0, 0, 105)),
    ("top", 150, 50, 1150, 45, (0, 0, 105)),
    ("window", -78, 3, 380, 60, (0, 0, 140)),
    ("rear_in", 180, 6, 380, 60, (-250, 0, 120)),
    ("wheel", -55, 6, 260, 45, (213, -70, 40)),
    ("low", 30, 1, 750, 50, (0, 0, 45)),
]
LOD_DISTS = [7, 14, 28]
eal = unreal.EditorAssetLibrary
info = {"errors": []}


def say(msg):
    unreal.log_warning("[JEEPNEY] " + msg)


os.makedirs(OUT, exist_ok=True)
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncTextureCompilation 0")
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncStaticMeshCompilation 0")
mesh = unreal.load_asset(ROOT + "/SM_Jeepney")
fab = {}
for a in eal.list_assets(FAB, recursive=False, include_folder=False):
    asset = unreal.load_asset(a)
    if isinstance(asset, unreal.StaticMesh):
        fab[asset.get_name()] = asset
for a in eal.list_assets(ROOT, recursive=True, include_folder=False):
    asset = unreal.load_asset(a)
    if isinstance(asset, unreal.Texture2D):
        asset.set_editor_property("never_stream", True)


def stats(m):
    s = unreal.MaterialEditingLibrary.get_statistics(m)
    return {"ps": s.num_pixel_shader_instructions, "vs": s.num_vertex_shader_instructions,
            "samplers": s.num_samplers}


fab_mats = set()
for m in fab.values():
    for s in m.get_editor_property("static_materials"):
        if s.material_interface:
            fab_mats.add(s.material_interface)
for mi in fab_mats:
    stats(mi)
info["shader"] = {"fab_parent": stats(next(iter(fab_mats)).get_base_material())}
for s in mesh.get_editor_property("static_materials"):
    info["shader"][str(s.material_slot_name)] = stats(s.material_interface)
info["draws"] = {"fab_sections": sum(m.get_num_sections(0) for m in fab.values()), "fab_meshes": len(fab),
                 "fab_materials": len(fab_mats),
                 "ours_sections": [mesh.get_num_sections(i) for i in range(mesh.get_num_lods())]}
info["tris"] = {"fab": sum(m.get_num_triangles(0) for m in fab.values()),
                "ours": [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())]}
say("shader %s; draws %s; tris %s" % (info["shader"], info["draws"], info["tris"]))

unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ell = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def light(pitch, yaw, intensity):
    a = ell.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.Rotator(0, pitch, yaw))
    lc = a.get_component_by_class(unreal.DirectionalLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity", intensity)


light(-45, -130, 6.0)
light(-20, 60, 2.5)
light(-25, -40, 2.0)
light(-80, 0, 1.5)
sky = ell.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
sc = sky.get_component_by_class(unreal.SkyLightComponent)
sc.set_mobility(unreal.ComponentMobility.MOVABLE)
sc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
sc.set_editor_property("cubemap", unreal.load_asset("/Engine/MapTemplates/Sky/DaylightAmbientCubemap"))
sc.set_editor_property("intensity", 1.5)
sc.recapture_sky()
floor = ell.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
floor.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
floor.set_actor_scale3d(unreal.Vector(80, 80, 1))

rt = unreal.RenderingLibrary.create_render_target2d(world, 1400, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cam = ell.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
c = cam.capture_component2d
c.set_editor_property("texture_target", rt)
c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
pp = c.get_editor_property("post_process_settings")
pp.set_editor_property("override_auto_exposure_method", True)
pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property("override_auto_exposure_bias", True)
pp.set_editor_property("auto_exposure_bias", EXPOSURE)
c.set_editor_property("post_process_settings", pp)
c.set_editor_property("post_process_blend_weight", 1.0)


def shoot(name, yaw, pitch, dist, fov, target):
    t = unreal.Vector(*target)
    y, p = math.radians(yaw), math.radians(pitch)
    loc = unreal.Vector(t.x + dist * math.cos(p) * math.cos(y), t.y + dist * math.cos(p) * math.sin(y),
                        t.z + dist * math.sin(p))
    cam.set_actor_location_and_rotation(loc, unreal.MathLibrary.make_rot_from_x(t - loc), False, False)
    c.set_editor_property("fov_angle", fov)
    for _ in range(4):
        c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, OUT, name + ".png")


# Before: the Fab parts put together (they share one origin), scaled and turned to our size and placement
lo = [min(m.get_bounding_box().min.x for m in fab.values()), 0, 0]
hi = [max(m.get_bounding_box().max.x for m in fab.values()), 0, 0]
wb = [fab[n].get_bounding_box() for n in ("mug01", "mug02")]
cx = (lo[0] + hi[0]) / 2
wy = (min(b.min.y for b in wb) + max(b.max.y for b in wb)) / 2
wz = min(b.min.z for b in wb)
fab_actors = []
for m in fab.values():
    a = ell.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(SCALE * cx, SCALE * wy, -SCALE * wz),
                                   unreal.Rotator(0, 0, 180))
    a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    a.static_mesh_component.set_static_mesh(m)
    a.set_actor_scale3d(unreal.Vector(SCALE, SCALE, SCALE))
    fab_actors.append(a)
for s in SHOTS:
    shoot("ue_before_" + s[0], *s[1:])
for a in fab_actors:
    a.set_actor_hidden_in_game(True)
    a.set_is_temporarily_hidden_in_editor(True)
    ell.destroy_actor(a)
say("before shots done")

jeep = ell.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
smc = jeep.static_mesh_component
smc.set_mobility(unreal.ComponentMobility.MOVABLE)
smc.set_static_mesh(mesh)
smc.set_forced_lod_model(1)
for s in SHOTS:
    shoot("ue_after_" + s[0], *s[1:])
say("after shots done")
for lod in range(mesh.get_num_lods()):
    smc.set_forced_lod_model(lod + 1)
    for d in LOD_DISTS:
        shoot("ue_lod%d_%dm" % (lod, d), 35, 6, d * 100, 75, (0, 0, 100))
smc.set_forced_lod_model(0)
say("LOD shots done")

# Line traces against the placed jeepney (its collision is what the game's traces see)
ch = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1   # Visibility


def trace(name, start, end, complex_):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(*start), unreal.Vector(*end), ch, complex_,
                                                 [], unreal.DrawDebugTrace.NONE, True)
    r = None
    if hit:
        t = hit.to_tuple()
        loc = t[4]
        actor = next((x for x in t if isinstance(x, unreal.Actor)), None)
        pm = next((x for x in t if isinstance(x, unreal.PhysicalMaterial)), None)
        r = {"hit": bool(t[0]), "at": [round(loc.x), round(loc.y), round(loc.z)],
             "actor": actor.get_name() if actor else None, "surface": pm.get_name() if pm else None}
    info.setdefault("traces", {})[name] = r
    return r


for cx_ in (-150, 0):   # through the open window band, side to side: should pass
    trace("window band x%d" % cx_, (cx_, -400, 150), (cx_, 400, 150), True)
trace("body side, x -150 z 80", (-150, -400, 80), (-150, 400, 80), True)
trace("roof from above", (-100, 0, 500), (-100, 0, 100), True)
trace("hood from the front", (500, 0, 90), (0, 0, 90), True)
trace("under the chassis, z 15", (0, -400, 15), (0, 400, 15), True)
trace("windscreen from the front", (500, 0, 160), (0, 0, 160), False)
say("traces %s" % info.get("traces"))

# The stored collision boxes, read back (centre and size, cm). They aren't drawn: the engine's BasicShapes cube and
# plane don't show in these captures at all (the floor neither); jeepney_clean_bl.py's coll_*.png draws them.
bs = mesh.get_editor_property("body_setup")
boxes = bs.get_editor_property("agg_geom").get_editor_property("box_elems")
info["boxes"] = []
for b in boxes:
    ctr, sz = b.get_editor_property("center"), [b.get_editor_property(k) for k in ("x", "y", "z")]
    info["boxes"].append([str(b.get_editor_property("name")), [round(ctr.x), round(ctr.y), round(ctr.z)], sz])
info["collision_trace_flag"] = str(bs.get_editor_property("collision_trace_flag"))
say("collision %s, %d boxes" % (info["collision_trace_flag"], len(boxes)))
json.dump(info, open(os.path.join(OUT, "jeepney_preview_ue.json"), "w"), indent=1, default=str)
say("done, errors %d" % len(info["errors"]))
