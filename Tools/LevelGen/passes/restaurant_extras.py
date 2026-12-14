# Pass `restaurant_extras` (Mission 2, levels/linear_restaurant.py; 2026-12-14). What Level 1's passes can't know about a level
# whose entered buildings are already in the map as a shell, run after the dressing and before the gameplay and resolve passes:
#   1. the layout's two lean-to roofs (the service lane behind the kitchen, part of the long alley), story_ground's sheet_roof on
#      posts, with whatever dressing would stand in them taken out;
#   2. nothing of the dressing inside a shell building or in the ground walked above the street (the workshop's roof, the plank,
#      the restaurant's balcony, the side stair's landing): a wire through either comes out whole, with the boxes only it used;
#   3. a roof tyre stacked higher over its sheet than check_dressing allows comes out (three of thirty on this level's roofs).
# Needs: items, ENTERED, UPPER_AREAS, EXTRA_SOLID, LAYOUT_RAW, sheet_roof (story_ground), _rod_line / _rot_axes (poles),
# _wall_tiles (street), ue / lay, LEVEL.
RX_ROOFS = "BackAlleys/Roofs"
RX_WIRES = "BackAlleys/Wires"
RX_HANG = tuple("BackAlleys/" + k for k in ("Awnings", "Rooms", "WallACs", "Laundry", "Tarps", "Signs", "Lights", "Cables", "Tanks", "Aerials"))
_rx_n = {"lean-tos": 0, "sheets": 0, "posts": 0, "under a lean-to, out": 0, "wires out": 0, "wire boxes out": 0, "in a walked space, out": 0,
         "tyres out": 0}


def _rx_in(r, lx, ly, pad=0.0):
    return r[0] - pad < lx < r[2] + pad and r[1] - pad < ly < r[3] + pad


def _rx_group(label):
    return "_".join(label.split("_")[:5])


# --- 1. The lean-tos ---------------------------------------------------------------------------------------------------
def _rx_doors_on(side_line, axis, lo, hi):
    """Door spans (layout m, along the line) of ground-floor door tiles within 0.6 m of a layout line."""
    out = []
    for t in _wall_tiles:
        if t["kind"] != "SM_WallDoor_01" or t["s"] != 0:
            continue
        a_ = lay(t["x"], t["y"])
        rx, ry = RUN[t["side"]]
        b_ = lay(t["x"] + rx * t["w"], t["y"] + ry * t["w"])
        if axis == "x" and abs(a_[1] - side_line) < 0.6 and abs(b_[1] - side_line) < 0.6:
            out.append((min(a_[0], b_[0]), max(a_[0], b_[0])))
        if axis == "y" and abs(a_[0] - side_line) < 0.6 and abs(b_[0] - side_line) < 0.6:
            out.append((min(a_[1], b_[1]), max(a_[1], b_[1])))
    return [d for d in out if d[1] > lo and d[0] < hi]


def _rx_posts(lo, hi, doors, step=3.0, clear=0.5):
    """Post positions along lo..hi about `step` apart, an end post at each end, none within `clear` of a door's span."""
    n = max(1, int(round((hi - lo - 0.8) / step)))
    out = []
    for k in range(n + 1):
        t = lo + 0.4 + k * (hi - lo - 0.8) / n
        for _ in range(12):
            d = next((d for d in doors if d[0] - clear < t < d[1] + clear), None)
            if d is None:
                break
            t = d[1] + clear + 0.05 if t - d[0] > d[1] - t else d[0] - clear - 0.05      # to the nearer jamb's far side
        if lo + 0.2 <= t <= hi - 0.2 and all(abs(t - q) > 0.8 for q in out):
            out.append(t)
    return out


