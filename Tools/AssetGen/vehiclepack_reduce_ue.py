"""Headless, WRITES the pack (editor closed): shrinks the VehicleVarietyPack's textures in place with Unreal's own source
resize (TextureAssetActions), so every material, paint instance and mesh keeps pointing at the same assets.

The painted outside of each vehicle (what M_VehiclePaint recolours, its lamps, and the truck's box) goes to BODY (2048,
the paint masks' size); interior, underside and glass go to REST (1024). The demo maps' own textures are left alone.
The 4K source is gone afterwards. Run once on 2026-11-14; the 4K versions are in commit f1e0895d8
(git checkout f1e0895d8 -- Content/VehicleVarietyPack/Textures, editor closed).

VEHPACK_DRY=1: list what would change, touch nothing (safe with the editor open).
VEHPACK=vol2: Volume 2 (/Game/VehicleVarietyVol2) instead, run against its staging project before the files are
copied into Bopis (vehiclepack2_stage.ps1), so the 4K versions never reach Bopis. Its painted sets: the sedan's body,
the SUV's body and its trim ("Pieces"), each with its colour mask.
Run (editor closed): .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\vehiclepack_reduce_ue.py"""
import os

import unreal

VOL2 = os.environ.get("VEHPACK") == "vol2"
PACK = "/Game/VehicleVarietyVol2/Textures" if VOL2 else "/Game/VehicleVarietyPack/Textures"
BODY = 2048
REST = 1024
VOL2_BODY_SETS = {
    "TX_Sedan_Body_DIF", "TX_Sedan_Body_NRM", "TX_Sedan_Body_ORM", "TX_Sedan_Body_MASK",
    "TX_SUV_DIF_1", "TX_SUV_NRM_2", "TX_SUV_ORM_3", "TX_SUV_Body_MASK_01a",          # MI_SUV_Body_01a
    "TX_SUV_DIF_", "TX_SUV_NRM_", "TX_SUV_ORM_", "TX_SUV_Details_MASK_01a",          # MI_SUV_Pieces_01a
}
BODY_SETS = VOL2_BODY_SETS if VOL2 else {
    "TX_Hatchback_Diffuse_0", "TX_Hatchback_Normal_0", "TX_Hatchback_ORM_0", "TX_Hatchback_EMM_0",
    "TX_Pickup_Diffuse", "TX_Pickup_Normal", "TX_Pickup_ORM", "TX_Pickup_EMM",
    "TX_SUV_Main_Diffuse", "TX_SUV_Main_Normal", "TX_SUV_Main_ORM", "TX_SUV_Main_Emissive",
    "TX_SportsCar_Exterior_Diffuse", "TX_SportsCar_Exterior_Normal", "TX_SportsCar_Exterior_ORM",
    "TX_Sportscar_Exterior_Emissive",
    "TX_Truck_Exterior_Diffuse", "TX_Truck_Exterior_Normal", "TX_Truck_Exterior_ORM", "TX_Truck_Exterior_EMM",
    "TX_Truck_Box_Diffuse", "TX_Truck_Box_Normal", "TX_Truck_Box_ORM",
}
DEMO = {"TX_Asphalt_Dry_Diffuse", "TX_Asphalt_Dry_Normal", "TX_Asphalt_Wet_RGB", "TX_LUT_Adjustments",
        "TX_StudioLighting"}
DRY = os.environ.get("VEHPACK_DRY") == "1"
CONTENT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())


def say(msg):
    unreal.log_warning("[VEHREDUCE] " + msg)


def disk(t):   # the .uasset's size on disk
    rel = t.get_outermost().get_name()[len("/Game/"):]
    p = os.path.join(CONTENT, rel + ".uasset")
    return os.path.getsize(p) if os.path.exists(p) else 0


# a commandlet never ticks, so a texture rebuilt asynchronously would never finish before its save
unreal.SystemLibrary.execute_console_command(None, "Editor.AsyncTextureCompilation 0")
eal = unreal.EditorAssetLibrary
acts = unreal.TextureAssetActionsBlueprintFns
names = set()
before = after = 0
done = 0
for a in sorted(eal.list_assets(PACK, recursive=True)):
    t = unreal.load_asset(a)
    if not isinstance(t, unreal.Texture2D):
        continue
    name = t.get_name()
    names.add(name)
    if name in DEMO or name.startswith("TX_Default_"):
        continue
    target = BODY if name in BODY_SETS else REST
    w, h = t.blueprint_get_size_x(), t.blueprint_get_size_y()
    size0 = disk(t)
    before += size0
    if max(w, h) <= target:
        say("%-34s %dx%d already <= %d" % (name, w, h, target))
        after += size0
        continue
    if DRY:
        say("%-34s %dx%d -> %d  (%.1f MB on disk)" % (name, w, h, target, size0 / 1e6))
        continue
    r = acts.resize_texture_source(t, target)
    if r != unreal.TextureAssetActionsBlueprintReturn.SUCCESS:
        say("%-34s resize FAILED: %s" % (name, r))
        after += size0
        continue
    if t.get_editor_property("lod_bias") != 0:   # it adjusts the bias to keep the old output size where it can
        t.set_editor_property("lod_bias", 0)
    eal.save_loaded_asset(t, False)
    size1 = disk(t)
    after += size1
    done += 1
    say("%-34s %dx%d -> %dx%d  %.1f -> %.1f MB" % (name, w, h, t.blueprint_get_size_x(), t.blueprint_get_size_y(),
                                                   size0 / 1e6, size1 / 1e6))
    if done % 8 == 0:
        unreal.SystemLibrary.collect_garbage()

missing = BODY_SETS - names
if missing:
    say("BODY_SETS names not found in the pack: %s" % sorted(missing))
if DRY:
    say("dry run: %.0f MB of textures on disk, nothing changed" % (before / 1e6))
else:
    say("resized %d textures: %.0f MB -> %.0f MB on disk" % (done, before / 1e6, after / 1e6))
