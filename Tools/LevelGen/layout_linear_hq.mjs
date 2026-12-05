// Paper layout for Mission 6, The Despot's headquarters (the user's campaign breakdown, 2026-11-28: "the level setups, Im ok to
// go with, the level types will not change"; lore LEVEL SCENARIO — MISSION 6). Act II, chapter 1.
//   node Tools/LevelGen/layout_linear_hq.mjs
// writes Design Document/Linear_HQ_Layout.html and Design Document/Linear_HQ_Layout.json.
// Forked from layout_linear_pier.mjs (Mission 5): the same raster with its horizon test, the profile and the checks. Metres from
// the NW corner, x east, y south. One sheet a floor: -1 (the car park) to 4 (the executive floor), 3.8 m a storey (an office
// building's, taller than the slum's 3.5).
// The scenario's shape: a visit to The Despot (the blueprints, his denial); a large armed attack while he's inside; the fight from
// the upper floors down through offices, meeting spaces, corridors, stairwells and service areas; he saves The Despot's life;
// the police in force, the chief takes the scene.
// The lead is "he" here: no name in the build (Claude-Rules §7). The Despot is the role the draft gives him, not a name.
// Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is what gets built.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_HQ_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_HQ_Layout.json");

const STOREY = 3.8, SHEETS = [4, 3, 2, 1, 0, -1], FH = f => +(f * STOREY).toFixed(2);
const fName = f => (f === -1 ? "the car park, -3.8" : f === 0 ? "ground" : `floor ${f}, +${FH(f)}`);
const hName = h => (h === 0 ? "ground" : h < 0 ? `${h}` : `+${String(+h.toFixed(1)).replace(/\.0$/, "")}`);
const TINT = [100, 101];      // every floor drawn alike
const PROF = { h0: -4.6, scale: 4, lines: [-3.8, 0, 3.8, 7.6, 11.4, 15.2], vy: 18 };
const BLD = [20, 20, 68, 50];  // the building, every floor above ground: 48 x 30 m

// ---------------------------------------------------------------------------------------------------------------
const SECTIONS = [
  { id: 1, name: "His office", ground: "floor 4", kind: "cutscene + fight",
    what: "The Despot's office on the executive floor: his desk, a wall of framed developments and a scale model of one (I1). The meeting, the blueprints, the denial; the attack starts (C1). The Despot's guards take him out by his private lift; his office fills with them.",
    label: { 4: [20.2, 53.4] } },
  { id: 2, name: "The executive floor", ground: "floor 4", kind: "fight",
    what: "Reception, the lounge, the glass boardroom, the assistants' room. They're coming up the main stair, so the way down is the service stair at the east end.",
    label: { 4: [44, 53.4] } },
  { id: 3, name: "The campaign floor", ground: "floor 3", kind: "fights",
    what: "Open plan, the campaign's: desks in clusters, poster boards and partitions, a phone bank, boxes of leaflets, the print room. East to west across it to the fire stair.",
    label: { 3: [20.2, 53.4] } },
  { id: 4, name: "The conference floor", ground: "floor 2", kind: "fights",
    what: "Glass meeting rooms off the corridor, the function hall (a stage, round tables, a bar), the press room, the pantry. Through two meeting rooms, the hall and the foyer to the main stair, clear now.",
    label: { 2: [20.2, 53.4] } },
  { id: 5, name: "The gallery", ground: "floor 1", kind: "fights",
    what: "Offices round the lobby's atrium: the gallery runs along three sides of it, over the lobby. He fights across the atrium and down into it before he's on the ground. Through the east offices to the service stair.",
    label: { 1: [20.2, 53.4] } },
  { id: 6, name: "Back of house", ground: "ground", kind: "fight",
    what: "The service stair comes down behind the staff door: the canteen kitchen and the canteen.",
    label: { 0: [52, 53.4] } },
  { id: 7, name: "The lobby", ground: "ground", kind: "wave encounter + fight",
    what: "Double height under the atrium: marble, the reception desk, turnstiles, a sculpture, the glass front and its revolving doors onto the street. Come into from the canteen side, under the gallery he crossed (F10, waves). Then the security office (I2) and the mail room to the fire stair down.",
    label: { 0: [20.2, 53.4] } },
  { id: 8, name: "The car park", ground: "-3.8", kind: "fight + defence + the end",
    what: "Under the building and past it: columns, parked cars in rows, the lift lobby, the ramp up to the street. The Despot pinned in his car at the foot of the ramp (C2): keep them off it (F13). Then the police, the chief, the end (C3).",
    label: { "-1": [12.2, 57.8] } },
];

const A = (id, sec, f, kind, x0, y0, x1, y1, label = "", o = {}) => ({ id, sec, f, kind, x0, y0, x1, y1, h: FH(f), label, ...o });
const CORES = (f, sec) => [A("CW" + f, sec, f, "room", 20, 20, 27, 28, f === -1 ? "fire stair" : "fire stair"), A("CM" + f, sec, f, "room", 40, 20, 48, 28, f === -1 ? "lift lobby" : "main stair"),
  A("CE" + f, sec, f, "room", 61, 20, 68, 28, "service stair")];
// stair flights in the cores (steep, 3.8 m in 4.2 m), up north; the upper floor has the hole
const FW = [21.6, 22, 25.4, 26.2], FM = [41.6, 22, 45.4, 26.2], FE = [62.6, 22, 66.4, 26.2];
const HOLE = (f, r, sec) => A("h" + f + r[0], sec, f, "void", ...r);
const AREAS = [
  // 4 the executive floor
  ...CORES(4, 2), A("COR4", 2, 4, "flat", 20, 28, 68, 31), A("OFF4", 1, 4, "room", 20, 31, 34, 50, "his office"),
  A("REC4", 2, 4, "flat", 34, 31, 48, 40, "reception"), A("LNG4", 2, 4, "flat", 34, 40, 48, 50, "lounge"),
  A("BRD4", 2, 4, "room", 48, 31, 61, 50, "boardroom", { glass: true }), A("SEC4", 2, 4, "room", 61, 31, 68, 50, "assistants"), HOLE(4, FE, 2),
  // 3 the campaign floor
  ...CORES(3, 3), A("OP3", 3, 3, "flat", 20, 28, 61, 50, "the campaign floor"), A("CE3c", 3, 3, "flat", 61, 28, 68, 31), A("PR3", 3, 3, "room", 61, 31, 68, 50, "print room"),
  HOLE(3, FW, 3),
  // 2 the conference floor
  ...CORES(2, 4), A("COR2", 4, 2, "flat", 20, 28, 68, 31), A("MR1", 4, 2, "room", 20, 31, 30, 40, "meeting", { glass: true }), A("MR2", 4, 2, "room", 30, 31, 40, 40, "meeting", { glass: true }),
  A("FOY2", 4, 2, "flat", 40, 31, 48, 40, "foyer"), A("MR3", 4, 2, "room", 48, 31, 58, 40, "meeting", { glass: true }), A("PAN2", 4, 2, "room", 58, 31, 68, 40, "pantry"),
  A("HALL2", 4, 2, "room", 20, 40, 48, 50, "function hall"), A("PRS2", 4, 2, "room", 48, 40, 68, 50, "press room"), HOLE(2, FM, 4),
  // 1 the gallery round the atrium
  ...CORES(1, 5), A("COR1", 5, 1, "flat", 20, 28, 68, 31), A("OW1", 5, 1, "room", 20, 31, 28, 50, "offices"), A("GN1", 5, 1, "flat", 28, 31, 60, 36, "gallery"),
  A("GW1", 5, 1, "flat", 28, 36, 32, 50), A("GE1", 5, 1, "flat", 56, 36, 60, 50), A("ATR1", 5, 1, "void", 32, 36, 56, 50, "the atrium"), A("OE1", 5, 1, "room", 60, 31, 68, 50, "offices"),
  HOLE(1, FE, 5),
  // 0 the ground: back of house, the lobby, the street (seen through the glass front)
  A("STR0", 0, 0, "off", 16, 50, 72, 60, "the street"), ...CORES(0, 7).map(a => a.id === "CE0" ? { ...a, sec: 6 } : a),
  A("CORw0", 7, 0, "flat", 20, 28, 32, 31), A("CORe0", 6, 0, "flat", 56, 28, 68, 31), A("LOB0", 7, 0, "flat", 32, 28, 56, 50, "the lobby"),
  A("KIT0", 6, 0, "room", 56, 31, 68, 42, "kitchen"), A("CAN0", 6, 0, "room", 56, 42, 68, 50, "canteen"),
  A("MAIL0", 7, 0, "room", 20, 31, 32, 40, "mail room"), A("SEC0", 7, 0, "room", 20, 40, 32, 50, "security office"), HOLE(0, FW, 7),
  // -1 the car park
  A("CP", 8, -1, "flat", 12, 16, 76, 54, "the car park"), A("RAMP", 8, -1, "flat", 76, 30, 84, 40, "ramp up"), ...CORES(-1, 8),
];
const O = (f, ax, ay, bx, by, k) => ({ f, a: [ax, ay], b: [bx, by], k });
const OPENINGS = [
  ...[4, 3, 2, 1, 0, -1].flatMap(f => [O(f, 23, 28, 24.2, 28, "door1"), O(f, 43.4, 28, 44.6, 28, "door1"), O(f, 64, 28, 65.2, 28, "door1")]),   // the core doors
  O(4, 34, 34, 34, 35.2, "door1"), O(4, 27, 31, 28.2, 31, "door1"), O(4, 48, 36, 48, 37.2, "door1"), O(4, 54, 31, 55.2, 31, "door1"), O(4, 63, 31, 64.2, 31, "door1"),
  O(3, 63, 31, 64.2, 31, "door1"),
  O(2, 24, 31, 25.2, 31, "door1"), O(2, 24, 40, 25.2, 40, "door1"), O(2, 30, 35, 30, 36.2, "door1"), O(2, 34, 31, 35.2, 31, "door1"), O(2, 44, 40, 45.2, 40, "door1"),
  O(2, 52, 31, 53.2, 31, "door1"), O(2, 62, 31, 63.2, 31, "door1"), O(2, 48, 45, 48, 46.2, "door1"),
  O(1, 28, 40, 28, 41.2, "door1"), O(1, 60, 44, 60, 45.2, "door1"), O(1, 63, 31, 64.2, 31, "door1"),
  O(0, 62, 31, 63.2, 31, "door1"), O(0, 62, 42, 63.2, 42, "door1"), O(0, 56, 46, 56, 47.2, "door1"), O(0, 32, 44, 32, 45.2, "door1"),
  O(0, 26, 40, 27.2, 40, "door1"), O(0, 26, 31, 27.2, 31, "door1"),
];
// glass: blocks movement, not sight (the glass front, the gallery's balustrade); gate: shut; fence as Mission 5
const BARRIERS = [
  { f: 4, a: [43.4, 28], b: [44.6, 28], k: "gate", label: "main stair: they're on it" },
  { f: 0, a: [56, 28], b: [56, 31], k: "gate", label: "staff door" },
  { f: 0, a: [32, 50], b: [40, 50], k: "glass", label: "" }, { f: 0, a: [48, 50], b: [56, 50], k: "glass", label: "glass front" },
  { f: 1, a: [32, 36], b: [56, 36], k: "glass", label: "" }, { f: 1, a: [32, 36], b: [32, 50], k: "glass", label: "" }, { f: 1, a: [56, 36], b: [56, 50], k: "glass", label: "" },
];
const STAIRS = [
  { f: 3, r: FE, up: "N", h: FH(3), rise: STOREY, sec: 3, label: "service stair" },
  { f: 2, r: FW, up: "N", h: FH(2), rise: STOREY, sec: 4, label: "fire stair" },
  { f: 1, r: FM, up: "N", h: FH(1), rise: STOREY, sec: 5, label: "main stair" },
  { f: 0, r: FE, up: "N", h: FH(0), rise: STOREY, sec: 6, label: "service stair" },
  { f: -1, r: FW, up: "N", h: FH(-1), rise: STOREY, sec: 8, label: "fire stair" },
];
const LADDERS = [], DROPS = [];