# (rect, the high side, cm at the high and low edges, finish). The service lane hangs off the restaurant's back wall and falls
# to posts along the houses opposite; the long alley's falls from its north houses to posts along the south ones.
RX_LEANTOS = {"LA": ("south", 322.0, 268.0, "Rust"), "AL3": ("north", 330.0, 262.0, "Galv")}
_rx_roofed = []
for _k, _rf in enumerate(LAYOUT_RAW["roofs"]):
    _x0, _y0, _x1, _y1 = _rf["r"]
    _aid = next((a["id"] for a in AREAS if a["kind"] != "room" and _rx_in(a["r"], (_x0 + _x1) / 2, (_y0 + _y1) / 2)), None)
    if _aid not in RX_LEANTOS:
        continue
    _high, _zh, _zl, _fin = RX_LEANTOS[_aid]
    _low_line = _y0 if _high == "south" else _y1
    _in = 0.15 if _high == "south" else -0.15
    _hi_off = -0.22 if _high == "south" else 0.22           # off the wall it hangs from, as Level 1's (22 cm)
    _rect = (_x0, _y0, _x1, _y1 + _hi_off) if _high == "south" else (_x0, _y0 + _hi_off, _x1, _y1)
    _posts = [(t, _low_line + _in) for t in _rx_posts(_x0, _x1, _rx_doors_on(_low_line, "x", _x0, _x1))]
    _i0 = len(items)
    _rx_n["sheets"] += sheet_roof("LeanTo_%s" % _aid, _rect, _high, _zh, _zl, RX_ROOFS, _fin, posts=_posts)
    for p in items[_i0:]:
        p["leanto"] = True
    _rx_n["lean-tos"] += 1
    _rx_n["posts"] += len(_posts)
    _rx_roofed.append((_rect, _high, _zh, _zl))

# --- 1b. The walked roof's parapet ---------------------------------------------------------------------------------------------
# The layout draws the workshop's roof "open, with a parapet"; the shell left it bare. It is also where the shell meets the street
# houses badly: their storeys are 3.4 to 4.2 m, the shell's 3.5, and a house beside a one-storey shell building builds no ground-
# storey face toward it, so from the roof a slit of up to 88 cm showed under its upper wall, into the house (seen in a capture,
# 2026-12-14). A hollow-block parapet 1.1 m high, capped as Level 1's yard walls are, on the sides LEVEL.ROOF_PARAPETS names, open
# where another walked area (the plank) meets the edge. The east and west runs stop at the north run's face, their caps at its cap's.
RX_PAR_H, RX_PAR_T, RX_CAP_OUT = 110.0, 0.15, 0.03
for a in UPPER_AREAS:
    _sides = getattr(LEVEL, "ROOF_PARAPETS", {}).get(a["id"], ())
    if not _sides:
        continue
    x0, y0, x1, y1 = a["r"]
    z = LEVEL.STOREY_IN * a["f"]
    _has_n, _has_s = "north" in _sides, "south" in _sides
    for side in _sides:
        if side in ("north", "south"):
            c = y0 if side == "north" else y1 - RX_PAR_T
            runs, axis = [(x0, x1)], "x"
        else:
            c = x0 if side == "west" else x1 - RX_PAR_T
            runs, axis = [(y0 + (RX_PAR_T if _has_n else 0.0), y1 - (RX_PAR_T if _has_s else 0.0))], "y"
        for o in UPPER_AREAS:                      # a gap where another walked area meets this edge
            if o is a:
                continue
            ox0, oy0, ox1, oy1 = o["r"]
            touch = {"north": abs(oy1 - y0) < 0.01, "south": abs(oy0 - y1) < 0.01, "west": abs(ox1 - x0) < 0.01, "east": abs(ox0 - x1) < 0.01}[side]
            if not touch:
                continue
            g0, g1 = (ox0, ox1) if axis == "x" else (oy0, oy1)
            runs = [q for r0, r1 in runs for q in ((r0, min(r1, g0)), (max(r0, g1), r1)) if q[1] - q[0] > 0.2]
        for k, (r0, r1) in enumerate(runs):
            lab = "RoofParapet_%s_%s%d" % (a["id"], side[0].upper(), k)
            c0, c1 = (r0, r1)
            if axis == "y":                        # the caps stop at the north / south run's cap
                c0 = r0 + (RX_CAP_OUT if _has_n and abs(r0 - (y0 + RX_PAR_T)) < 1e-6 else 0.0)
                c1 = r1 - (RX_CAP_OUT if _has_s and abs(r1 - (y1 - RX_PAR_T)) < 1e-6 else 0.0)
            for part, za, zb, mat, w in (("", z, z + RX_PAR_H, BM + "MI_BackAlleys_HollowBlocks_World", 0.0),
                                         ("_CapBody", z + RX_PAR_H, z + RX_PAR_H + 5.0, CONC, RX_CAP_OUT),
                                         ("_Cap", z + RX_PAR_H + 5.0, z + RX_PAR_H + 6.0, GM + "ConcreteOld", RX_CAP_OUT)):
                a0, a1 = (r0, r1) if not part else (c0, c1)
                if axis == "x":
                    _box(lab + part, a0, c - w, a1, c + RX_PAR_T + w, za, zb, RX_ROOFS, [mat])
                else:
                    _box(lab + part, c - w, a0, c + RX_PAR_T + w, a1, za, zb, RX_ROOFS, [mat])
                items[-1]["phys"] = PHYS + "Concrete"
                items[-1]["leanto"] = True         # (not dressing: the clearance below leaves it alone)
            _rx_n["parapet runs"] = _rx_n.get("parapet runs", 0) + 1

