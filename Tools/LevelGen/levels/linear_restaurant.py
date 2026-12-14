"""Level data: Mission 2, the restaurant block (`Lvl_02_Restaurant`; paper layout Design Document/Linear_Restaurant_Layout.json
from Tools/LevelGen/layout_linear_restaurant.mjs: never edit the JSON, edit the .mjs).

User 2026-12-14: "Do the same process from Level 1 to do the dressing on the level". Level 1's process (sections 1-2, 2026-11-09):
the built-up mass round the route becomes slum houses through the arena's house passes, their fronts unaligned, a real street
(road panels, sidewalk, curb), then the arena's dressing passes and its ground, litter and props passes. Here that runs on every
house: there is no compound (the alleys are "similar to what we have in the arena", user 2026-11-13), so no house is plain.

What this level does NOT build: the buildings the player enters. `Lvl_02_Restaurant` already has them as the 2026-11-29 shell
(rooms as boxes, Tools/LevelGen/shell_plans.mjs). The plan this writes goes into that map beside them
(Tools/LevelGen/dress_shell_ue.py), in place of the shell's blank backdrop blocks and its outdoor ground.

The helpers that cut the mass into blocks and stagger the fronts are Level 1's (levels/linear_slums.py), loaded as a library and
given this level's ground: its file isn't changed."""
import importlib.util
import math
import os

NAME = "linear_restaurant"
MAP = "/Game/ThirdPerson/Lvl_02_Restaurant"
LAYOUT = "Design Document/Linear_Restaurant_Layout.json"
LAYOUT_ENCODING = "utf-8"
OUT = "Saved/LinearRestaurant"
PREFIX = "plan_"
ORIGIN = (0.0, 0.0)               # the generator's frame; the shell's is X = lx * 100, Y = ly * 100, a quarter turn from it (dress_shell_ue.py turns the plan)
FOLDER_ROOT = "Block"

SWITCHES = {"COVER": False, "PICKUPS": False, "DRESSING": False, "TERRACES": True, "STAINS": True}
PASSES = ["base", "houses", "walls", "terraces", "roofs", "stains", "floors", "finish",
          "story_ground",
          "story_dress_begin", "awnings", "building_dressing", "street", "low_wires", "posters", "chain_wires", "poles", "asia_cables", "story_road_clear", "graffiti",
          "story_ground_dress", "dirt", "litter", "props",
          "story_dress_end",
          "restaurant_extras",
          "story_gameplay", "story_resolve", "story_sections"]
STREET_LIGHTS_ON = False          # day (user 2026-11-14: "make it day"): bulbs, tubes and lamps as unlit fittings, no light actors
PROP_DRUMS = 6
AFTER_WRITE = []

BALCONIES, WIDE_TERRACES, SHACKS = 8, 4, 5
NO_SPLIT = ()
FIXED = ()
ROOFS = {}
NO_BALCONY = ()
THIN_IDS = ()
SPECIAL = {}
DECK_FACE = None
P_THIRD = 0.2                     # Level 1's (user 2026-11-08: three storeys is "unusually high")
ASIA_CABLES = True
ROAD_CLEAR = 500.0                # the street is a main road, as Level 1's (user 2026-11-09: "Trucks should be able to pass through")

# story_ground's settings (its defaults are Level 1's): the ground material per section, no compound walls (every open area here is
# the neighbourhood's own), no drain channels yet, and none of Level 1's lane gates (this layout's gates are gameplay: chained,
# opened by a wave).
G_MAT = {1: "AsphaltPatch", 2: "ConcreteOld", 3: "ConcreteOld", 4: "ConcreteA", 5: "ConcreteB", 6: "ConcreteA", 7: "ConcreteOld",
         8: "ConcreteB", 9: "ConcreteA"}
G_AREA = {"CY": "ConcreteA", "PK": "ConcreteB", "BC": "ConcreteOld"}
GUTTER = {"LC": "east", "AL2": "west", "AL4": "east", "EX": "east"}     # a drain channel along one side, as Level 1's eskinitas
COMPOUND_FROM = 99
STORY_GATES = False