const C = (f, x0, y0, x1, y1, tall, label = "") => ({ f, r: [x0, y0, x1, y1], tall, label });
const COLS = (f, xs, ys) => xs.flatMap(x => ys.map(y => C(f, x - 0.3, y - 0.3, x + 0.3, y + 0.3, true, "column")));
const CAR = (x, y, tall, label) => C(-1, x, y, x + 2, y + 4.6, tall, label);
const COVER = [
  // 4
  C(4, 24, 40, 28, 41.6, false, "his desk"), C(4, 20.2, 34, 21, 46, true, "bookcase"), C(4, 30, 46, 33, 47.4, false, "sofa"), C(4, 24, 34, 28, 37, false, "the model"),
  C(4, 33, 31.4, 33.8, 32.2, true, "flag"), C(4, 38, 33, 44, 34.4, false, "reception desk"), C(4, 35, 38, 36.2, 39.2, true, "planter"), C(4, 46.6, 32, 47.8, 33.2, true, "planter"),
  C(4, 36, 44, 40, 45.4, false, "sofa"), C(4, 42, 46, 46, 47.4, false, "sofa"), C(4, 36, 41.4, 39, 42.4, true, "aquarium"), C(4, 51, 37, 58, 44, false, "boardroom table"),
  C(4, 62, 34, 64, 35.4, false, "desk"), C(4, 65, 40, 67, 41.4, false, "desk"), C(4, 67.2, 44, 67.8, 48, true, "filing"), C(4, 44, 48.6, 47.6, 49.8, true, "display case"),
  // 3
  C(3, 38, 38, 38.6, 42.6, true, "poster board"), C(3, 44, 31.6, 44.6, 37.6, true, "poster board"), C(3, 45.6, 40.6, 46.2, 44, true, "poster board"), C(3, 52.4, 37, 53, 42.6, true, "poster board"), C(3, 28, 39.4, 28.6, 46, true, "poster board"),
  C(3, 32, 45, 32.6, 49.6, true, "partition"), C(3, 56, 32.6, 56.6, 37, true, "partition"), C(3, 20.2, 40, 21, 48, true, "filing"), C(3, 48.6, 47.4, 51.6, 49.8, true, "leaflet boxes"),
  C(3, 23, 36, 27, 37.4, false, "desks"), C(3, 31, 33, 35, 34.4, false, "desks"), C(3, 40, 44.6, 44, 46, false, "desks"), C(3, 47, 31.6, 51, 33, false, "phone bank"),
  C(3, 55, 45, 59, 46.4, false, "desks"), C(3, 24, 47.4, 28, 48.8, false, "desks"), C(3, 46, 40, 49, 41.4, false, "desks"), C(3, 63, 36, 67, 38, true, "printers"),
  C(3, 62, 44, 66, 45.4, false, "guillotine"), ...COLS(3, [32, 40, 48, 56], [36, 44]),
  // 2
  C(2, 21, 33.6, 23.4, 38, false, "table"), C(2, 32, 33, 38, 37, false, "table"), C(2, 50, 33, 56, 37, false, "table"), C(2, 20.2, 41, 21, 49, true, "stage backdrop"),
  C(2, 21, 41, 25, 49.6, false, "stage"), C(2, 30, 41.4, 30.6, 44, true, "banner"), C(2, 36, 48, 39, 49.6, true, "stacked chairs"), C(2, 44, 47, 47.6, 48.4, false, "bar"),
  C(2, 28, 46, 30, 48, false, "round table"), C(2, 33, 42.4, 35, 44.4, false, "round table"), C(2, 40.6, 46, 42.6, 48, false, "round table"), C(2, 40.6, 32, 41.8, 33.2, true, "planter"),
  C(2, 46.2, 38.4, 47.4, 39.6, true, "planter"), C(2, 52, 42, 54, 49, false, "chairs"), C(2, 64, 41, 67.8, 42.2, false, "podium"), C(2, 58.2, 36, 67.8, 37.4, false, "counter"),
  C(2, 66, 32, 67.8, 35, true, "fridge"), C(2, 60, 46, 66, 47.4, false, "chairs"), C(2, 50, 44, 51.2, 47.6, true, "cameras and lights"),
  // 1
  C(1, 22, 34, 26, 35.4, false, "desks"), C(1, 22, 44, 26, 45.4, false, "desks"), C(1, 20.2, 38, 21, 42, true, "filing"), C(1, 62, 36, 62.6, 40, true, "partition"),
  C(1, 64.6, 46, 67, 47.4, false, "desks"), C(1, 66, 34, 67.8, 37, true, "filing"), C(1, 36, 32, 38, 33.4, false, "planter"), C(1, 50, 32, 52, 33.4, false, "planter"),
  C(1, 28.6, 44, 30, 46, true, "planter, tall"), C(1, 58.6, 39, 59.8, 41, true, "planter, tall"), C(1, 31.4, 35.4, 32, 36, true, "column"), C(1, 56, 35.4, 56.6, 36, true, "column"),
  C(1, 44, 31.2, 45, 33, true, "sculpture's top"),
  // 0
  C(0, 38, 34, 46, 35.6, false, "reception desk"), C(0, 36, 38, 48, 38.6, false, "turnstiles"), C(0, 33, 46, 34.6, 47.6, true, "planter"), C(0, 53.4, 47.8, 55, 49.4, true, "planter"),
  C(0, 40, 44, 44, 45.4, false, "seating"), C(0, 43, 41, 45, 43, true, "sculpture"), C(0, 35.7, 39.7, 36.3, 40.3, true, "column"), C(0, 51.7, 39.7, 52.3, 40.3, true, "column"),
  C(0, 58, 34, 61, 35.4, false, "counter"), C(0, 64, 38, 67, 39.4, false, "counter"), C(0, 67, 32, 67.8, 36, true, "fridges"), C(0, 58, 46, 60, 48, false, "tables"),
  C(0, 63, 45, 65, 47, false, "tables"), C(0, 20.2, 42, 21, 48, true, "monitors"), C(0, 24, 47, 28, 48.4, false, "desk"), C(0, 21, 32, 22, 38, true, "shelves"),
  C(0, 27, 34, 30, 35.4, false, "sorting table"), C(0, 50, 30, 53, 31.4, false, "bench"),
  // -1 the car park: columns, cars in two rows (SUVs and vans block sight, sedans don't), his car, the ramp walls
  ...COLS(-1, [24, 32, 40, 48, 56, 64], [33, 41, 49]),
  ...[[13, 1], [16, 0], [33.4, 1], [40, 1], [50, 1], [53, 0], [58.6, 1]].map(([x, t]) => CAR(x, 31.4, !!t, t ? "SUV" : "sedan")),
  ...[[13, 0], [16, 1], [19, 0], [34, 1], [37, 0], [41.4, 1], [58.6, 0], [61.6, 1]].map(([x, t]) => CAR(x, 44, !!t, t ? "van" : "sedan")),
  ...[[14, 1], [22, 0], [38, 0], [46.6, 1], [54, 1]].map(([x, t]) => C(-1, x, 50.4, x + 2, 54, !!t, t ? "van" : "sedan")),
  C(-1, 26, 42, 28, 44, true, "motorbikes"), C(-1, 46.4, 44, 48.4, 45.6, true, "motorbikes"), C(-1, 28.6, 35.4, 30.6, 37.4, true, "a car left at an angle"), C(-1, 66.4, 36.4, 68.4, 38.6, true, "hose cabinet"), C(-1, 60, 42.8, 62.6, 44.4, true, "motorbikes"), C(-1, 30, 16, 36, 19.6, true, "storage cages"), C(-1, 52, 16, 58, 19.6, true, "storage cages"),
  C(-1, 69, 38, 71.4, 43, true, "his car"), C(-1, 72, 44, 74, 48.6, false, "his guards' car"), C(-1, 12, 16, 20, 24, true, "plant room"),
  C(-1, 66, 50, 74, 54, true, "plant room"), C(-1, 30, 28.4, 34.6, 30.4, true, "a car left in the aisle"), C(-1, 52, 29, 56.6, 31, true, "a van left in the aisle"), C(-1, 73.4, 35, 76, 37.6, true, "ticket booth"), C(-1, 44, 37.4, 48.6, 40.4, true, "a van left in the aisle"), C(-1, 28, 51, 34, 53.6, false, "kerb stops"),
];
const FIREDOORS = [4, 3, 2, 1].flatMap(f => [C(f, 34, 28, 34.4, 29.9, true, "fire door, propped"), C(f, 55, 29.1, 55.4, 31, true, "fire door, propped")]);
COVER.push(...FIREDOORS);
const ROOFS = [];

