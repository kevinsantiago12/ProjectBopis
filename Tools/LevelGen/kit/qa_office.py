"""QAPoliceStation's office kit for the level generator (2026-12-05). Stateless data plus two placement helpers; no pass
uses it yet, so no level's plan changes. User: "since I added the QA Police asset pack, can you start analyzing it, maybe
read the showcase map and update the generator with that data?"

Sources (all headless and read-only, re-runnable):
  - Tools/AssetGen/manifest/QAPoliceStation.json: every pack mesh measured (measure_ue.py, MEASURE_PATH=/Game/QAPoliceStation/
    Meshes): bounds, pivot, triangles per LOD, collision, slots, openings traced through the wall and window pieces.
  - Saved/LevelGen/dump_OA_PoliceStation_Demo.json (+ QA_Holding_Cells_A/B, QA_PoliceStation_Moduls/_Props): every placed
    mesh and light in the pack's maps (analysis/dump_map_ue.py, DUMP_MAPS=...).
  - Saved/LevelGen/visual/sheets/QAPoliceStation_*.png: the contact sheets (VISUAL_CATALOGUE.md, QAPoliceStation section).

Units: cm, Unreal axes. A piece's local frame is the pack's: walls run along local -Y from the pivot (pivot "y:max"), and a
wall face's visible skin is a 1.2 cm plane 10 cm out on local +X. Yaw turns local (x, y) into world
(x cos - y sin, x sin + y cos), as everywhere in the generator.
"""
import math

QA = "/Game/QAPoliceStation/Meshes/"
QM, QP = QA + "Modules/", QA + "Props/"
QBP = "/Game/QAPoliceStation/Blueprints/"
LITE = "/Game/ThirdPerson/Props/ClaudeMade/Reduced/QAPoliceStation/"   # reduced copies of the heavy pieces (2026-12-05)

# ---- What the demo map does (OA_PoliceStation_Demo, 1,198 actors) ----------------------------------------------------
GRID = 300.0          # every wall line, floor and ceiling tile sits on a 3 m grid; 6 m pieces are two cells
CEIL_H = 300.0        # floor to ceiling. The holding-cell maps stack a second storey at z 330: a 30 cm slab
STOREY = 330.0        # floor to floor (the story levels' shells use 3.0-4.5 m storeys: the kit fits 3.3 m)
SKIN = 10.0           # a face's skin is 10 cm off the wall line, so a two-faced wall is 22.4 cm (SM_Wall_2m, _end)
SKIN_T = 1.2
WALL_T = 2 * (SKIN + SKIN_T)
SKIRT = (0.0, 20.0)   # skirting board, z (every wall face carries one)
DADO = (100.0, 120.0)  # the "plinth" is a chair rail at 1.0-1.2 m (every wall face carries one; "crutch" under a glazed strip)