FLOOR_T = 18.0
STOREY_IN = 350.0                 # the shell's storey (Lvl_01_Slum's)
SEC_Z = {s: 0.0 for s in range(1, 10)}
STEP_RISE = 0.0
# The buildings the player enters: in the map already (the shell). rects in layout metres; storeys as the shell built them.
ENTERED = [
    {"id": "REST", "rects": [(30.0, 49.5, 45.0, 66.0), (21.0, 55.5, 30.0, 66.0)], "storeys": 2, "sec": 2,
     "what": "the restaurant: dining room, videoke bar, kitchen; the family rooms, function hall and staff rooms over them"},
    {"id": "STORE", "rects": [(57.0, 39.0, 72.0, 54.0)], "storeys": 2, "sec": 4, "what": "storage, with the safe rooms over it"},
    {"id": "FLATS", "rects": [(42.0, 27.0, 54.0, 39.0)], "storeys": 2, "sec": 5, "what": "the flats"},
    {"id": "WORK", "rects": [(57.0, 27.0, 72.0, 39.0)], "storeys": 1, "sec": 6, "what": "the workshop; its flat roof is walked"},
    {"id": "SAFE", "rects": [(33.0, 6.0, 48.0, 21.0)], "storeys": 2, "sec": 8, "what": "the safe house"},
    {"id": "PRINT", "rects": [(48.0, 6.0, 66.0, 21.0)], "storeys": 2, "sec": 9, "what": "the print shop"},
]
WOODEN = {"id": "NOWOODEN", "sec": 9}        # story_sections asks for Level 1's wooden storey; this level has none
# The walked roof's parapet (passes/restaurant_extras.py): the workshop roof's north, east and west sides; its south is the storage
# building's upper wall. The plank's end stays open.
ROOF_PARAPETS = {"ROOF": ("north", "east", "west")}
# Walked ground above the street (layout f1, open): nothing of the dressing may stand or hang in it (passes/restaurant_extras.py).
UPPER_CLEAR_Z = (STOREY_IN - 20.0, STOREY_IN + 215.0)

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("level_linear_slums_lib", os.path.join(_HERE, "linear_slums.py"))
_S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_S)

_AREAS, _FOOT, _OPEN = _S._AREAS, _S._FOOT, _S._OPEN     # Level 1's helpers read these: here they hold this level's


def dress_house(b):
    return True


def dress_point(lx, ly):
    return True


_S.dress_point = dress_point                  # stagger() asks whether a face fronts dressed ground: all of it is, here
# The stagger's own draws for this level (Level 1's seed). One pair of fronts stays in line whatever the seed: M22h1 and M22h2 on the
# courtyard's south side, 3 m deep, with no room to step back. Their heights differ by two storeys.
STAGGER_SEED = 431
_S.STAGGER_RNG = __import__("random").Random(STAGGER_SEED)
stagger, stagger_heights, min_depth = _S.stagger, _S.stagger_heights, _S.min_depth
outside, ground_z, touches_edge, _rect_dist = _S.outside, _S.ground_z, _S.touches_edge, _S._rect_dist


def no_third(b):
    """A house that faces the main street stays at two storeys at most (Level 1's rule)."""
    return any(a["sec"] == 1 and _S._in(a["r"], lx, ly) for _, lx, ly in _S._probes(b) for a in _AREAS)