const FIGHTS = [
  { id: "F1", sec: 1, room: "His office", start: 4, wave: 3, max: 4, trigger: "C1 ends", f: 4,
    foes: [[30, 38], [32.4, 44, "c"], [22.6, 48], [26, 32.4]], waveDoors: [[27.6, 30]], lab: [27, 52],
    note: "Point-blank in an office full of money: the desk and the sofa low, the bookcase full. Two more in at the corridor door." },
  { id: "F2", sec: 2, room: "The executive floor", start: 6, wave: 4, max: 6, trigger: "out of his office", f: 4,
    foes: [[40, 36.4], [45, 32.6, "c"], [38, 47], [46, 45, "c"], [56, 46], [64, 44]], waveDoors: [[44, 29.4]], lab: [53, 52],
    note: "Reception, the lounge, through the glass boardroom: they see him through the glass. Two come up the main stair, which is theirs; the way down is the service stair." },
  { id: "F3", sec: 3, room: "The campaign floor, east", start: 7, wave: 4, max: 6, trigger: "off the service stair", f: 3,
    foes: [[54, 35], [58, 44, "c"], [48, 43], [53, 47.6], [42, 34.6, "c"], [56, 30], [60, 40, "c"]], waveDoors: [[64, 40]], lab: [52, 52],
    note: "Desks, poster boards, columns: an open floor broken up by the campaign's stuff. Four come out of the print room." },
  { id: "F4", sec: 3, room: "The campaign floor, west", start: 6, wave: 3, max: 6, trigger: "past the middle", f: 3,
    foes: [[36, 40], [30, 34, "c"], [24, 44], [34, 48, "c"], [22, 39], [30, 30]], waveDoors: [[23.6, 26.4]], lab: [30, 52],
    note: "The west half to the fire stair. Two come up it at him." },
  { id: "F5", sec: 4, room: "The meeting rooms", start: 6, wave: 3, max: 6, trigger: "off the fire stair", f: 2,
    foes: [[27, 34.4], [35, 38.4, "c"], [37, 32.4], [52, 38.4], [56, 29.6, "c"], [44, 34]], waveDoors: [[63, 34]], lab: [54, 52],
    note: "Glass rooms off the corridor: he sees them and they see him through every wall, but nobody walks through one. Two come out of the pantry." },
  { id: "F6", sec: 4, room: "The function hall", start: 7, wave: 4, max: 6, trigger: "into the hall", f: 2,
    foes: [[30, 44.6], [36, 42, "c"], [38, 46.4], [44, 44], [46, 49, "c"], [26, 46], [28, 49]], waveDoors: [[52, 45.6]], lab: [34, 52],
    note: "A stage, round tables, a bar, stacked chairs. Four come out of the press room." },
  { id: "F7", sec: 5, room: "The gallery", start: 7, wave: 4, max: 6, trigger: "off the main stair", f: 1,
    foes: [[36, 33.6], [30, 40, "c"], [30, 48], [24, 37], [58, 46, "c"], [46, 46, "", 0], [38, 42, "", 0]], waveDoors: [[24, 46]], lab: [44, 52],
    note: "Round the atrium: gunmen on the far side of the gallery and two below in the lobby, firing up through the void. Four come out of the west offices behind him." },
  { id: "F8", sec: 5, room: "The east offices", start: 5, wave: 0, max: 4, trigger: "the east offices' door", f: 1,
    foes: [[64, 37], [66, 44, "c"], [62.6, 48.6], [65, 41.4], [61.4, 34, "c"]], lab: [64, 52],
    note: "Desks and filing, close, to the service stair." },
  { id: "F9", sec: 6, room: "Back of house", start: 6, wave: 3, max: 6, trigger: "off the service stair", f: 0,
    foes: [[60, 33], [65, 37, "c"], [59, 40], [61, 44], [64.6, 48.6, "c"], [66, 43.6]], waveDoors: [[63, 29.6]], lab: [62, 57.4],
    note: "The kitchen and the canteen behind the staff door: counters, fridges, tables. Two come down the service stair behind him." },
  { id: "F10", sec: 7, room: "The lobby", kind: "waves", start: 5, wave: 11, max: 6, killTo: 16, trigger: "out of the canteen", f: 0,
    waves: [{ n: 5, from: "in the lobby, round the desk, the turnstiles and the sculpture" }, { n: 6, from: "in through the revolving doors from the street" }, { n: 5, from: "out of the main stair (they came down it behind him)" }],
    opens: "nothing: it's the way on clearing, toward the security office",
    foes: [[46, 37], [40, 43, "c"], [50, 41.4], [36, 42], [52, 48, "c"]], waveDoors: [[44, 49], [44, 29.4]], lab: [44, 57.4],
    note: "The lobby he looked down into from the gallery, now from the floor and from the other side. Their main force comes in off the street. Kill 16, at most 6 up." },
  { id: "F11", sec: 7, room: "Security and the mail room", start: 6, wave: 0, max: 5, trigger: "the security office door", f: 0,
    foes: [[24, 45], [29, 48.6, "c"], [22.6, 34], [28, 33, "c"], [30.6, 37.6], [24, 29.6, "c"]], lab: [26, 57.4],
    note: "The building's guards are dead here. I2 is the CCTV. Through to the fire stair down." },
  { id: "F12", sec: 8, room: "The car park", start: 7, wave: 5, max: 6, trigger: "off the fire stair", f: -1,
    foes: [[32, 37.6], [30, 47, "c"], [42, 37], [46, 50, "c"], [52, 40], [56, 51], [48, 30]], waveDoors: [[44, 29.4]], lab: [40, 57.4],
    note: "Columns and two rows of cars: the vans and SUVs hide a man, the sedans don't. Five come out of the lift lobby." },
  { id: "F13", sec: 8, room: "His car", kind: "waves", protect: "The Despot, in his car at the foot of the ramp", start: 4, wave: 10, max: 6, killTo: 14, trigger: "C2", f: -1,
    waves: [{ n: 4, from: "round the car, from the rows" }, { n: 5, from: "down the ramp from the street" }, { n: 5, from: "out of the lift lobby and up the service stair" }],
    opens: "the end: C3 when the last of them is down",
    foes: [[74.6, 33.6], [62, 34, "c"], [64, 48, "c"], [58, 42]], waveDoors: [[82, 35], [44, 29.4], [64.6, 29.4]], lab: [70, 57.4],
    note: "The Despot is pinned in his car by the ramp, his last guard down. Keep them off it: if they reach the car, he's dead (how the defence fails is yours). Kill 14, at most 6 up." },
];
const INSPECTS = [
  { id: "I1", f: 4, x: 26, y: 35.6, sec: 1, name: "The model", req: false,
    src: "scenario", what: "He owns or controls numerous properties.", sug: "A scale model of a development and a wall of framed projects: the buildings from the blueprints are among them.", does: "" },
  { id: "I2", f: 0, x: 22.4, y: 45, sec: 7, name: "The CCTV", req: false,
    src: "suggestion", what: "", sug: "The attack on the monitors: vans with no plates, men who move like soldiers, not a street gang.", does: "" },
  { id: "I3", f: -1, x: 66.4, y: 44, sec: 8, name: "One of them", req: true,
    src: "scenario", what: "He keeps a separate lead concerning the attackers and a drug operation (the exact piece of evidence isn't fixed).", sug: "Something on a dead attacker: a packet, an address, a phone.", does: "C3 fires after it" },
];
const CUTS = [
  { id: "C1", f: 4, x: 26.6, y: 42.6, sec: 1, at: "the level's start", src: "scenario",
    shows: "The meeting: he asks why blueprints of The Despot's properties were with trafficking documents. The Despot rejects it: arrogant, dismissive, sure he's beyond scrutiny. Then the attack: gunfire below, the lights, his guards hustle him out by his private lift. F1 starts as it ends.",
    path: [[22, 42], [21, 30], [21, 24]] },
  { id: "C2", f: -1, x: 64.4, y: 42.4, sec: 8, at: "F12 done, by his car", src: "suggestion",
    shows: "His car at the foot of the ramp, his guards dead round it, The Despot inside, and more of them coming. F13 starts as it ends.",
    path: [[80, 35], [74, 37]] },
  { id: "C3", f: -1, x: 67.6, y: 44.6, sec: 8, at: "after I3", src: "scenario",
    shows: "The police, fast and in force. The chief takes the scene and the evidence, calls the attack a reason for a wider crackdown on The Despot's opponents, pushes the trafficking case aside and warns him off The Despot. Quietly, his friend the detective agrees to look into the chief. The level ends.",
    path: [[84, 35], [74, 40]] },
];
const CUT_S = [5, 12];
const CHECKPOINTS = [
  { id: "CP1", f: 4, x: 27.6, y: 43.4, sec: 1, at: "level start (after C1)" },
  { id: "CP2", f: 4, x: 35.4, y: 35.6, sec: 2, at: "out of his office, F1 done" },
  { id: "CP3", f: 4, x: 63, y: 29.6, sec: 2, at: "the service stair, F2 done" },
  { id: "CP4", f: 3, x: 62.4, y: 29.6, sec: 3, at: "the campaign floor" },
  { id: "CP5", f: 3, x: 40, y: 47.4, sec: 3, at: "the middle, F3 done" },
  { id: "CP6", f: 2, x: 22.4, y: 29.6, sec: 4, at: "the conference floor, F4 done" },
  { id: "CP7", f: 2, x: 26.4, y: 41.6, sec: 4, at: "into the hall, F5 done" },
  { id: "CP8", f: 1, x: 42, y: 29.6, sec: 5, at: "the gallery, F6 done" },
  { id: "CP9", f: 1, x: 61.4, y: 43.4, sec: 5, at: "the east offices, F7 done" },
  { id: "CP10", f: 0, x: 61.4, y: 29.6, sec: 6, at: "the ground, F8 done" },
  { id: "CP11", f: 0, x: 57.6, y: 47.4, sec: 7, at: "into the lobby, F9 done (before F10)" },
  { id: "CP12", f: 0, x: 33.4, y: 43.4, sec: 7, at: "the security office, F10 done" },
  { id: "CP13", f: -1, x: 25.4, y: 30, sec: 8, at: "the car park, F11 done" },
  { id: "CP14", f: -1, x: 62.4, y: 40.4, sec: 8, at: "F12 done, before C2 (Checkpoint Before)" },
  { id: "CP15", f: -1, x: 65, y: 46, sec: 8, at: "F13 done" },
];
const PICKUPS = [
  { f: 4, x: 32.4, y: 33, label: "first aid" }, { f: 4, x: 66, y: 33, label: "first aid" }, { f: 3, x: 58, y: 48.6, label: "first aid" },
  { f: 3, x: 22, y: 30, label: "first aid" }, { f: 2, x: 38.4, y: 33, label: "first aid" }, { f: 2, x: 46.6, y: 42, label: "first aid" },
  { f: 1, x: 22, y: 48.6, label: "first aid" }, { f: 1, x: 66.6, y: 33, label: "first aid" }, { f: 0, x: 66.6, y: 48.6, label: "first aid" },
  { f: 0, x: 30.6, y: 48.6, label: "first aid" }, { f: -1, x: 14, y: 28, label: "first aid" }, { f: -1, x: 50, y: 26, label: "first aid" }, { f: -1, x: 74.6, y: 51, label: "first aid" },
];
const ARMS = "not set yet: Mission 1's .45 pistols, revolvers and shotguns assumed; the attackers are heavily armed (the scenario), so rifles are likely";
const CIVILIANS = [];
const CONNECTORS = [
  { from: 1, to: 2, f: 4, a: [34, 34], b: [34, 35.2], note: "his office door" },
  { from: 2, to: 3, f: 4, a: [64, 28], b: [65.2, 28], note: "the service stair down" },
  { from: 3, to: 4, f: 3, a: [23, 28], b: [24.2, 28], note: "the fire stair down" },
  { from: 4, to: 5, f: 2, a: [43.4, 28], b: [44.6, 28], note: "the main stair down" },
  { from: 5, to: 6, f: 1, a: [64, 28], b: [65.2, 28], note: "the service stair down" },
  { from: 6, to: 7, f: 0, a: [56, 46], b: [56, 47.2], note: "the canteen door into the lobby" },
  { from: 7, to: 8, f: 0, a: [23, 28], b: [24.2, 28], note: "the fire stair down" },
];
const STREAM_NOTE = "A building, so floors stream as sections: the floor he's on and the next one down. The lobby (7) is open to the gallery (5) through the atrium, so both are loaded from 5 to 7. "
  + "The street outside the glass front and the city's towers are a low-detail backdrop.";
const START = { f: 4, x: 26, y: 44 };
const TRAIL_ON = false, PROF_START = "his office";

// stair legs: in at the core's door, along the flight's side, to its top (upper sheet); down the flight and out (lower sheet)
const DOWN = { E: [[64.6, 28], [67.2, 26.6], [67.2, 21], [64.5, 21], [64.5, 22]], W: [[23.6, 28], [26.2, 26.6], [26.2, 21], [23.5, 21], [23.5, 22]], M: [[44, 28], [46.8, 26.6], [46.8, 21], [43.5, 21], [43.5, 22]] };
const OUT = { E: [[64.5, 22], [64.5, 26.2], [64.6, 28]], W: [[23.5, 22], [23.5, 26.2], [23.6, 28]], M: [[43.5, 22], [43.5, 26.2], [44, 28]] };
const ROUTE = [
  { sec: 1, f: 4, pts: [[26, 44], [29, 42], [32, 36], [34, 34.6]] },
  { sec: 2, f: 4, pts: [[34, 34.6], [37, 37], [41, 43.4], [46, 44], [48, 36.6], [50, 34], [54.6, 32.6], [54.6, 31], [54.6, 28.6], [62, 28.6], ...DOWN.E] },
  { sec: 3, f: 3, pts: [...OUT.E, [60, 29.6], [52, 33], [46, 39], [52, 44], [44, 48], [36, 44], [30, 38], [24, 33], [23.6, 29.6], ...DOWN.W] },
  { sec: 4, f: 2, pts: [...OUT.W, [24.6, 29.6], [24.6, 31], [26, 35], [24.6, 40], [26, 44], [34, 47], [40, 43], [44.6, 40], [44, 33], [44, 29.6], ...DOWN.M] },
  { sec: 5, f: 1, pts: [...OUT.M, [44, 29.6], [50, 33.4], [58, 34], [58, 46], [60, 44.6], [64, 42], [64, 33], [63.6, 31], [64, 29.6], ...DOWN.E] },
  { sec: 6, f: 0, pts: [...OUT.E, [63, 29.6], [62.6, 31], [64, 36], [62.6, 42], [60, 46.6], [56, 46.6]] },
  { sec: 7, f: 0, pts: [[56, 46.6], [50, 44], [44, 38], [38, 46], [34, 44.6], [32, 44.6], [26, 45], [26.6, 40], [26.6, 31], [24, 29.6], ...DOWN.W] },
  { sec: 8, f: -1, pts: [...OUT.W, [24, 30], [28, 38], [36, 39.4], [41, 40], [43, 42.4], [50, 44], [58, 38.4], [64, 42], [66.4, 44], [67.6, 44.6]] },
];
const pathLen = p => p.slice(1).reduce((n, q, k) => n + Math.hypot(q[0] - p[k][0], q[1] - p[k][1]), 0);
const WALK_MS = 2.5, GUN_S = [12, 20], INSP_S = [15, 45];
const half = (v, up) => (up ? Math.ceil(v * 2) : Math.floor(v * 2)) / 2;
for (const S of SECTIONS) {
  const len = ROUTE.filter(L => L.sec === S.id).reduce((n, L) => n + pathLen(L.pts), 0);
  const foes = FIGHTS.filter(F => F.sec === S.id).reduce((n, F) => n + F.start + F.wave, 0);
  const insp = INSPECTS.filter(i => i.sec === S.id).length;
  const cuts = CUTS.filter(c => c.sec === S.id).length;
  S.route_m = Math.round(len);
  const extra = [0, 1].map(k => FIGHTS.filter(F => F.sec === S.id).reduce((n, F) => n + (F.secs ? F.secs[k] : 0) + (F.extraS ? F.extraS[k] : 0), 0));
  S.secs = [0, 1].map(k => len / WALK_MS + foes * GUN_S[k] + insp * INSP_S[k] + cuts * CUT_S[k] + extra[k]);
  S.mins = S.secs.map((v, k) => half(v / 60, k === 1));
}
const secsAll = SECTIONS.reduce((m, S) => [m[0] + S.secs[0], m[1] + S.secs[1]], [0, 0]);
const routeAll = SECTIONS.reduce((n, S) => n + S.route_m, 0);

