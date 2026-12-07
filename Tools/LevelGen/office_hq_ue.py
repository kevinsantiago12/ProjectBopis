"""Headless office pass for Lvl_06_HQ (2026-12-06). User: "now start populatng the office level with the new added assets, if
there are missing pieces, ignore it for now".

Furnishes the shell from the QAPoliceStation kit (kit/qa_office.py): every cover spot in the paper layout
(Design Document/Linear_HQ_Layout.json, `cover`) whose label the pack can honestly fill gets its furniture, laid out in the spot
the layout drew, so the fights keep the cover they were designed with. Labels the pack has nothing for (cars, planters, the
aquarium, printers, partitions, the stage...) are skipped and listed in the log. Ceiling fittings go on a 3 m grid in every
room and indoor floor, mesh only: the level is daylit for now and its lighting is later work, so no light actors.

Re-runnable: everything it places carries the tag QAOffice and is removed first; nothing else in the map is touched.
Editor closed:  .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\office_hq_ue.py
Writes Saved/LevelGen/office_hq_plan.json (every piece, with its world box) and logs [OFFICE] lines.
"""
import json
import math
import os
import random
import sys

import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
sys.path.insert(0, os.path.join(ROOT, "Tools", "LevelGen"))
from kit import qa_office as K  # noqa: E402

MAP = "/Game/ThirdPerson/Lvl_06_HQ"
LAYOUT = os.path.join(ROOT, "Design Document", "Linear_HQ_Layout.json")
SHELL = os.path.join(ROOT, "Saved", "Shells", "hq", "plan.json")
OUT = os.path.join(ROOT, "Saved", "LevelGen", "office_hq_plan.json")
TAG = "QAOffice"
QP, QBP, LITE = K.QP, K.QBP, K.LITE
PC = "/Game/ThirdPerson/Props/"

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(s):
    unreal.log_warning("[OFFICE] " + s)


# ---- the layout and the shell ------------------------------------------------------------------------------------------
L = json.load(open(LAYOUT, encoding="utf-8"))
S = json.load(open(SHELL, encoding="utf-8"))
AREAS = L["areas"]


def boxes(kinds):
    out = []
    for p in S["pieces"]:
        if p["kind"] in kinds:
            x, y, z = p["loc"]
            sx, sy, sz = p["scale"]
            out.append((x, y, z, x + sx * 100, y + sy * 100, z + sz * 100))
    return out


WALLS = boxes(("Walls",))
SLABS = boxes(("Floors", "Roofs", "Ground", "Mass"))


def area_at(f, x, y):
    """The area on sheet f at (x, y) in metres: later areas overwrite earlier ones, as on the page."""
    for a in reversed(AREAS):
        if a["f"] == f and a["x0"] <= x <= a["x1"] and a["y0"] <= y <= a["y1"]:
            return a
    return None


def floor_z(f):
    for a in AREAS:
        if a["f"] == f and a["kind"] != "off":
            return a["h"] * 100.0
    return 0.0


def ceiling_at(fz, x, y):
    """The underside of the lowest slab over (x, y) cm at least 2.2 m above the floor."""
    best = fz + 380.0
    for b in SLABS:
        if b[0] <= x <= b[3] and b[1] <= y <= b[4] and b[2] >= fz + 220.0:
            best = min(best, b[2])
    return best


def wall_dist(fz, x, y, d, cap=1500.0):
    """How far from (x, y) cm along unit d before a wall (at hand height)."""
    z = fz + 100.0
    walls = [b for b in WALLS if b[2] <= z <= b[5]]
    t = 0.0
    while t < cap:
        px, py = x + d[0] * t, y + d[1] * t
        for b in walls:
            if b[0] < px < b[3] and b[1] < py < b[4]:
                return t
        t += 5.0
    return cap


# Keep-clear zones per sheet, in cm: doors (1.2 m each side of the opening), stairs (their own sheet and the hole above),
# gameplay points (first aid, checkpoints, inspects, the start), and cover spots this pass leaves for later pieces.
KEEP = {}


def keep(f, x0, y0, x1, y1, why):
    KEEP.setdefault(f, []).append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), why))


for o in L["openings"]:
    (ax, ay), (bx, by) = o["a"], o["b"]
    if abs(ax - bx) < 1e-6:      # a wall along y: the door is crossed along x
        keep(o["f"], ax * 100 - 120, ay * 100 - 15, ax * 100 + 120, by * 100 + 15, "door")
    else:
        keep(o["f"], ax * 100 - 15, ay * 100 - 120, bx * 100 + 15, ay * 100 + 120, "door")