# --- 2. Boxes nothing of the dressing may stand or hang in -----------------------------------------------------------------
# (rect in layout m, z0, z1 in cm, pad in m, what): the shell's buildings up to a little over their roofs; the walked ground above
# the street, from its floor to head height; under and through each lean-to.
_rx_boxes = []
for e in EXTRA_SOLID:
    _rx_boxes.append(((e["x0"], e["y0"], e["x1"], e["y1"]), -50.0, e["top"] + 45.0, -0.12, "in a shell building"))
for a in UPPER_AREAS:
    _rx_boxes.append((a["r"], LEVEL.UPPER_CLEAR_Z[0], LEVEL.UPPER_CLEAR_Z[1], 0.25, "in a walked space"))


def _rx_sheet_z(r, high, zh, zl, ly):
    """The lean-to's sheet height (cm) at layout y: it falls from its high edge to the opposite one."""
    f = (r[3] - ly) / (r[3] - r[1]) if high == "north" else (ly - r[1]) / (r[3] - r[1])
    return zl + (zh - zl) * max(0.0, min(1.0, 1.0 - f))


def _rx_hit(q):
    lx, ly = lay(q[0], q[1])
    for r, z0, z1, pad, what in _rx_boxes:
        if z0 < q[2] < z1 and _rx_in(r, lx, ly, pad):
            return what
    for r, high, zh, zl in _rx_roofed:              # from 85 cm under the sheets (the frame, and head room) to 30 cm over them
        if _rx_in(r, lx, ly, 0.3):
            zs = _rx_sheet_z(r, high, zh, zl, min(max(ly, r[1]), r[3]))
            if zs - 85.0 < q[2] < zs + 30.0:
                return "under a lean-to"
    return None


# Wires: a wire is its rods (<wire>_<k>), a bundle the wires of one label but the _W<j> (story_road_clear's reading of them).
_rx_wires = {}
for p in items:
    if p["folder"] == RX_WIRES and p["asset"] == CUBE:
        q = p["label"].rsplit("_", 1)
        if len(q) == 2 and q[1].isdigit():
            _rx_wires.setdefault(q[0], []).append(p)


def _rx_bundle(w_):
    q = w_.rsplit("_", 1)
    return q[0] if len(q) == 2 and q[1][:1] == "W" and q[1][1:].isdigit() else w_