// The blood trail: every 6 m along the route from his front door, off the inspect detour into the neighbour's
const TRAIL = (() => {
  const out = []; let acc = 0;
  if (!TRAIL_ON) return out;
  for (const L of ROUTE) {
    if (L.sec === 1) continue;
    for (let k = 1; k < L.pts.length; k++) {
      const [ax, ay] = L.pts[k - 1], [bx, by] = L.pts[k], d = Math.hypot(bx - ax, by - ay);
      for (let s = (6 - acc) % 6; s < d; s += 6) {
        const x = ax + (bx - ax) * s / d, y = ay + (by - ay) * s / d;
        if (L.f === 1 && x > 12 && x < 24 && y > 64) continue;
        out.push([L.f, +(x + 0.3 * Math.sin(out.length * 2.1)).toFixed(2), +(y + 0.3 * Math.cos(out.length * 1.7)).toFixed(2)]);
      }
      acc = (acc + d) % 6;
    }
  }
  return out;
})();

// ---------------------------------------------------------------------------------------------------------------
// Raster for sightlines (0.25 m cells): the height of each cell. SOLID blocks, VOIDH is see-through with no floor.
// A line from a roof at height h runs over anything no higher than h and stops at anything higher (a wall going up), so
// a higher roof is never seen into from a lower one; looking down from a higher one is measured apart ("looking down").
const CELL = 0.25, GX0 = -10, GY0 = -2, GX1 = 196, GY1 = 140, SOLID = 99, VOIDH = -99;
const NX = Math.round((GX1 - GX0) / CELL), NY = Math.round((GY1 - GY0) / CELL);
function rasterSheet(f) {
  const H = new Float32Array(NX * NY).fill(SOLID), sec = new Uint8Array(NX * NY);
  const rect = (x0, y0, x1, y1, h, s) => {
    const i0 = Math.max(0, Math.round((x0 - GX0) / CELL)), i1 = Math.min(NX, Math.round((x1 - GX0) / CELL));
    const j0 = Math.max(0, Math.round((y0 - GY0) / CELL)), j1 = Math.min(NY, Math.round((y1 - GY0) / CELL));
    for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) { H[j * NX + i] = h; sec[j * NX + i] = s; }
  };
  const areas = AREAS.filter(a => a.f === f);
  for (const a of areas) rect(a.x0, a.y0, a.x1, a.y1, a.kind === "void" ? VOIDH : a.h, a.kind === "void" || a.kind === "off" ? 0 : a.sec);
  for (const st of STAIRS.filter(s => s.f === f)) rect(...st.r, st.h, st.sec);
  const W = 0.25;
  for (const a of areas.filter(a => a.kind === "room" && !a.glass)) {
    rect(a.x0, a.y0, a.x1, a.y0 + W, SOLID, 0); rect(a.x0, a.y1 - W, a.x1, a.y1, SOLID, 0);
    rect(a.x0, a.y0, a.x0 + W, a.y1, SOLID, 0); rect(a.x1 - W, a.y0, a.x1, a.y1, SOLID, 0);
  }
  for (const o of OPENINGS.filter(o => o.f === f)) {
    const [ax, ay] = o.a, [bx, by] = o.b;
    for (const a of areas.filter(a => a.kind === "room")) {
      if (ax === bx && ax >= a.x0 - 0.01 && ax <= a.x1 + 0.01 && Math.max(ay, a.y0) < Math.min(by, a.y1)) rect(ax - 0.3, Math.max(ay, a.y0 + W), ax + 0.3, Math.min(by, a.y1 - W), a.h, a.sec);
      if (ay === by && ay >= a.y0 - 0.01 && ay <= a.y1 + 0.01 && Math.max(ax, a.x0) < Math.min(bx, a.x1)) rect(Math.max(ax, a.x0 + W), ay - 0.3, Math.min(bx, a.x1 - W), ay + 0.3, a.h, a.sec);
    }
  }
  for (const b of BARRIERS.filter(b => b.f === f && b.k !== "grille" && b.k !== "fence" && b.k !== "glass")) rect(Math.min(b.a[0], b.b[0]) - 0.15, Math.min(b.a[1], b.b[1]) - 0.15, Math.max(b.a[0], b.b[0]) + 0.15, Math.max(b.a[1], b.b[1]) + 0.15, SOLID, 0);
  for (const c of COVER.filter(c => c.f === f && c.tall)) rect(...c.r, SOLID, 0);
  return { H, sec };
}
const RAST = Object.fromEntries(SHEETS.map(f => [f, rasterSheet(f)]));
const cellAt = (f, x, y) => { const i = Math.floor((x - GX0) / CELL), j = Math.floor((y - GY0) / CELL); return i >= 0 && j >= 0 && i < NX && j < NY ? j * NX + i : -1; };
function longestSightlines(f) {
  const { H, sec } = RAST[f];
  const best = {};
  const DIRS = 180, STEP = 0.25, HALF = 0.6, MAXL = 160;
  for (let y = GY0 + 0.5; y < GY1; y += 1) for (let x = GX0 + 0.5; x < GX1; x += 1) {
    const k = cellAt(f, x, y);
    if (k < 0 || !sec[k] || H[k] >= SOLID || H[k] < -50) continue;
    const s = sec[k], h0 = H[k];
    const ok = (px, py) => { const q = cellAt(f, px, py); return q >= 0 && H[q] < SOLID && H[q] <= h0 + 0.01; };
    for (let d = 0; d < DIRS; d++) {
      const t = (d / DIRS) * 2 * Math.PI, dx = Math.cos(t), dy = Math.sin(t), px = -dy * HALF, py = dx * HALF;
      if (!ok(x + px, y + py) || !ok(x - px, y - py)) continue;
      let L = 0, Ls = 0, Ld = 0, Lv = 0, maxA = -Infinity;
      const eye = h0 + 1.6;
      while (L < MAXL) {
        const nx = x + dx * (L + STEP), ny = y + dy * (L + STEP);
        if (!ok(nx, ny) || !ok(nx + px, ny + py) || !ok(nx - px, ny - py)) break;
        L += STEP;
        const q = cellAt(f, nx, ny), top = H[q] < -50 ? -105 : H[q];
        if (sec[q] && (H[q] + 1.6 - eye) / L >= maxA - 1e-6) { Lv = L; if (sec[q] === s) { if (Math.abs(H[q] - h0) < 0.01) Ls = L; else Ld = L; } }
        maxA = Math.max(maxA, (top - eye) / L);
      }
      const b = best[s] || (best[s] = { same: { len: 0 }, down: { len: 0 }, view: { len: 0 } });
      if (process.env.SIGHTDBG && (Ls > 38 || Ld > 45)) (globalThis.DBG ||= []).push({ s, k: Ls > 38 ? "same" : "down", L: Ls > 38 ? Ls : Ld, a: [x, y], b: [x + dx * (Ls > 38 ? Ls : Ld), y + dy * (Ls > 38 ? Ls : Ld)] });
      if (Ls > b.same.len) b.same = { len: Ls, a: [x, y], b: [x + dx * Ls, y + dy * Ls], f, h: h0 };
      if (Ld > b.down.len) b.down = { len: Ld, a: [x, y], b: [x + dx * Ld, y + dy * Ld], f, h: h0 };
      if (Lv > b.view.len) b.view = { len: Lv, a: [x, y], b: [x + dx * Lv, y + dy * Lv], f, h: h0 };
    }
  }
  return best;
}
{
  const bad = [];
  const free = (f, x, y) => { const k = cellAt(f, x, y); return k >= 0 && RAST[f].sec[k] && RAST[f].H[k] < SOLID; };
  for (const F of FIGHTS) for (const e of F.foes) if (!free(e[3] ?? F.f, e[0], e[1])) bad.push(F.id + " foe " + e.slice(0, 2));
  for (const p of PICKUPS) if (!free(p.f, p.x, p.y)) bad.push("pickup " + [p.x, p.y]);
  for (const L of ROUTE) for (let k = 1; k < L.pts.length; k++) { const [ax, ay] = L.pts[k - 1], [bx, by] = L.pts[k], n = Math.ceil(Math.hypot(bx - ax, by - ay) / 0.25);
    for (let i = 0; i <= n; i++) { const x = ax + (bx - ax) * i / n, y = ay + (by - ay) * i / n, q = cellAt(L.f, x, y); if (q < 0 || RAST[L.f].H[q] >= SOLID) { bad.push("route S" + L.sec + " f" + L.f + " at " + [x, y].map(v => v.toFixed(1))); break; } } }
  if (bad.length) console.log("CHECK:\n  " + bad.join("\n  "));
}
const SIGHT = {};
if (process.env.SIGHTDBG) process.on("exit", () => { const out = []; for (const d of (globalThis.DBG || []).sort((p, q) => q.L - p.L)) { const n = (u, v) => Math.hypot(u[0] - v[0], u[1] - v[1]) < 8; if (out.filter(o => o.s === d.s).length >= 6) continue; if (out.some(o => o.s === d.s && ((n(o.a, d.a) && n(o.b, d.b)) || (n(o.a, d.b) && n(o.b, d.a)) || Math.abs(Math.atan2(o.b[1] - o.a[1], o.b[0] - o.a[0]) % Math.PI - Math.atan2(d.b[1] - d.a[1], d.b[0] - d.a[0]) % Math.PI) < 0.05 && n(o.a, d.a)))) continue; out.push(d); } console.log("LONG:\n  " + out.map(d => "S" + d.s + " " + d.k + " " + d.L.toFixed(1) + " (" + d.a.map(v => v.toFixed(1)) + " -> " + d.b.map(v => v.toFixed(1)) + ")").join("\n  ")); });
for (const f of SHEETS) { const b = longestSightlines(f); for (const s in b) { const o = SIGHT[s] || (SIGHT[s] = { same: { len: 0 }, down: { len: 0 }, view: { len: 0 } }); for (const k of ["same", "down", "view"]) if (b[s][k].len > o[k].len) o[k] = b[s][k]; } }
// the height under a point on the route (sheet 1's stair and sheet 0's fire escape ramp)
function heightAt(f, x, y) {
  for (const st of STAIRS.filter(s => s.f === f)) {
    const [x0, y0, x1, y1] = st.r;
    if (x >= x0 - 0.01 && x <= x1 + 0.01 && y >= y0 - 0.01 && y <= y1 + 0.01) {
      const u = { N: (y1 - y) / (y1 - y0), S: (y - y0) / (y1 - y0), E: (x - x0) / (x1 - x0), W: (x1 - x) / (x1 - x0) }[st.up];
      return st.h + st.rise * Math.min(1, Math.max(0, u));
    }
  }
  const k = cellAt(f, x, y); if (k < 0 || !RAST[f].sec[k]) return null;
  return RAST[f].H[k] < SOLID ? RAST[f].H[k] : null;
}

