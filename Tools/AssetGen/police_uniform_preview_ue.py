"""Headless with -Render. Renders a Character Customizer body wearing the police uniform, CC's own colours next to the
PNP instances from police_uniform_ue.py, in a throwaway map (nothing saved), to Saved/AssetGen/preview/police/ue_<shot>.png.
Each piece is its own SkeletalMeshActor in the reference pose (they share CCMH_Skeleton, so they line up unposed).
CC's own looks use its apparel-table colour options (Main Tint / Print) on dynamic instances, as the customizer does.
POLICE_SHOTS=<prefix> renders only the shots whose name starts with it.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\police_uniform_preview_ue.py -Render"""
import math
import os

import unreal

OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "preview", "police")
EXPOSURE = 10.0
CC = "/Game/CharacterCustomizer/Characters/CCMH"
AP = CC + "/Apparel/ApparelPack_01"
PNP = "/Game/Characters/CC/Apparel/Police"
TEX = {"dark": AP + "/Male/UpperBody/Police_Shirt_01/T_Police_Shirt_01_Dark",
       "light": AP + "/Male/UpperBody/Police_Shirt_01/T_Police_Shirt_01_Light"}
MESH = {
    ("M", "body"): CC + "/Meshes/CCMH_Body_Male", ("M", "head"): CC + "/Meshes/CCMH_Head_Male",
    ("F", "body"): CC + "/Meshes/CCMH_Body_Female", ("F", "head"): CC + "/Meshes/CCMH_Head_Female",
    ("M", "shirtA"): AP + "/Male/UpperBody/Police_Shirt_01/Police_Shirt_01A",
    ("M", "shirtB"): AP + "/Male/UpperBody/Police_Shirt_01/Police_Shirt_01B",
    ("F", "shirtA"): AP + "/Female/UpperBody/Police_Shirt_01/Police_Shirt_01A",
    ("F", "shirtB"): AP + "/Female/UpperBody/Police_Shirt_01/Police_Shirt_01B",
    ("M", "pants"): AP + "/Male/LowerBody/Police_Pants_01/Police_Pants_01",
    ("F", "pants"): AP + "/Female/LowerBody/Police_Pants_01/Police_Pants_01",
    ("M", "cap"): AP + "/Male/Head/Officer_Hat_01/Officer_Hat_01", ("F", "cap"): AP + "/Male/Head/Officer_Hat_01/Officer_Hat_01",
    ("M", "boots"): AP + "/Male/Footwear/Combat_Boots_01/Combat_Boots_01",
    ("F", "boots"): AP + "/Female/Footwear/Combat_Boots_01/Combat_Boots_01",
}
# Looks: per piece, slot -> ("mi", path) | ("cc", {param: value}) (a dynamic instance of the slot's material with CC's
# table-row values, as the customizer applies them). Pieces left out use the mesh's own materials.
CC_PANTS = {"M": {"Tint": (0.0625, 0.0625, 0.0625)}, "F": {"Tint": (0.0469, 0.0469, 0.0469), "Tint R": (0.0469, 0.0469, 0.0469)}}
CC_CAP = {"Tint": (0.04286, 0.063296, 0.104167), "Tint R": (0.041667, 0.041667, 0.041667), "Tint G": (0.526042, 0.391512, 0.106432)}


def row_slots(table, row_name):
    """A table row's first colour option as the customizer applies it: per slot, a dynamic instance of the Material
    Override (or the mesh's own) with Main Tint -> Tint, Tint R/G/B, Print."""
    import json
    rows = json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(unreal.load_asset(table)))
    row = next(r for r in rows if r["Name"] == row_name)
    out = {}
    for i, s in enumerate(row["Material Definitions"][0]["Material Collection"]):
        params = {"Tint": s["Main Tint"], "Tint R": s["Tint R"], "Tint G": s["Tint G"], "Tint B": s["Tint B"]}
        params = {k: (v["R"], v["G"], v["B"]) for k, v in params.items()}
        if s["Print"] not in ("None", ""):
            params["Print"] = s["Print"].split("'")[1] if "'" in s["Print"] else s["Print"]
        mo = s["Material Override"]
        out[i] = ("cc", params, None if mo in ("None", "") else (mo.split("'")[1] if "'" in mo else mo))
    return out