_rx_bad = {}
for w_, rods in _rx_wires.items():
    for p in rods:
        a3, b3 = _rod_line(p)
        for k in range(7):
            why = _rx_hit(tuple(a3[i] + (b3[i] - a3[i]) * k / 6.0 for i in range(3)))
            if why:
                _rx_bad[_rx_bundle(w_)] = why
                break
_rx_ends, _rx_gone = [], set()
for w_, rods in _rx_wires.items():
    rods = sorted(rods, key=lambda p: int(p["label"].rsplit("_", 1)[1]))
    ends = (_rod_line(rods[0])[0], _rod_line(rods[-1])[1])
    if _rx_bundle(w_) in _rx_bad:
        _rx_gone.update(id(p) for p in rods)
        _rx_n["wires out"] += 1
        for e in ends:
            _rx_ends.append((e, False))
    else:
        for e in ends:
            _rx_ends.append((e, True))
# a box only removed wires ended at goes with them
for p in items:
    if p["folder"] == RX_WIRES and p["asset"].endswith("SM_ElectricBox_C_002"):
        near = [kept for e, kept in _rx_ends if math.hypot(e[0] - p["loc"][0], e[1] - p["loc"][1]) < 30.0 and abs(e[2] - p["loc"][2]) < 30.0]
        if near and not any(near):
            _rx_gone.add(id(p))
            _rx_n["wire boxes out"] += 1
# hanging dressing by where it's fixed: a piece in a box takes its whole group (an air conditioner and its glass, a room and its struts)
_rx_groups = {}
for p in items:
    if p["folder"] in RX_HANG and not p.get("leanto"):
        why = _rx_hit(p["loc"])
        if why and why != "in a shell building":         # a neighbour's eave or tank over a shell building's roof is fine
            _rx_groups[(p["folder"], _rx_group(p["label"]))] = why
for p in items:
    why = _rx_groups.get((p["folder"], _rx_group(p["label"]))) if p["folder"] in RX_HANG and not p.get("leanto") else None
    if why:
        _rx_gone.add(id(p))
        _rx_n["under a lean-to, out" if why == "under a lean-to" else "in a walked space, out"] += 1

# --- 3. Tyres stacked too high over their sheet (check_dressing's own measure) ----------------------------------------------
_rx_sheets = [p for p in items if p["folder"] == RX_ROOFS and "SM_MetalPlate_A" in p["asset"] and p["label"].startswith("Roof_")]
for p in items:
    if p["folder"] != "BackAlleys/Tyres" or not p["label"].endswith("_Top"):
        continue
    best = None
    for q in _rx_sheets:
        if q["label"].split("_")[1] != p["label"].split("_")[1]:
            continue
        X, Y, Z = _rot_axes(q["rot"])
        if Y[2] < 0.0:
            Y = (-Y[0], -Y[1], -Y[2])
        d3 = tuple(p["loc"][i] - q["loc"][i] for i in range(3))
        a_, m_, h_ = sum(d3[i] * X[i] for i in range(3)), -sum(d3[i] * Z[i] for i in range(3)), sum(d3[i] * Y[i] for i in range(3))
        len_ = (164.9 if q["asset"].endswith(("_003", "_004")) else 324.9) * abs(q["scale"][2])
        if abs(a_) <= 81.2 * abs(q["scale"][0]) and 0.0 <= m_ <= len_:
            best = h_ if best is None else max(best, h_)
    if best is None or not (5.0 < best < 34.5):
        _rx_gone.add(id(p))
        _rx_n["tyres out"] += 1

items[:] = [p for p in items if id(p) not in _rx_gone]
for p in items:
    p.pop("leanto", None)
print("  removed groups:", sorted((k[1], v) for k, v in _rx_groups.items()))
print("restaurant extras:", _rx_n, "| wires out, by cause:", {k: sum(1 for v in _rx_bad.values() if v == k) for k in sorted(set(_rx_bad.values()))})
