// Paper layout for Mission 5, the pier warehouses (the user's campaign breakdown, 2026-11-28: "the level setups, Im ok to go
// with, the level types will not change"; lore LEVEL SCENARIO — MISSION 5). The end of Act I.
//   node Tools/LevelGen/layout_linear_pier.mjs
// writes Design Document/Linear_Pier_Layout.html and Design Document/Linear_Pier_Layout.json.
// Forked from layout_linear_rooftops.mjs (Mission 4): the same height-aware raster, ladders, drops and profile. Metres from the NW
// corner, x east, y south. Two sheets: f0 is the ground and the tops of the container stacks (each area carries its height h);
// f1 is the upper floors inside the two warehouses (the trafficking warehouse's mezzanine office at +3.5, the boss's office and
// catwalks at +4.5).
// The scenario's shape: alone into the complex; dockside storage, then a warehouse; the cargo berth, where "2 loads" turns out to
// be two containers of people, one gone; the rescue (a cutscene: he doesn't escort them); the second warehouse, the boss's; a
// three-to-four-minute survival shootout; the boss; the woman, the can, the empty gun.
// The lead is "he" here: no name in the build (Claude-Rules §7). Nor are the backup detective or the boss named.
// Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is what gets built.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_Pier_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_Pier_Layout.json");

const STOREY = 3.5, SHEETS = [0, 1], CTR = 2.6;   // a container is 2.6 m high, 12.2 x 2.44 m
const fName = f => (f === 1 ? "upper floors" : "the ground and the stacks");
const hName = h => (h === 0 ? "ground" : `+${String(+h.toFixed(1)).replace(/\.0$/, "")}`);
const TINT = [0, 8];         // heights drawn from light (0) to dark (8 m)
const PROF = { h0: -0.5, scale: 12, lines: [0, 2.6, 3.5, 4.5, 5.2], vy: 14 };

// ---------------------------------------------------------------------------------------------------------------
const SECTIONS = [
  { id: 1, name: "The gate", ground: "ground", kind: "cutscene",
    what: "The port road outside the complex's west gate at night: his car, the gatehouse dark, a chain-link fence. He calls for backup on the police radio and decides not to wait (C1).",
    label: { 0: [-8.6, 56.4] } },
  { id: 2, name: "The storage sheds", ground: "ground", kind: "fights",
    what: "Inside the gate: the dockside storage, sheds and stacks of pallets, sacks and drums, a box truck, a forklift. Through one shed and out of another, north then east.",
    label: { 0: [15, -1.2] } },
  { id: 3, name: "The container yard", ground: "ground", kind: "fights",
    what: "Rows of containers stacked one and two high, 4-5 m lanes between them. First crossing, on the ground, west to north, to the trafficking warehouse's loading door.",
    label: { 0: [57.4, 70.6] } },
  { id: 4, name: "The trafficking warehouse", ground: "ground, +3.5", kind: "fights",
    what: "The local operation's warehouse: 76 x 32 m, a steel shell, pallet racking in rows that leave a gap at one end or the other, so the way through zigzags. A mezzanine office at the east end, up a steel stair (I1).",
    label: { 0: [49, 2.6], 1: [49, 2.6] } },
  { id: 5, name: "The cargo berth", ground: "ground", kind: "fight + the rescue",
    what: "The quay north-east of the warehouse: bollards, a site cabin, stacked containers, the berth's gate to the port road. Two container slots: one empty (I2, the second load gone), one container still on its chassis. He opens it (C2).",
    label: { 0: [125, -1.2] } },
  { id: 6, name: "The stack tops", ground: "+5.2, +2.6", kind: "fight",
    what: "The customs fence closes the quay south, so the way to the second warehouse is over the containers: up a ladder onto the two-high row along the yard's east side, south along its top, down onto the one-high row and west along it, looking down into the lanes he fought through, then down over the boss's yard wall.",
    label: { 0: [126, 50.4] } },
  { id: 7, name: "The boss's yard", ground: "ground", kind: "fights",
    what: "The second warehouse's yard behind its wall: parked cars, a guard hut, the front office in the warehouse's corner, the way in.",
    label: { 0: [115.4, 101.6] } },
  { id: 8, name: "The boss's warehouse", ground: "ground, +4.5", kind: "survival + the boss + the end",
    what: "A 70 x 36 m warehouse floor: crate stacks, a container, a forklift, the boss's car. Catwalks along the north and south walls, his office up a stair at the west end. Three to four minutes of his men coming in (F13), then the boss comes down (C3, F14). At the body: the woman (C4). The level ends.",
    label: { 0: [44.6, 143.6], 1: [44.6, 143.6] } },
];

const A = (id, sec, f, kind, x0, y0, x1, y1, h, label = "") => ({ id, sec, f, kind, x0, y0, x1, y1, h, label });
const OFF = (id, x0, y0, x1, y1, h, label = "") => A(id, 0, 0, "off", x0, y0, x1, y1, h, label);
const VOID = (id, x0, y0, x1, y1, label = "", f = 0) => A(id, 0, f, "void", x0, y0, x1, y1, -1, label);
const STK = (id, x0, y0, x1, y1, n) => A(id, 0, 0, "off", x0, y0, x1, y1, n * CTR, "");   // a stack n containers high
const AST = [100, 6, 104.2, 7.8];         // the trafficking warehouse's steel stair, ground to +3.5 (up east)
const BST = [59, 108, 61, 112.2];          // the boss's office stair, ground to +4.5 (up north)
const AREAS = [
  // round it: the port road, the harbour, the customs zone, the cold store
  OFF("XW", -10, -6, -2, 146, 9, "warehouses"), OFF("RW", -2, -6, 4, 146, 0, ""), OFF("RW2", 4, -6, 14, 58, 0, ""), OFF("RW3", 4, 80, 14, 146, 0, ""),
  OFF("RN", 14, -6, 164, 0, 0, "the port road"), OFF("CZ", 124, 46, 164, 146, 0, "the customs zone, fenced"), OFF("CS", 14, 96, 44, 146, 7, "a cold store"),
  OFF("XE", 114, 96, 124, 146, 0, ""), OFF("XS", 44, 140, 114, 146, 0, ""), VOID("BAY", 164, -6, 186, 146, "the harbour"),
  // 1 the gate
  A("G", 1, 0, "flat", 4, 58, 14, 80, 0, "the port road"),
  // 2 the storage sheds
  A("Y2a", 2, 0, "flat", 14, 0, 48, 40, 0, ""), A("Y2b", 2, 0, "flat", 14, 40, 44, 96, 0, ""),
  A("SH2", 2, 0, "room", 18, 50, 30, 62, 0, "shed"), A("SH4", 2, 0, "room", 32, 24, 42, 36, 0, "shed"),
  // 3 the container yard (the ground), A's apron lane
  A("Y3", 3, 0, "flat", 44, 40, 114, 88, 0, ""), A("Y3s", 3, 0, "flat", 44, 88, 56, 96, 0, ""), A("AP", 3, 0, "flat", 48, 36, 124, 42, 0, ""),
  STK("B1", 48, 44, 60, 48.9, 1), STK("B2", 64, 44, 76, 48.9, 2), STK("B3", 80, 44, 92, 48.9, 1), STK("B4", 96, 44, 110, 48.9, 2),
  STK("B5", 48, 54, 54.4, 66.2, 2), STK("B6", 58, 53, 70, 57.9, 1), STK("B7", 74, 54, 86, 58.9, 2), STK("B8", 90, 53, 102, 57.9, 3),
  STK("B9", 62, 62, 74, 66.9, 2), STK("B10", 78, 63, 90, 67.9, 1), STK("B11", 94, 62, 106, 66.9, 2),
  STK("B12", 48, 72, 60, 76.9, 1), STK("B13", 64, 71, 76, 75.9, 2), STK("B14", 82, 72, 94, 76.9, 1), STK("B15", 98, 71, 110, 75.9, 2),
  STK("B16", 52, 80, 64, 84.9, 2), STK("B17", 70, 80, 82, 84.9, 1), STK("B18", 88, 80, 100, 84.9, 2), STK("B19", 104, 80, 112, 82.44, 1),
  // 4 the trafficking warehouse (ground), its office upstairs (sheet 1)
  A("WA", 4, 0, "room", 48, 4, 124, 36, 0, "the trafficking warehouse"),
  VOID("WAv", 48, 4, 124, 36, "", 1), A("MZ", 4, 1, "flat", 100, 4, 106, 10, 3.5, ""), A("OFA", 4, 1, "room", 106, 4, 124, 16, 3.5, "the office"),
  VOID("ASTh", ...AST, "", 1),
  // 5 the cargo berth
  A("BR", 5, 0, "flat", 124, 0, 164, 46, 0, "the cargo berth"),
  // 6 the stack tops
  A("SP", 6, 0, "flat", 114, 42, 124, 92, 2 * CTR, "two high"), A("SR", 6, 0, "flat", 56, 88, 114, 96, CTR, "one high"), STK("SRe", 114, 92, 124, 96, 1),
  // 7 the boss's yard and front office
  A("YB", 7, 0, "flat", 44, 96, 114, 104, 0, "the boss's yard"),
  // 8 the boss's warehouse (ground), his office and the catwalks (sheet 1)
  A("WB", 8, 0, "room", 44, 104, 114, 140, 0, "the boss's warehouse"), A("FO", 7, 0, "room", 96, 104, 114, 116, 0, "front office"),
  VOID("WBv", 44, 104, 114, 140, "", 1), A("OFB", 8, 1, "room", 44, 104, 58, 116, 4.5, "his office"), A("LD", 8, 1, "plank", 58, 104, 62.2, 108, 4.5, ""),
  A("CWN", 8, 1, "plank", 62.2, 104, 96, 105.6, 4.5, ""), A("CWS", 8, 1, "plank", 44, 138.4, 114, 140, 4.5, ""), VOID("BSTh", ...BST, "", 1),
];

