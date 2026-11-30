"""Headless with -Render, read-only (a throwaway map; nothing is saved). The textured jeepney in the vehicle-paint light
rig (vehiclepaint_preview_ue.py's lights, sky and exposure), to Saved/AssetGen/preview/jeepney/:
- ue_tex_<shot>.png: from jeepney_preview_ue.py's cameras (SHOTS), so they pair with its ue_after_<shot>.png (the
  palette version);
- ue_tex_lineup_<front|rear>.png: beside VehicleVarietyPack cars as they are in the game (LINEUP);
- ue_tex_colours.png: recoloured with vehiclepaint_palette.py's colours (dynamic instances, in memory);
- ue_tex_lod<n>_<dist>m.png: every LOD at 7, 14 and 28 m with a gameplay FOV.
The mesh is SM_Jeepney once jeepney_textures_ue.py JEEPNEY_TEX_APPLY=1 has put the textured instances on it
(a Wheels slot: the pickup's wheels); before that, SM_Jeepney_Wheels.fbx imported in memory under
/Game/_JeepneyTexPreview, the instances pointed at their sets in memory (nothing saved).
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\jeepney_textures_preview_ue.py -Render"""
import json
import math
import os
import sys

import unreal

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from vehiclepaint_palette import PALETTE  # noqa: E402

ROOT = "/Game/ThirdPerson/Vehicles/Jeepney"
MATS = ROOT + "/Materials"
SRC = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "import", "jeepney_tex")
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "preview", "jeepney")
EXPOSURE = 10.0
SLOT_MI = {"Body": "MI_Jeepney_Paint_Stock", "Metal": "MI_Jeepney_Trim", "Dark": "MI_Jeepney_Trim",
           "Interior": "MI_Jeepney_Cabin", "Glass": "MI_Jeepney_Glass", "Stainless": "MI_Jeepney_Stainless",
           "Wheels": "/Game/VehicleVarietyPack/Materials/Pickup/M_Pickup_Under"}
INSTANCE_SET = {"MI_Jeepney_Paint_Stock": "Body", "MI_Jeepney_Trim": "Trim", "MI_Jeepney_Cabin": "Interior"}
TEX = ROOT + "/Textures"
SHOTS = [   # as jeepney_preview_ue.py: (name, yaw, pitch, distance cm, fov, target)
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
    ("grille", 20, 8, 320, 45, (270, 0, 90)),
    ("spare", -75, 4, 330, 45, (90, -95, 75)),        # the user's close-up: spare tyre, side panel, running board
    ("tread", -20, 10, 170, 45, (213, -71, 40)),       # the front tyre's tread
]
LINEUP = ["/Game/VehicleVarietyPack/Meshes/SM_Pickup", "/Game/VehicleVarietyVol2/Meshes/SM_Sedan_01a", "JEEPNEY",
          "/Game/VehicleVarietyPack/Meshes/SM_SUV", "/Game/VehicleVarietyPack/Meshes/SM_Hatchback"]
COLOURS = ["Stock", "White", "Navy", "Maroon", "Beige", "Silver"]
LOD_DISTS = [7, 14, 28]
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
info = {"errors": []}


def say(msg):
    unreal.log_warning("[JEEPNEY] " + msg)


os.makedirs(OUT, exist_ok=True)
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncTextureCompilation 0")
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncStaticMeshCompilation 0")
mis = {n: unreal.load_asset(n if n.startswith("/Game/") else MATS + "/" + n) for n in set(SLOT_MI.values())}


def full_mips(m):
    texs = list(mel.get_material_used_textures(m) or [])
    if isinstance(m, unreal.MaterialInstance):
        texs += [p.parameter_value for p in m.get_editor_property("texture_parameter_values") or []
                 if p.parameter_value]
    for t in texs:
        t.set_editor_property("never_stream", True)
    mel.get_statistics(m)


