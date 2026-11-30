"""Headless, new assets only (anything that exists is kept, so the editor can stay open). Colour variants for the
VehicleVarietyPack Volume 2 bodies in Bopis, as material instances next to Volume 1's, under
/Game/ThirdPerson/Vehicles/VehiclePaint/Materials/<Vehicle>/MI_<Body>_Paint_<Colour>.

Volume 2 can already recolour: its M_Master paints diffuse x lerp(Flat Colour, Masked Colour, Colour Mask). So each
instance is a child of the pack's own body instance with only "03c - Masked Colour" changed: no new material, no new
shaders. The value is the palette colour (vehiclepaint_palette.py, as Volume 1) divided by the diffuse's median under
the mask (vehiclepaint2_calib_bl.py, Saved/AssetGen/import/vehiclepaint2/vehiclepaint2.json), so a colour comes out
the same as on Volume 1's cars. _Stock is the pack's own colour. Silver can't be metallic here (the pack's metalness
comes from its ORM for the whole material, lamps included, not the paint alone), and at Volume 1's 0.42 it read as a
second white. So it's a darker, non-metallic grey (NONMETAL), about how Volume 1's metallic silver reads.

The SUV's paint is on two slots, the body (M_Exterior_01a) and its trim (M_Details_01a): set both to the same colour.
VEHPAINT2_UPDATE_COLOURS=1 (editor closed) sets the existing instances' colours again after a palette change.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\vehiclepaint2_import_ue.py"""
import json
import os
import sys

import unreal

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from vehiclepaint_palette import PALETTE  # noqa: E402

PACK = "/Game/VehicleVarietyVol2/Materials"
MATS = "/Game/ThirdPerson/Vehicles/VehiclePaint/Materials"
CALIB = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "import", "vehiclepaint2", "vehiclepaint2.json")
PARAM = "03c - Masked Colour"
# instance prefix: (folder, the pack's body instance it's a child of)
BODIES = {
    "Sedan": ("Sedan", "Sedan/Mi_Sedan_Body_01a"),
    "SUV2_Body": ("SUV2", "SUV/MI_SUV_Body_01a"),
    "SUV2_Trim": ("SUV2", "SUV/MI_SUV_Pieces_01a"),
}
NONMETAL = {"Silver": (0.22, 0.225, 0.23)}   # palette colours that rely on metallic in Volume 1
UPDATE = os.environ.get("VEHPAINT2_UPDATE_COLOURS") == "1"
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def say(msg):
    unreal.log_warning("[VEHPAINT2] " + msg)


calib = json.load(open(CALIB))
made = kept = 0
for prefix, (folder, parent_rel) in BODIES.items():
    parent = unreal.load_asset(PACK + "/" + parent_rel)
    median = calib[parent.get_name()]["median"]
    for colour in ["Stock"] + list(PALETTE):
        name = "MI_%s_Paint_%s" % (prefix, colour)
        path = "%s/%s/%s" % (MATS, folder, name)
        value = None
        if colour != "Stock":
            c = NONMETAL.get(colour, PALETTE[colour][0])
            value = unreal.LinearColor(c[0] / median[0], c[1] / median[1], c[2] / median[2], 1.0)
        if eal.does_asset_exist(path):
            kept += 1
            if not (UPDATE and value):
                continue
            mi = unreal.load_asset(path)
        else:
            mi = tools.create_asset(name, "%s/%s" % (MATS, folder), unreal.MaterialInstanceConstant,
                                    unreal.MaterialInstanceConstantFactoryNew())
            mel.set_material_instance_parent(mi, parent)
            made += 1
        if value:
            mel.set_material_instance_vector_parameter_value(mi, PARAM, value)
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, False)
        say("%s  %s" % (name, "pack colour" if value is None else
                        "Masked Colour (%.3f, %.3f, %.3f)" % (value.r, value.g, value.b)))
say("%d made, %d already there%s" % (made, kept, " (colours updated)" if UPDATE else ""))