// ---------------------------------------------------------------------------------------------------------------
// Drawing
const r2 = v => Math.round(v * 100) / 100;
const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
function wallSegments(a, f) {
  const segs = [];
  const edges = [[a.x0, a.y0, a.x1, a.y0], [a.x0, a.y1, a.x1, a.y1], [a.x0, a.y0, a.x0, a.y1], [a.x1, a.y0, a.x1, a.y1]];
  for (const [x0, y0, x1, y1] of edges) {
    const horiz = y0 === y1; let cuts = [];
    for (const o of OPENINGS.filter(o => o.f === f)) {
      if (horiz && o.a[1] === o.b[1] && Math.abs(o.a[1] - y0) < 0.01) cuts.push([o.a[0], o.b[0]]);
      if (!horiz && o.a[0] === o.b[0] && Math.abs(o.a[0] - x0) < 0.01) cuts.push([o.a[1], o.b[1]]);
    }
    let s0 = horiz ? x0 : y0; const s1 = horiz ? x1 : y1;
    cuts = cuts.map(([p, q]) => [Math.max(p, s0), Math.min(q, s1)]).filter(([p, q]) => q > p).sort((u, v) => u[0] - v[0]);
    for (const [p, q] of cuts) { if (p > s0) segs.push(horiz ? [s0, y0, p, y0] : [x0, s0, x0, p]); s0 = Math.max(s0, q); }
    if (s1 > s0) segs.push(horiz ? [s0, y0, s1, y0] : [x0, s0, x0, s1]);
  }
  return segs;
}
function stairSvg(s, t) {
  const [x0, y0, x1, y1] = s.r; let out = `<rect x="${x0}" y="${y0}" width="${r2(x1 - x0)}" height="${r2(y1 - y0)}" class="stair"/>`;
  const vert = s.up === "N" || s.up === "S", len = vert ? y1 - y0 : x1 - x0, n = Math.max(3, Math.round(len / 0.5));
  for (let k = 1; k < n; k++) { const p = (vert ? y0 : x0) + (len * k) / n; out += vert ? `<line x1="${x0}" y1="${r2(p)}" x2="${x1}" y2="${r2(p)}" class="tread"/>` : `<line x1="${r2(p)}" y1="${y0}" x2="${r2(p)}" y2="${y1}" class="tread"/>`; }
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, h = 0.55 * t;
  const tri = { N: `M${cx} ${y0 + 0.3} l${-h} ${h * 1.6} h${2 * h}z`, S: `M${cx} ${y1 - 0.3} l${-h} ${-h * 1.6} h${2 * h}z`, E: `M${x1 - 0.3} ${cy} l${-h * 1.6} ${-h} v${2 * h}z`, W: `M${x0 + 0.3} ${cy} l${h * 1.6} ${-h} v${2 * h}z` }[s.up];
  return out + `<path d="${tri}" class="arrowhead"/>`;
}
const tint = h => r2(Math.max(0, Math.min(1, (h - TINT[0]) / (TINT[1] - TINT[0]))));   // darker = higher
// Overheard conversations (user, 2026-12-05): gunmen talking before a fight, heard unseen; interruptible, so not in the minutes.
const OVERHEARD = resolveOverheard(["F3","F6","F8","F11"].map(fight => ({ fight })), FIGHTS,
  F => { const on = L => (L.f ?? F.f) === F.f, a = ROUTE.filter(L => on(L) && (L.sec === F.sec || L.sec === F.sec - 1)); return (a.length ? a : ROUTE.filter(L => on(L) && L.sec <= F.sec)).flatMap(L => L.pts); });

function plan(f, vb, opt = {}) {
  const [vx, vy, vw, vh] = vb, t = opt.t || 1, fs = n => r2(n * t);
  const inView = (x, y) => x >= vx - 1 && x <= vx + vw + 1 && y >= vy - 1 && y <= vy + vh + 1;
  const I = opt.id;
  let s = `<svg class="${opt.cls || "plan"}" viewBox="${vx} ${vy} ${vw} ${vh}" role="img" aria-label="${esc(opt.aria || "plan")}" style="--t:${t}">`;
  s += `<defs><pattern id="g1${I}" width="1.5" height="1.5" patternUnits="userSpaceOnUse"><path d="M1.5 0V1.5H0" class="g1" fill="none"/></pattern>`
    + `<pattern id="g5${I}" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="url(#g1${I})"/><path d="M6 0V6H0" class="g5" fill="none"/></pattern>`
    + `<pattern id="hatch${I}" width=".9" height=".9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2=".9" class="hl"/></pattern>`
    + `<pattern id="tin${I}" width=".6" height=".6" patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2=".6" class="tl"/></pattern>`
    + `<marker id="ch${I}" viewBox="0 0 4 4" refX="3" refY="2" markerWidth="3" markerHeight="3" orient="auto"><path d="M0 0L4 2L0 4z" class="chh"/></marker>`
    + `<pattern id="roof${I}" width="1.2" height="1.2" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="1.2" class="rl"/></pattern></defs>`;
  s += `<rect x="${vx}" y="${vy}" width="${vw}" height="${vh}" fill="url(#g5${I})"/>`;
  const areas = AREAS.filter(a => a.f === f);
  for (const a of areas) {
    const R = `x="${a.x0}" y="${a.y0}" width="${r2(a.x1 - a.x0)}" height="${r2(a.y1 - a.y0)}"`;
    if (a.kind === "void") { s += `<rect ${R} fill="url(#hatch${I})" class="void"/>`; continue; }
    if (a.kind === "off") { s += `<rect ${R} class="blk"/><rect ${R} class="hgt" style="opacity:${r2(tint(a.h) * 0.5)}"/>`; continue; }
    s += `<rect ${R} class="${a.kind === "plank" ? "plank" : a.kind === "room" ? "room-f" : "lane"}"/>`;
    if (a.kind === "tin") s += `<rect ${R} fill="url(#tin${I})"/>`;
    if (f === 0 && a.kind !== "room" && a.kind !== "plank" && a.h > 0) s += `<rect ${R} class="hgt" style="opacity:${r2(tint(a.h) * 0.3)}"/><rect ${R} class="parapet"/>`;
  }
  for (const rf of ROOFS.filter(r => r.f === f)) { const [x0, y0, x1, y1] = rf.r; s += `<rect x="${x0}" y="${y0}" width="${r2(x1 - x0)}" height="${r2(y1 - y0)}" fill="url(#roof${I})" class="roofo"/>`; }
  for (const st of STAIRS.filter(st => st.f === f)) s += stairSvg(st, t);
  for (const c of COVER.filter(c => c.f === f)) { const [x0, y0, x1, y1] = c.r; s += `<rect x="${x0}" y="${y0}" width="${r2(x1 - x0)}" height="${r2(y1 - y0)}" class="${c.tall ? "tall" : "cover"}"/>`; }
  for (const a of areas.filter(a => a.kind === "room")) for (const [x0, y0, x1, y1] of wallSegments(a, f)) s += `<line x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}" class="${a.glass ? "glass" : "wallx"}"/>`;
  for (const b of BARRIERS.filter(b => b.f === f)) s += `<line x1="${b.a[0]}" y1="${b.a[1]}" x2="${b.b[0]}" y2="${b.b[1]}" class="${b.k}"/>`;
  if (f === 0) {
    for (const d of DROPS) {
      const mx = (d.a[0] + d.b[0]) / 2, my = (d.a[1] + d.b[1]) / 2, vert = d.a[0] === d.b[0];
      s += `<line x1="${d.a[0]}" y1="${d.a[1]}" x2="${d.b[0]}" y2="${d.b[1]}" class="drop"/>`;
      s += `<text x="${r2(mx + (vert ? 0.6 * t : 0))}" y="${r2(my + (vert ? 0.3 * t : -0.5 * t))}" class="t-dr" ${vert ? "" : 'text-anchor="middle"'} style="font-size:${fs(0.7)}px">↓${String(+(d.from - d.to).toFixed(1))}</text>`;
    }
    for (const l of LADDERS) {
      const [x, y] = l.at, w = 0.9 * t;
      s += `<rect x="${r2(x - w / 2)}" y="${r2(y - w / 2)}" width="${r2(w)}" height="${r2(w)}" class="lad"/><path d="M${r2(x - w / 2)} ${r2(y - w / 6)}H${r2(x + w / 2)}M${r2(x - w / 2)} ${r2(y + w / 6)}H${r2(x + w / 2)}" class="ladr"/>`;
      s += `<text x="${r2(x + 0.75 * t)}" y="${r2(y - 0.55 * t)}" class="t-dr" style="font-size:${fs(0.7)}px">${l.id} ↑${String(+(l.to - l.from).toFixed(1))}</text>`;
    }
  }
  if (opt.connectors) for (const c of CONNECTORS.filter(c => c.f === f)) {
    const mx = (c.a[0] + c.b[0]) / 2, my = (c.a[1] + c.b[1]) / 2;
    s += `<line x1="${c.a[0]}" y1="${c.a[1]}" x2="${c.b[0]}" y2="${c.b[1]}" class="conn"/>`;
    s += `<g transform="translate(${mx} ${my})"><rect x="${fs(-1.55)}" y="${fs(-0.62)}" width="${fs(3.1)}" height="${fs(1.24)}" rx="${fs(0.62)}" class="connb"/><text y="${fs(0.27)}" class="t-conn" text-anchor="middle" style="font-size:${fs(0.78)}px">${c.from}↔${c.to}</text></g>`;
  }
  const drawn = [], near = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 3;
  if (opt.sight) for (const [sid, v] of Object.entries(SIGHT)) for (const [kind, w] of [["same", v.same], ["down", v.down]]) {
    if (!w.len || w.f !== f || !opt.sight.includes(+sid) || (kind === "down" && !opt.down)) continue;
    if (drawn.some(d => (near(d.a, w.a) && near(d.b, w.b)) || (near(d.a, w.b) && near(d.b, w.a)))) continue;
    drawn.push(w);
    s += `<line x1="${r2(w.a[0])}" y1="${r2(w.a[1])}" x2="${r2(w.b[0])}" y2="${r2(w.b[1])}" class="sight${kind === "down" ? " dn" : ""}"/>`;
    const mx = (w.a[0] + w.b[0]) / 2, my = (w.a[1] + w.b[1]) / 2;
    s += `<text x="${r2(mx)}" y="${r2(my - 0.5 * t)}" class="t-a" text-anchor="middle" style="font-size:${fs(0.8)}px">${w.len.toFixed(1)} m${kind === "down" ? " ↓" : ""}</text>`;
  }
  for (const a of areas) if (a.label && a.kind !== "void" && a.kind !== "off") {
    const cx = (a.x0 + a.x1) / 2, cy = (a.y0 + a.y1) / 2, w = a.x1 - a.x0;
    const txt = f === 0 && a.kind !== "room" && a.h > 0 ? `${a.label} · ${hName(a.h)}` : a.label;
    const size = Math.min(0.8 * t, w / Math.max(4, txt.length) * 1.9);
    s += `<text x="${r2(cx)}" y="${r2(a.kind === "room" ? a.y0 + 1.15 * t : a.y0 + 1.5 * t)}" class="t-sub" text-anchor="middle" style="font-size:${r2(size)}px">${esc(txt)}</text>`;
  }
  for (const a of areas) if (a.label && (a.kind === "void" || a.kind === "off")) {
    const cx = (a.x0 + a.x1) / 2, cy = (a.y0 + a.y1) / 2;
    s += `<text x="${r2(cx)}" y="${r2(cy + 0.4 * t)}" class="t-dim" text-anchor="middle" style="font-size:${fs(0.8)}px">${esc(a.label)}${a.kind === "off" ? ` · ${hName(a.h)}` : ""}</text>`;
  }
  for (const [tf, x, y] of TRAIL) if (tf === f) s += `<circle cx="${x}" cy="${y}" r="${fs(0.22)}" class="trail"/>`;
  for (const p of PICKUPS.filter(p => p.f === f)) s += `<rect x="${r2(p.x - 0.42 * t)}" y="${r2(p.y - 0.42 * t)}" width="${fs(0.84)}" height="${fs(0.84)}" class="pick" transform="rotate(45 ${p.x} ${p.y})"/>`;
  for (const F of FIGHTS) {
    let any = false;
    for (const e of F.foes) { const ef = e[3] !== undefined ? e[3] : F.f; if (ef !== f) continue; any = true;
      s += e[2] === "c" ? `<circle cx="${e[0]}" cy="${e[1]}" r="${fs(0.5)}" class="foe-c"/><circle cx="${e[0]}" cy="${e[1]}" r="${fs(0.2)}" class="spawn-d"/>` : `<circle cx="${e[0]}" cy="${e[1]}" r="${fs(0.5)}" class="spawn-d"/>`; }
    if (F.f === f) for (const w of F.waveDoors || []) { s += `<circle cx="${w[0]}" cy="${w[1]}" r="${fs(0.8)}" class="spawn"/>`; any = true; }
    if (any && F.f === f && inView(...F.lab)) s += `<text x="${F.lab[0]}" y="${F.lab[1]}" class="t-w" text-anchor="middle" style="font-size:${fs(0.82)}px">${F.id} · ${F.kind === "survive" ? "hold out " + F.secs[0] / 60 + "–" + F.secs[1] / 60 + " min" : F.kind === "waves" ? "waves, kill " + F.killTo : F.start + (F.wave ? "+" + F.wave : "")}</text>`;
  }
  for (const c of CUTS.filter(c => c.f === f)) {
    if (c.path.length) s += `<path d="${c.path.map((q, k) => (k ? "L" : "M") + q[0] + " " + q[1]).join("")}" class="chase" marker-end="url(#ch${I})"/>`;
    s += `<g transform="translate(${c.x} ${c.y})"><rect x="${fs(-0.6)}" y="${fs(-0.6)}" width="${fs(1.2)}" height="${fs(1.2)}" rx="${fs(0.2)}" class="cut"/><path d="M${fs(-0.22)} ${fs(-0.34)}L${fs(0.32)} 0L${fs(-0.22)} ${fs(0.34)}z" class="cutp"/><text x="${fs(0.95)}" y="${fs(1.35)}" class="t-c" style="font-size:${fs(0.66)}px">${c.id}</text></g>`;
  }
  s += overheardSvg(OVERHEARD, f, fs);
  for (const i of INSPECTS.filter(i => i.f === f)) s += `<g transform="translate(${i.x} ${i.y})"><circle r="${fs(0.62)}" class="insp${i.req ? " req" : ""}"/><line x1="${fs(0.44)}" y1="${fs(0.44)}" x2="${fs(0.95)}" y2="${fs(0.95)}" class="insp-h"/><text x="${fs(1.15)}" y="${fs(-0.5)}" class="t-i" style="font-size:${fs(0.72)}px">${i.id}</text></g>`;
  for (const c of CHECKPOINTS.filter(c => c.f === f)) s += `<g transform="translate(${c.x} ${c.y})"><path d="M0 ${fs(0.7)}V${fs(-0.85)}l${fs(1)} ${fs(0.35)}l${fs(-1)} ${fs(0.35)}" class="cp"/><text x="${fs(-0.3)}" y="${fs(1.55)}" class="t-cp" text-anchor="middle" style="font-size:${fs(0.6)}px">${c.id}</text></g>`;
  if (f === START.f && inView(START.x, START.y)) s += `<circle cx="${START.x}" cy="${START.y}" r="${fs(0.6)}" class="start"/><text x="${START.x - 1.2 * t}" y="${START.y + 0.3 * t}" class="t-a" text-anchor="end" style="font-size:${fs(0.74)}px">START</text>`;
  if (opt.route) for (const L of ROUTE.filter(L => L.f === f)) s += `<path d="${L.pts.map((q, k) => (k ? "L" : "M") + q[0] + " " + q[1]).join("")}" class="routeo"/>`;
  if (opt.sections) for (const S of SECTIONS) if (S.label[f]) s += `<text x="${S.label[f][0]}" y="${S.label[f][1]}" class="t-sec" style="font-size:${fs(1.5)}px">${S.id} ${esc(S.name.toUpperCase())}</text>`;
  if (opt.extra) s += opt.extra;
  return s + "</svg>";
}

