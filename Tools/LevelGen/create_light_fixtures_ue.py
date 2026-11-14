"""Headless, new assets only (2026-11-13): light fixtures as Blueprints, each a fitting (mesh) and its light(s) together, to place by
hand (user: "you have mesh and lights together, can you mae those into BPs so I can place them easily?"). The same fittings, lights and
settings the level generator and the alley's light pass place as loose actors:

  BP_Light_WallBulb     the street's door bulb: SM_Light_A_002 (0.7) on a rust arm, a warm point light 87 cm under the fitting's top.
                        Pivot on the wall face; +X points out of the wall.
  BP_Light_HangingBulb  the rooms' bulb: SM_Light_A_002 (0.45) and its light 60 cm down. Pivot where it hangs from (the ceiling).
  BP_Light_WallTube     the street's fluorescent tube: SM_StreetLamp_05 + _06 glow (0.504), a cool point light 110 cm long. Pivot on the
                        wall face, centred on the tube; +X out of the wall.
  BP_Light_StreetLamp   the cobra lamp: SM_StreetLamp_02 (0.67), a spot light at its head pointing down and the fill under it (the
                        "Fill under directional lights" rule: 12% of the spot, half its reach, a 40 cm source). Pivot on the wall/pole;
                        +X along the arm.

Every component is Static (the lights bake). The fittings have no collision, don't affect navigation, cast no shadow (a bulb inside its
own glass would block it, 2026-11-09) and take the volumetric lightmap, as the placed ones do. Values from the placed templates in
Lvl_01_Slum (analysis/lights_dump_ue.py).

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\create_light_fixtures_ue.py
Writes into /Game/ThirdPerson/Blueprints/Lights. Existing assets are kept, never overwritten."""
import traceback

import unreal

DEST = "/Game/ThirdPerson/Blueprints/Lights"
BULB = "/Game/AsiaSlum/FBX/SM_Light_A_002"
BULB_MAT = "/Game/AsiaSlum/Material/MI_Light_A_001"
CUBE = "/Game/LevelPrototyping/Meshes/SM_Cube"
RUST = "/Game/ThirdPerson/BackAlleys/Materials/MI_BackAlleys_MetalSheet_Rust"
TUBE, GLOW = "/Game/Megapack/Meshes/Favela/SM_StreetLamp_05", "/Game/Megapack/Meshes/Favela/SM_StreetLamp_06"
GLOW_MAT = "/Game/Megapack/Material/Favela/MI_StopSupport_03"
LAMP = "/Game/Megapack/Meshes/Favela/SM_StreetLamp_02"
WARM, ROOM, COOL, SODIUM = (255, 184, 112), (255, 179, 107), (219, 255, 230), (255, 158, 77)
STATIC = unreal.ComponentMobility.STATIC
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary


def say(msg):
    unreal.log_warning("[FIXTURES] " + msg)


def v(x, y, z):
    return unreal.Vector(x, y, z)


def r(pitch, yaw, roll):
    return unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)


def add(bp, parent, cls, name):
    params = unreal.AddNewSubobjectParams(parent_handle=parent, new_class=cls, blueprint_context=bp)
    handle, fail = sds.add_new_subobject(params)
    if not fail.is_empty():
        raise RuntimeError("add %s: %s" % (name, fail))
    sds.rename_subobject(handle, unreal.Text(name))
    return lib.get_object(lib.get_data(handle))


def place(c, loc, rot=(0.0, 0.0, 0.0), scale=1.0):
    c.set_editor_property("relative_location", v(*loc))
    c.set_editor_property("relative_rotation", r(*rot))
    c.set_editor_property("relative_scale3d", v(scale, scale, scale) if not isinstance(scale, tuple) else v(*scale))
    c.set_editor_property("mobility", STATIC)


def fitting(bp, root, name, mesh, mat, loc, rot=(0.0, 0.0, 0.0), scale=1.0):
    c = add(bp, root, unreal.StaticMeshComponent, name)
    c.set_editor_property("static_mesh", unreal.load_asset(mesh))
    if mat:
        c.set_editor_property("override_materials", [unreal.load_asset(mat)])
    place(c, loc, rot, scale)
    c.set_editor_property("cast_shadow", False)
    c.set_editor_property("lightmap_type", unreal.LightmapType.FORCE_VOLUMETRIC)
    c.set_editor_property("can_ever_affect_navigation", False)
    c.set_editor_property("use_default_collision", False)
    c.set_collision_profile_name("NoCollision")
    return c


