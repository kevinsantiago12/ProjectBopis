"""Headless. Builds the dead cop (the murdered patrolman, Mission 1's yard) from deadcop_bl.py's output:
  - A_DeadCop_Pose (one-frame clip on CCMH_Skeleton) and SM_DeadCop_Tarp in /Game/Characters/CC/DeadCop/;
  - CCMH_Preset_DeadCop: a copy of CCMH_Preset_PH_Male whose Default Options is one fixed look in the PNP uniform
    (user: "Make the CC a Preset so it does not reseed"), frozen from one run of RandomizeLook;
  - BP_DeadCop (/Game/ThirdPerson/Blueprints/CC/): a copy of BP_Player_Cutscene (a CC character with no gameplay
    code, no collision) that builds from that preset with randomizing off, the body holding the pose, the tarp on it.
Only new assets: re-running replaces them (the look is frozen again only if DEADCOP_NEW_LOOK=1). Then spawns it in a
throwaway map and checks what the construction script built.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\deadcop_build_ue.py"""
import os
import re
import sys

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tools", "AnimAuthoring", "lib"))
import uelib  # noqa: E402

WORK = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "deadcop")
DEST = "/Game/Characters/CC/DeadCop"
PRESET_SRC, PRESET = "/Game/Characters/CC/Presets/CCMH_Preset_PH_Male", "/Game/Characters/CC/Presets/CCMH_Preset_DeadCop"
BP_SRC, BP = "/Game/ThirdPerson/Blueprints/CC/BP_Player_Cutscene", "/Game/ThirdPerson/Blueprints/CC/BP_DeadCop"
SKELETON = "/Game/CharacterCustomizer/Characters/CCMH/Animation/CCMH_Skeleton"
TARP_MI = "/Game/AsiaSlum/Material/MI_TarpCover_A_001_Blue"
OUTFIT = ("PNP_Shirt_01B", "PNP_Pants_01", "Combat_Boots_01")   # no cap (user: "Not worn")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def say(msg):
    unreal.log_warning("[DEADCOP] " + str(msg)[:900])


for cvar in ("Editor.AsyncTextureCompilation 0", "Editor.AsyncStaticMeshCompilation 0", "Editor.AsyncSkeletalMeshCompilation 0"):
    unreal.SystemLibrary.execute_console_command(None, cvar)
if not eal.does_directory_exist(DEST):
    eal.make_directory(DEST)
skel = unreal.load_asset(SKELETON)
if not skel:   # find it by the body mesh
    skel = unreal.load_asset("/Game/CharacterCustomizer/Characters/CCMH/Meshes/CCMH_Body_Male").get_editor_property("skeleton")
say("skeleton " + skel.get_path_name())

# 1. the pose and the tarp
uelib.use_legacy_fbx_import()
pose = uelib.import_anim(os.path.join(WORK, "A_DeadCop_Pose.fbx"), DEST, "A_DeadCop_Pose", skel)
say("pose %s length %.3f" % (pose.get_path_name() if pose else None, pose.get_play_length() if pose else -1))
ui = unreal.FbxImportUI()
ui.set_editor_property("import_mesh", True)
ui.set_editor_property("import_as_skeletal", False)
ui.set_editor_property("import_materials", False)
ui.set_editor_property("import_textures", False)
ui.set_editor_property("import_animations", False)
ui.set_editor_property("automated_import_should_detect_type", False)
ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
d = ui.get_editor_property("static_mesh_import_data")
d.set_editor_property("combine_meshes", True)
d.set_editor_property("auto_generate_collision", False)
d.set_editor_property("import_uniform_scale", 1.0)
d.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
task = unreal.AssetImportTask()
for k, v in (("filename", os.path.join(WORK, "SM_DeadCop_Tarp.fbx")), ("destination_path", DEST),
             ("destination_name", "SM_DeadCop_Tarp"), ("automated", True), ("replace_existing", True), ("save", False),
             ("options", ui)):
    task.set_editor_property(k, v)
tools.import_asset_tasks([task])
tarp = unreal.load_asset(DEST + "/SM_DeadCop_Tarp")
tarp.set_material(0, unreal.load_asset(TARP_MI))
b = tarp.get_bounding_box()
say("tarp tris %d bounds %s .. %s" % (tarp.get_num_triangles(0), b.min, b.max))
eal.save_loaded_asset(tarp, only_if_is_dirty=False)

# 2. the look, frozen: one run of the double's RandomizeLook with the police outfit, then the PNP rows put in
look_file = os.path.join(WORK, "look.txt")
unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
ell = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if os.environ.get("DEADCOP_NEW_LOOK") == "1" or not os.path.exists(look_file):
    # the construction script reads the class defaults: changed in memory only (BP_Player_Cutscene is never saved)
    src_cls = unreal.load_asset(BP_SRC).generated_class()
    src_cdo = unreal.get_default_object(src_cls)
    for k, v in (("bUseSavedLook", False), ("bRandomizeLook", True), ("Outfits", ["Police_Officer"]),
                 ("Hairstyles", ["SidePart_01", "SidePart_02", "Buzzcut"]), ("BeardChance", 0.0)):
        src_cdo.set_editor_property(k, v)
    a = ell.spawn_actor_from_class(src_cls, unreal.Vector(0, 0, 100))
    cust = next(c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("CharacterCustomizer"))
    text = cust.get_editor_property("CC_Saved_Variables").export_text()
    ell.destroy_actor(a)
    with open(look_file, "w") as f:
        f.write(text)
    say("look frozen from RandomizeLook (%d chars)" % len(text))
