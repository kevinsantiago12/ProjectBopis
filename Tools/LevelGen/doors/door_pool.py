"""The picture doors: which combinations exist (user 2026-12-10: "replace the doors that are not interactable to be textures of
a door or door behind a grille, use color maps to make color variations of the grille and door").

Pure data, read by create_picture_doors_ue.py (which makes one material instance per entry) and by the generator
(passes/walls.py, which draws from them). One plane per door: the grille is part of the picture, never a mesh.
A change here needs create_picture_doors_ue.py run again before the plan is placed."""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "..", "..", "ArtSource", "Generated", "2026-12-10"))
with open(os.path.join(SRC, "derived", "doors.json"), encoding="utf-8") as _f:
    INFO = json.load(_f)

DOORS = {"Flush": ("door_flush_0", "Wood", 0.75), "Panel": ("door_panel_0", "Wood", 0.75),
         "Steel": ("door_steel_0", "Metal", 0.55), "Louvre": ("door_louvre_0", "Wood", 0.75)}
GRILLES = {"Diamond": "grille_diamond_0", "Bars": "grille_bars_0", "Lattice": "grille_lattice_0"}
DOOR_TINTS, GRILLE_TINTS, GAIN = INFO["door_tints"], INFO["grille_tints"], INFO["gain"]
PREFIX = "MI_BackAlleys_PDoor_"


def _pool():
    """Per door: three bare colours and six grilled ones (each grille twice). Grille and door never the same colour name."""
    rng = random.Random(2610)
    bare, grilled = [], []
    for d in DOORS:
        tints = rng.sample(sorted(DOOR_TINTS), len(DOOR_TINTS))
        for t in tints[:3]:
            bare.append(dict(name="%s%s_%s" % (PREFIX, d, t.capitalize()), door=d, tint=t, grille=None, gtint=None))
        for i, g in enumerate(sorted(GRILLES) * 2):
            t = tints[(3 + i) % len(tints)]
            gt = rng.choice([c for c in sorted(GRILLE_TINTS) if c != t])
            grilled.append(dict(name="%s%s_%s_%s_%s" % (PREFIX, d, t.capitalize(), g, gt.capitalize()),
                                door=d, tint=t, grille=g, gtint=gt))
    return bare, grilled


BARE, GRILLED = _pool()
ALL = BARE + GRILLED
assert len({e["name"] for e in ALL}) == len(ALL)

if __name__ == "__main__":
    for e in ALL:
        print(e["name"])
    print(len(BARE), "bare,", len(GRILLED), "behind a grille")