const O = (f, ax, ay, bx, by, k) => ({ f, a: [ax, ay], b: [bx, by], k });
const OPENINGS = [
  O(0, 23, 62, 24.2, 62, "door1"), O(0, 23, 50, 24.2, 50, "door1"),          // the first shed, in and out
  O(0, 32, 29, 32, 30.2, "door1"), O(0, 37, 36, 38.2, 36, "door1"),          // the north shed, in and out
  O(0, 70, 36, 76, 36, "roll"),                                              // the trafficking warehouse's loading door (3|4)
  O(0, 124, 14, 124, 20, "roll"),                                            // its quay door (4|5)
  O(0, 48, 18, 48, 20, "door1"),                                             // its west door (F6's wave)
  O(1, 106, 6, 106, 7.2, "door1"),                                           // the office door
  O(0, 104, 104, 105.2, 104, "door1"), O(0, 96, 110, 96, 111.2, "door1"),    // the front office, from the yard and onto the floor
  O(1, 58, 105, 58, 106.2, "door1"),                                         // the boss's office, from the landing
];
// gate: shut (blocks movement and sight); fence: chain-link or a grille (blocks movement, not sight); wall
const BARRIERS = [
  { f: 0, a: [14, -6], b: [14, 66], k: "fence", label: "" }, { f: 0, a: [14, 72], b: [14, 96], k: "fence", label: "" },
  { f: 0, a: [124, 46], b: [164, 46], k: "fence", label: "customs fence" },
  { f: 0, a: [124, 36], b: [124, 42], k: "fence", label: "" }, { f: 0, a: [124, 92], b: [124, 96], k: "fence", label: "" },
  { f: 0, a: [124, 0], b: [126, 0], k: "fence", label: "" }, { f: 0, a: [134, 0], b: [164, 0], k: "fence", label: "" },
  { f: 0, a: [14, 96], b: [56, 96], k: "wall", label: "" }, { f: 0, a: [44, 96], b: [44, 104], k: "wall", label: "" }, { f: 0, a: [114, 96], b: [114, 104], k: "wall", label: "" },
  { f: 0, a: [70, 104], b: [76, 104], k: "gate", label: "roll-up, shut" },
  { f: 0, a: [114, 122], b: [114, 128], k: "gate", label: "quay door" }, { f: 0, a: [78, 140], b: [79.2, 140], k: "gate", label: "side door" },
];
const STAIRS = [
  { f: 0, r: AST, up: "E", h: 0, rise: 3.5, sec: 4, label: "to the office" },
  { f: 0, r: BST, up: "N", h: 0, rise: 4.5, sec: 8, label: "to his office" },
];
const LADDERS = [
  { id: "L1", at: [124, 44], from: 0, to: 2 * CTR, sec: 5, label: "up the stacks" },
];
const DROPS = [
  { id: "D1", a: [114, 88], b: [114, 92], from: 2 * CTR, to: CTR, sec: 6 },
  { id: "D2", a: [60, 96], b: [68, 96], from: CTR, to: 0, sec: 6 },
];