# One wall face = the wall skin + its skirting + its plinth (the pack's BP_Wall_* Blueprints are exactly these three).
# length, the hole through the face (y0, y1 along local Y, z top) and the skirting / plinth that match the hole.
FACES = {
    "3m":        dict(wall=QM + "SM_Wall_3m", skirt=QM + "SM_Skirting_3m", dado=QM + "SM_Plinth_3m", L=300, hole=None),
    "6m":        dict(wall=QM + "SM_Wall_6m", skirt=QM + "SM_Skirting_6m", dado=QM + "SM_Plinth_6m", L=600, hole=None),
    # 1.0 x 2.12 m door hole, 24 cm from the run's start (BP_Wall_3000_door); for SM_Door_Frame / BP_Door
    "3m_door":   dict(wall=QM + "SM_Wall_3000_door", skirt=QM + "SM_Skirting_3m_Door", dado=QM + "SM_Plinth_3m_Door",
                      L=300, hole=(-124, -24, 212)),
    # the same hole in the middle (y -200..-100); this wall piece carries its own 10 cm reveal (11.2 cm deep)
    "3m_doorC":  dict(wall=QM + "SM_Wall_3m_door", skirt=QM + "SM_Skirting_3m_DoorA", dado=QM + "SM_Plinth_3m_DoorA",
                      L=300, hole=(-200, -100, 212)),
    "6m_door":   dict(wall=QM + "SM_Wall_6m_door", skirt=QM + "SM_Skirting_6m_door", dado=QM + "SM_Plinth_6m_door",
                      L=600, hole=(-348, -248, 212)),
    # 1.04 x 2.92 m: the glazed main door with its transom (SM_MainDoor_*; BP_MainDoor / _DoorA)
    "3m_main":   dict(wall=QM + "SM_Wall_3m_MainDoor", skirt=QM + "SM_Skirting_3m_MainDoor", dado=QM + "SM_Plinth_3m_MainDoor",
                      L=300, hole=(-152, -48, 292)),
    # glazed partitions: A is a high strip (sill 1.72 m), B a full window (sill 1.0 m); the frame + glass go in once per wall
    "3m_glassA": dict(wall=QM + "SM_WallWindowInnerA_3m", skirt=QM + "SM_Skirting_3m", dado=QM + "SM_Plinth_3m", L=300,
                      hole=(-288, -12, 300), frame=QM + "SM_WindowInnerA_3m", glass=QM + "SM_WindowInnerA_3m_Glass"),
    "6m_glassA": dict(wall=QM + "SM_WallWindowInnerA_6m", skirt=QM + "SM_Skirting_6m", dado=QM + "SM_Plinth_6m", L=600,
                      hole=(-588, -12, 300), frame=QM + "SM_WindowInnerA_6m", glass=QM + "SM_WindowInnerA_6m_Glass"),
    "3m_glassB": dict(wall=QM + "SM_WallWindowInnerB_3m", skirt=QM + "SM_Skirting_3m", dado=QM + "SM_Plinth_crutch_3m", L=300,
                      hole=(-288, -12, 300), frame=QM + "SM_WindowInnerB_3m", glass=QM + "SM_WindowInnerB_3m_Glass"),
    "6m_glassB": dict(wall=QM + "SM_WallWindowInnerB_6m", skirt=QM + "SM_Skirting_6m", dado=QM + "SM_Plinth_crutch_6m", L=600,
                      hole=(-588, -12, 300), frame=QM + "SM_WindowInnerB_6m", glass=QM + "SM_WindowInnerB_6m_Glass"),
}
CORNER_IN = dict(wall=QM + "SM_Wall_corner_inside", skirt=QM + "SM_Skirting_corner_inside", dado=QM + "SM_Plinth_corner_inside")
CORNER_OUT = dict(wall=QM + "SM_Wall_corner_outside", skirt=QM + "SM_Skirting_corner_outside", dado=QM + "SM_Plinth_corner_outside")
# Solid, both faces in one mesh (22.4 cm, "WallBlock" paint): short returns and wall ends, used round the cells
WALL_BLOCK_2M, WALL_END = QM + "SM_Wall_2m", QM + "SM_Wall_end"
CELL_FRONT = (QM + "SM_Wall_DoorCell_L", QM + "SM_Wall_DoorCell_R")   # 3 m faces with a 2.04 x 2.2 m hole for BP_Cell / BP_DoorCell

# Doors: the frame at the hole's centre on the wall line, the leaf hinged 47 cm off it (from the Blueprints).
# A door on the other hand is the whole Blueprint at scale (1, -1, 1), as the demo map does.
DOORS = {
    "office": dict(bp=QBP + "BP_Door", frame=QP + "SM_Door_Frame", leaf=QP + "SM_Door_Door", handle=QP + "SM_Door_Handle",
                   leaf_off=(-12, -47, 0), clear=(95, 208)),
    "glass":  dict(bp=QBP + "BP_MainDoor", frame=QP + "SM_MainDoor_DoorFrame", leaf=QP + "SM_MainDoor_Door",
                   handle=QP + "SM_MainDoor_Handle", leaf_off=(-12, -47, 0), clear=(94, 285)),
    "steel":  dict(bp=QBP + "BP_DoorSteel", frame=QP + "SM_DoorSteel_Frame", leaf=QP + "SM_DoorSteel_DoorSteel",
                   leaf_off=(-48, -2, 0), clear=(98, 208)),
    "cell":   dict(bp=QBP + "BP_DoorCell", clear=(112, 207)),
    "prison": dict(bp=QBP + "BP_DoorPrison", clear=(98, 207)),
}
# Outside glazing: 3 x 3.3 m floor-to-floor modules (z -15..315), frame + one glass plane. A = one light, B = two.
# Black frames, fixed: reads as a 1990s-2000s glass office front, not as a house window.
FACADE_GLAZING = {"A": (QM + "SM_Window_A", QM + "SM_Window_Glass"), "B": (QM + "SM_Window_B", QM + "SM_Window_Glass")}
WINDOW_POST = QM + "SM_WindowColumn"      # 20 x 22 cm mullion post between modules (scaled 1.15 in Y in the demo)
FLOOR = {300: QM + "SM_Floor_3m", 600: QM + "SM_Floor_6m"}       # one-sided planes, pivot at a corner (x:min, y:max)
CEILING = {300: QM + "SM_Ceiling_3m", 600: QM + "SM_Ceiling_6m"}  # the same, at CEIL_H, facing down
COLUMNS = {"A": QM + "SM_ColumnA", "B": QM + "SM_ColumnB", "C": QM + "SM_ColumnC"}  # 1.02 m square, 0.51 m half (on a wall), 0.53 m round
STAIR = dict(flight=QM + "SM_Stairs", walls=QM + "SM_Stairs_walls", rails=[QM + "SM_Stairs_rails_" + k for k in "ABCD"],
             balustrade=QM + "SM_Stairs_balustrade")   # a 6 x 2.8 m dog-leg core rising 3.3 m. The rails are 2.5-2.8k tris each