for s in L["stairs"]:
    r = [v * 100 for v in s["r"]]
    keep(s["f"], r[0] - 60, r[1] - 60, r[2] + 60, r[3] + 60, "stair")
    keep(s["f"] + 1, r[0] - 30, r[1] - 30, r[2] + 30, r[3] + 30, "stair hole")
for k in ("pickups", "checkpoints", "inspects"):
    for p in L[k]:
        keep(p["f"], p["x"] * 100 - 60, p["y"] * 100 - 60, p["x"] * 100 + 60, p["y"] * 100 + 60, k[:-1])
st = L["start"]
keep(st["f"], st["x"] * 100 - 80, st["y"] * 100 - 80, st["x"] * 100 + 80, st["y"] * 100 + 80, "start")

# ---- what the pack fills ---------------------------------------------------------------------------------------------
DESK_ROWS = {"desks", "desk", "his desk", "reception desk", "phone bank", "monitors"}
FILLED = DESK_ROWS | {"filing", "bookcase", "sofa", "seating", "poster board", "table", "boardroom table", "round table",
                      "chairs", "podium", "counter", "bar", "tables", "sorting table", "leaflet boxes", "shelves", "bench",
                      "hose cabinet", "column"}
for c in L["cover"]:
    if c["label"] not in FILLED:
        r = [v * 100 for v in c["r"]]
        keep(c["f"], r[0], r[1], r[2], r[3], "later: " + c["label"])

# ---- placing ---------------------------------------------------------------------------------------------------------
_cls = {}


def asset_of(path):
    if path not in _cls:
        name = path.rsplit("/", 1)[-1]
        if name.startswith("BP_"):
            _cls[path] = ("bp", unreal.EditorAssetLibrary.load_blueprint_class(path))
        else:
            _cls[path] = ("mesh", unreal.load_asset(path))
        if _cls[path][1] is None:
            log("MISSING asset %s" % path)
    return _cls[path]


PLAN, PLACED, SKIPPED = [], [], []      # PLACED: (f, box, label) of the furniture already down, for overlap tests
stats = {"placed": 0, "blocked": 0, "missing": 0}


def overlaps(a, b, tol=2.0):
    return a[0] < b[3] - tol and b[0] < a[3] - tol and a[1] < b[4] - tol and b[1] < a[4] - tol and \
        a[2] < b[5] - tol and b[2] < a[5] - tol


def put(f, path, cx, cy, bottom, yaw, label, sec, scale=(1.0, 1.0, 1.0), solid=True, small=False, ignore=(),
        ignore_placed=(), structure=False):
    """Spawn path so its bounds' centre sits on (cx, cy) and its bottom on `bottom`, turned by yaw. A solid piece that would
    go into a wall, a keep-clear zone or another solid piece is taken out again and counted as blocked. A structural piece
    (a column) is only tested against the walls: the building is there before the furniture and the gameplay points.
    ignore_placed: labels of placed pieces whose axis-aligned box may overlap this one (chairs round a round table)."""
    path = K.swap(path)
    if path.startswith("/Game/QAPoliceStation/") and not K.allowed(path):   # by name: our own SM_Keyboard shares the pack's
        return None
    kind, obj = asset_of(path)
    if obj is None:
        stats["missing"] += 1
        return None
    rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)
    if kind == "bp":
        a = eas.spawn_actor_from_class(obj, unreal.Vector(cx, cy, bottom), rot)
    else:
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(cx, cy, bottom), rot)
        a.static_mesh_component.set_static_mesh(obj)
    if a is None:
        stats["missing"] += 1
        return None
    a.set_actor_scale3d(unreal.Vector(*scale))
    o, e = a.get_actor_bounds(False)
    loc = a.get_actor_location()
    a.set_actor_location(unreal.Vector(loc.x + cx - o.x, loc.y + cy - o.y, loc.z + bottom - (o.z - e.z)), False, False)
    o, e = a.get_actor_bounds(False)
    box = (o.x - e.x, o.y - e.y, o.z - e.z, o.x + e.x, o.y + e.y, o.z + e.z)
    if solid:
        why = None
        for w in WALLS:
            if overlaps(box, w):
                why = "wall"
                break
        if why is None and not structure:
            for k in KEEP.get(f, []):
                if k[4] not in ignore and box[0] < k[2] and k[0] < box[3] and box[1] < k[3] and k[1] < box[4]:
                    why = k[4]
                    break
        if why is None and not structure:
            for p in PLACED:
                if p[0] == f and p[2] not in ignore_placed and overlaps(box, p[1]):
                    why = "overlaps " + p[2]
                    break
        if why:
            a.destroy_actor()
            stats["blocked"] += 1
            if len(SKIPPED) < 400:
                SKIPPED.append("%s at (%.0f, %.0f) f%d: %s" % (label, cx, cy, f, why))
            return None
        PLACED.append((f, box, label))
    if small:
        for comp in a.get_components_by_class(unreal.StaticMeshComponent):
            comp.set_editor_property("can_ever_affect_navigation", False)
            comp.set_editor_property("ld_max_draw_distance", 3000.0)
    a.set_actor_label("Office_%s_%04d" % (label.replace(" ", ""), stats["placed"]))
    a.set_folder_path("Office/F%d/%s" % (f, label))
    tags = [unreal.Name(TAG)]
    if sec:
        tags.append(unreal.Name("S%d" % sec))
    a.set_editor_property("tags", tags)
    stats["placed"] += 1
    PLAN.append({"f": f, "asset": path, "label": label, "sec": sec, "yaw": round(yaw, 1),
                 "box": [round(v, 1) for v in box]})
    return a