const C = (f, x0, y0, x1, y1, tall, label = "") => ({ f, r: [x0, y0, x1, y1], tall, label });
const COVER = [
  // 1 the gate
  C(0, 5, 60, 7, 64.6, true, "his car"), C(0, 9, 74, 13, 78, true, "gatehouse"),
  // 2 the storage sheds
  C(0, 14.4, 72, 30, 84, true, "shed"), C(0, 14.4, 26, 28, 40, true, "shed"), C(0, 32, 60, 34.4, 67, true, "box truck"),
  C(0, 34, 48, 36.4, 50, false, "pallets"), C(0, 38, 56, 39.6, 57.6, false, "drums"), C(0, 20, 44, 23, 45.4, false, "sacks"),
  C(0, 36, 42, 37.4, 44.6, true, "forklift"), C(0, 36, 72, 39, 75, true, "crates"), C(0, 24, 12, 27, 15, true, "crates"),
  C(0, 18, 6, 21, 8, false, "pallets"), C(0, 32, 2, 46, 14, true, "shed"), C(0, 32, 78, 44, 90, true, "shed"), C(0, 30.4, 66, 32.8, 76, true, "a container"), C(0, 28.4, 14, 30.8, 24, true, "a container"), C(0, 18, 88, 26, 92, true, "tarp-covered pile"),
  C(0, 32, 86, 36, 89, false, "pallets"), C(0, 40, 58, 45, 61, true, "crates"), C(0, 39.6, 48, 42.4, 51, true, "crates"), C(0, 34.4, 53, 38, 56, true, "crates"), C(0, 44.4, 66, 47.6, 70, true, "pallets, stacked"), C(0, 43, 22, 46.6, 25, true, "crates"), C(0, 24, 66.6, 27, 68, false, "drums"), C(0, 33, 10, 35, 12, false, "sacks"),
  C(0, 19, 52, 20.2, 59, true, "shelves"), C(0, 25, 55, 27.4, 57, false, "crates"),
  C(0, 34, 26, 36.4, 28, false, "crates"), C(0, 40.6, 25, 41.8, 33, true, "shelves"),
  // 3 the container yard, the apron lane
  C(0, 46, 50, 47.4, 52, false, "drums"), C(0, 66, 49.4, 70, 52.6, true, "prime mover"), C(0, 100, 49.4, 104, 52.6, true, "container on a chassis"), C(0, 66, 59, 69, 61, false, "pallets"), C(0, 82, 59.6, 84, 61, false, "drums"),
  C(0, 94, 59, 100, 61.4, true, "container on a chassis"), C(0, 78.6, 36.2, 81, 38.6, true, "pallets, stacked"), C(0, 110.4, 62, 113.6, 66, true, "pallets, stacked"), C(0, 60, 68, 62, 70, false, "drums"), C(0, 86, 69, 88.4, 71.4, true, "forklift"),
  C(0, 46, 78, 48, 80, false, "pallets"), C(0, 102, 68, 104.4, 70, false, "drums"), C(0, 76, 77, 80, 79.6, true, "container on a chassis"), C(0, 96, 77.2, 100, 79.6, true, "prime mover"), C(0, 64, 85.4, 68, 87.6, true, "container on a chassis"), C(0, 92, 85.4, 96, 87.6, true, "prime mover"),
  C(0, 56, 38, 62, 40.4, true, "prime mover"), C(0, 86, 37, 89, 39.6, false, "pallets"), C(0, 66, 40, 72, 43.4, true, "prime mover"), C(0, 100, 40.6, 104, 43.6, true, "forklift"), C(0, 86, 40, 98.2, 42.44, true, "container on a chassis"), C(0, 104, 37, 108, 40, true, "site cabin"),
  // 4 the trafficking warehouse: racking rows, a gap at alternate ends
  C(0, 54, 4, 55.2, 26, true, "racking"), C(0, 62, 14, 63.2, 36, true, "racking"), C(0, 82, 4, 83.2, 26, true, "racking"),
  C(0, 90, 14, 91.2, 36, true, "racking"), C(0, 98, 12, 99.2, 36, true, "racking"),
  C(0, 50, 28, 53, 31, false, "pallets"), C(0, 68, 20, 71, 23, true, "crates"), C(0, 76, 10, 79, 13, false, "pallets"),
  C(0, 76, 24, 79, 27, true, "crates"), C(0, 94, 20, 96, 22, false, "drums"), C(0, 108, 22, 112, 26, true, "crates"),
  C(0, 116, 26, 119, 32, true, "box truck"), C(0, 112, 7, 114.6, 9.6, true, "crates"), C(0, 110, 12, 113, 15, true, "crates"), C(0, 58, 6, 60, 8, false, "drums"),
  C(1, 108, 12, 111, 13.4, false, "desk"), C(1, 116, 5, 118.6, 6.4, false, "desk"), C(1, 122.4, 8, 123.8, 12, true, "filing"),
  C(1, 112, 4.2, 114, 4.8, true, "cabinet"),
  // 5 the cargo berth
  C(0, 138, 12, 150.2, 14.44, true, "the container"), C(0, 126, 4, 132, 8, true, "site cabin"), C(0, 130, 32, 142.2, 36.9, true, "stack, one high"),
  C(0, 148, 30, 160.2, 34.9, true, "stack, two high"), C(0, 156, 16, 158, 20, false, "pallets"), C(0, 148.4, 20.4, 153, 23.6, true, "site cabin"), C(0, 145, 18, 147.6, 21, true, "drums, stacked"), C(0, 160.6, 6, 163, 18.2, true, "a container"), C(0, 129.4, 14, 132.8, 17.4, true, "drums, stacked"), C(0, 159, 20, 161.6, 24, true, "drums, stacked"), C(0, 124.4, 22, 126.8, 26, true, "pallets, stacked"), C(0, 140, 27, 144, 30, true, "drums, stacked"), C(0, 136, 2, 139.4, 6, true, "site cabin"), C(0, 128, 24, 130, 26, false, "drums"),
  ...[22, 30, 38].map(y => C(0, 162.6, y, 163.4, y + 0.8, false, "bollard")), C(0, 144, 4, 148, 6.4, true, "reach stacker"),
  // 6 the stack tops: a third container here and there
  C(0, 121.4, 74, 124, 76.4, true, "third container"), C(0, 114, 60, 116.4, 75, true, "third container"), C(0, 114, 77, 116.4, 88, true, "third container"), C(0, 114, 42, 115.6, 50, true, "third container"), C(0, 120.4, 55, 122.4, 57.4, true, "drums, stacked"), C(0, 118, 63, 120.4, 65.4, true, "drums, stacked"), C(0, 116.4, 79, 118.6, 83, true, "drums, stacked"), C(0, 92, 90.6, 95, 93.4, true, "second container"), C(0, 86, 93.6, 98.2, 96, true, "second container"), C(0, 72, 88, 76, 90.4, true, "second container"), C(0, 114, 50, 117.6, 58.4, true, "third container"), C(0, 100, 88, 104, 90.4, true, "second container"),
  // 7 the boss's yard, the front office
  C(0, 48, 98, 52.6, 100, true, "SUV"), C(0, 76, 97, 80.6, 99, true, "sedan"), C(0, 86, 101.6, 89, 103.8, true, "guard hut"), C(0, 80, 98.6, 84, 100.6, true, "pickup"), C(0, 100, 97, 102, 98.6, false, "drums"), C(0, 60, 100.4, 64.6, 102.4, true, "car"), C(0, 95, 98.4, 99.4, 100.4, true, "van"),
  C(0, 108, 97.6, 112.6, 99.6, true, "box truck"), C(0, 58, 102, 60, 103.6, false, "pallets"),
  C(0, 98, 106, 101, 107.4, false, "desk"), C(0, 110, 110, 113.6, 111.4, true, "filing"), C(0, 106, 114.4, 109, 115.6, false, "bench"),
  // 8 the boss's warehouse
  C(0, 48, 122, 52, 126, true, "crates"), C(0, 64, 126, 68, 129.6, true, "crates"), C(0, 78, 112, 82, 116, true, "crates"), C(0, 86, 124, 90, 128, true, "crates"),
  C(0, 60, 118, 72.2, 120.44, true, "a container"), C(0, 92, 118, 93.4, 120.6, true, "forklift"), C(0, 100, 126, 102, 131, true, "his car"),
  C(0, 74, 132, 77, 134, true, "pallets, stacked"), C(0, 56, 132, 59, 135, true, "crates"), C(0, 84, 133.4, 88, 140, true, "crates"), C(0, 66, 110, 69, 114.6, true, "crates"), C(0, 62.4, 104.4, 65, 107.4, true, "crates"), C(0, 74, 121, 77, 124, true, "crates"), C(0, 80, 116.4, 83, 119, true, "crates"), C(0, 82, 128.6, 85, 131.6, true, "crates"), C(0, 108, 126, 111, 129, true, "crates"), C(0, 106, 134, 109, 137, true, "crates"), C(0, 104, 120, 110, 121.2, false, "workbench"), C(0, 82, 132, 85, 134, false, "sacks"),
  C(0, 96, 132, 99, 135, true, "crates"), C(0, 70, 114, 73, 117, true, "crates"), C(0, 100, 122, 103, 125.4, true, "crates"), C(0, 50, 108, 54, 110, false, "pallets"), C(0, 70, 108, 73, 110, true, "drums, stacked"),
  C(1, 46, 108, 50, 109.4, false, "desk"), C(1, 52, 112, 56, 113.4, false, "sofa"), C(1, 44.2, 114, 46, 115.8, true, "safe"),
];
const ROOFS = [];