// The height walked, along the route: the chase's profile
const PROFILE = (() => {
  const pts = []; let d = 0, last = 10.5;
  const legStart = [];
  for (const L of ROUTE) {
    legStart.push({ d, sec: L.sec });
    for (let k = 1; k < L.pts.length; k++) {
      const [ax, ay] = L.pts[k - 1], [bx, by] = L.pts[k], len = Math.hypot(bx - ax, by - ay), n = Math.max(1, Math.ceil(len / 0.5));
      for (let i = 0; i <= n; i++) {
        const x = ax + (bx - ax) * i / n, y = ay + (by - ay) * i / n, h = heightAt(L.f, x, y);
        if (h !== null) last = h;
        pts.push({ d: d + len * i / n, h: last, f: L.f, x, y });
      }
      d += len;
    }
  }
  return { pts, legStart, total: d };
})();
const routeD = (f, x, y, after = 0) => PROFILE.pts.filter(p => p.f === f && p.d >= after).reduce((b, p) => { const e = Math.hypot(p.x - x, p.y - y); return e < b.e ? { e, d: p.d } : b; }, { e: 1e9, d: after }).d;
const profileSvg = (() => {
  const D = PROFILE.total, W = D + 30, X = d => r2(d + 22), Y = h => r2(112 - (h - PROF.h0) * PROF.scale);
  let g = `<svg viewBox="0 ${PROF.vy} ${r2(W)} ${132 - PROF.vy}" class="stack" role="img" aria-label="The height he's at along the route, from his flat to the last roof">`;
  for (const h of PROF.lines) g += `<line x1="${X(0)}" y1="${Y(h)}" x2="${X(D)}" y2="${Y(h)}" class="g5" style="stroke-width:.4"/><text x="${X(-2)}" y="${r2(Y(h) + 2.2)}" class="t-dim" text-anchor="end" style="font-size:6px">${hName(h)}</text>`;
  for (const { d, sec } of PROFILE.legStart) g += `<line x1="${X(d)}" y1="${Y(PROF.lines.at(-1) + 2)}" x2="${X(d)}" y2="${Y(PROF.h0)}" class="conn" style="stroke-width:.6"/><text x="${r2(X(d) + 1.5)}" y="${Y(PROF.lines.at(-1) + 1.7)}" class="t-r" style="font-size:6px">${sec}</text>`;
  g += `<path d="${PROFILE.pts.map((p, k) => (k ? "L" : "M") + X(p.d) + " " + Y(p.h)).join("")}" class="route" style="stroke-width:1.6"/>`;
  let after = 0;
  const firstLeg = sec => PROFILE.legStart.filter(l => l.sec === sec).map(l => l.d);
  FIGHTS.forEach((F, k) => {
    const fo = F.foes.filter(e => (e[3] ?? F.f) === F.f), cx = fo.reduce((n, e) => n + e[0], 0) / fo.length, cy = fo.reduce((n, e) => n + e[1], 0) / fo.length;
    const legs = firstLeg(F.sec), from = Math.max(after, legs.find(d => d >= after - 1) ?? after);
    const d = routeD(F.f, cx, cy, from); after = d; F._d = d;
    const p = PROFILE.pts.reduce((b, q) => Math.abs(q.d - d) < Math.abs(b.d - d) ? q : b);
    g += `<circle cx="${X(d)}" cy="${Y(p.h)}" r="2.2" class="spawn-d"/><text x="${X(d)}" y="${r2(Y(p.h) + (k % 2 ? 9.5 : -4.5))}" class="t-w" text-anchor="middle" style="font-size:5.6px">${F.id}</text>`;
  });
  for (const c of CUTS) { const prev = FIGHTS.filter(F => F._d !== undefined && F.trigger.includes(c.id)), d = prev.length ? prev[0]._d : routeD(c.f, c.x, c.y), p = PROFILE.pts.reduce((b, q) => Math.abs(q.d - d) < Math.abs(b.d - d) ? q : b); g += `<rect x="${r2(X(d) - 2.4)}" y="${r2(Y(p.h) - 2.4)}" width="4.8" height="4.8" rx="1" class="cut"/><text x="${X(d)}" y="${r2(Y(p.h) + 10)}" class="t-c" text-anchor="middle" style="font-size:5.6px">${c.id}</text>`; }
  g += `<text x="${X(D)}" y="128" class="t-dim" text-anchor="end" style="font-size:6px">${Math.round(D)} m walked</text><text x="${X(0)}" y="128" class="t-dim" style="font-size:6px">${PROF_START}</text>`;
  return g + "</svg>";
})();

// ---------------------------------------------------------------------------------------------------------------
const STYLE = `
:root {
  --bg: #e8ebe6; --sheet: #f4f5f1; --floor: #fbfbf8; --ink: #1d2729; --muted: #5e6b6b; --line: #c3cbc6;
  --grid: #dfe4df; --grid2: #cdd5cf; --wall: #263235; --mass: #c9d0cc; --cover: #aab4b0; --tall: #7d8985;
  --accent: #c97a12; --foe: #b3332b; --pick: #23786a; --trig: #6a52a8; --insp: #1f6fb2; --cp: #3a8a2e; --lane: #f1f2ec;
  --display: "Big Shoulders Text", "Arial Narrow", sans-serif; --body: "IBM Plex Sans", system-ui, sans-serif; --mono: "IBM Plex Mono", ui-monospace, Consolas, monospace;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #111719; --sheet: #172023; --floor: #1d282b; --ink: #dfe6e3; --muted: #8e9c9a; --line: #2f3b3d; --grid: #1a2427; --grid2: #243134;
  --wall: #c8d2cf; --mass: #2c383b; --cover: #4a5856; --tall: #6d7a77; --accent: #f0a53a; --foe: #e2594d; --pick: #4fb7a2; --trig: #a28be0;
  --insp: #5aa7e6; --cp: #6cc35e; --lane: #1a2427; color-scheme: dark } }
:root[data-theme="dark"] {
  --bg: #111719; --sheet: #172023; --floor: #1d282b; --ink: #dfe6e3; --muted: #8e9c9a; --line: #2f3b3d; --grid: #1a2427; --grid2: #243134;
  --wall: #c8d2cf; --mass: #2c383b; --cover: #4a5856; --tall: #6d7a77; --accent: #f0a53a; --foe: #e2594d; --pick: #4fb7a2; --trig: #a28be0;
  --insp: #5aa7e6; --cp: #6cc35e; --lane: #1a2427; color-scheme: dark }
body { background: var(--bg); color: var(--ink); font-family: var(--body); font-size: 15px; line-height: 1.5; margin: 0; }
.wrap { max-width: 1240px; margin: 0 auto; padding-block: 28px 56px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); display: grid; gap: 28px; }
header { display: grid; gap: 6px; }
.eyebrow { font: 600 12px/1.3 var(--mono); letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
h1 { font: 800 clamp(34px, 6vw, 56px)/1 var(--display); letter-spacing: .01em; text-transform: uppercase; margin: 0; text-wrap: balance; }
h2 { font: 700 22px/1.1 var(--display); text-transform: uppercase; letter-spacing: .03em; margin: 0; }
h3 { font: 700 16px/1.1 var(--display); text-transform: uppercase; letter-spacing: .03em; margin: 0; }
.lede { max-width: 80ch; margin: 4px 0 0; color: var(--muted); }
.lede b { color: var(--ink); font-weight: 600; }
.stats { display: flex; flex-wrap: wrap; gap: 10px 28px; margin-top: 8px; }
.stats div { display: grid; }
.stats b { font: 700 28px/1 var(--display); }
.stats span { font: 500 11px var(--mono); text-transform: uppercase; letter-spacing: .06em; color: var(--muted); }
.sheet { background: var(--sheet); border: 1px solid var(--line); min-width: 0; }
.sheet-head { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px 20px; align-items: baseline; padding: 12px 16px; border-bottom: 1px solid var(--line); }
.sheet-head .meta { font: 500 12px var(--mono); color: var(--muted); }
.scroll { overflow-x: auto; }
.plan { display: block; width: 100%; min-width: 1900px; height: auto; }
.plan-s { display: block; width: 100%; height: auto; }
.pad { padding: 12px 16px 16px; display: grid; gap: 10px; }
.note { font-size: 13px; color: var(--muted); margin: 0; }
.note b { color: var(--ink); font-weight: 600; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px 20px; align-items: start; }
.grid2 figure, figure { margin: 0; display: grid; gap: 4px; }
figcaption { font: 600 12px var(--mono); color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }
.legend { display: flex; flex-wrap: wrap; gap: 6px 16px; padding: 10px 16px; border-bottom: 1px solid var(--line); font-size: 12.5px; }
.legend span { display: inline-flex; align-items: center; gap: 6px; }
.legend svg { width: 22px; height: 16px; overflow: visible; }
table { border-collapse: collapse; width: 100%; font-size: 13.5px; }
th, td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--line); vertical-align: top; }
th { font: 600 11px var(--mono); text-transform: uppercase; letter-spacing: .06em; color: var(--muted); }
td:first-child { font: 500 12.5px var(--mono); white-space: nowrap; }
.small { font-size: 12.5px; color: var(--muted); }
.tag { font: 600 10.5px var(--mono); text-transform: uppercase; color: var(--sheet); background: var(--insp); padding: 1px 5px; border-radius: 3px; }
td.nw { white-space: nowrap; }
.src { font: 600 10px var(--mono); text-transform: uppercase; color: var(--insp); }
.src.sug { color: var(--accent); }
.lists { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 28px; }
.lists section { display: grid; gap: 8px; align-content: start; min-width: 0; }
.lists ul, .lists ol { margin: 0; padding-left: 18px; display: grid; gap: 6px; font-size: 14px; }
.lists .owned { border-left: 3px solid var(--trig); padding-left: 14px; }
code { font: 500 .9em var(--mono); }
.tw { overflow-x: auto; }
.order { margin: 0; padding-left: 18px; display: grid; gap: 4px; font-size: 13.5px; }
.order b { font-family: var(--mono); color: var(--trig); }
/* drawing (user units are metres) */
.g1 { stroke: var(--grid); stroke-width: .05; } .g5 { stroke: var(--grid2); stroke-width: .09; }
.blk { fill: var(--mass); } .hgt { fill: var(--ink); }
.lane { fill: var(--lane); } .room-f { fill: var(--floor); } .plank { fill: var(--accent); opacity: .55; }
.void { stroke: none; } .hl { stroke: var(--cover); stroke-width: .12; } .tl { stroke: var(--grid2); stroke-width: .12; }
.parapet { fill: none; stroke: var(--wall); stroke-width: .16; }
.roofo { stroke: var(--muted); stroke-width: .08; stroke-dasharray: .4 .3; } .rl { stroke: var(--grid2); stroke-width: .14; }
.wallx { stroke: var(--wall); stroke-width: .3; stroke-linecap: square; }
.gate { stroke: var(--wall); stroke-width: .7; } .fence { stroke: var(--muted); stroke-width: .24; stroke-dasharray: .3 .2; } .grille { stroke: var(--wall); stroke-width: .3; stroke-dasharray: .15 .15; }
.stair { fill: var(--floor); stroke: var(--wall); stroke-width: .1; } .tread { stroke: var(--muted); stroke-width: .07; }
.arrowhead { fill: var(--accent); }
.cover { fill: var(--cover); } .tall { fill: var(--tall); }
.drop { stroke: var(--accent); stroke-width: .5; stroke-dasharray: .4 .25; } .t-dr { font-family: var(--mono); font-weight: 600; fill: var(--accent); }
.lad { fill: var(--sheet); stroke: var(--accent); stroke-width: .18; } .ladr { stroke: var(--accent); stroke-width: .14; }
.spawn { fill: none; stroke: var(--foe); stroke-width: .22; stroke-dasharray: .35 .25; } .spawn-d { fill: var(--foe); }
.foe-c { fill: var(--sheet); stroke: var(--foe); stroke-width: .2; }
.pick { fill: var(--pick); } .start { fill: var(--accent); }
.insp { fill: var(--sheet); stroke: var(--insp); stroke-width: .2; } .insp.req { fill: var(--insp); } .insp-h { stroke: var(--insp); stroke-width: .25; stroke-linecap: round; }
.cp { fill: var(--cp); stroke: var(--cp); stroke-width: .14; stroke-linejoin: round; }
.conn { stroke: var(--trig); stroke-width: .5; stroke-dasharray: .5 .3; } .connb { fill: var(--trig); } .t-conn { font-family: var(--mono); font-weight: 600; fill: var(--sheet); }
.chase { fill: none; stroke: var(--foe); stroke-width: .16; stroke-dasharray: .35 .3; } .chh { fill: var(--foe); }
.cut { fill: var(--trig); } .cutp { fill: var(--sheet); } .t-c { font-family: var(--mono); font-weight: 600; fill: var(--trig); }
.sight { fill: none; stroke: var(--accent); stroke-width: .24; stroke-dasharray: .9 .5; stroke-linecap: round; } .sight.dn { stroke-dasharray: .3 .4; }
.route { fill: none; stroke: var(--trig); stroke-width: .5; stroke-linecap: round; stroke-linejoin: round; }
.routeo { fill: none; stroke: var(--trig); stroke-width: .28; stroke-linecap: round; stroke-linejoin: round; opacity: .55; }
.stack { width: 100%; height: auto; display: block; }
.trail { fill: var(--foe); opacity: .55; }
.t-sub { font-family: var(--body); fill: var(--muted); }
.t-w { font-family: var(--mono); font-weight: 600; fill: var(--foe); }
.t-a { font-family: var(--mono); font-weight: 600; fill: var(--accent); }
.t-r { font-family: var(--mono); font-weight: 600; fill: var(--trig); }
.t-i { font-family: var(--mono); font-weight: 600; fill: var(--insp); }
.t-cp { font-family: var(--mono); font-weight: 600; fill: var(--cp); }
.t-dim { font-family: var(--mono); font-weight: 500; fill: var(--muted); }
.t-sec { font: 800 1.5px var(--display); fill: var(--trig); letter-spacing: .06px; opacity: .85; }
@media (max-width: 900px) { .lists, .grid2 { grid-template-columns: 1fr; } }
`;
// Page
const totalFoes = FIGHTS.reduce((n, F) => n + F.start + F.wave, 0);
const mins = [Math.floor(secsAll[0] / 60), Math.ceil(secsAll[1] / 60)];
const needed = INSPECTS.filter(i => i.req).length;
const sRow = (s, k) => SIGHT[s] && SIGHT[s][k].len ? `${SIGHT[s][k].len.toFixed(1)} m` : "—";
const fightSame = Math.max(...Object.values(SIGHT).map(v => v.same.len));
const waveFights = FIGHTS.filter(F => F.kind === "waves");