def vec(yaw):
    return math.cos(math.radians(yaw)), math.sin(math.radians(yaw))


def ang(d):
    return math.degrees(math.atan2(d[1], d[0]))


def local(cx, cy, yaw, lx, ly):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return cx + lx * c - ly * s, cy + lx * s + ly * c


class Spot:
    """A cover rectangle in cm with its long axis u, its depth axis v (both unit), and how far the walls are each side."""

    def __init__(self, c):
        self.f, self.label = c["f"], c["label"]
        x0, y0, x1, y1 = [v * 100 for v in c["r"]]
        self.cx, self.cy = (x0 + x1) / 2, (y0 + y1) / 2
        if x1 - x0 >= y1 - y0:
            self.u, self.v, self.len, self.dep = (1.0, 0.0), (0.0, 1.0), x1 - x0, y1 - y0
        else:
            self.u, self.v, self.len, self.dep = (0.0, 1.0), (1.0, 0.0), y1 - y0, x1 - x0
        self.fz = floor_z(self.f)
        a = area_at(self.f, self.cx / 100, self.cy / 100)
        self.area = a
        self.sec = a.get("sec") if a else None
        self.rng = random.Random("%d %.0f %.0f %s" % (self.f, self.cx, self.cy, self.label))
        # wall distance from each long edge outward
        nv = (-self.v[0], -self.v[1])
        self.d_pos = wall_dist(self.fz, self.cx + self.v[0] * self.dep / 2, self.cy + self.v[1] * self.dep / 2, self.v)
        self.d_neg = wall_dist(self.fz, self.cx + nv[0] * self.dep / 2, self.cy + nv[1] * self.dep / 2, nv)

    def side_to_wall(self):
        return self.v if self.d_pos < self.d_neg else (-self.v[0], -self.v[1])

    def side_to_room(self):
        return (-self.v[0], -self.v[1]) if self.d_pos < self.d_neg else self.v

    def toward(self, x, y):
        """The depth-axis direction that points toward (x, y) cm."""
        dot = (x - self.cx) * self.v[0] + (y - self.cy) * self.v[1]
        return self.v if dot >= 0 else (-self.v[0], -self.v[1])

    def along(self, n, pitch):
        """n positions along u, `pitch` apart, centred on the spot."""
        return [(-(n - 1) / 2.0 + i) * pitch for i in range(n)]

    def at(self, t, s=0.0):
        """The point t along u and s along v from the centre."""
        return self.cx + self.u[0] * t + self.v[0] * s, self.cy + self.u[1] * t + self.v[1] * s


def room_name(sp):
    return (sp.area or {}).get("label", "") or ""


# ---- desks ------------------------------------------------------------------------------------------------------------
TOP_SET = [(p.replace("BP_DeskLamp", "BP_DeskLamp_off"), w) for p, w in K.DESK_TOP_SET]   # the lit lamp carries a static light
# The PC set was removed 2026-12-07 ("I will buy an actual asset for that"; hq_drop_pcset_ue.py cleared it from the map). Desks get no
# computer until the bought set's four paths go in here.
CRT = TOWER = KEYB = MOUSE = None
TOP = K.DESK_TOP


