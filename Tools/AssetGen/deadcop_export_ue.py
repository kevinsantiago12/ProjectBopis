"""Headless with -Render (skeletal meshes need it). Exports what the dead cop's tarp is draped over in Blender: the CC male
body and head, the PNP uniform's meshes and the Mannequin death clips, as FBX in Saved/AssetGen/deadcop/fbx/.
Existing files are kept (delete one to export it again).
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\deadcop_export_ue.py -Render"""
import os
import sys

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tools", "AnimAuthoring", "lib"))
import uelib  # noqa: E402

OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "deadcop", "fbx")
CC = "/Game/CharacterCustomizer/Characters/CCMH"
AP = CC + "/Apparel/ApparelPack_01/Male"
ASSETS = {
    "Body.fbx": CC + "/Meshes/CCMH_Body_Male",
    "Head.fbx": CC + "/Meshes/CCMH_Head_Male",
    "Shirt.fbx": AP + "/UpperBody/Police_Shirt_01/Police_Shirt_01B",
    "Pants.fbx": AP + "/LowerBody/Police_Pants_01/Police_Pants_01",
    "Boots.fbx": AP + "/Footwear/Combat_Boots_01/Combat_Boots_01",
}
for n in ("Back_01", "Front_01", "Front_02", "Front_03", "Left_01", "Right_01"):
    ASSETS["MM_Death_%s.fbx" % n] = "/Game/Characters/Mannequins/Anims/Death/MM_Death_" + n
# The Lyra deaths end mid-fall (ragdoll takes over in the game); the shootdodge landings end on the back, on the floor.
for n in ("anim_Dodge_End_Bwd_P", "anim_Dodge_End_Bwd_Left_P", "anim_Dodge_End_Bwd_Right_P", "anim_Dodge_Idle_P",
          "anim_Prone_Bwd_Aim_Mid_P"):
    ASSETS[n + ".fbx"] = "/Game/Dodge_Prone_Anim_Set/Animations/Dodge/" + n

os.makedirs(OUT, exist_ok=True)
info = {}
for name, path in ASSETS.items():
    uelib.export_asset(path, os.path.join(OUT, name), info)
for e in info.get("errors", []):
    unreal.log_warning("[DEADCOP] export error: " + e)
unreal.log_warning("[DEADCOP] exports %s" % info.get("exports"))
unreal.log_warning("[DEADCOP] files %s" % sorted(os.listdir(OUT)))