BLINDS = {"A": "SM_BlindsA_", "B": "SM_BlindsB_"}  # + 3m/6m, closed_, broken_: horizontal blinds for the glazed partitions
BLINDS_VERTICAL = (LITE + "SM_BlindsVertical_Lite", LITE + "SM_BlindsVertical_closed_Lite")   # 3 m wide, hung from the ceiling

# Lights. Ceiling fittings sit on the ceiling at the middle of a 3 m cell, one or two per cell (69 SM_CeilingLampA in the demo,
# each a static RectLight 4,000 (6,000 in two), radius 5 m, warm white (255, 250, 203)). The desk lamp is a RectLight 400,
# radius 3 m. Claude-Rules section 8 "Fill under directional lights": a rect light shines one way, so each also gets the
# shadowless fill point light at its source (about 12 % of its intensity, half its reach, 40 cm source).
LAMPS = {
    "office":  dict(bp=QBP + "BP_CeilingLamp", mesh=QP + "SM_CeilingLampA", rect=4000.0, radius=500.0, color=(255, 250, 203)),
    "small":   dict(mesh=QP + "SM_CeilingLampB", rect=4000.0, radius=500.0, color=(255, 250, 203)),
    "cell":    dict(bp=QBP + "BP_CeilingLampPrisonA", mesh=QP + "SM_CeilingLampPrisonA", rect=9000.0, radius=500.0,
                    color=(248, 255, 247)),
    "cell_b":  dict(bp=QBP + "BP_CeilingLampPrisonB", mesh=QP + "SM_CeilingLampPrisonB", rect=6000.0, radius=500.0,
                    color=(251, 255, 242)),
    "desk":    dict(bp=QBP + "BP_DeskLamp", rect=400.0, radius=300.0, color=(255, 247, 222)),
}
FILL_SHARE, FILL_REACH, FILL_SOURCE = 0.12, 0.5, 40.0
CEILING_DRESS = [QP + "SM_Ventilation", QP + "SM_FireSensor", QP + "SM_FireSprinkler_FireSprinkler_LOD0", QP + "SM_SpeakerCeiling"]
WALL_DRESS = [QP + "SM_Socket", QBP + "BP_Switch", QP + "SM_SignExit", QP + "SM_FireAlarm_SM_FireAlarm",
              QP + "SM_Extinguisher_Extinguisher_LOD0", QBP + "BP_CaseFireSafety", QBP + "BP_Clock", QBP + "BP_ClockB",
              QP + "SM_VentilationA", QP + "SM_VentilationB"]
SWITCH_Z, SWITCH_SCALE = 160.0, 1.5     # the demo's light switches: 1.6 m up, at 1.5x
SOCKET_Z = 30.0

# ---- Furniture (BP where the pack has drawers or moving parts) -------------------------------------------------------------
DESKS = {   # 0.76-0.91 x 1.52 m, 74 cm top. The chair stands about 95 cm out along the desk's local +X, on a 1.2 m chair mat
    "steel":    QBP + "BP_SteelTankerDesk_A", "steel_b": QBP + "BP_SteelTankerDesk_B", "steel_c": QBP + "BP_SteelTankerDesk_C",
    "steel_d":  QP + "SM_SteelTankerDesk_D", "plain": QBP + "BP_Desk", "plain_b": QP + "SM_DeskB",
}
DESK_TOP, CHAIR_OUT, CHAIR_MAT = 74.0, 95.0, QP + "SM_ChairMat"
CHAIRS = {"swivel": QP + "SM_ChairOffice", "swivel_green": QP + "SM_ChairOffice_Green", "visitor": QP + "SM_Chair",
          "arm": QP + "SM_ChairA", "exec": LITE + "SM_Armchair_Lite", "exec_b": LITE + "SM_ArmchairB_Lite"}