def pick(rng, table):
    tot = sum(w for _, w in table)
    r = rng.uniform(0, tot)
    for p, w in table:
        r -= w
        if r <= 0:
            return p
    return table[-1][0]


def desk_top(sp, dx, dy, dyaw, workstation, extras, rng, phone=False, crts=1):
    """Things on a desk. Desk local frame: the worker on +X, the desk's length along Y (-76..76)."""
    top = sp.fz + TOP
    used = []
    item_yaw = dyaw - 90.0           # the PC set's fronts face +Y: turn them to the worker
    if workstation and CRT:
        for i in range(crts):
            ly = 22.0 if crts == 1 else (-30.0 + 60.0 * i)
            x, y = local(dx, dy, dyaw, -12.0, ly)
            put(sp.f, CRT, x, y, top, item_yaw + rng.uniform(-8, 8), "desk top", sp.sec, solid=False, small=True)
        x, y = local(dx, dy, dyaw, 20.0, 22.0 if crts == 1 else 0.0)
        put(sp.f, KEYB, x, y, top, item_yaw + rng.uniform(-6, 6), "desk top", sp.sec, solid=False, small=True)
        x, y = local(dx, dy, dyaw, 22.0, 55.0)
        put(sp.f, MOUSE, x, y, top, item_yaw + rng.uniform(-25, 25), "desk top", sp.sec, solid=False, small=True)
        if crts == 1:
            x, y = local(dx, dy, dyaw, -14.0, -48.0)
            # the tower's front panel is its +X, not +Y like the monitor and keyboard (seen in the captures, 2026-12-06)
            put(sp.f, TOWER, x, y, top, dyaw + rng.uniform(-4, 4), "desk top", sp.sec, solid=False, small=True)
            used = [(-14.0, -48.0)]
        else:
            used = [(-14.0, -60.0)]
    if phone:
        x, y = local(dx, dy, dyaw, 10.0, -58.0)
        put(sp.f, LITE + "SM_Phone_Lite", x, y, top, dyaw + 180 + rng.uniform(-20, 20), "desk top", sp.sec, solid=False,
            small=True)
        used.append((10.0, -58.0))
    slots = [(15.0, -40.0), (-20.0, -62.0), (12.0, 62.0), (-18.0, 60.0)] if workstation else \
        [(-15.0, -50.0), (15.0, -10.0), (-15.0, 40.0), (12.0, 60.0), (-20.0, 0.0)]
    rng.shuffle(slots)
    n = 0
    for lx, ly in slots:
        if n >= extras:
            break
        if any(abs(lx - ux) < 28 and abs(ly - uy) < 28 for ux, uy in used):
            continue
        x, y = local(dx, dy, dyaw, lx, ly)
        put(sp.f, pick(rng, TOP_SET), x, y, top, rng.uniform(0, 360), "desk top", sp.sec, solid=False, small=True)
        used.append((lx, ly))
        n += 1