def look(sex, shirt, pnp):
    if pnp == "row":   # straight from the PNP rows police_uniform_rows_ue.py added
        return {shirt: row_slots(AP + "/DT_Apparel_%s_UpperBody+" % sex, "PNP_Shirt_01B"),
                "pants": row_slots(AP + "/DT_Apparel_%s_LowerBody+" % sex, "PNP_Pants_01"),
                "cap": row_slots(AP + "/DT_Apparel_%s_Headwear+" % sex, "PNP_Cap_01")}
    if pnp:
        return {shirt: {0: ("mi", PNP + "/MI_PNP_Shirt_01")}, "pants": {0: ("mi", PNP + "/MI_PNP_Trousers_" + sex)},
                "cap": {0: ("mi", PNP + "/MI_PNP_Cap_01")}}
    return {shirt: {0: ("cc", {"Print": TEX[pnp is None and "light" or "dark"]})}, "pants": {0: ("cc", CC_PANTS[sex])},
            "cap": {0: ("cc", CC_CAP)}}


# (name, sex, shirt, look, camera yaw around the body (0 = in front), pitch, distance cm, fov, target height cm)
FULL, CLOSE = (300, 40, 95), (140, 35, 145)
SHOTS = [
    ("cc_dark_full", "M", "shirtB", False, 25, 5) + FULL,
    ("cc_light_full", "M", "shirtB", None, 25, 5) + FULL,
    ("pnp_full", "M", "shirtB", True, 25, 5) + FULL,
    ("pnp_front", "M", "shirtB", True, 0, 3) + FULL,
    ("pnp_close", "M", "shirtB", True, 20, 5) + CLOSE,
    ("pnp_side_patch", "M", "shirtB", True, -80, 5) + CLOSE,
    ("pnp_back", "M", "shirtB", True, 160, 8) + FULL,
    ("pnp_long_full", "M", "shirtA", True, 25, 5) + FULL,
    ("pnp_f_full", "F", "shirtB", True, 25, 5) + FULL,
    ("pnp_f_close", "F", "shirtB", True, 20, 5) + CLOSE,
    ("cc_dark_f_full", "F", "shirtB", False, 25, 5) + FULL,
    ("row_pnp_full", "M", "shirtB", "row", 25, 5) + FULL,
    ("row_pnp_f_full", "F", "shirtB", "row", 25, 5) + FULL,
]


def say(msg):
    unreal.log_warning("[POLICE] " + msg)


os.makedirs(OUT, exist_ok=True)
for cvar in ("Editor.AsyncTextureCompilation 0", "Editor.AsyncStaticMeshCompilation 0", "Editor.AsyncSkeletalMeshCompilation 0"):
    unreal.SystemLibrary.execute_console_command(None, cvar)
meshes = {}
for k, p in MESH.items():
    m = unreal.load_asset(p)
    if not m:
        say("MISSING mesh " + p)
    meshes[k] = m


def textures_of(mat, out):
    """A commandlet never streams textures: collect every texture a material uses (through its parents) to pin."""
    while mat is not None:
        if isinstance(mat, unreal.MaterialInstance):
            for t in mat.get_editor_property("texture_parameter_values"):
                v = t.get_editor_property("parameter_value")
                if v:
                    out.add(v)
            mat = mat.get_editor_property("parent")
        else:
            try:
                for v in unreal.MaterialEditingLibrary.get_used_textures(mat):
                    out.add(v)
            except Exception:
                pass
            mat = None


mats, texs = set(), set(unreal.load_asset(p) for p in TEX.values())
for m in meshes.values():
    if m:
        for sm in m.get_editor_property("materials"):
            mi = sm.get_editor_property("material_interface")
            if mi:
                mats.add(mi)
for n in ("MI_PNP_Shirt_01", "MI_PNP_Trousers_M", "MI_PNP_Trousers_F", "MI_PNP_Cap_01"):
    mats.add(unreal.load_asset(PNP + "/" + n))
for mi in mats:
    textures_of(mi, texs)
for t in texs:
    try:
        t.set_editor_property("never_stream", True)   # in memory only, never saved
    except Exception:
        pass
for mi in mats:   # compile now, or the capture catches them still compiling (default material)
    unreal.MaterialEditingLibrary.get_statistics(mi)