TABLES = {"meeting": QP + "SM_MeetingTable", "round_module": QP + "SM_TableRound_module", "round_corner": QP + "SM_TableRound_corner",
          "island": QP + "SM_TableIsland", "side": QP + "SM_Table", "school": QP + "SM_Table_Chair"}
STORAGE = {"file4": QBP + "BP_FileCabinetB", "file4_c": QBP + "BP_FileCabinetC", "file3": QBP + "BP_FileCabinetE",
           "file_a": QP + "SM_FileCabinetA", "file_yellow": QP + "SM_FileCabinetA_Yellow", "file_d": QP + "SM_FileCabinetD",
           "cupboard": QBP + "BP_Cabinet", "cupboard_a": QBP + "BP_CabinetA", "rack": QP + "SM_Rack",
           "locker": QBP + "BP_SM_LockerRoom", "locker_a": QBP + "BP_SM_LockerRoomA", "lockers4": QBP + "BP_LockerRooms",
           "locker_bench": QP + "SM_LockerRoomBench", "coat": QP + "SM_CoatRack", "coat_a": QP + "SM_CoatRackA",
           "gun_shelf": QBP + "BP_StorageShelvingWeapon_section", "gun_shelf_open": QBP + "BP_StorageShelvingWeapon_open_section"}
ROOM_PROPS = {"cooler": QBP + "BP_WaterCooler", "fan": QBP + "BP_Fan", "bin": QP + "SM_TrashBin", "basket": QP + "SM_TrashCanA",
              "sofa": LITE + "SM_Sofa_Lite", "board_cork": QP + "SM_InformationBoard_06_SM_InformationBoard_06",
              "board_white": QP + "SM_InformationBoard_08_SM_InformationBoard_08", "board_stand": LITE + "SM_InformationBoard_01_Lite",
              "lectern": QP + "SM_Pulpit", "radio_bank": LITE + "SM_RadioSets_Lite", "toilet": QBP + "BP_Toilet",
              "prison_bed": QP + "SM_PrisonBed", "mattress": QP + "SM_Mattress", "cell_bars": QBP + "BP_Cell"}

# What the demo puts on a desk (19 desks): a desk lamp on half of them, then phone, keyboard + mouse + mousepad, pencil cup,
# paper cup, paper tray, folders (the demo's case files are left out: US print), a coffee maker on one in four. Weights are how often each turned up.
DESK_TOP_SET = [(QBP + "BP_DeskLamp", 10), (LITE + "SM_Phone_Lite", 5), (QP + "SM_PaperCup", 8), (QP + "SM_GlassWithPencilsB", 5),
                (QP + "SM_PaperTrayA", 4), (QP + "SM_Folder", 3), (QP + "SM_FolderA", 3),
                (QP + "SM_StackPapers", 3), (QP + "SM_NotebookClose", 3), (QP + "SM_Thermos", 3), (QP + "SM_CupB_full", 3),
                (QP + "SM_Scotch", 3), (QP + "SM_Stapler", 2), (QP + "SM_RingBinder", 2), (QBP + "BP_CoffeeMaker", 4)]
# A workstation in 2002 is a CRT, a beige tower, a keyboard and a ball mouse: ours, not the pack's flat-panel SM_PC / SM_PC1
# or its slim SM_Keyboard (user 2026-12-05: "use tripo3d, remake the monitor pc and keyboard").
WORKSTATION_2002 = ["/Game/ThirdPerson/Props/CRTMonitor/SM_CRTMonitor", "/Game/ThirdPerson/Props/PCTower/SM_PCTower",
                    "/Game/ThirdPerson/Props/Keyboard/SM_Keyboard", "/Game/ThirdPerson/Props/ClaudeMade/OfficeTech/SM_Mouse",
                    QP + "SM_Mousepad"]
OFFICE_2002_EXTRA = ["/Game/ThirdPerson/Props/ClaudeMade/OfficeTech/SM_FaxMachine",
                     "/Game/ThirdPerson/Props/ClaudeMade/OfficeTech/SM_Typewriter"]

