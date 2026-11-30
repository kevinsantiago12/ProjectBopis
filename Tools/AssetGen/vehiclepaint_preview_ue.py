"""Headless with -Render, read-only (a throwaway map; nothing is saved). Each VehicleVarietyPack vehicle in every
paint instance (vehiclepaint_import_ue.py), side by side in a grid in COLOURS order (left to right, then the next
row; a colour a body skips leaves its place out), to Saved/AssetGen/preview/vehiclepaint/ue_<Vehicle>_<view>.png.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\vehiclepaint_preview_ue.py -Render"""
import math
import os

import unreal

PACK = "/Game/VehicleVarietyPack/Meshes"
MATS = "/Game/ThirdPerson/Vehicles/VehiclePaint/Materials"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "preview", "vehiclepaint")
COLOURS = ["Stock", "White", "Silver", "Black", "Red", "Maroon", "Navy", "Beige"]
# mesh: {pack body material name: instance prefix}, instance folder
VEHICLES = {
    "SM_Hatchback": ({"M_Hatchback_Body": "Hatchback"}, "Hatchback"),
    "SM_Pickup": ({"M_Pickup_Body": "Pickup"}, "Pickup"),
    "SM_SUV": ({"M_SUV_Body": "SUV"}, "SUV"),
    "SM_SportsCar": ({"M_SportsCar_Body": "SportsCar"}, "SportsCar"),
    "SM_Truck_Box": ({"M_BoxTruck_Body": "BoxTruck_Cab", "M_BoxTruck_Box": "BoxTruck_Box"}, "BoxTruck"),
    # Volume 2 (vehiclepaint2_import_ue.py): children of the pack's own body instances
    "/Game/VehicleVarietyVol2/Meshes/SM_Sedan_01a": ({"Mi_Sedan_Body_01a": "Sedan"}, "Sedan"),
    "/Game/VehicleVarietyVol2/Meshes/SM_SUV_01a": ({"MI_SUV_Body_01a": "SUV2_Body", "MI_SUV_Pieces_01a": "SUV2_Trim"},
                                                   "SUV2"),
}
VIEWS = [("front", 35, 22), ("rear", 215, 22)]   # (name, camera yaw around the grid, pitch)
EXPOSURE = 10.0


def say(msg):
    unreal.log_warning("[VEHPAINT] " + msg)


os.makedirs(OUT, exist_ok=True)
# Before anything loads: a commandlet never ticks, so a texture or mesh that starts compiling asynchronously never
# finishes (textures stay placeholders, meshes don't draw at all: the first run came out black).
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncTextureCompilation 0")
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncStaticMeshCompilation 0")
unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ell = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
for a in eal.list_assets(MATS, recursive=True):
    m = unreal.load_asset(a)
    # full mips on everything the instances sample (the masks too): a commandlet never streams them in, and a
    # low-mip mask fades wide at the seams, which looks like the edge fringe the masks' growth fixes
    for t in unreal.MaterialEditingLibrary.get_material_used_textures(m) or []:
        t.set_editor_property("never_stream", True)
    unreal.MaterialEditingLibrary.get_statistics(m)


def light(pitch, yaw, intensity):
    a = ell.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.Rotator(0, pitch, yaw))
    c = a.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity", intensity)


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
c.set_editor_property("fov_angle", 40)

# VEHPAINT_TRY=1: the masks from Saved/AssetGen/import/vehiclepaint/ and the colours from vehiclepaint_palette.py,
# put on the instances in memory only (nothing is saved), to check a change before applying it. To .../try/.
if os.environ.get("VEHPAINT_TRY") == "1":
    import sys
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from vehiclepaint_palette import PALETTE
    src = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "import", "vehiclepaint")
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mel = unreal.MaterialEditingLibrary
    for a in eal.list_assets(MATS, recursive=True):
        mi = unreal.load_asset(a)
        if not isinstance(mi, unreal.MaterialInstanceConstant):
            continue
        prefix, colour = mi.get_name()[3:].rsplit("_Paint_", 1)   # MI_<Prefix>_Paint_<Colour>
        tname = "T_%s_PaintMask" % prefix.replace("_", "")         # BoxTruck_Cab -> BoxTruckCab
        tpath = "/Game/_VehPaintTry/" + tname
        if not eal.does_asset_exist(tpath):
            task = unreal.AssetImportTask()
            task.filename = os.path.join(src, tname + ".png")
            task.destination_path = "/Game/_VehPaintTry"
            task.destination_name = tname
            task.automated = True
            task.save = False
            tools.import_asset_tasks([task])
            t = unreal.load_asset(tpath)
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
            t.set_editor_property("srgb", False)
            t.set_editor_property("never_stream", True)
        mel.set_material_instance_texture_parameter_value(mi, "PaintMask", unreal.load_asset(tpath))
        if colour in PALETTE:
            pc = PALETTE[colour][0]
            mel.set_material_instance_vector_parameter_value(mi, "PaintColor", unreal.LinearColor(pc[0], pc[1], pc[2], 1))
        mel.update_material_instance(mi)
        mel.get_statistics(mi)
    say("trying the new masks and colours (not saved)")
    OUT = os.path.join(OUT, "try")
    os.makedirs(OUT, exist_ok=True)

