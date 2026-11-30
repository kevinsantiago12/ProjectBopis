"""Headless. Makes the PNP-coloured police uniform: child material instances of the Character Customizer's police
pieces, in /Game/Characters/CC/Apparel/Police/. The CC originals are never changed. Re-running updates the instances.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\police_uniform_ue.py

Target: the PNP general office uniform of 1997-2014 (so 2002): a blue-grey short-sleeve shirt, dark navy trousers and
a dark navy peaked cap. Sources and the reasoning behind the values: TechnicalDesignSpec, "NPC characters (CC2)" ->
"PNP police uniform".

The shirt's colour is all in its Print texture (T_Police_Shirt_01_Light / _Dark, opaque everywhere), and the apparel
master lays Print over the tinted base, so no tint reaches it. The PNP shirt therefore drops the Print and feeds the
light-blue texture in as Base Color instead, where Tint multiplies it. Everything printed on that texture (the sleeve
patches, the buttons) takes the tint too.

The Character Customizer sets Tint / Tint R / G / B / Print on its own dynamic instance from the apparel table row's
colour option (Main Tint etc.), so a table colour option that uses these must carry the same values (TINTS below)."""
import unreal

DEST = "/Game/Characters/CC/Apparel/Police"
CC = "/Game/CharacterCustomizer/Characters/CCMH/Apparel"
SHIRT_TEX = CC + "/ApparelPack_01/Male/UpperBody/Police_Shirt_01/T_Police_Shirt_01_Light"
NO_PRINT = "/Game/CharacterCustomizer/Base_Materials/Textures/T_Transparent"

# linear colour multipliers (what goes into Tint / Main Tint)
SHIRT_TINT = (0.95, 0.66, 0.58)       # light blue #819DCC (texture average) -> grey periwinkle, about #7A8AAB
NAVY = (0.025, 0.03, 0.07)            # about #2C304B: trousers and the cap's crown (CC's own trousers: 0.0625 grey)
TINTS = {
    # name: (parent, {vector param: value}, {texture param: asset})
    "MI_PNP_Shirt_01": (CC + "/ApparelPack_01/Male/UpperBody/Police_Shirt_01/MI_Police_Shirt_01",
                        {"Tint": SHIRT_TINT}, {"Print": NO_PRINT, "Base Color": SHIRT_TEX}),
    # male Police_Pants_01, slot 0 (the trousers; slot 1 is the belt, kept)
    "MI_PNP_Trousers_M": (CC + "/Male/LowerBody/Suit_Pants_01/MI_Suit_Pants", {"Tint": NAVY}, {}),
    # female Police_Pants_01, slot 0; Tint R is the slacks' masked trim, near-black as in CC's own table row
    "MI_PNP_Trousers_F": (CC + "/ApparelPack_01/Female/LowerBody/Slacks_01/MI_Slacks_01",
                          {"Tint": NAVY, "Tint R": (0.047, 0.047, 0.047)}, {}),
    # Officer_Hat_01, slot 0 (slot 1 is the badge, kept); Tint R (visor) and Tint G (cord) as CC's "Blue" option
    "MI_PNP_Cap_01": (CC + "/ApparelPack_01/Male/Head/Officer_Hat_01/MI_Officer_Hat_01",
                      {"Tint": NAVY, "Tint R": (0.0417, 0.0417, 0.0417), "Tint G": (0.526, 0.3915, 0.1064)}, {}),
}


def say(msg):
    unreal.log_warning("[POLICE] " + msg)


mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
if not eal.does_directory_exist(DEST):
    eal.make_directory(DEST)
for name, (parent_path, vectors, textures) in TINTS.items():
    parent = unreal.load_asset(parent_path)
    if not parent:
        say("MISSING parent %s, skipped %s" % (parent_path, name))
        continue
    path = DEST + "/" + name
    mi = unreal.load_asset(path) if eal.does_asset_exist(path) else \
        tools.create_asset(name, DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    for p, (r, g, b) in vectors.items():
        mel.set_material_instance_vector_parameter_value(mi, p, unreal.LinearColor(r, g, b, 1.0))
    for p, t in textures.items():
        mel.set_material_instance_texture_parameter_value(mi, p, unreal.load_asset(t))
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi, only_if_is_dirty=False)
    say("%s <- %s %s %s" % (name, parent.get_name(), vectors, {k: v.split("/")[-1] for k, v in textures.items()}))
say("done")