say("%d materials, %d textures pinned" % (len(mats), len(texs)))

unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ell = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def light(pitch, yaw, intensity):
    a = ell.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.Rotator(0, pitch, yaw))
    c = a.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity", intensity)


light(-40, -150, 6.0)   # key from the front-left (the body faces +X)
light(-20, 40, 2.0)
light(-25, 150, 2.0)
light(-80, 0, 1.5)
light(-10, 180, 2.5)    # low front fill, for the trousers
light(-30, 0, 3.0)      # from behind, for the back shot
floor = ell.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -5))
floor.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
floor.set_actor_scale3d(unreal.Vector(40, 40, 0.1))
cm = unreal.load_asset("/Engine/MapTemplates/Sky/DaylightAmbientCubemap")
if cm:
    sky = ell.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
    sc = sky.get_component_by_class(unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    sc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
    sc.set_editor_property("cubemap", cm)
    sc.set_editor_property("intensity", 1.0)
    sc.recapture_sky()

rt = unreal.RenderingLibrary.create_render_target2d(world, 900, 1200, unreal.TextureRenderTargetFormat.RTF_RGBA8)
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

ROT = unreal.Rotator(0, 0, -90)   # the meshes face +Y; turn them to face +X
pieces = {}   # (sex, piece) -> component, spawned once, hidden when not in the shot


def piece(sex, name):
    key = (sex, name)
    if key not in pieces:
        a = ell.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0), ROT)
        comp = a.skeletal_mesh_component
        try:
            comp.set_skeletal_mesh_asset(meshes[key])
        except Exception:
            comp.set_skinned_asset_and_update(meshes[key])
        comp.set_editor_property("forced_lod_model", 1)
        pieces[key] = comp
        if name != "body":   # follow the body's bones, as CC does (the female body is shorter than the male hat's pose)
            comp.set_leader_pose_component(piece(sex, "body"))
    return pieces[key]


def logged_params(comp):
    m = comp.get_material(0)
    if m:
        say("body material %s textures: %s" % (m.get_name(), [str(n) for n in unreal.MaterialEditingLibrary.get_texture_parameter_names(m)
                                                              if "ask" in str(n) or "Region" in str(n)]))


only = os.environ.get("POLICE_SHOTS", "")
first = True
for name, sex, shirt, pnp, yaw, pitch, dist, fov, tz in SHOTS:
    if only and not name.startswith(only):
        continue
    want = {"body", "head", shirt, "pants", "cap", "boots"}
    for (s, n), comp in pieces.items():
        comp.set_visibility(s == sex and n in want, True)
    lk = look(sex, shirt, pnp)
    for n in want:
        comp = piece(sex, n)
        comp.set_visibility(True, True)
        mesh_mats = meshes[(sex, n)].get_editor_property("materials")
        for i, sm in enumerate(mesh_mats):   # back to the mesh's own, then this look's
            comp.set_material(i, sm.get_editor_property("material_interface"))
        for slot, spec in lk.get(n, {}).items():
            kind, val = spec[0], spec[1]
            if kind == "mi":
                comp.set_material(slot, unreal.load_asset(val))
            else:
                base = unreal.load_asset(spec[2]) if len(spec) > 2 and spec[2] else \
                    mesh_mats[slot].get_editor_property("material_interface")
                mid = comp.create_dynamic_material_instance(slot, base)
                for p, v in val.items():
                    if isinstance(v, str):
                        mid.set_texture_parameter_value(p, unreal.load_asset(v))
                    else:
                        mid.set_vector_parameter_value(p, unreal.LinearColor(v[0], v[1], v[2], 1.0))
    if first:
        logged_params(piece(sex, "body"))
        first = False
    y, p = math.radians(yaw), math.radians(pitch)
    loc = unreal.Vector(dist * math.cos(p) * math.cos(y), dist * math.cos(p) * math.sin(y), tz + dist * math.sin(p))
    cam.set_actor_location_and_rotation(loc, unreal.Rotator(0, -pitch, yaw + 180), False, False)
    c.set_editor_property("fov_angle", fov)
    for _ in range(4):
        c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, OUT, "ue_%s.png" % name)
    say("ue_%s.png" % name)
say("done")