jeep = unreal.load_asset(ROOT + "/SM_Jeepney")
applied = "Wheels" in [str(s.material_slot_name) for s in jeep.get_editor_property("static_materials")]
if not applied:   # the instances on their sets' textures, in memory only (jeepney_textures_ue.py APPLY saves this)
    for n, set_name in INSTANCE_SET.items():
        for param, kind in (("BaseColor", "D"), ("ORM", "ORM"), ("Normal", "N")):
            mel.set_material_instance_texture_parameter_value(
                mis[n], param, unreal.load_asset("%s/T_Jeepney_%s_%s" % (TEX, set_name, kind)))
        mel.set_material_instance_texture_parameter_value(mis[n], "PaintMask",
                                                          unreal.load_asset(TEX + "/T_Jeepney_Body_PaintMask"))
        if n == "MI_Jeepney_Paint_Stock":
            ref = json.load(open(os.path.join(SRC, "jeepney_tex.json")))["paint_ref"]
            mel.set_material_instance_scalar_parameter_value(mis[n], "PaintRef", ref)
        mel.update_material_instance(mis[n])
    st = mis["MI_Jeepney_Stainless"]   # as APPLY sets it (jeepney_textures_ue.py STAINLESS)
    mel.set_material_instance_vector_parameter_value(st, "Color", unreal.LinearColor(0.6, 0.6, 0.59, 1))
    mel.set_material_instance_scalar_parameter_value(st, "Roughness", 0.3)
    mel.update_material_instance(st)
for m in mis.values():
    full_mips(m)
if not applied:   # SM_Jeepney not switched over yet: the textured FBX, in memory only
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("automated_import_should_detect_type", False)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    ui.set_editor_property("auto_compute_lod_distances", False)
    for i, s in enumerate([1.0, 0.45, 0.22, 0.1]):
        ui.set_editor_property("lod_distance%d" % i, s)
    ui.set_editor_property("lod_number", 4)
    d = ui.get_editor_property("static_mesh_import_data")
    d.set_editor_property("combine_meshes", True)
    d.set_editor_property("import_mesh_lods", True)
    d.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    d.set_editor_property("auto_generate_collision", False)
    d.set_editor_property("generate_lightmap_u_vs", False)
    d.set_editor_property("build_nanite", False)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.join(SRC, "SM_Jeepney_Wheels.fbx"))
    task.set_editor_property("destination_path", "/Game/_JeepneyTexPreview")
    task.set_editor_property("destination_name", "SM_Jeepney_TexPreview")
    task.set_editor_property("automated", True)
    task.set_editor_property("save", False)
    task.set_editor_property("options", ui)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    jeep = unreal.load_asset("/Game/_JeepneyTexPreview/SM_Jeepney_TexPreview")
    for i, s in enumerate(jeep.get_editor_property("static_materials")):
        jeep.set_material(i, mis[SLOT_MI[str(s.material_slot_name)]])
info["mesh"] = jeep.get_path_name()
info["applied"] = applied
info["lods"] = [jeep.get_num_triangles(i) for i in range(jeep.get_num_lods())]
info["materials"] = [s.material_interface.get_name() for s in jeep.get_editor_property("static_materials")]
say("mesh %s (applied %s), LODs %s, materials %s" % (info["mesh"], applied, info["lods"], info["materials"]))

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
rt = unreal.RenderingLibrary.create_render_target2d(world, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8)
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
    y, p_ = math.radians(yaw), math.radians(pitch)
    loc = unreal.Vector(t.x + dist * math.cos(p_) * math.cos(y), t.y + dist * math.cos(p_) * math.sin(y),
                        t.z + dist * math.sin(p_))
    cam.set_actor_location_and_rotation(loc, unreal.MathLibrary.make_rot_from_x(t - loc), False, False)
    c.set_editor_property("fov_angle", fov)
    for _ in range(4):
        c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, OUT, name + ".png")


def place(mesh, x, y):
    b = mesh.get_bounding_box()
    a = ell.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, -b.min.z))
    a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    a.static_mesh_component.set_static_mesh(mesh)
    return a


def remove(actors):
    for a in actors:
        ell.destroy_actor(a)