def light(bp, root, name, cls, loc, intensity, radius, colour, source, rot=(0.0, 0.0, 0.0), length=0.0, outer=0.0):
    c = add(bp, root, cls, name)
    place(c, loc, rot)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", intensity)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("source_radius", source)
    c.set_editor_property("light_color", unreal.Color(r=colour[0], g=colour[1], b=colour[2], a=255))
    c.set_editor_property("cast_shadows", True)
    if length:
        c.set_editor_property("source_length", length)
    if outer:
        c.set_editor_property("outer_cone_angle", outer)
        c.set_editor_property("inner_cone_angle", outer * 0.55)
    return c


def make(name, build):
    path = DEST + "/" + name
    if eal.does_asset_exist(path):
        say("%s exists, kept" % name)
        return
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.Actor)
    bp = tools.create_asset(name, DEST, unreal.Blueprint, f)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    root = next(h for h in handles if isinstance(lib.get_object(lib.get_data(h)), unreal.SceneComponent))
    lib.get_object(lib.get_data(root)).set_editor_property("mobility", STATIC)
    build(bp, root)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    say("%s saved (%d components)" % (name, len(sds.k2_gather_subobject_data_for_blueprint(bp)) - 1))


def wall_bulb(bp, root):
    k = 0.7
    fitting(bp, root, "Fitting", BULB, BULB_MAT, (26.0, 0.0, 0.0), scale=k)
    fitting(bp, root, "Arm", CUBE, RUST, (-2.1, -1.1, -1.1), scale=(0.292, 0.022, 0.022))          # 1 cm into the wall to the fitting
    light(bp, root, "Light", unreal.PointLightComponent, (26.0, 0.0, -124.0 * k), 4.5, 460.0, WARM, 3.0)


def hanging_bulb(bp, root):
    fitting(bp, root, "Fitting", BULB, BULB_MAT, (0.0, 0.0, 0.0), scale=0.45)
    light(bp, root, "Light", unreal.PointLightComponent, (0.0, 0.0, -59.8), 6.0, 650.0, ROOM, 3.0)


def wall_tube(bp, root):
    # street.py `_tube`: built by axes, X along the wall, Y down, Z out. With +X out of the wall here, that's yaw -90, roll 90, the tube
    # running along -Y; the fitting starts 60 cm along +Y so the tube is centred on the pivot, its base 1 cm off the wall.
    k = 0.504
    fitting(bp, root, "Fitting", TUBE, None, (1.0, 60.0, 0.0), (0.0, -90.0, 90.0), k)
    fitting(bp, root, "Glow", GLOW, GLOW_MAT, (1.0 + 7.9 * k, 60.0 - 6.7 * k, -11.9 * k), (0.0, -90.0, 90.0), k)
    light(bp, root, "Light", unreal.PointLightComponent, (21.0, 0.0, -8.0), 6.0, 520.0, COOL, 3.0, length=110.0)


def street_lamp(bp, root):
    # The mesh's arm runs along its -X (every lamp placed in Lvl_01_Slum has its head at its yaw + 180), so yaw 180 puts the head on +X:
    # 280 x scale out and 20 x scale up, the spot pointing straight down; the fill 25 cm under it. Brightness as the placed lamps (40 cd, 12 m).
    k = 0.67
    fitting(bp, root, "Fitting", LAMP, None, (0.0, 0.0, 0.0), (0.0, 180.0, 0.0), k)
    light(bp, root, "Light", unreal.SpotLightComponent, (280.0 * k, 0.0, 20.0 * k), 40.0, 1200.0, SODIUM, 8.0, rot=(-90.0, 0.0, 0.0), outer=66.0)
    light(bp, root, "Fill", unreal.PointLightComponent, (280.0 * k, 0.0, 20.0 * k - 25.0), 40.0 * 0.12, 600.0, SODIUM, 40.0)


try:
    if not eal.does_directory_exist(DEST):
        eal.make_directory(DEST)
    for name, build in (("BP_Light_WallBulb", wall_bulb), ("BP_Light_HangingBulb", hanging_bulb), ("BP_Light_WallTube", wall_tube),
                        ("BP_Light_StreetLamp", street_lamp)):
        try:
            make(name, build)
        except Exception:
            say("ERROR %s: %s" % (name, traceback.format_exc()))
except Exception:
    say("ERROR " + traceback.format_exc())