const ORDER = [
  [1, "C1: the meeting, the attack", ["F1"]], [2, "east, the service stair", ["F2"]], [3, "east to west, the fire stair", ["F3", "F4"]],
  [4, "the meeting rooms, the hall, the main stair", ["F5", "F6"]], [5, "round the atrium, the service stair", ["F7", "F8"]],
  [6, "the kitchen, the canteen", ["F9"]], [7, "the lobby from below, the fire stair", ["F10", "F11"]], [8, "C2, his car, I3, C3", ["F12", "F13"]],
];
const orderList = `<ol class="order">${ORDER.map(([id, how, fl]) => {
  const S = SECTIONS.find(S => S.id === id), foes = FIGHTS.filter(F => fl.includes(F.id)).reduce((n, F) => n + F.start + F.wave, 0);
  return `<li><b>${id}</b> ${esc(S.name)} <span class="small">(${esc(S.ground)}) · ${esc(how)} · ${fl.join(" ")} (${foes})</span></li>`;
}).join("")}</ol>`;
const outline = f => f === -1 ? `<rect x="12" y="16" width="64" height="38" class="shell"/>` : `<rect x="${BLD[0]}" y="${BLD[1]}" width="${BLD[2] - BLD[0]}" height="${BLD[3] - BLD[1]}" class="shell"/>`;
const floorPlan = f => plan(f, f === -1 ? [8, 12, 80, 48] : f === 0 ? [16, 17, 58, 44] : [16, 17, 58, 38], { id: "f" + String(f).replace("-", "m"), t: 0.62, cls: "plan-s", connectors: true, sections: true, sight: SECTIONS.map(S => S.id), route: true,
  extra: outline(f), aria: `${fName(f)}: plan` });
const FLOORS_SHOWN = [
  [4, "Floor 4 · +15.2 · the executive floor", "S1 his office (C1, F1, I1) · S2 reception, the boardroom (F2)"],
  [3, "Floor 3 · +11.4 · the campaign floor", "S3 (F3, F4)"],
  [2, "Floor 2 · +7.6 · the conference floor", "S4 the meeting rooms, the hall (F5, F6)"],
  [1, "Floor 1 · +3.8 · the gallery", "S5 round the atrium (F7), the east offices (F8)"],
  [0, "Ground · the lobby, back of house", "S6 the kitchen and canteen (F9) · S7 the lobby (F10), security (F11, I2)"],
  [-1, "The car park · -3.8", "S8 (F12, C2, F13, I3, C3)"],
];

const sectionRows = SECTIONS.map(S => {
  const ids = list => list.filter(x => x.sec === S.id).map(x => x.id).join(", ") || "—";
  const outs = CONNECTORS.filter(c => c.from === S.id);
  return `<tr><td>${S.id}</td><td><b>${esc(S.name)}</b><br><span class="small">${esc(S.what)}</span></td><td>${esc(S.ground)}</td><td class="nw">${S.mins[0]}–${S.mins[1]}</td><td class="nw">${S.route_m}</td><td>${ids(FIGHTS)}</td><td>${ids(CHECKPOINTS)}</td><td>${outs.length ? outs.map(o => esc(o.note)).join("<br>") : "the end (C3)"}</td><td class="nw">${sRow(S.id, "same")}</td></tr>`;
}).join("");
const fightRows = FIGHTS.map(F => `<tr><td>${F.id}</td><td>${F.sec} · ${esc(F.room)} <span class="small">(${fName(F.f)})</span>${F.kind === "waves" ? ` <span class="tag">${F.protect ? "defence" : "waves"}</span>` : ""}</td><td>${F.kind === "waves" ? `kill ${F.killTo}: ${F.waves.map(w => w.n).join(" + ")} (${F.max} at once)<br><span class="small">${F.protect ? `protect: ${esc(F.protect)}<br>` : ""}${F.waves.map((w, k) => `${k + 1}: ${esc(w.from)}`).join("<br>")}<br>then ${esc(F.opens)}</span>` : `${F.start}${F.wave ? ` + ${F.wave} (${F.max} at once)` : ""}`}${F.foes.some(e => e[2] === "c") ? `<br><span class="small">${F.foes.filter(e => e[2] === "c").length} crouched</span>` : ""}${F.foes.some(e => e[3] !== undefined && e[3] !== F.f) ? `<br><span class="small">${F.foes.filter(e => e[3] !== undefined && e[3] !== F.f).length} on another floor</span>` : ""}</td><td>${esc(F.trigger)}</td><td class="small">${esc(F.note)}</td></tr>`).join("");
const cutRows = CUTS.map(c => `<tr><td>${c.id}</td><td>${c.sec}</td><td>${esc(c.at)}</td><td class="small">${esc(c.shows)} <span class="src${c.src === "scenario" ? "" : " sug"}">${c.src}</span></td></tr>`).join("");
const inspRows = INSPECTS.map(i => `<tr><td>${i.id}</td><td>${i.sec}</td><td><b>${esc(i.name)}</b>${i.req ? ' <span class="tag">needed</span>' : ""}</td><td class="small">${i.what ? esc(i.what) + (i.src === "scenario" ? ' <span class="src">scenario</span>' : "") : ""}${i.sug ? `${i.what ? "<br>" : ""}<i>${esc(i.sug)}</i> <span class="src sug">suggestion</span>` : ""}</td><td class="small">${esc(i.does) || "—"}</td></tr>`).join("");
const travRows = STAIRS.map(s => `<tr><td>stair</td><td>${s.sec}</td><td>${fName(s.f + 1)} → ${fName(s.f)}</td><td class="small">${esc(s.label)}</td></tr>`).join("");

const json = {
  name: "Mission 6: The Despot's headquarters", drafted: "2026-11-28",
  guides: "Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is followed.",
  time_model: { walk_m_s: WALK_MS, s_per_gunman: GUN_S, s_per_inspect: INSP_S, s_per_cutscene: CUT_S, route_m: routeAll, minutes: mins },
  route: ROUTE, order_played: ORDER.map(([id, how]) => `${id} (${how})`),
  units: "m, x east, y south, from the NW corner; h = the height of the floor walked", building: BLD,
  sheets: Object.fromEntries(SHEETS.map(f => [String(f), fName(f)])), storey_m: STOREY,
  sections: SECTIONS.map(({ label, secs, ...S }) => S), connectors: CONNECTORS, streaming: STREAM_NOTE,
  areas: AREAS, openings: OPENINGS, barriers: BARRIERS, stairs: STAIRS, cover: COVER,
  arms: ARMS, fights: FIGHTS.map(({ _d, ...F }) => F), inspects: INSPECTS, overheard: OVERHEARD, cutscenes: CUTS, checkpoints: CHECKPOINTS,
  pickups: PICKUPS, civilians: CIVILIANS, start: START,
  sightlines_measured: Object.fromEntries(Object.entries(SIGHT).map(([s, v]) => [s, Object.fromEntries(["same"].filter(k => v[k].len).map(k => [k, { len: r2(v[k].len), sheet: v[k].f, a: v[k].a.map(r2), b: v[k].b.map(r2) }]))])),
};
fs.writeFileSync(OUT_JSON, JSON.stringify(json, null, 1));