text = open(look_file).read()
text = re.sub(r"(ApparelNames_[0-9A-Za-z_]+=)\([^)]*\)", lambda m: m.group(1) + "(" + ",".join('"%s"' % n for n in OUTFIT) + ")", text)
text = re.sub(r"(ApparelMaterialOptions_[0-9A-Za-z_]+=)\([^)]*\)", lambda m: m.group(1) + "(" + ",".join("0" for _ in OUTFIT) + ")", text)
text = re.sub(r"(Preset_[0-9A-Za-z_]+=)\"[^\"]*\"", lambda m: m.group(1) + "\"/Game/CharacterCustomizer/CharacterCustomizer_Core/Data/CC_Preset_DataAsset.CC_Preset_DataAsset_C'%s.%s'\"" % (PRESET, PRESET.split("/")[-1]), text)
say("look: hair %s, apparel %s, morphs %d" % (re.search(r"HairNames_[^=]+=(\([^)]*\))", text).group(1),
    re.search(r"ApparelNames_[^=]+=(\([^)]*\))", text).group(1), text.count("PropertyName_")))
say("head shapes: %s" % sorted(set(re.findall(r'"(shp_head_[a-z]+_0\d)"', text))))

# 3. the preset
preset = unreal.load_asset(PRESET) if eal.does_asset_exist(PRESET) else eal.duplicate_asset(PRESET_SRC, PRESET)
opts = preset.get_editor_property("Default Options")
err = opts.import_text(text)
preset.set_editor_property("Default Options", opts)
eal.save_loaded_asset(preset, only_if_is_dirty=False)
check = preset.get_editor_property("Default Options").export_text()
say("preset %s, Default Options apparel now %s" % (PRESET, re.search(r"ApparelNames_[^=]+=(\([^)]*\))", check).group(1)))

# 4. the Blueprint
fresh = not eal.does_asset_exist(BP)   # an existing one is updated in place (its references stay)
bp = eal.duplicate_asset(BP_SRC, BP) if fresh else unreal.load_asset(BP)
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("Preset", preset)
cdo.set_editor_property("bUseSavedLook", False)
cdo.set_editor_property("bRandomizeLook", False)
look = cdo.get_editor_property("Look")
look.import_text(text)
cdo.set_editor_property("Look", look)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
mesh_handle, mesh = None, None
for h in handles:
    o = lib.get_object(lib.get_data(h))
    if isinstance(o, unreal.SkeletalMeshComponent) and mesh is None:
        mesh_handle, mesh = h, o
mesh.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
play = unreal.SingleAnimationPlayData()
play.set_editor_property("anim_to_play", pose)
play.set_editor_property("saved_looping", False)
play.set_editor_property("saved_playing", False)
play.set_editor_property("saved_position", 0.0)
play.set_editor_property("saved_play_rate", 0.0)
mesh.set_editor_property("animation_data", play)
tc, fail = None, ""
for h in handles:
    o = lib.get_object(lib.get_data(h))
    if isinstance(o, unreal.StaticMeshComponent) and o.get_name().startswith("Tarp"):
        tc = o
if tc is None:
    params = unreal.AddNewSubobjectParams(parent_handle=mesh_handle, new_class=unreal.StaticMeshComponent, blueprint_context=bp)
    th, fail = sds.add_new_subobject(params)
    sds.rename_subobject(th, unreal.Text("Tarp"))
    tc = lib.get_object(lib.get_data(th))
tc.set_editor_property("static_mesh", tarp)
tc.set_collision_profile_name("NoCollision")
tc.set_editor_property("can_ever_affect_navigation", False)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)
say("BP %s saved (tarp add: %s)" % (BP, fail))

# 5. check: what the construction script builds
cls = unreal.load_asset(BP).generated_class()
a = ell.spawn_actor_from_class(cls, unreal.Vector(0, 0, 96))
for c in a.get_components_by_class(unreal.SceneComponent):
    extra = ""
    if isinstance(c, unreal.SkeletalMeshComponent):
        m = c.get_skinned_asset()
        ad = c.get_editor_property("animation_data")
        extra = " mesh=%s mode=%s anim=%s tags=%s" % (m.get_name() if m else None, c.get_editor_property("animation_mode"),
                                                    ad.anim_to_play.get_name() if ad.anim_to_play else None, [str(t) for t in c.component_tags])
    elif isinstance(c, unreal.StaticMeshComponent):
        extra = " sm=%s parent=%s coll=%s" % (c.static_mesh.get_name() if c.static_mesh else None,
                                             c.get_attach_parent().get_name() if c.get_attach_parent() else None, c.get_collision_profile_name())
    say("  built %s (%s)%s" % (c.get_name(), c.get_class().get_name(), extra))
cust = next(c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("CharacterCustomizer"))
applied = cust.get_editor_property("CC_Saved_Variables").export_text()
say("applied apparel %s, hair %s" % (re.search(r"ApparelNames_[^=]+=(\([^)]*\))", applied).group(1),
                                    re.search(r"HairNames_[^=]+=(\([^)]*\))", applied).group(1)))
b2 = ell.spawn_actor_from_class(cls, unreal.Vector(300, 0, 96))
cust2 = next(c for c in b2.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("CharacterCustomizer"))
say("a second spawn has the same look: %s" % (cust2.get_editor_property("CC_Saved_Variables").export_text() == applied))
say("done")