// Fights: enemies [x, y, "c" crouched, sheet if not the fight's]. kind "survive": held for a time, not a kill count.
const FIGHTS = [
  { id: "F1", sec: 2, room: "Inside the gate", start: 6, wave: 3, max: 6, trigger: "C1 ends, through the gate", f: 0,
    foes: [[20, 69.6], [28, 64.6, "c"], [33, 70], [36, 58], [34.6, 76, "c"], [40, 66]], waveDoors: [[40, 90]], lab: [27, 87],
    note: "Guards between the sheds by the gate: a box truck, drums, pallets. Three more come from the south sheds." },
  { id: "F2", sec: 2, room: "The first shed", start: 4, wave: 0, max: 4, trigger: "the shed's south door", f: 0,
    foes: [[21.4, 54], [27, 52, "c"], [22.6, 60.6], [28.4, 59, "c"]], lab: [24, 64.8],
    note: "In one door and out of the other, between shelves and crates: close." },
  { id: "F3", sec: 2, room: "The north sheds", start: 6, wave: 3, max: 6, trigger: "out of the first shed", f: 0,
    foes: [[24, 46.6], [33, 47, "c"], [26, 19], [35, 32], [39, 29, "c"], [40.6, 40.6]], waveDoors: [[30, 2]], lab: [38, 18.6],
    note: "North past the sheds, through the north shed and out of its south door to the yard. Three come down from the port-road side." },
  { id: "F4", sec: 3, room: "The yard, west lanes", start: 6, wave: 3, max: 6, trigger: "into the yard", f: 0,
    foes: [[46, 60], [56, 68], [60, 51.4, "c"], [66, 60.4], [52, 70, "c"], [72, 69.4]], waveDoors: [[50, 86.6]], lab: [60, 78.8],
    note: "The lanes between the stacks: one high and two high, so a gunman can be round any corner. Three more come up the south lanes." },
  { id: "F5", sec: 3, room: "The yard, east lanes", start: 6, wave: 3, max: 6, trigger: "the lane east", f: 0,
    foes: [[80, 61], [92, 61.6], [90.6, 69.6, "c"], [96, 51.4, "c"], [104, 60], [100, 69, "c"]], waveDoors: [[108, 86]], lab: [96, 79],
    note: "East, then north up a cross lane to the warehouse's apron. A forklift and a chassis in the lanes." },
  { id: "F6", sec: 4, room: "The warehouse, west", start: 6, wave: 3, max: 6, trigger: "the loading door", f: 0,
    foes: [[70, 31], [66, 22, "c"], [78, 20], [60, 10], [76, 8, "c"], [86, 32]], waveDoors: [[50, 19]], lab: [70, 2.6],
    note: "In at the loading door, into the racking: each row leaves a gap at one end, so the way east zigzags and no line runs the building's length. Three come in at the west door behind him." },
  { id: "F7", sec: 4, room: "The warehouse, east", start: 6, wave: 3, max: 6, trigger: "past the third row", f: 0,
    foes: [[88, 20, "c"], [94, 28], [96, 10], [106, 30], [114, 34, "c"], [120, 12]], waveDoors: [[122, 30]], lab: [108, 2.6],
    note: "The last rows to the steel stair, a box truck backed in by the quay door." },
  { id: "F8", sec: 4, room: "The office", start: 6, wave: 0, max: 5, trigger: "the top of the stair", f: 1,
    foes: [[110, 8], [116, 12, "c"], [120, 6], [103, 8.6, "c"], [119.4, 14], [109, 14.4, "c"]], lab: [114, 18.4],
    note: "The operation's office over the floor: desks, filing, a window onto the racking. I1 is here." },
  { id: "F9", sec: 5, room: "The cargo berth", start: 7, wave: 4, max: 6, trigger: "the quay door", f: 0,
    foes: [[128, 12], [134, 22, "c"], [152, 17.4], [154, 10], [156, 26, "c"], [140, 40], [128, 34]], waveDoors: [[130, 2]], lab: [146, 43.4],
    note: "Out onto the quay: the cabin, a reach stacker, stacks, bollards. Four come in at the berth's gate from the port road. Then the two slots (I2) and the container." },
  { id: "F10", sec: 6, room: "The stack tops", start: 6, wave: 3, max: 6, trigger: "the top of the ladder", f: 0,
    foes: [[118, 66], [121, 84, "c"], [104, 92], [80.6, 90.4, "c"], [104, 78.4], [96, 86.4]], waveDoors: [[70, 92]], lab: [100, 101.4],
    note: "On the tops in the open, two on the stacks with him and the rest in the lanes below and on the low row ahead. The yard he fought through on the ground, from above. Three climb up onto the low row ahead." },
  { id: "F11", sec: 7, room: "The boss's yard", start: 6, wave: 3, max: 6, trigger: "down off the stacks", f: 0,
    foes: [[70, 100.6], [82, 101, "c"], [92, 100.4], [100, 101, "c"], [106, 102], [56, 100.6]], waveDoors: [[104.6, 104.8]], lab: [76, 94.8],
    note: "Behind the wall, his yard: two cars, a guard hut, a box truck. Three come out of the front office." },
  { id: "F12", sec: 7, room: "The front office", start: 6, wave: 0, max: 5, trigger: "the front office door", f: 0,
    foes: [[100, 109], [108, 112.6, "c"], [111, 106], [99, 114.6, "c"], [104, 108], [112, 114.6, "c"]], lab: [105, 118.4],
    note: "A small room, close: the desk, the filing. I3 is here. The far door opens onto the warehouse floor." },
  { id: "F13", sec: 8, room: "The warehouse: hold out", kind: "survive", secs: [180, 240], start: 6, wave: 0, max: 6, trigger: "onto the floor", f: 0,
    waves: [{ n: 0, from: "in at the quay door (east)" }, { n: 0, from: "in at the side door (south)" }, { n: 0, from: "onto the catwalks, firing down" }, { n: 0, from: "out of the front office behind him" }],
    foes: [[80, 120], [70, 126, "c"], [88, 132], [60, 132], [52, 116, "c"], [76, 108.6]], waveDoors: [[112.6, 125], [78.6, 138.6], [97.4, 110.6]], lab: [80, 142.8],
    note: "The scenario's three to four minutes: his remaining men keep coming, at most 6 up, from every door and along the catwalks, until the boss comes down. A timer, not a kill count. Crate stacks, the container, the forklift, his car." },
  { id: "F14", sec: 8, room: "The boss", start: 3, wave: 0, max: 3, extraS: [30, 60], trigger: "C3 ends", f: 0,
    foes: [[56.6, 113], [62, 114.6, "c"], [52, 119]], lab: [56, 103],
    note: "The boss comes down from his office with two of his own. How he fights is yours (an open call): tougher, armoured, a shotgun, or just a man." },
];
const INSPECTS = [
  { id: "I1", f: 1, x: 114, y: 9.6, sec: 4, name: "The office", req: false,
    src: "suggestion", what: "", sug: "The shipping board: two container numbers on one line marked \"2\", one crossed through, a time beside it.", does: "" },
  { id: "I2", f: 0, x: 144, y: 25.8, sec: 5, name: "The empty slot", req: true,
    src: "scenario", what: "What \"2 loads\" meant: two containers holding people. Only one is still at the pier; the other has already been moved.", sug: "The second slot empty: fresh tyre marks, a chassis gone, water bottles and a bucket on the ground where the doors were.", does: "" },
  { id: "I3", f: 0, x: 103, y: 106.8, sec: 7, name: "The front office", req: false,
    src: "scenario", what: "He hopes to find something about the missing container and the people responsible.", sug: "Nothing about where it went: the trail goes cold here. A ledger, cash, the boss's name on the gate pass.", does: "" },
];
const CUTS = [
  { id: "C1", f: 0, x: 9, y: 64, sec: 1, at: "the level's start", src: "scenario",
    shows: "He pulls up at the pier warehouse the hit-squad leader named and calls for backup on the police radio: the detective who answers is a friend he trusts, honest, nobody's man. He won't wait: they could move the rest. He goes in alone. F1 starts as it ends.",
    path: [] },
  { id: "C2", f: 0, x: 137, y: 13.2, sec: 5, at: "the container's doors, F9 done", src: "scenario",
    shows: "He opens the container and frees the people inside. He calls the detective on his mobile: they're coming out and need protecting. The detective will secure them when the police arrive. They go out through the berth's gate; he doesn't take them. He knows there's another warehouse.",
    path: [[134, 12], [130, 4], [130, -4]] },
  { id: "C3", f: 0, x: 60, y: 113.2, sec: 8, at: "F13's time runs out", src: "scenario",
    shows: "The boss comes out of his office and down the stair to face him himself (the scenario has him emerge and confront him directly). F14 starts as it ends.",
    path: [[52, 110], [60, 108], [60, 112]] },
  { id: "C4", f: 0, x: 58, y: 119.6, sec: 8, at: "the boss's body, F14 done", src: "scenario",
    shows: "He goes toward the body. A metal cleaning can comes rolling across the floor; he turns and fires his last two bullets at it. The woman is behind him. He turns, pulls the trigger: click, empty. She winks and knocks him out with her pistol, and leaves him alive. The level ends on it.",
    path: [[66, 131], [62, 124]] },
];
const CUT_S = [5, 12];
const CHECKPOINTS = [
  { id: "CP1", f: 0, x: 11, y: 67, sec: 1, at: "level start (after C1)" },
  { id: "CP2", f: 0, x: 23.6, y: 64, sec: 2, at: "the first shed, F1 done" },
  { id: "CP3", f: 0, x: 23.6, y: 48.6, sec: 2, at: "out of the first shed, F2 done" },
  { id: "CP4", f: 0, x: 41, y: 42, sec: 2, at: "out of the north shed, F3 done" },
  { id: "CP5", f: 0, x: 72, y: 61, sec: 3, at: "the yard, F4 done" },
  { id: "CP6", f: 0, x: 73, y: 38.6, sec: 3, at: "the loading door, F5 done" },
  { id: "CP7", f: 0, x: 86, y: 31, sec: 4, at: "the third row, F6 done" },
  { id: "CP8", f: 0, x: 99.4, y: 8.8, sec: 4, at: "the stair, F7 done" },
  { id: "CP9", f: 0, x: 120, y: 18.4, sec: 4, at: "the quay door, F8 done" },
  { id: "CP10", f: 0, x: 133, y: 18, sec: 5, at: "F9 done, before C2 (Checkpoint Before)" },
  { id: "CP11", f: 0, x: 126.4, y: 41, sec: 5, at: "the ladder, after C2" },
  { id: "CP12", f: 0, x: 115.6, y: 89, sec: 6, at: "the drop to the low row" },
  { id: "CP13", f: 0, x: 64, y: 98.4, sec: 7, at: "down in the boss's yard, F10 done" },
  { id: "CP14", f: 0, x: 104.6, y: 102.6, sec: 7, at: "the front office door, F11 done" },
  { id: "CP15", f: 0, x: 95, y: 111.6, sec: 8, at: "onto the floor, F12 done (before F13)" },
  { id: "CP16", f: 0, x: 62.4, y: 116, sec: 8, at: "F13 done, before C3 (Checkpoint Before)" },
];
const PICKUPS = [
  { f: 0, x: 27, y: 46.6, label: "first aid" }, { f: 0, x: 39.4, y: 34, label: "first aid" }, { f: 0, x: 84, y: 62, label: "first aid" },
  { f: 0, x: 80, y: 32, label: "first aid" }, { f: 1, x: 123, y: 14.6, label: "first aid" }, { f: 0, x: 160, y: 40, label: "first aid" },
  { f: 0, x: 120, y: 90.4, label: "first aid" }, { f: 0, x: 112, y: 101.6, label: "first aid" }, { f: 0, x: 104, y: 124, label: "first aid" },
  { f: 0, x: 76, y: 136, label: "first aid" }, { f: 0, x: 48, y: 132, label: "first aid" },
];
const ARMS = "not set yet: Mission 1's .45 pistols, revolvers and shotguns assumed; his pistol runs dry in C4 (a cutscene)";
const CIVILIANS = [];
const CONNECTORS = [
  { from: 1, to: 2, f: 0, a: [14, 66], b: [14, 72], note: "the gate" },
  { from: 2, to: 3, f: 0, a: [44, 48], b: [44, 56], note: "into the yard" },
  { from: 3, to: 4, f: 0, a: [70, 36], b: [76, 36], note: "the loading door" },
  { from: 4, to: 5, f: 0, a: [124, 14], b: [124, 20], note: "the quay door" },
  { from: 5, to: 6, f: 0, a: [124, 43], b: [124, 45], note: "the ladder up the stacks (L1)" },
  { from: 6, to: 7, f: 0, a: [60, 96], b: [68, 96], note: "down off the stacks (D2)" },
  { from: 7, to: 8, f: 0, a: [96, 110], b: [96, 111.2], note: "the front office's far door" },
];
const STREAM_NOTE = "The complex is flat and open between its buildings, so the yard (3) is seen from the gate side, the berth and the stack tops: it stays loaded from 2 to 7. "
  + "The two warehouses are closed boxes: each loads with the section at its door and unloads behind him. The harbour and the port road are a low-detail backdrop.";