const legend = `<div class="legend">
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="lane"/></svg>Open floor</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="room-f"/><path d="M0 .1H2" class="wallx"/></svg>Room, wall</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="room-f"/><path d="M0 .1H2" class="glass"/></svg>Glass wall (see-through, no way through)</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" fill="url(#hatchL)"/></svg>No floor: the atrium, a stair hole</span>
  <span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="gate"/></svg>Shut door</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="stair"/><path d="M.67 0V1.4M1.33 0V1.4" class="tread"/></svg>Stair (arrow points up)</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="cover"/></svg>Low cover (dive past)</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="tall"/></svg>Full height (blocks sight)</span>
  <span><svg viewBox="-1 -1 2 2"><circle r=".5" class="spawn-d"/></svg>Gunman</span>
  <span><svg viewBox="-1 -1 2 2"><circle r=".5" class="foe-c"/><circle r=".2" class="spawn-d"/></svg>Gunman, crouched</span>
  <span><svg viewBox="-1 -1 2 2"><circle r=".8" class="spawn"/></svg>Wave door</span>
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="routeo"/></svg>The route</span>
  <span><svg viewBox="-1.2 -1.2 2.6 2.6"><circle r=".62" class="insp req"/><line x1=".44" y1=".44" x2=".95" y2=".95" class="insp-h"/></svg>Inspect (filled = needed)</span>
  <span><svg viewBox="-1.2 -1 2.6 2"><path d="M-.95 -.6h1.9v1h-1.1l-.5 .45v-.45h-.3z" class="oh-b"/></svg>Overheard: gunmen talking, heard unseen</span>
  <span><svg viewBox="-1 -1 2.4 2"><path d="M0 .7V-.85l1 .35l-1 .35" class="cp"/></svg>Checkpoint</span>
  <span><svg viewBox="-1 -1 2 2"><rect x="-.6" y="-.6" width="1.2" height="1.2" rx=".2" class="cut"/><path d="M-.22 -.34L.32 0L-.22 .34z" class="cutp"/></svg>Cutscene trigger</span>
  <span><svg viewBox="-1 -1 2 2"><rect x="-.42" y="-.42" width=".84" height=".84" class="pick" transform="rotate(45)"/></svg>First aid</span>
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="conn"/></svg>Section border</span>
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="sight"/></svg>Longest sightline on the floor</span>
</div>`;

const html = `<title>Despot's Headquarters Linear Layout</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Text:wght@500;700;800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600&display=swap">
<!-- Generated by Tools/LevelGen/layout_linear_hq.mjs. Edit the script, not this file. -->
<style>
${STYLE}
.shell { fill: none; stroke: var(--wall); stroke-width: .45; }
.glass { stroke: var(--insp); stroke-width: .22; opacity: .8; }
${OH_CSS}
</style>
<svg width="0" height="0" style="position:absolute"><defs><pattern id="hatchL" width=".5" height=".5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2=".5" class="hl"/></pattern></defs></svg>

<div class="wrap">
  <header>
    <div class="eyebrow">ProjectBopis · level layout · linear story level · mission 6 · the despot's headquarters · act II, chapter 1 · draft 2026-11-28</div>
    <h1>Despot's Headquarters Linear Layout</h1>
    <p class="lede">Mission 6 from your campaign breakdown: <b>one office building, fought from the top floor down</b>, as the scenario has it. It opens in <b>The Despot's office on floor 4</b>: the blueprints, his denial, then the attack (C1). From there the route snakes down, <b>a different stair each floor</b>: the service stair because they hold the main one, across <b>the campaign floor</b>, through <b>the glass meeting rooms and the function hall</b>, round <b>the gallery over the lobby's atrium</b> (fighting down into it), through <b>the kitchen and canteen</b>, and into <b>the lobby</b> from below and from the other side for <b>the attack's main force</b> (F10, waves). Then down to <b>the car park</b>, where <b>The Despot is pinned in his car</b> and he has to keep them off it (F13, a defence). The police take the scene (C3). <b>Longest sightline on a floor: ${fightSame.toFixed(1)} m</b> (1.2 m-wide line, through glass). <b>Gunmen and pickups are rough guides; the layout is what gets built.</b></p>
    <div class="stats">
      <div><b>${mins[0]}–${mins[1]} min</b><span>estimated, first play</span></div>
      <div><b>${routeAll} m</b><span>walked</span></div>
      <div><b>${SECTIONS.length}</b><span>sections</span></div>
      <div><b>6</b><span>floors, car park to floor 4</span></div>
      <div><b>${FIGHTS.length}</b><span>fights, ${waveFights.length} wave encounters</span></div>
      <div><b>${totalFoes}</b><span>gunmen</span></div>
      <div><b>${INSPECTS.length}</b><span>inspects, ${needed} needed</span></div>
      <div><b>${CHECKPOINTS.length}</b><span>checkpoints</span></div>
    </div>
  </header>

  <div class="sheet">
    <div class="sheet-head"><h2>The floors</h2><span class="meta">metres from the NW corner (x east, y south) · grid 1.5 m · north up · 3.8 m a storey · the building is 48 × 30 m; the car park runs past it</span></div>
    ${legend}
    <div class="pad grid2">
      ${FLOORS_SHOWN.map(([f, h, cap]) => `<figure><figcaption>${h} · ${cap}</figcaption>${floorPlan(f)}</figure>`).join("\n      ")}
    </div>
    <div class="pad"><p class="note">Every floor has three stair cores along the north side: the fire stair (west), the main stair and lifts (middle), the service stair (east). The route takes a different one down each floor, so every floor is crossed end to end. The atrium is open from the lobby to floor 1's ceiling; the gallery's balustrade is glass.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Down, floor by floor</h2><span class="meta">the height he's at, along the route walked · sections at the top · fights in red, cutscenes in purple</span></div>
    <div class="pad">
      <figure><figcaption>The height walked</figcaption>${profileSvg}</figure>
      <div class="grid2">
        <div><h3>The order played</h3>${orderList}<p class="note" style="margin-top:8px">${mins[0]}–${mins[1]} min · ${routeAll} m walked · ${FIGHTS.length} fights · ${totalFoes} gunmen</p></div>
        <div class="pad" style="padding:0;align-content:start">
          <p class="note"><b>Top to bottom, as the scenario has it.</b> The attackers came in at the street and up the main stair, so he goes down the other way and meets them coming up, and finally their main force at the door.</p>
          <p class="note"><b>The lobby twice.</b> The atrium is the level's mid room (your loop rule): F7 is fought round it from the gallery, with gunmen below in the lobby; F10 is fought in it, from the floor, entered from the canteen on the far side.</p>
          <p class="note"><b>Saving him.</b> His guards get him out of the office in C1 and down by his private lift; he's pinned at his car in the car park (C2). F13 is a defence: keep them off the car. That's my reading of "saves The Despot's life" (an open call).</p>
          <p class="note"><b>The people inside</b> are got out in cutscenes, as Missions 2 to 5: staff running in C1, nobody placed. Through the glass of the meeting rooms they're the empty chairs and the dropped papers.</p>
          <p class="note"><b>A different place from Act I.</b> Glass, carpet, marble, wood panel, money: the scenario's "affluent corporate and political" look, and almost none of it is in the packs (the asset report has Mission 6 at about 15%).</p>
        </div>
      </div>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Sections + streaming</h2><span class="meta">one persistent map, sections as tags until streaming is built (as Lvl_01_Slum)</span></div>
    <div class="pad">
      <p class="note"><b>Streaming:</b> ${esc(STREAM_NOTE)} A death reloads from the last checkpoint.</p>
      <div class="tw"><table><tr><th>#</th><th>Section</th><th>Floor</th><th>Min</th><th>Route m</th><th>Fights</th><th>Checkpoints</th><th>Ways out</th><th>Longest sightline</th></tr>${sectionRows}</table></div>
      <p class="note"><b>The minutes are Mission 1's rough model:</b> the route walked at ${WALK_MS} m/s, stairs by their run (${routeAll} m), ${GUN_S[0]}–${GUN_S[1]} s a gunman, ${INSP_S[0]}–${INSP_S[1]} s an inspect, ${CUT_S[0]}–${CUT_S[1]} s a cutscene, first play, no deaths.</p>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Stairs</h2><span class="meta">every way down, in the order taken</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>From → to</th><th>Core</th></tr>${travRows}</table></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Fights</h2><span class="meta">${totalFoes} gunmen · never more than 6 up at once · arms ${esc(ARMS)}</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Where</th><th>Gunmen</th><th>Starts on</th><th>Notes</th></tr>${fightRows}</table>
    <p class="note"><b>Rough guides (your call, 2026-11-12):</b> where the gunmen stand, how many and the pickups are starting points. The floors, the cores, the rooms and the glass are what gets built.</p></div>
  </div>

${overheardSheet(OVERHEARD)}
  <div class="sheet">
    <div class="sheet-head"><h2>Cutscenes</h2><span class="meta">on a trigger (plan 53) · <span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Fires at</th><th>Shows</th></tr>${cutRows}</table>
    <p class="note">C2 has a checkpoint just before it (CP14). C3 ends the level from its After list. C1's arrow is The Despot taken out to his lift; C2's and C3's are the ramp.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Inspects · story beats</h2><span class="meta"><span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine, yours to replace</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Inspect</th><th>What's there</th><th>Does</th></tr>${inspRows}</table></div>
  </div>

  <div class="lists">
    <section>
      <h2>The generator has to learn</h2>
      <ol>
        <li><b>An office building:</b> a 48 × 30 m plate, six floors with a car park, three stair cores, a lift lobby, a glass front, an atrium open to floor 1 with a gallery round it.</li>
        <li><b>Office interiors:</b> executive office, reception, lounge, boardroom, open-plan campaign floor, glass meeting rooms, a function hall, a press room, pantry, kitchen and canteen, mail room, security office.</li>
        <li><b>Glass walls</b> that stop movement but not sight, and break when shot.</li>
        <li><b>The furniture and the finish:</b> desks, filing, partitions, poster boards, conference tables, leather chairs, sofas, a stage, round tables, a reception desk, turnstiles, planters, period phones and computers; marble, carpet, wood panel. Almost none of it is in the packs.</li>
        <li><b>The car park:</b> columns, cars in rows, a ramp to the street, plant rooms.</li>
      </ol>
    </section>
    <section>
      <h2>New gameplay it needs</h2>
      <ul>
        <li><b>A defence</b> (F13): a wave encounter with something to protect that can be lost. Waves exist; a fail state on a protected thing doesn't.</li>
        <li><b>Breakable glass</b>, sight and shots through it.</li>
        <li><b>Gunmen firing across the atrium</b> from one floor to another.</li>
        <li>A level that opens on a cutscene into a fight and ends on one.</li>
      </ul>
      <h3 style="margin-top:12px">Layout calls I made</h3>
      <ul>
        <li>Top to bottom by a different stair each floor, so no floor is skipped and no stair is walked twice.</li>
        <li>They hold the main stair at first, so the way down starts at the service stair.</li>
        <li>The atrium as the mid room: fought round from above, then in from below.</li>
        <li>The Despot taken out by his guards and found again at his car.</li>
        <li>The lead to the drug den on a dead attacker, as a needed inspect (I3), its contents yours.</li>
        <li>No live staff (as Missions 2 to 5).</li>
      </ul>
    </section>
    <section class="owned">
      <h2>Open — yours to call</h2>
      <ul>
        <li><b>Settled:</b> the level is <code>Lvl_06_HQ</code> (your call, 2026-11-29: "for all the levels Name them Lvl_01_LevelName").</li>
        <li>Time of day: office hours fit a visit.</li>
        <li>How he saves The Despot: a defence at his car (my suggestion), an escort, or a cutscene.</li>
        <li>What the defence's fail state is.</li>
        <li>How the attack starts and how they get in.</li>
        <li>What I3 is: the evidence that points to the drug den.</li>
        <li>The Despot's building: whose name is on it, what it looks like from the street.</li>
      </ul>
    </section>
  </div>
  <p class="note">Build data: <code>Design Document/Linear_HQ_Layout.json</code> (areas by floor, openings, glass, doors, stairs, cover, fights, inspects, cutscenes, checkpoints, the route, measured sightlines). Drawing, JSON and measurements all come from <code>Tools/LevelGen/layout_linear_hq.mjs</code>.</p>
</div>
`;
fs.writeFileSync(OUT_HTML, html);
console.log("sections:", SECTIONS.map(S => `S${S.id} ${S.route_m}m ${S.mins[0]}-${S.mins[1]}min ${S.id in SIGHT ? SIGHT[S.id].same.len.toFixed(1) : "-"}m`).join(", "));
console.log("secs:", secsAll.map(Math.round), "foes:", totalFoes, " mins:", mins, " route m:", routeAll, " html bytes:", html.length);