# Heavy pack meshes and the copy to place instead (qa_lite_import_ue.py). Triangles: pack -> Lite.
USE_LITE = {QP + "SM_Armchair": LITE + "SM_Armchair_Lite", QP + "SM_ArmchairB": LITE + "SM_ArmchairB_Lite",
            QP + "SM_Sofa": LITE + "SM_Sofa_Lite", QP + "SM_Phone": LITE + "SM_Phone_Lite", QP + "SM_PhoneA": LITE + "SM_PhoneA_Lite",
            QP + "SM_PhoneB": LITE + "SM_PhoneB_Lite", QP + "SM_PhoneC": LITE + "SM_PhoneC_Lite",
            QP + "SM_InformationBoard_01": LITE + "SM_InformationBoard_01_Lite",
            QP + "SM_InformationBoard_05_InformationBoard_05_LOD0": LITE + "SM_InformationBoard_05_Lite",
            QM + "SM_BlindsVertical": LITE + "SM_BlindsVertical_Lite", QM + "SM_BlindsVertical_closed": LITE + "SM_BlindsVertical_closed_Lite",
            QP + "SM_RadioSets": LITE + "SM_RadioSets_Lite", QP + "SM_FanHead": LITE + "SM_FanHead_Lite"}

# Never placed: wrong country (US flags, LA print, sheriff caps and badges, US maps), wrong era (laptops, flat screens, the
# modern cooler, takeaway cups, sports bottle), or ask-first (photos of people, printed art). VISUAL_CATALOGUE.md says why.
NEVER = {"SM_Flag", "SM_Flag_USA", "SM_Banner_Flag", "SM_BannerA", "SM_BannerB", "SM_BannerC", "SM_BannerD", "SM_BannerE",
         "SM_BoxBigA", "SM_BoxBigB", "SM_BoxBigC", "SM_BoxBigOpenA", "SM_CapSheriff", "SM_CapSheriffA", "SM_PoliceBadge",
         "SM_PoliceBadgeA", "SM_PoliceBadgeB", "SM_PoliceBadgeC", "SM_Map", "SM_InformationBoard_04_InformationBoard_04_LOD0",
         "SM_ShoulderA", "SM_ShoulderB", "SM_NameplateCID", "SM_NameplateSergeantA", "SM_NameplateSergeantB",
         "SM_NameplateDetectiveA", "SM_NameplateDetectiveB", "SM_NameplateInvOfficer", "SM_NameplateOfficerA", "SM_NameplateOfficerB",
         "SM_NameplateBriefingRoom", "SM_Laptop", "SM_LaptopClose", "SM_PC", "SM_PC1", "SM_TV", "SM_TV_for_wal", "SM_Keyboard",
         "SM_WaterCoolerModern", "SM_BigCupCoffee", "SM_CoffeeToGo", "SM_SportsWaterBottle", "SM_YellowLine",
         "SM_CaseFile"}   # the case file is printed "U.S. Marshal" (seen on the contact sheet)
ASK_FIRST = {"SM_CriminalPhoto_%02d" % i for i in range(1, 12)} | {"SM_Poster", "SM_Children_sDrawing", "SM_CapPolice",
             "SM_CertificateA", "SM_CertificateB", "SM_CertificateC"} | {"SM_Frame%02d" % i for i in range(1, 16)}


def allowed(asset):
    """False for anything in NEVER or ASK_FIRST (by mesh name); the generator should not place those on its own."""
    name = asset.rsplit("/", 1)[-1]
    return name not in NEVER and name not in ASK_FIRST


def swap(asset):
    """The asset to place: the Lite copy where one exists, else the asset itself."""
    return USE_LITE.get(asset, asset)


def _turn(x, y, yaw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x * c - y * s, x * s + y * c


def wall_faces(kind, X, Y, Z, yaw, sides=(0, 1)):
    """A wall line's pieces as (asset, x, y, z, yaw). The line starts at (X, Y), runs FACES[kind]["L"] along local -Y turned
    by yaw. sides: 0 is the face on the line's local +X side, 1 the face on its -X side (the pack's BP_WallWindowInner pattern:
    the second face is turned 180 and starts at the run's far end). An outside wall of a building takes only its inner side;
    a partition takes both. The glazed kinds add their frame and glass once."""
    f = FACES[kind]
    out = []
    for side in sides:
        if side == 0:
            ox, oy, yw = 0.0, 0.0, yaw
        else:
            ox, oy = _turn(0.0, -f["L"], yaw)
            yw = yaw + 180.0
        for k in ("wall", "skirt", "dado"):
            out.append((f[k], X + ox, Y + oy, Z, yw))
    for k in ("frame", "glass"):
        if k in f:
            out.append((f[k], X, Y, Z, yaw))
    return out


def fill_light(rect_intensity, radius):
    """The fill point light that goes with a rect or spot light (Claude-Rules section 8): (intensity, radius, source radius)."""
    return rect_intensity * FILL_SHARE, radius * FILL_REACH, FILL_SOURCE