# The jeepney alone, from jeepney_preview_ue.py's cameras
j = place(jeep, 0, 0)
j.set_actor_location(unreal.Vector(0, 0, 0), False, False)   # its pivot is on the ground already
for s in SHOTS:
    fill = None
    if s[0] == "tread":   # the rig leaves the wheels in shadow: a low fill light in front of the tyre
        fill = ell.spawn_actor_from_class(unreal.PointLight, unreal.Vector(420, -260, 60))
        fl = fill.get_component_by_class(unreal.PointLightComponent)
        fl.set_mobility(unreal.ComponentMobility.MOVABLE)
        fl.set_editor_property("intensity", 40.0)   # the rig renders at +10 EV
        fl.set_editor_property("attenuation_radius", 1200.0)
    shoot("ue_tex_" + s[0], *s[1:])
    if fill:
        ell.destroy_actor(fill)
smc = j.static_mesh_component
for lod in range(jeep.get_num_lods()):
    smc.set_forced_lod_model(lod + 1)
    for dd in LOD_DISTS:
        shoot("ue_tex_lod%d_%dm" % (lod, dd), 35, 6, dd * 100, 75, (0, 0, 100))
smc.set_forced_lod_model(0)
remove([j])
say("jeepney shots done")

# Beside the pack's cars, as they are (their own materials)
actors, y, widths = [], 0.0, []
meshes = []
for path in LINEUP:
    m = jeep if path == "JEEPNEY" else unreal.load_asset(path)
    if m is None:
        info["errors"].append("no %s" % path)
        continue
    for s in m.get_editor_property("static_materials"):
        if s.material_interface:
            full_mips(s.material_interface)
    meshes.append(m)
gap = 160.0
total = sum(m.get_bounding_box().max.y - m.get_bounding_box().min.y for m in meshes) + gap * (len(meshes) - 1)
y = -total / 2
for m in meshes:
    b = m.get_bounding_box()
    w = b.max.y - b.min.y
    cx = -(b.min.x + b.max.x) / 2   # each one's middle on x = 0
    a = ell.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(cx, y - b.min.y, -b.min.z))
    a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    a.static_mesh_component.set_static_mesh(m)
    actors.append(a)
    info.setdefault("lineup", []).append([m.get_name(), round(b.max.x - b.min.x), round(w), round(b.max.z - b.min.z)])
    y += w + gap
span = total
shoot("ue_tex_lineup_front", 25, 14, span * 1.75, 40, (0, 0, 110))
shoot("ue_tex_lineup_rear", 205, 14, span * 1.75, 40, (0, 0, 110))
remove(actors)
say("lineup done: %s" % info.get("lineup"))

# Recoloured, as M_VehiclePaint does the cars
actors = []
jw = jeep.get_bounding_box().max.y - jeep.get_bounding_box().min.y + gap
body_index = [str(s.material_slot_name) for s in jeep.get_editor_property("static_materials")].index("Body")
for k, name in enumerate(COLOURS):
    a = place(jeep, 0, (k - (len(COLOURS) - 1) / 2) * jw)
    a.set_actor_location(unreal.Vector(0, (k - (len(COLOURS) - 1) / 2) * jw, 0), False, False)
    if name != "Stock":
        mid = a.static_mesh_component.create_dynamic_material_instance(body_index, mis["MI_Jeepney_Paint_Stock"])
        col, metallic = PALETTE[name]
        mid.set_vector_parameter_value("PaintColor", unreal.LinearColor(col[0], col[1], col[2], 1))
        mid.set_scalar_parameter_value("PaintAmount", 1.0)
        if metallic is not None:
            mid.set_scalar_parameter_value("PaintMetallic", metallic)
            mid.set_scalar_parameter_value("PaintMetallicAmount", 1.0)
    actors.append(a)
shoot("ue_tex_colours", 30, 18, len(COLOURS) * jw * 1.6, 40, (0, 0, 110))
remove(actors)
json.dump(info, open(os.path.join(OUT, "jeepney_textures_preview_ue.json"), "w"), indent=1, default=str)
say("done, errors %d" % len(info["errors"]))