def _mass_blocks(lay, cuts, cell=0.75, max_depth=10.5):
    """The layout's built-up mass as house blocks, on its 0.75 m cells: greedy largest rectangles, thin strips merged into the
    block beside them, those deeper than max_depth halved (back to back, each facing its own street). Level 1's, less its compound."""
    mass = [tuple(r) for r in lay["mass_auto"]]
    xs0 = math.floor(min(r[0] for r in mass) / cell) * cell
    ys0 = math.floor(min(r[1] for r in mass) / cell) * cell
    xs1, ys1 = max(r[2] for r in mass), max(r[3] for r in mass)
    nx, ny = int(round((xs1 - xs0) / cell)) + 1, int(round((ys1 - ys0) / cell)) + 1
    g = [[False] * nx for _ in range(ny)]
    for j in range(ny):
        for i in range(nx):
            x, y = xs0 + (i + 0.5) * cell, ys0 + (j + 0.5) * cell
            if any(_S._in(a["r"], x, y) for a in _AREAS) or any(_S._in(c, x, y) for c in cuts):
                continue
            g[j][i] = any(_S._in(r, x, y) for r in mass)
    out = _S._absorb_thin(_S._grid_rects(g, nx, ny, xs0, ys0, cell))
    blocks = []
    for x0, y0, x1, y1 in out:
        w, d = x1 - x0, y1 - y0
        pieces = [(x0, y0, x1, y1)]
        if min(w, d) > max_depth:
            if w < d:
                m = x0 + round(w / 2 / 1.5) * 1.5
                pieces = [(x0, y0, m, y1), (m, y0, x1, y1)]
            else:
                m = y0 + round(d / 2 / 1.5) * 1.5
                pieces = [(x0, y0, x1, m), (x0, m, x1, y1)]
        blocks.extend(pieces)
    return blocks


def setup(NS):
    """Called by gen_level.py before the passes: the level's bounds, ground and blocks."""
    lay = NS["L"]
    upper = []
    for a in lay["areas"]:
        a2 = dict(a, r=(a["x0"], a["y0"], a["x1"], a["y1"]), z=0.0)
        if a["f"] != 0:
            if a["kind"] == "open":
                upper.append(a2)
            continue
        _AREAS.append(a2)
        if a2["kind"] != "room":
            _OPEN.append(a2)
    cuts = [r for e in ENTERED for r in e["rects"]]
    blocks = []
    for k, (x0, y0, x1, y1) in enumerate(sorted(_mass_blocks(lay, cuts), key=lambda r: (r[1], r[0]))):
        thin_ = min(x1 - x0, y1 - y0) < 3.0
        blocks.append({"id": "M%02d" % (k + 1), "x0": x0, "y0": y0, "x1": x1, "y1": y1, "storeys": 1 if thin_ else 2})
    _FOOT.extend(a["r"] for a in _AREAS)
    _FOOT.extend((b["x0"], b["y0"], b["x1"], b["y1"]) for b in blocks)
    _FOOT.extend(cuts)
    extra = []
    for e in ENTERED:
        for k, (x0, y0, x1, y1) in enumerate(e["rects"]):
            extra.append({"id": e["id"] if not k else "%s_%d" % (e["id"], k), "x0": x0, "y0": y0, "x1": x1, "y1": y1,
                          "storeys": e["storeys"], "top": e["storeys"] * STOREY_IN + (100.0 if e["id"] == "WORK" else 0.0)})
    NS["LAYOUT_RAW"] = lay
    NS["W0"], NS["W"] = min(r[0] for r in _FOOT) - 1.0, max(r[2] for r in _FOOT) + 1.0
    NS["H0"], NS["H"] = min(r[1] for r in _FOOT) - 1.0, max(r[3] for r in _FOOT) + 1.0
    NS.update(ENTERED=ENTERED, WOODEN=WOODEN, FLOOR_T=FLOOR_T, STEP_RISE=STEP_RISE, SEC_Z=SEC_Z, UPPER_AREAS=upper)
    NS["AREAS"] = _AREAS
    NS["EXTRA_SOLID"] = extra
    NS["EDGE_RECTS"] = [{"x0": a["r"][0], "y0": a["r"][1], "x1": a["r"][2], "y1": a["r"][3]} for a in _AREAS]
    NS["outside"], NS["touches_edge"], NS["ground_z"] = outside, touches_edge, ground_z
    NS["L"] = {"blocks": blocks, "deck": {"x0": -1e6, "y0": -1e6, "x1": -1e6 + 1, "y1": -1e6 + 1},
               "stairs": [], "doors": [], "cover": [], "pickups": [], "wander": [],
               "player_start": {"x": lay["start"][0], "y": lay["start"][1]},
               "bounds": [NS["W0"], NS["H0"], NS["W"], NS["H"]]}
    print("linear restaurant: %d areas on the ground, %d walked above it, %d street blocks, %d entered buildings (the shell's)" % (
        len(_AREAS), len(upper), len(blocks), len(ENTERED)))