const START = { f: 0, x: 7.6, y: 66 };
const TRAIL_ON = false, PROF_START = "the gate";   // no blood trail in this level

const ROUTE = [
  { sec: 1, f: 0, pts: [[7.6, 66], [10, 66.6], [12.6, 68.6], [14, 69]] },
  { sec: 2, f: 0, pts: [[14, 69], [18, 66], [23.6, 63], [23.6, 56], [23.6, 49], [26, 46], [29.6, 42], [30, 29.6], [32, 29.6], [37, 30], [37.6, 36], [41, 44], [44, 52]] },
  { sec: 3, f: 0, pts: [[44, 52], [50, 51.4], [56, 51.4], [56, 60], [72, 60], [88, 60.4], [88, 51], [78, 51], [78, 41], [73, 39], [73, 36]] },
  { sec: 4, f: 0, pts: [[73, 36], [73, 31], [80, 30], [86, 30], [87, 10], [95, 9], [100, 6.9], [104.2, 6.9]] },
  { sec: 4, f: 1, pts: [[104.2, 6.9], [106, 6.6], [112, 10], [106, 6.6], [104.2, 6.9]] },
  { sec: 4, f: 0, pts: [[104.2, 6.9], [100, 6.9], [103, 12], [110, 20], [118, 17], [124, 17]] },
  { sec: 5, f: 0, pts: [[124, 17], [128, 20], [132, 26], [144, 25.8], [136, 22], [136.4, 13.2], [128, 30], [126, 40], [125, 44]] },
  { sec: 6, f: 0, pts: [[124, 44], [122, 44], [118, 52], [121, 62], [122, 67], [118, 72], [120, 82], [117, 90], [114, 90], [104, 92], [92, 90], [80, 93], [70, 91], [64, 95], [64, 96]] },
  { sec: 7, f: 0, pts: [[64, 96], [64, 98], [70, 100], [78, 102.6], [90, 100], [104.6, 103], [104.6, 104], [103, 108], [97, 110.6], [96, 110.6]] },
  { sec: 8, f: 0, pts: [[96, 110.6], [88, 116], [80, 124], [70, 130], [62, 132], [56, 126], [54, 120], [60, 112.6]] },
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
const CELL = 0.25, GX0 = -10, GY0 = -2, GX1 = 196, GY1 = 140, SOLID = 99, VOIDH = -1;
const NX = Math.round((GX1 - GX0) / CELL), NY = Math.round((GY1 - GY0) / CELL);
function rasterSheet(f) {
  const H = new Float32Array(NX * NY).fill(f === 0 ? VOIDH : SOLID), sec = new Uint8Array(NX * NY);
  const rect = (x0, y0, x1, y1, h, s) => {
    const i0 = Math.max(0, Math.round((x0 - GX0) / CELL)), i1 = Math.min(NX, Math.round((x1 - GX0) / CELL));
    const j0 = Math.max(0, Math.round((y0 - GY0) / CELL)), j1 = Math.min(NY, Math.round((y1 - GY0) / CELL));
    for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) { H[j * NX + i] = h; sec[j * NX + i] = s; }
  };
  const areas = AREAS.filter(a => a.f === f);
  for (const a of areas) rect(a.x0, a.y0, a.x1, a.y1, a.kind === "void" ? VOIDH : a.h, a.kind === "void" || a.kind === "off" ? 0 : a.sec);
  for (const st of STAIRS.filter(s => s.f === f && f === 0)) rect(...st.r, st.h, st.sec);
  const W = 0.25;
  for (const a of areas.filter(a => a.kind === "room")) {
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
  for (const b of BARRIERS.filter(b => b.f === f && b.k !== "grille" && b.k !== "fence")) rect(Math.min(b.a[0], b.b[0]) - 0.15, Math.min(b.a[1], b.b[1]) - 0.15, Math.max(b.a[0], b.b[0]) + 0.15, Math.max(b.a[1], b.b[1]) + 0.15, SOLID, 0);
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
    if (k < 0 || !sec[k] || H[k] >= SOLID || H[k] < 0) continue;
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
        const q = cellAt(f, nx, ny), top = H[q] < 0 ? -5 : H[q];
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
const SIGHTUP = longestSightlines(1);
for (const f of [0]) { const b = longestSightlines(f); for (const s in b) { const o = SIGHT[s] || (SIGHT[s] = { same: { len: 0 }, down: { len: 0 }, view: { len: 0 } }); for (const k of ["same", "down", "view"]) if (b[s][k].len > o[k].len) o[k] = b[s][k]; } }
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
const OVERHEARD = resolveOverheard(["F3","F6","F10","F12"].map(fight => ({ fight })), FIGHTS,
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
  for (const a of areas.filter(a => a.kind === "room")) for (const [x0, y0, x1, y1] of wallSegments(a, f)) s += `<line x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}" class="wallx"/>`;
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
const fightSame = Math.max(...Object.entries(SIGHT).filter(([s]) => +s >= 2).map(([, v]) => v.same.len));
const downMax = Math.max(...Object.values(SIGHT).map(v => v.down.len));
const SURV = FIGHTS.find(F => F.kind === "survive");
const upMax = s => SIGHTUP[s] ? SIGHTUP[s].same.len.toFixed(1) : "—";

const ORDER = [
  [1, "C1, alone", []], [2, "north, then east", ["F1", "F2", "F3"]], [3, "west to north, on the ground", ["F4", "F5"]],
  [4, "the racking, the office", ["F6", "F7", "F8"]], [5, "2 loads, C2", ["F9"]], [6, "back over the yard, on top", ["F10"]],
  [7, "over the wall", ["F11", "F12"]], [8, "hold out, C3, the boss, C4", ["F13", "F14"]],
];
const orderList = `<ol class="order">${ORDER.map(([id, how, fl]) => {
  const S = SECTIONS.find(S => S.id === id), foes = FIGHTS.filter(F => fl.includes(F.id)).reduce((n, F) => n + F.start + F.wave, 0);
  return `<li><b>${id}</b> ${esc(S.name)} <span class="small">(${esc(S.ground)}) · ${esc(how)}${fl.length ? ` · ${fl.join(" ")} (${foes}${fl.includes(SURV.id) ? " + 3–4 min" : ""})` : ""}</span></li>`;
}).join("")}</ol>`;
const overview = plan(0, [-10, -6, 196, 152], { id: "o", t: 1.5, connectors: true, sections: true, sight: SECTIONS.map(S => S.id), route: true,
  aria: "Top-down plan of the pier: the gate and the storage sheds in the west, the trafficking warehouse in the north, the container yard in the middle, the cargo berth on the quay, the boss's yard and warehouse in the south" });
const upA = plan(1, [96, 1, 30, 18], { id: "ua", t: 0.55, cls: "plan-s", connectors: false, sections: false, sight: [4], aria: "The trafficking warehouse's mezzanine office at +3.5 m" });
const upB = plan(1, [42, 101, 74, 42], { id: "ub", t: 0.9, cls: "plan-s", connectors: false, sections: false, sight: [8], aria: "The boss's warehouse at +4.5 m: his office, the landing and the two catwalks over the floor" });

const sectionRows = SECTIONS.map(S => {
  const ids = list => list.filter(x => x.sec === S.id).map(x => x.id).join(", ") || "—";
  const outs = CONNECTORS.filter(c => c.from === S.id);
  return `<tr><td>${S.id}</td><td><b>${esc(S.name)}</b><br><span class="small">${esc(S.what)}</span></td><td>${esc(S.ground)}</td><td class="nw">${S.mins[0]}–${S.mins[1]}</td><td class="nw">${S.route_m}</td><td>${ids(FIGHTS)}</td><td>${ids(CHECKPOINTS)}</td><td>${outs.length ? outs.map(o => esc(o.note)).join("<br>") : "the end (C4)"}</td><td class="nw">${sRow(S.id, "same")}</td><td class="nw">${sRow(S.id, "down")}</td></tr>`;
}).join("");
const fightRows = FIGHTS.map(F => `<tr><td>${F.id}</td><td>${F.sec} · ${esc(F.room)}${F.kind === "survive" ? ' <span class="tag">survival</span>' : ""}</td><td>${F.kind === "survive" ? `hold out ${F.secs[0] / 60}–${F.secs[1] / 60} min, ${F.max} at once; ${F.start} there when it starts<br><span class="small">${F.waves.map((w, k) => `${k + 1}: ${esc(w.from)}`).join("<br>")}</span>` : `${F.start}${F.wave ? ` + ${F.wave} (${F.max} at once)` : ""}`}${F.foes.some(e => e[2] === "c") ? `<br><span class="small">${F.foes.filter(e => e[2] === "c").length} crouched</span>` : ""}</td><td>${esc(F.trigger)}</td><td class="small">${esc(F.note)}</td></tr>`).join("");
const cutRows = CUTS.map(c => `<tr><td>${c.id}</td><td>${c.sec}</td><td>${esc(c.at)}</td><td class="small">${esc(c.shows)} <span class="src${c.src === "scenario" ? "" : " sug"}">${c.src}</span></td></tr>`).join("");
const inspRows = INSPECTS.map(i => `<tr><td>${i.id}</td><td>${i.sec}</td><td><b>${esc(i.name)}</b>${i.req ? ' <span class="tag">needed</span>' : ""}</td><td class="small">${i.what ? esc(i.what) + (i.src === "scenario" ? ' <span class="src">scenario</span>' : "") : ""}${i.sug ? `${i.what ? "<br>" : ""}<i>${esc(i.sug)}</i> <span class="src sug">suggestion</span>` : ""}</td><td class="small">${esc(i.does) || "—"}</td></tr>`).join("");
const travRows = [...LADDERS.map(l => `<tr><td>${l.id}</td><td>${l.sec}</td><td>ladder ${hName(l.from)} ↔ ${hName(l.to)}</td><td class="small">${esc(l.label)}</td></tr>`),
  ...DROPS.map(d => `<tr><td>${d.id}</td><td>${d.sec}</td><td>drop ${hName(d.from)} → ${hName(d.to)}</td><td class="small">one way: it can't be climbed back</td></tr>`),
  ...STAIRS.map(s => `<tr><td>stair</td><td>${s.sec}</td><td>${hName(s.h)} ↔ ${hName(s.h + s.rise)}</td><td class="small">${esc(s.label)}</td></tr>`)].join("");

const json = {
  name: "Mission 5: the pier warehouses", drafted: "2026-11-28",
  guides: "Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is followed.",
  time_model: { walk_m_s: WALK_MS, s_per_gunman: GUN_S, s_per_inspect: INSP_S, s_per_cutscene: CUT_S, survival_s: SURV.secs, route_m: routeAll, minutes: mins },
  route: ROUTE, order_played: ORDER.map(([id, how]) => `${id} (${how})`),
  units: "m, x east, y south, from the NW corner; h = the height of the floor walked", container_m: { l: 12.2, w: 2.44, h: CTR },
  sheets: { 0: "the ground and the stack tops", 1: "the warehouses' upper floors" }, storey_m: STOREY,
  sections: SECTIONS.map(({ label, secs, ...S }) => S), connectors: CONNECTORS, streaming: STREAM_NOTE,
  areas: AREAS, openings: OPENINGS, barriers: BARRIERS, stairs: STAIRS, ladders: LADDERS, drops: DROPS, cover: COVER,
  arms: ARMS, fights: FIGHTS.map(({ _d, ...F }) => F), inspects: INSPECTS, overheard: OVERHEARD, cutscenes: CUTS, checkpoints: CHECKPOINTS,
  pickups: PICKUPS, civilians: CIVILIANS, start: START,
  sightlines_measured: Object.fromEntries(Object.entries(SIGHT).map(([s, v]) => [s, Object.fromEntries(["same", "down"].filter(k => v[k].len).map(k => [k, { len: r2(v[k].len), sheet: v[k].f, from_h: v[k].h, a: v[k].a.map(r2), b: v[k].b.map(r2) }]))])),
};
fs.writeFileSync(OUT_JSON, JSON.stringify(json, null, 1));

const legend = `<div class="legend">
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="blk"/></svg>Not walked: a container stack (darker = higher), the buildings round it</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="lane"/></svg>Open ground, a stack's top</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="room-f"/><path d="M0 .1H2" class="wallx"/></svg>Inside, wall</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" fill="url(#hatchL)"/></svg>No floor: the harbour, the air under a catwalk</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="plank"/></svg>Catwalk, landing</span>
  <span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="fence"/></svg>Fence, see-through</span>
  <span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="gate"/></svg>Shut door</span>
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="drop"/></svg>Drop, one way (↓ m)</span>
  <span><svg viewBox="-1 -1 2 2"><rect x="-.5" y="-.5" width="1" height="1" class="lad"/><path d="M-.5 -.17H.5M-.5 .17H.5" class="ladr"/></svg>Ladder (↑ m)</span>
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
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="sight"/></svg>Longest sightline on one level</span>
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="sight dn"/></svg>… looking down</span>
</div>`;

const html = `<title>Pier Warehouses Linear Layout</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Text:wght@500;700;800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600&display=swap">
<!-- Generated by Tools/LevelGen/layout_linear_pier.mjs. Edit the script, not this file. -->
<style>
${STYLE}
${OH_CSS}
</style>
<svg width="0" height="0" style="position:absolute"><defs><pattern id="hatchL" width=".5" height=".5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2=".5" class="hl"/></pattern></defs></svg>

<div class="wrap">
  <header>
    <div class="eyebrow">ProjectBopis · level layout · linear story level · mission 5 · the pier warehouses · end of act I · draft 2026-11-28</div>
    <h1>Pier Warehouses Linear Layout</h1>
    <p class="lede">Mission 5 from your campaign breakdown, as <b>${SECTIONS.length} streamed sections</b> on one pier. He comes in <b>alone at the west gate</b> (C1), through <b>the storage sheds</b>, across <b>the container yard</b> on the ground, and through <b>the trafficking warehouse</b>, its racking and its office. On <b>the cargo berth</b> he finds what "2 loads" meant: two container slots, <b>one empty</b> (I2), one container still there. He opens it, and the people walk out to his backup (C2); he doesn't take them. <b>The customs fence closes the quay</b>, so the way to the second warehouse is <b>back over the yard on top of the containers</b>, looking down at the lanes he fought through: the level's loop, the yard met a second time from a new side and height. Then over <b>the boss's yard wall</b>, through his front office, onto <b>his warehouse floor</b> for <b>${SURV.secs[0] / 60}–${SURV.secs[1] / 60} minutes of holding out</b> (F13), until the boss comes down (C3, F14). At the body, <b>the woman, the can, the empty gun</b> (C4): the end of Act I. <b>Longest sightline in a fight: ${fightSame.toFixed(1)} m</b>; looking down from the stacks ${downMax.toFixed(1)} m (1.2 m-wide line; a higher stack blocks a lower view). <b>Gunmen and pickups are rough guides; the layout is what gets built.</b></p>
    <div class="stats">
      <div><b>${mins[0]}–${mins[1]} min</b><span>estimated, first play</span></div>
      <div><b>${routeAll} m</b><span>walked</span></div>
      <div><b>${SECTIONS.length}</b><span>sections</span></div>
      <div><b>${FIGHTS.length}</b><span>fights, 1 survival</span></div>
      <div><b>${totalFoes}</b><span>gunmen, plus the survival's</span></div>
      <div><b>${INSPECTS.length}</b><span>inspects, ${needed} needed</span></div>
      <div><b>${CUTS.length}</b><span>cutscenes</span></div>
      <div><b>${CHECKPOINTS.length}</b><span>checkpoints</span></div>
    </div>
  </header>

  <div class="sheet">
    <div class="sheet-head"><h2>Plan · the pier</h2><span class="meta">metres from the NW corner (x east, y south) · grid 1.5 m, heavy line every 6 m · north up · containers 12.2 × 2.44 m, 2.6 m a container · scrolls sideways</span></div>
    ${legend}
    <div class="scroll">${overview}</div>
    <div class="pad"><p class="note">The container stacks are drawn by height: one high (2.6 m) lighter, two high (5.2 m) darker. On the ground they're walls; on top, the row along the yard's east side and the row along its south are walked (section 6). The warehouses' upper floors are on the sheets below.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>In, across, through, back over, down</h2><span class="meta">the height he's at, along the route walked · sections at the top · fights in red, cutscenes in purple</span></div>
    <div class="pad">
      <figure><figcaption>The height walked</figcaption>${profileSvg}</figure>
      <div class="grid2">
        <div><h3>The order played</h3>${orderList}<p class="note" style="margin-top:8px">${mins[0]}–${mins[1]} min · ${routeAll} m walked · ${FIGHTS.length} fights · ${totalFoes} gunmen plus F13's</p></div>
        <div class="pad" style="padding:0;align-content:start">
          <p class="note"><b>The yard twice.</b> The container yard is the level's mid room (your loop rule). He crosses it on the ground first, west to north, in the lanes. After the rescue he comes back over it from the east, on top of the stacks, and fights the men in the lanes he walked from above: a new side and a new height, not a reverse run.</p>
          <p class="note"><b>Why over the top.</b> The quay south of the berth is the customs zone, behind a fence; the yard's own fence closes its east side. The two-high row along the east side has a ladder on the quay face, so the stacks are the only way to the boss's warehouse, and the drops off them are one way.</p>
          <p class="note"><b>The rescue is a cutscene</b> (as Mission 2's civilians): the people walk out to the berth's gate and his backup. Nobody to escort, as the scenario has it.</p>
          <p class="note"><b>The survival is a timer.</b> ${SURV.secs[0] / 60}–${SURV.secs[1] / 60} minutes on the boss's warehouse floor, his men in at every door and along the catwalks, ${SURV.max} at most up; then he comes down himself. It's the act's climax, so the floor is the biggest room in the level and the cover is spread for moving, not holding one spot.</p>
        </div>
      </div>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>The floors above</h2><span class="meta">the trafficking warehouse's office (+3.5) · the boss's office and catwalks (+4.5) · hatched = the floor below · longest up here: the office ${upMax(4)} m, catwalk to catwalk across the boss's floor ${upMax(8)} m</span></div>
    <div class="pad grid2">
      <figure><figcaption>The trafficking warehouse · the office (F8, I1)</figcaption>${upA}</figure>
      <figure><figcaption>The boss's warehouse · his office, the catwalks (F13's gunmen fire down from them)</figcaption>${upB}</figure>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Sections + streaming</h2><span class="meta">one persistent map, sections as tags until streaming is built (as Lvl_01_Slum)</span></div>
    <div class="pad">
      <p class="note"><b>Streaming:</b> ${esc(STREAM_NOTE)} A death reloads from the last checkpoint.</p>
      <div class="tw"><table><tr><th>#</th><th>Section</th><th>Height</th><th>Min</th><th>Route m</th><th>Fights</th><th>Checkpoints</th><th>Ways out</th><th>Sightline, one level</th><th>Looking down</th></tr>${sectionRows}</table></div>
      <p class="note"><b>The minutes are Mission 1's rough model:</b> the route walked at ${WALK_MS} m/s (${routeAll} m), ${GUN_S[0]}–${GUN_S[1]} s a gunman, ${INSP_S[0]}–${INSP_S[1]} s an inspect, ${CUT_S[0]}–${CUT_S[1]} s a cutscene, F13's ${SURV.secs[0]}–${SURV.secs[1]} s as it stands, and 30–60 s more for the boss, first play, no deaths.</p>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Ladders, drops, stairs</h2><span class="meta">every way between two heights</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>What</th><th>Note</th></tr>${travRows}</table></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Fights</h2><span class="meta">${totalFoes} gunmen and F13's · never more than 6 up at once · arms ${esc(ARMS)}</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Where</th><th>Gunmen</th><th>Starts on</th><th>Notes</th></tr>${fightRows}</table>
    <p class="note"><b>Rough guides (your call, 2026-11-12):</b> where the gunmen stand, how many and the pickups are starting points. The buildings, the stacks, the fences and the ways between them are what gets built.</p></div>
  </div>

${overheardSheet(OVERHEARD)}
  <div class="sheet">
    <div class="sheet-head"><h2>Cutscenes</h2><span class="meta">on a trigger (plan 53) · <span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Fires at</th><th>Shows</th></tr>${cutRows}</table>
    <p class="note">C2 and C3 each have a checkpoint just before them (CP10, CP16). C4 ends the level from its After list. The C2 arrow is the people walking out.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Inspects · story beats</h2><span class="meta"><span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine, yours to replace</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Inspect</th><th>What's there</th><th>Does</th></tr>${inspRows}</table></div>
  </div>

  <div class="lists">
    <section>
      <h2>The generator has to learn</h2>
      <ol>
        <li><b>Warehouse shells:</b> steel frame and corrugated walls and roof, roll-up doors, the inside lit and dark by turns.</li>
        <li><b>Racking in rows</b> with a gap at alternate ends, and the stock on it.</li>
        <li><b>Mezzanine offices</b> on steel posts, up a steel stair; catwalks along the walls.</li>
        <li><b>Container stacks</b> one and two high (a third here and there), in rows with lanes, walkable on top along two rows; containers on chassis; one container that opens, with people inside (for C2).</li>
        <li><b>The quay:</b> its edge, bollards, fenders, the water; a reach stacker; site cabins.</li>
        <li><b>Fences:</b> chain-link with a gate, the customs fence, the yard walls.</li>
        <li><b>Storage:</b> sheds, pallets, sacks, drums, crates, a box truck, forklifts, a prime mover.</li>
        <li><b>The boss's warehouse:</b> crate stacks, a container inside, his car, his office (desk, sofa, safe).</li>
      </ol>
    </section>
    <section>
      <h2>New gameplay it needs</h2>
      <ul>
        <li><b>A survival encounter on a timer</b> (F13): waves until the time runs out, then a cutscene. Room and wave encounters exist; a timed one doesn't.</li>
        <li><b>A boss</b> (F14): one gunman who takes more killing, or fights differently. Yours to define.</li>
        <li><b>Ladders and one-way drops</b> (shared with Mission 4).</li>
        <li><b>Gunmen on catwalks</b> firing down onto a floor, and on stack tops.</li>
        <li><b>Doors that open for a wave</b> (the quay door, the side door), shut before it.</li>
        <li>A level that ends on a cutscene (C4).</li>
      </ul>
      <h3 style="margin-top:12px">Layout calls I made</h3>
      <ul>
        <li>Both warehouses on one pier, the yard between them, so the second is reached by going back over the first's ground.</li>
        <li>The customs fence, so the stacks are the way: the loop and the climb.</li>
        <li>The office upstairs in the first warehouse, where the board or the papers would be (I1, a suggestion).</li>
        <li>The empty slot as a needed inspect: the scenario's discovery of "2 loads".</li>
        <li>The people leave by the berth's gate in C2, toward the port road and his backup.</li>
        <li>The boss's office looks down on the survival floor; he comes down its stair.</li>
      </ul>
    </section>
    <section class="owned">
      <h2>Open — yours to call</h2>
      <ul>
        <li><b>Settled:</b> the level is <code>Lvl_05_Pier</code> (your call, 2026-11-29: "for all the levels Name them Lvl_01_LevelName").</li>
        <li>Time of day: straight after Mission 4, at night, or later.</li>
        <li>The boss: who, and how he fights (F14).</li>
        <li>How long F13 runs: 3 or 4 minutes, or something between.</li>
        <li>The rescue: how many people, and whether any of it is seen beyond C2.</li>
        <li>Where his backup arrives (sirens at the gate is my suggestion).</li>
        <li>What I1 and I3 show; what he sees at the empty slot (I2).</li>
        <li>Where the woman hides before C4 (behind the crates by the body is my suggestion).</li>
      </ul>
    </section>
  </div>
  <p class="note">Build data: <code>Design Document/Linear_Pier_Layout.json</code> (areas with heights, openings, fences and doors, stairs, the ladder, drops, cover, fights, inspects, cutscenes, checkpoints, the route, measured sightlines). Drawing, JSON and measurements all come from <code>Tools/LevelGen/layout_linear_pier.mjs</code>.</p>
</div>
`;
fs.writeFileSync(OUT_HTML, html);
console.log("sightlines:\n  " + Object.entries(SIGHT).map(([s, v]) => `S${s} view ${v.view.len.toFixed(1)} | same ${v.same.len.toFixed(1)}m @${v.same.h} (${(v.same.a || []).map(r2)} -> ${(v.same.b || []).map(r2)}) | down ${v.down.len.toFixed(1)}m @${v.down.h} (${(v.down.a || []).map(r2)} -> ${(v.down.b || []).map(r2)})`).join("\n  "));
console.log("sections:", SECTIONS.map(S => `S${S.id} ${S.route_m}m ${S.mins[0]}-${S.mins[1]}min`).join(", "));
console.log("secs:", secsAll.map(Math.round), "foes:", totalFoes, " mins:", mins, " route m:", routeAll, " html bytes:", html.length);