only = os.environ.get("VEHPAINT_ONLY", "")   # e.g. "Hatchback" or "Sedan,SUV2": only those vehicles
for mesh_name, (slots, folder) in VEHICLES.items():
    if only and folder not in only.split(","):
        continue
    mesh = unreal.load_asset(mesh_name if mesh_name.startswith("/Game/") else PACK + "/" + mesh_name)
    mesh_name = mesh.get_name()
    b = mesh.get_bounding_box()
    say("%s: %d verts at LOD0, bounds %s to %s" % (mesh_name, unreal.EditorStaticMeshLibrary.get_number_verts(mesh, 0),
                                                  b.min, b.max))   # the vert count also waits for the build
    for s in mesh.get_editor_property("static_materials"):   # full mips: a commandlet never streams them in
        if s.material_interface:
            texs = list(unreal.MaterialEditingLibrary.get_material_used_textures(s.material_interface) or [])
            if isinstance(s.material_interface, unreal.MaterialInstance):   # (comes back empty for some)
                texs += [p.parameter_value for p in s.material_interface.get_editor_property(
                    "texture_parameter_values") or [] if p.parameter_value]
            for t in texs:
                t.set_editor_property("never_stream", True)
    length, width, height = b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z
    body_slots = {}
    for i, s in enumerate(mesh.get_editor_property("static_materials")):
        mat = s.material_interface.get_name() if s.material_interface else ""
        if mat in slots:
            body_slots[i] = slots[mat]
    actors = []
    k = 0
    for colour in COLOURS:
        mis = {i: unreal.load_asset("%s/%s/MI_%s_Paint_%s" % (MATS, folder, prefix, colour))
               for i, prefix in body_slots.items()}
        if not all(mis.values()):
            continue
        col, row = k % 4, k // 4
        # each car centred on its grid spot, whatever its pivot
        loc = unreal.Vector(-row * (length + 250) - (b.min.x + b.max.x) / 2.0,
                            col * (width + 120) - (b.min.y + b.max.y) / 2.0, -b.min.z)
        a = ell.spawn_actor_from_class(unreal.StaticMeshActor, loc)
        smc = a.static_mesh_component
        smc.set_mobility(unreal.ComponentMobility.MOVABLE)
        smc.set_static_mesh(mesh)
        for i, mi in mis.items():
            smc.set_material(i, mi)
        actors.append(a)
        k += 1
    rows = (k + 3) // 4
    centre = unreal.Vector(-(rows - 1) * (length + 250) / 2.0, 1.5 * (width + 120), height * 0.4)
    extent = max(4 * (width + 120), rows * (length + 250))
    dist = extent * 1.25
    for view, yaw, pitch in VIEWS:
        y, p = math.radians(yaw), math.radians(pitch)
        loc = unreal.Vector(centre.x + dist * math.cos(p) * math.cos(y), centre.y + dist * math.cos(p) * math.sin(y),
                            centre.z + dist * math.sin(p))
        cam.set_actor_location_and_rotation(loc, unreal.Rotator(0, -pitch, yaw + 180), False, False)
        for _ in range(4):
            c.capture_scene()
        name = "ue_%s_%s.png" % (folder, view)
        unreal.RenderingLibrary.export_render_target(world, rt, OUT, name)
        say("%s (%d colours, body slots %s)" % (name, k, sorted(body_slots)))
    for a in actors:
        ell.destroy_actor(a)