def desks(sp):
    rng = sp.rng
    lab = sp.label
    room = room_name(sp)
    # which side the worker sits: a desk flush on a wall faces away from it; a single desk keeps its back to the wall;
    # an open-plan row takes the roomier side
    near = min(sp.d_pos, sp.d_neg)
    if near < 60.0 or lab in ("desks", "phone bank"):
        n = sp.side_to_room()
    else:
        n = sp.side_to_wall()
    if lab == "monitors":
        n = sp.side_to_room()
    dyaw = ang(n)
    count = max(1, int((sp.len + 10) // 155))
    if lab == "his desk":
        count = 1
    asset = {"his desk": QP + "SM_DeskB", "reception desk": QBP + "BP_Desk"}.get(lab)
    choices = [QBP + "BP_SteelTankerDesk_A", QBP + "BP_SteelTankerDesk_B", QP + "SM_SteelTankerDesk_D"]
    run = rng.choice(choices)
    # the desk against the spot's far edge from the worker, the chair out on the worker's side
    back = -(sp.dep / 2.0 - 40.0)
    for i, t in enumerate(sp.along(count, 154.0)):
        if asset is None and rng.random() < 0.25:
            run = rng.choice(choices)       # runs of one model, broken now and then
        da = asset or run
        dx, dy = sp.at(t)
        dx, dy = dx + n[0] * back, dy + n[1] * back
        d = put(sp.f, da, dx, dy, sp.fz, dyaw, lab, sp.sec)
        if d is None:
            continue
        work = lab in ("desks", "monitors", "reception desk") or (lab == "desk" and room != "") or lab == "phone bank"
        if lab == "his desk":
            work = False
        desk_top(sp, dx, dy, dyaw, work, rng.randint(1, 3) if lab != "monitors" else 1, rng,
                 phone=(lab in ("phone bank", "his desk", "reception desk")), crts=2 if lab == "monitors" else 1)
        cx, cy = dx + n[0] * K.CHAIR_OUT + rng.uniform(-6, 6), dy + n[1] * K.CHAIR_OUT + rng.uniform(-8, 8)
        chair = K.CHAIRS["exec"] if lab == "his desk" else (K.CHAIRS["swivel_green"] if rng.random() < 0.2 else K.CHAIRS["swivel"])
        put(sp.f, chair, cx, cy, sp.fz, dyaw + 180.0 + rng.uniform(-25, 25), "chair", sp.sec)
        if lab == "his desk":
            for side in (-45.0, 45.0):
                vx, vy = local(dx, dy, dyaw, -120.0, side)
                put(sp.f, K.CHAIRS["arm"], vx, vy, sp.fz, dyaw + rng.uniform(-10, 10), "chair", sp.sec)


# ---- rows along a wall --------------------------------------------------------------------------------------------------
def against_wall(sp, assets, width, depth, label_yaw_front=True, runs=True):
    """A row of `width`-wide pieces whose front (+X) faces away from the nearest wall, backs flush on the spot's wall edge."""
    rng = sp.rng
    n = sp.side_to_room()
    yaw = ang(n)
    count = max(1, int(sp.len // width))
    back = -(sp.dep / 2.0) + depth / 2.0 + 2.0
    cur = rng.choice(assets)
    for t in sp.along(count, width):
        if runs and rng.random() < 0.3:
            cur = rng.choice(assets)
        x, y = sp.at(t)
        put(sp.f, cur, x + n[0] * back, y + n[1] * back, sp.fz, yaw, sp.label, sp.sec)


FILES = [QBP + "BP_FileCabinetB", QBP + "BP_FileCabinetC", QBP + "BP_FileCabinetE", QP + "SM_FileCabinetA",
         QP + "SM_FileCabinetD"]


def filing(sp):
    files = FILES + ([QP + "SM_FileCabinetA_Yellow"] if sp.rng.random() < 0.3 else [])
    against_wall(sp, files, 42.0, 71.0)


def bookcase(sp):
    against_wall(sp, [QBP + "BP_Cabinet", QBP + "BP_CabinetA"], 102.0, 47.0)


def shelves(sp):
    against_wall(sp, [QP + "SM_Rack"], 125.0, 62.0, runs=False)
    # cartons on the racks' shelves would need the shelf heights; a few on the floor in front instead
    for t in sp.along(max(1, int(sp.len // 125)), 125.0):
        if sp.rng.random() < 0.5:
            x, y = sp.at(t)
            n = sp.side_to_room()
            put(sp.f, sp.rng.choice([QP + "SM_BoxBig", QP + "SM_BoxPortableA", QP + "SM_BoxPortableD"]),
                x + n[0] * 70, y + n[1] * 70, sp.fz, sp.rng.uniform(0, 360), "boxes", sp.sec)


def hose(sp):
    against_wall(sp, [QBP + "BP_CaseFireSafety"], 55.0, 22.0, runs=False)


def bench(sp):
    yaw = ang(sp.u) - 90.0       # the bench's length is its local Y
    for t in sp.along(max(1, int(sp.len // 190)), 190.0):
        x, y = sp.at(t)
        put(sp.f, QP + "SM_LockerRoomBench", x, y, sp.fz, yaw, "bench", sp.sec)


def boards(sp):
    yaw = ang(sp.u) - 90.0       # boards run along their local Y
    count = max(1, int((sp.len + 10) // 250))
    for t in sp.along(count, 248.0):
        x, y = sp.at(t)
        put(sp.f, LITE + "SM_InformationBoard_01_Lite", x, y, sp.fz, yaw + sp.rng.choice((0.0, 180.0)), "poster board", sp.sec)


def sofas(sp):
    n = sp.toward(*sp_area_centre(sp))
    if min(sp.d_pos, sp.d_neg) < 80.0:
        n = sp.side_to_room()
    yaw = ang(n)
    left = sp.len
    pieces = []
    while left >= 225.0:
        pieces.append((LITE + "SM_Sofa_Lite", 225.0))
        left -= 225.0
    while left >= 80.0 and len(pieces) < 3:
        pieces.append((LITE + "SM_Armchair_Lite" if sp.rng.random() < 0.5 else LITE + "SM_ArmchairB_Lite", 80.0))
        left -= 80.0
    total = sum(w for _, w in pieces)
    t = -total / 2.0
    for p, w in pieces:
        x, y = sp.at(t + w / 2.0)
        put(sp.f, p, x, y, sp.fz, yaw, sp.label, sp.sec)
        t += w


def sp_area_centre(sp):
    a = sp.area
    if not a:
        return sp.cx, sp.cy
    return (a["x0"] + a["x1"]) * 50.0, (a["y0"] + a["y1"]) * 50.0


# ---- tables -----------------------------------------------------------------------------------------------------------
def meeting(sp, chair_asset, end_asset=None, rows=None):
    """Meeting tables (85 x 180, long along their Y) end to end along u, one or two side by side, chairs round them."""
    rng = sp.rng
    yaw = ang(sp.u) - 90.0
    nt = max(1, int(min(sp.len - 120.0, 540.0) // 180)) if sp.len > 200 else 1
    nr = rows or (2 if sp.dep >= 300 else 1)
    for r in range(nr):
        s = (-(nr - 1) / 2.0 + r) * 85.0
        for t in sp.along(nt, 180.0):
            x, y = sp.at(t, s)
            put(sp.f, K.TABLES["meeting"], x, y, sp.fz, yaw, "table", sp.sec)
    half_w = nr * 85.0 / 2.0
    tl = nt * 180.0
    count = max(1, int(tl // 75))
    for side in (1.0, -1.0):
        for t in sp.along(count, tl / count):
            x, y = sp.at(t + rng.uniform(-5, 5), side * (half_w + 42.0 + rng.uniform(-4, 8)))
            face = ang((-sp.v[0] * side, -sp.v[1] * side))
            put(sp.f, chair_asset, x, y, sp.fz, face + rng.uniform(-12, 12), "chair", sp.sec)
    for end in (1.0, -1.0):
        x, y = sp.at(end * (tl / 2.0 + 45.0))
        put(sp.f, end_asset or chair_asset, x, y, sp.fz, ang((-sp.u[0] * end, -sp.u[1] * end)) + rng.uniform(-8, 8), "chair",
            sp.sec)


def round_table(sp):
    rng = sp.rng
    for k in range(4):
        put_quarter(sp, k)
    n = 6
    off = rng.uniform(0, 60)
    for i in range(n):
        a = off + i * 360.0 / n
        d = vec(a)
        put(sp.f, K.CHAIRS["visitor"], sp.cx + d[0] * 128, sp.cy + d[1] * 128, sp.fz, a + 180.0 + rng.uniform(-10, 10), "chair",
            sp.sec, ignore_placed=("round table",))   # the quarters' boxes are square, the table is round


def put_quarter(sp, k):
    """SM_TableRound_corner is a quarter disc (x 0..85, y -85..0): four turned about the centre make a 1.7 m round table."""
    yaw = 90.0 * k
    qx, qy = local(sp.cx, sp.cy, yaw, 42.5, -42.5)
    put(sp.f, K.TABLES["round_corner"], qx, qy, sp.fz, yaw, "round table", sp.sec)


def canteen_tables(sp):
    meeting(sp, K.CHAIRS["visitor"], rows=1)


def counter(sp, things=True):
    yaw = ang(sp.u) - 90.0
    count = max(1, int((sp.len + 10) // 210))
    for t in sp.along(count, 210.0):
        x, y = sp.at(t)
        put(sp.f, K.TABLES["island"], x, y, sp.fz, yaw, sp.label, sp.sec)
    if things and room_name(sp) in ("pantry", "kitchen", "function hall"):
        rng = sp.rng
        for t in sp.along(count, 210.0):
            for p in rng.sample([QBP + "BP_CoffeeMaker", QP + "SM_PaperCup", QP + "SM_CupA_full", QP + "SM_Thermos",
                                 QP + "SM_CupB", QP + "SM_PaperCups"], 2):
                x, y = sp.at(t + rng.uniform(-70, 70), rng.uniform(-25, 25))
                put(sp.f, p, x, y, sp.fz + 100.0, rng.uniform(0, 360), "counter top", sp.sec, solid=False, small=True)


def sorting(sp):
    yaw = ang(sp.u) - 90.0
    count = max(1, int((sp.len + 20) // 180))
    for t in sp.along(count, 180.0):
        x, y = sp.at(t)
        put(sp.f, K.TABLES["meeting"], x, y, sp.fz, yaw, "sorting table", sp.sec)
        rng = sp.rng
        for _ in range(rng.randint(2, 4)):
            bx, by = sp.at(t + rng.uniform(-70, 70), rng.uniform(-22, 22))
            put(sp.f, rng.choice([QP + "SM_Box", QP + "SM_BoxA", QP + "SM_BoxB", QP + "SM_StackPapers", QP + "SM_Papers",
                                  QP + "SM_FolderClose"]),
                bx, by, sp.fz + 75.0, rng.uniform(0, 360), "table top", sp.sec, solid=False, small=True)


def leaflets(sp):
    """Cartons stacked 2-4 high over the spot (all the same carton per stack, a mix across stacks)."""
    rng = sp.rng
    cartons = [QP + "SM_BoxPortable" + c for c in "ABCDEFGHJ"]
    nu, nv = max(1, int(sp.len // 44)), max(1, int(sp.dep // 34))
    for i in range(nu):
        for j in range(nv):
            if rng.random() < 0.15:
                continue
            x, y = sp.at((-(nu - 1) / 2.0 + i) * 44.0, (-(nv - 1) / 2.0 + j) * 34.0)
            z = sp.fz
            c = rng.choice(cartons)
            yaw = ang(sp.u) + rng.uniform(-4, 4)
            for k in range(rng.randint(2, 4)):
                a = put(sp.f, c, x + rng.uniform(-2, 2), y + rng.uniform(-2, 2), z, yaw + rng.uniform(-3, 3), "leaflet boxes",
                        sp.sec, solid=(k == 0))
                if a is None:
                    break
                o, e = a.get_actor_bounds(False)
                z = o.z + e.z


def chair_rows(sp):
    """Rows of visitor chairs facing the podium (or stage) in the same room, else the room's middle."""
    rng = sp.rng
    fx, fy = sp_area_centre(sp)
    for c in L["cover"]:
        if c["f"] == sp.f and c["label"] in ("podium", "stage"):
            a = area_at(c["f"], (c["r"][0] + c["r"][2]) / 2, (c["r"][1] + c["r"][3]) / 2)
            if a is sp.area:
                fx, fy = (c["r"][0] + c["r"][2]) * 50.0, (c["r"][1] + c["r"][3]) * 50.0
    dx, dy = fx - sp.cx, fy - sp.cy
    # facing snapped to the spot's axes; rows run across it
    if abs(dx * sp.u[0] + dy * sp.u[1]) > abs(dx * sp.v[0] + dy * sp.v[1]):
        face = sp.u if dx * sp.u[0] + dy * sp.u[1] > 0 else (-sp.u[0], -sp.u[1])
        across, along_len, deep = sp.v, sp.dep, sp.len
    else:
        face = sp.v if dx * sp.v[0] + dy * sp.v[1] > 0 else (-sp.v[0], -sp.v[1])
        across, along_len, deep = sp.u, sp.len, sp.dep
    per = max(1, int(along_len // 58))
    rows = max(1, int((deep + 20) // 95))
    for r in range(rows):
        back = (-(rows - 1) / 2.0 + r) * 95.0
        for i in range(per):
            s = (-(per - 1) / 2.0 + i) * 58.0
            x = sp.cx + across[0] * s + face[0] * back + rng.uniform(-4, 4)
            y = sp.cy + across[1] * s + face[1] * back + rng.uniform(-4, 4)
            put(sp.f, K.CHAIRS["visitor"], x, y, sp.fz, ang(face) + rng.uniform(-6, 6), "chairs", sp.sec)


def podium(sp):
    # the lectern's raised front (+X) faces the chairs
    target = None
    for c in L["cover"]:
        if c["f"] == sp.f and c["label"] == "chairs":
            a = area_at(c["f"], (c["r"][0] + c["r"][2]) / 2, (c["r"][1] + c["r"][3]) / 2)
            if a is sp.area:
                target = ((c["r"][0] + c["r"][2]) * 50.0, (c["r"][1] + c["r"][3]) * 50.0)
    n = sp.toward(*target) if target else sp.side_to_room()
    yaw = ang(n)
    a = put(sp.f, QP + "SM_Pulpit", sp.cx, sp.cy, sp.fz, yaw, "podium", sp.sec)
    if a:
        o, e = a.get_actor_bounds(False)
        mx, my = local(sp.cx, sp.cy, yaw, 8.0, 0.0)
        put(sp.f, QP + "SM_Microphone", mx, my, o.z + e.z - 6.0, yaw + 180.0, "podium", sp.sec, solid=False, small=True)
    # a table either side for the panel
    for s in (-1.0, 1.0):
        x, y = sp.at(s * 120.0)
        put(sp.f, K.TABLES["meeting"], x, y, sp.fz, ang(sp.u) - 90.0, "podium", sp.sec)


def column(sp):
    fz = sp.fz
    h = ceiling_at(fz, sp.cx, sp.cy) - fz
    s = (sp.len + 2.0) / 102.0
    put(sp.f, K.COLUMNS["A"], sp.cx, sp.cy, fz, 0.0, "column", sp.sec, scale=(s, s, h / 300.0), structure=True)


# ---- ceiling fittings -------------------------------------------------------------------------------------------------
def lamps():
    """SM_CeilingLampA (mesh only, unlit) at the middle of every 3 m cell of rooms and indoor floors, sheets 0 to 4.
    The stair cores and the car park are left for their own fittings."""
    n = 0
    for a in AREAS:
        if a["f"] < 0 or a["kind"] not in ("room", "flat") or "stair" in a.get("label", "") or a["f"] < -1:
            continue
        fz = a["h"] * 100.0
        x0, y0, x1, y1 = a["x0"] * 100, a["y0"] * 100, a["x1"] * 100, a["y1"] * 100
        nx, ny = max(1, int((x1 - x0) // 300)), max(1, int((y1 - y0) // 300))
        px, py = (x1 - x0) / nx, (y1 - y0) / ny
        for i in range(nx):
            for j in range(ny):
                x, y = x0 + px * (i + 0.5), y0 + py * (j + 0.5)
                if area_at(a["f"], x / 100, y / 100) is not a:
                    continue
                z = ceiling_at(fz, x, y)
                if put(a["f"], K.LAMPS["office"]["mesh"], x, y, z - 3.0, 0.0 if px >= py else 90.0, "ceiling lamp",
                       a.get("sec"), solid=False, small=True):
                    n += 1
    return n


HANDLERS = {"desks": desks, "desk": desks, "his desk": desks, "reception desk": desks, "phone bank": desks, "monitors": desks,
            "filing": filing, "bookcase": bookcase, "shelves": shelves, "hose cabinet": hose, "bench": bench,
            "poster board": boards, "sofa": sofas, "seating": sofas,
            "table": lambda sp: meeting(sp, K.CHAIRS["arm"]),
            "boardroom table": lambda sp: meeting(sp, K.CHAIRS["arm"], end_asset=K.CHAIRS["exec"], rows=2),
            "round table": round_table, "tables": canteen_tables, "counter": counter, "bar": counter,
            "sorting table": sorting, "leaflet boxes": leaflets, "chairs": chair_rows, "podium": podium, "column": column}


def clear():
    gone = 0
    for a in eas.get_all_level_actors():
        if any(str(t) == TAG for t in a.tags):
            a.destroy_actor()
            gone += 1
    return gone


def run():
    if not les.load_level(MAP):
        log("ABORT: could not open %s" % MAP)
        return
    log("removed %d pieces from an earlier run" % clear())
    # columns first (structure), then the big pieces, then everything else
    order = sorted(L["cover"], key=lambda c: (c["label"] != "column", c["label"] not in DESK_ROWS))
    skipped = {}
    for c in order:
        h = HANDLERS.get(c["label"])
        if h is None:
            skipped[c["label"]] = skipped.get(c["label"], 0) + 1
            continue
        h(Spot(c))
    nl = lamps()
    log("placed %d (ceiling fittings %d), blocked %d, missing assets %d" % (stats["placed"], nl, stats["blocked"],
                                                                            stats["missing"]))
    log("left for later (nothing in the packs yet): " + ", ".join("%s x%d" % kv for kv in sorted(skipped.items())))
    for s in SKIPPED:
        log("  blocked: " + s)
    json.dump({"map": MAP, "pieces": PLAN, "blocked": SKIPPED, "later": skipped}, open(OUT, "w"), indent=1)
    log("saved: %s" % les.save_current_level())


run()
