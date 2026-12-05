// Paper layout for Mission 11, the palengke / public market (the user's campaign breakdown, 2026-11-28; lore LEVEL SCENARIO —
// MISSION 11). Act III, chapter 1. Level: Lvl_11_Palengke.
//   node Tools/LevelGen/layout_linear_palengke.mjs
// writes Design Document/Linear_Palengke_Layout.html and .json.
// Forked from layout_linear_hotel.mjs (Mission 8): the same raster with its horizon test, the profile and the checks. Metres
// from the NW corner, x east, y south. Two sheets: 0 the ground (the street, the market floor, the lanes), 1 the upper floor (+4.5).
// The scenario's shape: a message from a woman; the palengke; the reunion and the undercover reveal; armed criminals interrupt;
// the two fight together for the first time, a running fight through stalls, covered aisles, storage and service lanes; away in a
// vehicle. Isa is a working name (lore). The lead is "he" (Claude-Rules §7). Gunmen and pickups are rough guides (2026-11-12).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_Palengke_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_Palengke_Layout.json");

const STOREY = 4.5, SHEETS = [0, 1], FH = f => +(f * STOREY).toFixed(2);
const fName = f => (f === 0 ? "ground" : `upper floor, +${FH(f)}`);
const hName = h => (h === 0 ? "ground" : h < 0 ? `${h}` : `+${String(+h.toFixed(1)).replace(/\.0$/, "")}`);
const TINT = [100, 101];
const PROF = { h0: -1, scale: 5, lines: [0, 4.5], vy: 64 };
const BLD = [0, 0, 0, 0];

const SECTIONS = [
  { id: 1, name: "The street, the market", ground: "ground", kind: "cutscene, no fight",
    what: "The jeepney stop on the street outside, in through the wet section's front, up its stair (C1).",
    label: { 0: [1, 79.4] } },
  { id: 2, name: "The gallery, the carinderias", ground: "upper floor", kind: "cutscenes + fight",
    what: "The gallery over the wet section, the eateries upstairs: counters, tables, a TV. Isa is waiting (C2). They're found (C3). Together (F1).",
    label: { 1: [17, 20.6] } },
  { id: 3, name: "The dry goods upstairs", ground: "upper floor", kind: "fight",
    what: "Rice sacks stacked high, racks of clothes, the back stair down.",
    label: { 1: [51, 43.6] } },
  { id: 4, name: "The vegetables, the dry goods", ground: "ground", kind: "fight",
    what: "The ground floor's dry side: vegetable stalls in staggered rows, baskets, sacks.",
    label: { 0: [51, 20.6] } },
  { id: 5, name: "The storage rooms", ground: "ground", kind: "fight",
    what: "Behind the stalls: rice storage, crates, the ice room.",
    label: { 0: [80.6, 44.6] } },
  { id: 6, name: "The service lane", ground: "ground", kind: "fights",
    what: "Behind the market: delivery trucks, the garbage skip, ice blocks, the men's van (I1).",
    label: { 0: [40, 6.6] } },
  { id: 7, name: "The covered passage", ground: "ground", kind: "fight",
    what: "The roofed passage down the market's west side, stalls along it, a chained gate at its south end.",
    label: { 0: [-11, 30] } },
  { id: 8, name: "The wet section", ground: "ground", kind: "wave encounter",
    what: "Fish and meat stalls in staggered rows, wet concrete, tin roofs: the market's heart, from the west side this time. Waves (F8).",
    label: { 0: [14, 20.6] } },
  { id: 9, name: "The street, the car", ground: "ground", kind: "fight + the end",
    what: "Back out the front onto the street: jeepneys, tricycles, the waiting shed. Her car (C4).",
    label: { 0: [60, 79.4] } },
];
const A = (id, sec, f, kind, x0, y0, x1, y1, label = "", o = {}) => ({ id, sec, f, kind, x0, y0, x1, y1, h: FH(f), label, ...o });
const OFF = (id, f, x0, y0, x1, y1, label = "shops", h = FH(f) + 3.5) => A(id, 0, f, "off", x0, y0, x1, y1, label, { h });
const STAIR_A = [16, 58, 24, 62];   // the wet section's stair, up west to the gallery
const STAIR_B = [74, 40, 78, 48];   // the back stair, up north to the dry goods upstairs
const AREAS = [
  A("STREETw", 1, 0, "flat", 0, 64, 36, 76, "the street"), A("STREETe", 9, 0, "flat", 36, 64, 100, 76), OFF("SHOPSs", 0, 0, 76, 100, 82, "shops across the street"),
  A("WET", 8, 0, "room", 10, 22, 50, 64, "wet section"), A("DRY", 4, 0, "room", 50, 22, 80, 64, "vegetables, dry goods"),
  A("STO", 5, 0, "room", 80, 22, 96, 40, "storage"), OFF("STO2", 0, 80, 40, 100, 64, "stores"),
  A("LANE", 6, 0, "flat", 10, 10, 96, 22, "service lane"), A("PASSW", 7, 0, "flat", 0, 10, 10, 64, "covered passage"),
  OFF("BACKn", 0, 0, 2, 100, 10, "houses"), OFF("SHOPSe", 0, 96, 10, 100, 40, "shops"),
  // 1: the gallery over the wet section, the carinderias, the dry goods upstairs
  A("GALw", 2, 1, "flat", 10, 34, 16, 64, "gallery"), A("WETv", 0, 1, "void", 16, 34, 50, 64, "the wet section below"),
  A("CAR1", 2, 1, "room", 10, 22, 50, 34, "carinderias"), A("DRY1", 3, 1, "room", 50, 22, 80, 40, "dry goods upstairs"),
];
const O = (f, ax, ay, bx, by, k = "door1") => ({ f, a: [ax, ay], b: [bx, by], k });
const OPENINGS = [
  O(0, 18, 64, 24, 64, "front"), O(0, 36, 64, 42, 64, "front"), O(0, 60, 64, 66, 64, "front"),
  O(0, 10, 40, 10, 43, "wide"), O(0, 28, 22, 31, 22, "wide"), O(0, 50, 30, 50, 33, "wide"), O(0, 50, 52, 50, 55, "wide"),
  O(0, 80, 34, 80, 35.2), O(0, 88, 22, 90.4, 22, "double"), O(0, 66, 22, 69, 22, "wide"),
  O(1, 11, 34, 15, 34, "wide"), O(1, 50, 28, 50, 30.4, "double"), O(1, 74, 40, 78, 40, "stair"),
];
const BARRIERS = [
  { f: 1, a: [16, 34], b: [16, 58], k: "fence", label: "the gallery's rail" }, { f: 1, a: [16, 62], b: [16, 64], k: "fence", label: "" },
  { f: 0, a: [0, 50], b: [10, 50], k: "gate", label: "a gate across the passage, chained" },
  { f: 0, a: [96, 10], b: [96, 22], k: "gate", label: "the lane's gate" },
];
const STAIRS = [
  { f: 0, r: STAIR_A, up: "W", h: 0, rise: STOREY, sec: 1, label: "the wet section's stair, up to the gallery", dir: "up" },
  { f: 0, r: STAIR_B, up: "N", h: 0, rise: STOREY, sec: 3, label: "the back stair, down to the vegetables", dir: "down" },
];
const LADDERS = [], DROPS = [];

const C = (f, x0, y0, x1, y1, tall, label = "") => ({ f, r: [x0, y0, x1, y1], tall, label });
// stalls: tall where the back partition, the racks and the hanging goods block sight; the counters in front of them are part of it
const STALLS = [];
for (const y of [25, 39, 53]) for (const x of [13, 22, 31, 40]) STALLS.push(C(0, x, y, x + 6, y + 4, true, "stalls"));
for (const y of [32, 46]) for (const x of [16, 25, 34, 43]) STALLS.push(C(0, x, y, x + 6, y + 4, true, "stalls"));
for (const y of [32, 46]) STALLS.push(C(0, 10.25, y, 13, y + 4, true, "stalls"));
for (const y of [25, 39, 53]) for (const x of [52, 61, 70]) STALLS.push(C(0, x, y, x + (x === 70 && y === 39 ? 3 : 6), y + 4, true, "vegetable stalls"));
for (const y of [32, 46]) for (const x of [55, 64]) STALLS.push(C(0, x, y, x + 6, y + 4, true, "vegetable stalls"));
const COVER = [
  ...STALLS,
  C(0, 47.6, 29.9, 48.8, 31.1, true, "column"), C(0, 47.6, 43.9, 48.8, 45.1, true, "column"), C(0, 11.2, 36.9, 12.4, 38.1, true, "column"), C(0, 11.2, 50.9, 12.4, 52.1, true, "column"),
  C(0, 30, 58.6, 34, 60, false, "ice chests"), C(0, 26, 57.25, 28, 63.75, true, "fish stall"), C(0, 36.4, 22.25, 37.6, 23.5, true, "column"), C(0, 44, 59, 48, 61, false, "basins"),
  C(0, 55.6, 29.8, 56.8, 31, true, "column"), C(0, 76.25, 56, 78, 60, true, "sacks"), C(0, 78, 26, 79.75, 28, true, "baskets, stacked"), C(0, 76.6, 51.4, 77.8, 52.6, true, "column"), C(0, 66, 58.6, 70, 60, false, "baskets"), C(0, 54, 59, 57, 62, false, "sacks"),
  // the street
  C(0, 26, 71, 32, 73.5, true, "jeepney"), C(0, 46, 66, 48.5, 68, true, "tricycle"), C(0, 52, 70.5, 58, 73, true, "jeepney"), C(0, 62, 66.5, 68, 70, true, "jeepney"), C(0, 60, 73.5, 66, 75.75, true, "sidewalk stalls"),
  C(0, 66, 64.25, 70, 66, true, "waiting shed"), C(0, 74, 70, 76, 72, false, "cart"), C(0, 84, 70, 89, 72, true, "her car"), C(0, 8, 66, 10, 68, false, "vendor's cart"),
  C(0, 92, 65, 95, 70, true, "tricycles"), C(0, 76, 71.8, 79, 75.75, true, "tricycles"), C(0, 38, 73, 42, 75.75, false, "benches"),
  // the storage rooms
  C(0, 82, 24, 86, 30, true, "rice sacks"), C(0, 91, 24, 95.75, 28, true, "crates"), C(0, 82, 37, 87, 39.75, false, "crates"), C(0, 92, 32, 95.75, 39.75, true, "ice room"),
  C(0, 86.6, 31, 89, 33, false, "scale"),
  // the service lane
  C(0, 86, 10.25, 90, 16.5, true, "delivery truck"), C(0, 76, 15.5, 79, 21.75, true, "garbage skip"), C(0, 64, 10.25, 69, 16.5, true, "delivery truck"),
  C(0, 54, 15.5, 57, 21.75, true, "ice blocks"), C(0, 42, 10.25, 47, 16.5, true, "the men's van"), C(0, 31, 15.5, 34, 21.75, true, "crates"),
  C(0, 20, 10.25, 24, 16.5, true, "jeepney, broken down"), C(0, 14, 20, 17, 21.75, false, "drums"),
  // the covered passage
  C(0, 0.25, 22, 3.6, 28, true, "stalls"), C(0, 6.4, 30, 9.75, 36, true, "stalls"), C(0, 0.25, 40, 3.6, 46, true, "stalls"), C(0, 6.4, 46, 9.75, 49.75, false, "crates"),
  C(0, 6.4, 13, 9.75, 15, false, "bins"), C(0, 4.4, 18.5, 6.4, 20, true, "water drums"),
  // the carinderias: cooking counters with their shelves, tables
  C(1, 18, 22.25, 26, 24, true, "cooking counters"), C(1, 34, 22.25, 42, 24, true, "cooking counters"), C(1, 22, 27, 24, 29, false, "table"),
  C(1, 30, 26.6, 32, 28.6, false, "table"), C(1, 37, 28, 39, 30, false, "table"), C(1, 44, 26.6, 46, 28.6, false, "table"), C(1, 17, 30.4, 19, 32.4, false, "table"),
  C(1, 28.6, 31.6, 33.4, 33.75, true, "counter, TV"), C(1, 46, 31, 49.75, 33.75, false, "crates"), C(1, 11.4, 23.6, 13.6, 26, false, "table"),
  // the gallery
  C(1, 10.25, 44, 12.6, 48, true, "sacks"), C(1, 13.4, 50, 15.75, 54, true, "shelves"), C(1, 21.4, 25.4, 22.6, 26.6, true, "fridge"), C(1, 29.4, 28.2, 30.6, 30.8, true, "pillar, menu board"), C(1, 39.4, 31, 40.6, 32.2, true, "pillar"), C(1, 19.4, 31.2, 20.6, 32.4, true, "pillar"), C(1, 33.8, 26.6, 35, 28.4, true, "shelf"), C(1, 39.4, 24.6, 40.6, 25.8, true, "pillar"),
  // the dry goods upstairs
  C(1, 58, 30, 62, 34, true, "rice sacks"), C(1, 64, 22.25, 66, 28, true, "clothes racks"), C(1, 70, 30, 72, 36, true, "clothes racks"), C(1, 52, 36, 55, 39.75, false, "boxes"),
  C(1, 75, 24, 79.75, 27, true, "rice sacks"), C(1, 66, 36.4, 69, 39.75, false, "bales"),
];
const ROOFS = [];

const FIGHTS = [
  { id: "F1", sec: 2, room: "The carinderias", start: 6, wave: 3, max: 6, trigger: "C3 ends", f: 1,
    foes: [[42, 29.4], [46, 25, "c"], [20, 25], [34, 29.6], [48, 29], [26, 31, "c"]], waveDoors: [[13, 34.6], [49.4, 29.2]], lab: [30, 37.2],
    note: "Together for the first time: Isa beside him from here to the car. Counters full height, tables low. Up the gallery behind them and in from the dry goods." },
  { id: "F2", sec: 3, room: "The dry goods upstairs", start: 6, wave: 2, max: 6, trigger: "through the double door", f: 1,
    foes: [[60, 26], [68, 30, "c"], [73, 26], [78, 34], [62, 38], [56, 24]], waveDoors: [[76, 39.4]], lab: [66, 42.6],
    note: "Rice sacks stacked high, racks of clothes. Two up the back stair, the way down." },
  { id: "F3", sec: 4, room: "The vegetables, the dry goods", start: 6, wave: 3, max: 6, trigger: "foot of the back stair", f: 0,
    foes: [[59, 51.5], [68, 44.5, "c"], [53, 37.5], [62, 30.5], [74, 30.5, "c"], [72, 58]], waveDoors: [[50.6, 53.5], [67.5, 22.6]], lab: [64, 66.6],
    note: "Staggered rows: a man in the next aisle is out of sight until a cross aisle. In from the wet section and the lane." },
  { id: "F4", sec: 5, room: "The storage rooms", start: 4, wave: 2, max: 4, trigger: "the storage door", f: 0,
    foes: [[88.6, 36], [84, 33, "c"], [94, 30], [90, 24.4]], waveDoors: [[89.2, 22.6]], lab: [88, 42.6],
    note: "Sacks, crates and the ice room, close. Two in from the lane." },
  { id: "F5", sec: 6, room: "The service lane, east", start: 6, wave: 2, max: 6, trigger: "out into the lane", f: 0,
    foes: [[80, 13], [70, 19, "c"], [60, 15], [92, 17], [72, 11.6], [58, 20.4, "c"]], waveDoors: [[95.4, 16]], lab: [82, 6.6],
    note: "Trucks, the skip and the ice blocks staggered along twelve metres of lane. Two over the lane's gate behind them." },
  { id: "F6", sec: 6, room: "The service lane, west", start: 5, wave: 2, max: 5, trigger: "past the ice blocks", f: 0,
    foes: [[36, 16], [26, 19.6, "c"], [18, 13], [12, 20], [28, 12]], waveDoors: [[29.5, 22.6]], lab: [24, 6.6],
    note: "The men's van (I1), the crates, a broken-down jeepney. Two out of the wet section's back door." },
  { id: "F7", sec: 7, room: "The covered passage", start: 5, wave: 2, max: 5, trigger: "round the corner", f: 0,
    foes: [[5, 26], [2, 34, "c"], [8, 40], [4, 48], [7, 44]], waveDoors: [[5, 50.6]], lab: [-6, 42],
    note: "Ten metres wide under a roof, stalls along the walls. Two over the chained gate. The way on is into the wet section." },
  { id: "F8", sec: 8, room: "The wet section, from the west", kind: "waves", start: 6, wave: 12, max: 6, killTo: 18, trigger: "through the side door", f: 0,
    waves: [{ n: 6, from: "among the stalls" }, { n: 6, from: "in from the street through the front" }, { n: 6, from: "along the gallery above and down its stair" }],
    opens: "the front, to the street",
    foes: [[20.5, 37.5], [32.5, 44.5, "c"], [38.5, 30.5], [26.5, 51.5], [44.5, 37.5], [47, 55, "c"]], waveDoors: [[21, 63.4], [39, 63.4], [24.6, 60]], lab: [30, 67],
    note: "The market's heart, the third time: walked in from the street, looked down on from the gallery, and now fought through from the west. Kill 18, at most 6 up." },
  { id: "F9", sec: 9, room: "The street", start: 6, wave: 2, max: 6, trigger: "out of the front", f: 0,
    foes: [[52, 68.6], [62, 70, "c"], [72, 67], [80, 74], [90, 72.6], [64, 72.4]], waveDoors: [[99.4, 70]], lab: [62, 79.4],
    note: "Jeepneys, tricycles, the waiting shed: to her car at the end. Two more coming up the street." },
];
const INSPECTS = [
  { id: "I1", f: 0, x: 44.5, y: 17.2, sec: 6, name: "The men's van", req: false,
    src: "suggestion", what: "", sug: "Her photograph on the dashboard, and the market's name: someone sold her out.", does: "" },
];
const CUTS = [
  { id: "C1", f: 0, x: 4, y: 69, sec: 1, at: "the level's start", src: "scenario",
    shows: "Jun-Jun's message (\"She said next time, learn to count your bullets\") brings him to the palengke, in pain, looking over his shoulder. In through the wet section to the stair.",
    path: [[0, 70], [6, 70]] },
  { id: "C2", f: 1, x: 30, y: 27.6, sec: 2, at: "at her table in the carinderias", src: "scenario",
    shows: "Isa. The hitman, the pier, why she left him alive; she pulled him out of the harbour. She's a police officer, undercover, her operation compromised. The two loads, and why she let them go. Neither gives in.",
    path: [] },
  { id: "C3", f: 1, x: 36, y: 30.6, sec: 2, at: "after the talk", src: "scenario",
    shows: "Armed men up the stair and through the dry goods: her cover is gone and he's a target too. F1 starts as it ends.",
    path: [[13, 40], [13, 35]] },
  { id: "C4", f: 0, x: 86.4, y: 68.4, sec: 9, at: "her car", src: "scenario",
    shows: "Away in her car. \"Why did you call on me? Infatuated?\" \"Desperate.\" Both police, both outside the law now. Salcedo's findings by a safe channel (provisional); the lead to the weapons operation. The level ends.",
    path: [[89, 71], [99, 71]] },
];
const CUT_S = [5, 12];
const CHECKPOINTS = [
  { id: "CP1", f: 0, x: 12, y: 69, sec: 1, at: "level start (after C1)" },
  { id: "CP2", f: 1, x: 13, y: 30, sec: 2, at: "the carinderias, after C3 (Checkpoint Before F1)" },
  { id: "CP3", f: 1, x: 52, y: 29.2, sec: 3, at: "the dry goods, F1 done" },
  { id: "CP4", f: 0, x: 76, y: 49.6, sec: 4, at: "foot of the back stair, F2 done" },
  { id: "CP5", f: 0, x: 81.6, y: 34.6, sec: 5, at: "the storage door, F3 done" },
  { id: "CP6", f: 0, x: 89.2, y: 20.6, sec: 6, at: "the lane, F4 done" },
  { id: "CP7", f: 0, x: 50, y: 19, sec: 6, at: "the lane, F5 done" },
  { id: "CP8", f: 0, x: 8, y: 20, sec: 7, at: "the passage, F6 done" },
  { id: "CP9", f: 0, x: 8.6, y: 41.5, sec: 8, at: "the side door, F7 done (Checkpoint Before F8)" },
  { id: "CP10", f: 0, x: 39, y: 66.4, sec: 9, at: "the front, F8 done" },
];
const PICKUPS = [
  { f: 1, x: 11, y: 33, label: "first aid" }, { f: 1, x: 49, y: 23, label: "first aid" }, { f: 1, x: 79, y: 38.6, label: "first aid" },
  { f: 0, x: 79, y: 49, label: "first aid" }, { f: 0, x: 51, y: 23, label: "first aid" }, { f: 0, x: 95, y: 30.6, label: "first aid" },
  { f: 0, x: 94, y: 21, label: "first aid" }, { f: 0, x: 48, y: 15.6, label: "first aid" }, { f: 0, x: 1, y: 12, label: "first aid" },
  { f: 0, x: 11, y: 44, label: "first aid" }, { f: 0, x: 49, y: 62.6, label: "first aid" },
];
const ARMS = "not set yet: The Criminal's men (pistols and SMGs fit a crowded market); Isa armed beside him";
const CIVILIANS = [];
const CONNECTORS = [
  { from: 1, to: 2, f: 0, a: [16, 58], b: [16, 62], note: "the stair up to the gallery" },
  { from: 2, to: 3, f: 1, a: [50, 28], b: [50, 30.4], note: "the double door to the dry goods" },
  { from: 3, to: 4, f: 0, a: [74, 40], b: [78, 40], note: "the back stair down" },
  { from: 4, to: 5, f: 0, a: [80, 34], b: [80, 35.2], note: "the storage door" },
  { from: 5, to: 6, f: 0, a: [88, 22], b: [90.4, 22], note: "out to the lane" },
  { from: 6, to: 7, f: 0, a: [10, 10], b: [10, 22], note: "round into the covered passage" },
  { from: 7, to: 8, f: 0, a: [10, 40], b: [10, 43], note: "the wet section's side door" },
  { from: 8, to: 9, f: 0, a: [36, 64], b: [42, 64], note: "out the front" },
];
const STREAM_NOTE = "A ring round the market: up from the street (1, 2), across the upper floor (3), down through the dry side and its storage (4, 5), back along the lane behind (6) and the passage down its west side (7), through the wet section (8) and out onto the street again (9). "
  + "The wet section is loaded for 1, 2 (seen from the gallery) and 8.";
const START = { f: 0, x: 4, y: 70 };
const TRAIL_ON = false, PROF_START = "the street";

const ROUTE = [
  { sec: 1, f: 0, pts: [[4, 70], [21, 69], [21, 64], [25, 62.6], [25, 60], [24, 60], [16, 60]] },
  { sec: 2, f: 1, pts: [[15.6, 60], [12, 57], [12, 49], [14.2, 47], [14.2, 35], [13, 33], [20, 29], [30, 25.4], [36, 25.8], [42, 27.6], [48, 26], [50, 29.2]] },
  { sec: 3, f: 1, pts: [[50, 29.2], [56, 29.2], [56, 35.4], [70, 37], [74, 38.6], [76, 39.6], [76, 40]] },
  { sec: 4, f: 0, pts: [[76, 40], [76, 48], [76, 49], [73.6, 51.5], [62.5, 51.5], [62.5, 44.5], [51, 44.5], [51, 37.5], [62.5, 37.5], [62.5, 30.5], [78, 30.5], [78, 34.6], [80, 34.6]] },
  { sec: 5, f: 0, pts: [[80, 34.6], [84, 34.6], [88, 31], [89.2, 24], [89.2, 22]] },
  { sec: 6, f: 0, pts: [[89.2, 22], [89.2, 19], [83, 19], [80, 13], [72, 13], [70, 19], [62, 19], [59, 13], [52, 13], [49, 19], [40, 19], [37, 13], [29, 13], [26, 19], [18, 19], [12, 16], [10, 16]] },
  { sec: 7, f: 0, pts: [[10, 16], [8, 18], [8, 28], [5, 29], [5, 38.6], [5, 41.5], [10, 41.5]] },
  { sec: 8, f: 0, pts: [[10, 41.5], [11.5, 41.5], [11.5, 44.5], [23.5, 44.5], [23.5, 51.5], [38.5, 51.5], [38.5, 63], [39, 64]] },
  { sec: 9, f: 0, pts: [[39, 64], [39, 67], [50, 69.6], [58, 69.6], [61.5, 71.6], [70, 71.4], [80, 69.2], [82.6, 68.6]] },
];

const META = {
  mission: 11, subject: "the palengke / public market", act: "act III, chapter 1", level: "Lvl_11_Palengke",
  script: "layout_linear_palengke.mjs", out: "Linear_Palengke_Layout", h1: "Palengke Linear Layout",
  lede: "Mission 11 from your campaign breakdown: Jun-Jun's message brings him to <b>a palengke</b>, and <b>Isa</b> is waiting <b>in the carinderias upstairs</b> (C1, C2). The reveal is cut short by <b>armed men</b> (C3), and the two of them <b>fight together for the first time</b>, <b>a running fight round the market</b>: the eateries (F1), <b>the dry goods upstairs</b> (F2), down to <b>the vegetables</b> and <b>the storage rooms</b> (F3, F4), back along <b>the service lane</b> behind (F5, F6, I1) and <b>the covered passage</b> (F7), through <b>the wet section</b> they first walked in by (F8, waves), and out to <b>her car</b> on the street (F9, C4).",
  floorsStat: "levels: the ground, the upper floor",
  sheetTitle: "The market", sheetMeta: "4.5 m to the upper floor · about 100 × 80 m with the street",
  vb: { 0: [-14, 0, 116, 84], 1: [8, 19, 74, 47] }, t: { 0: 0.9, 1: 0.75 },
  floors: [
    [1, "Upper floor · +4.5", "S2 the gallery and the carinderias (C2, C3, F1) · S3 the dry goods upstairs (F2)"],
    [0, "Ground", "S1 the street and in (C1) · S4 the vegetables (F3) · S5 the storage (F4) · S6 the lane (F5, F6, I1) · S7 the passage (F7) · S8 the wet section (F8) · S9 the street, the car (F9, C4)"],
  ],
  legendOpen: "Open ground (the street, the lane, the passage, the gallery)", legendOff: "Not entered (shops, stores, houses)", legendVoid: "Open to the floor below",
  legendExtra: `<span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="fence"/></svg>The gallery's rail (seen through)</span>`,
  sheetNote: "The market is one big roofed floor in two halves, wet (fish and meat) and dry (vegetables, sacks), with an upper floor of eateries and dry goods. The wet section is open to its tin roof; its gallery looks down on it over a rail. The stalls are drawn as blocks: the counters, back partitions and hanging goods block sight together, and the rows are staggered so no aisle runs straight across.",
  profTitle: "Round the market",
  order: [
    [1, "C1, in through the wet section, up its stair", []], [2, "the gallery, C2, C3, the carinderias", ["F1"]], [3, "the dry goods upstairs, the back stair down", ["F2"]],
    [4, "the vegetables", ["F3"]], [5, "the storage rooms", ["F4"]], [6, "the service lane, the van (I1)", ["F5", "F6"]],
    [7, "the covered passage", ["F7"]], [8, "the wet section from the west (waves)", ["F8"]], [9, "the street, her car, C4", ["F9"]],
  ],
  notes: [
    "<b>A running fight, not a defence (the scenario).</b> Nine sections in a ring round the market, every one a different kind of space: eateries, sacks and racks, vegetable rows, storage, the lane, a roofed passage, the wet stalls, the street.",
    "<b>The wet section three times (your loop rule).</b> Walked in from the street (no fight), looked down on from the gallery during F1, then fought through from its west side door (F8), the third side.",
    "<b>Together.</b> Isa fights beside him from F1 to the car: the first time. How she plays (an AI partner, scripted, both) is yours.",
    "<b>No walk-around.</b> The breakdown keeps pre-combat walk-arounds out of these descriptions (note 11), so the way in is short: the street, the front, the stair.",
    "<b>Nobody else.</b> The market is closing (your call is open); vendors and shoppers are in the cutscenes only, none placed.",
  ],
  endNote: "the end (C4)",
  minNote: "S9 ends on C4.",
  builtNote: "The market, its lane and its passage are what gets built.",
  cutNote: "C2 and C3 play back to back at her table; CP2 is just after them. C4's arrow is her car pulling away.",
  generator: [
    "<b>A palengke:</b> a big roofed floor of stall rows (counters, back partitions, hanging goods), wet and dry sides, wet concrete, tin roofs, metal shutters.",
    "<b>An upper floor:</b> carinderias (cooking counters, tables), dry goods (rice sacks, racks of clothes), a gallery over the wet section with a rail.",
    "<b>Behind it:</b> storage rooms, a service lane (trucks, a skip, ice blocks), a roofed passage down one side.",
    "<b>The street in front:</b> a jeepney stop, tricycles, a waiting shed.",
  ],
  gameplay: [
    "<b>A partner:</b> Isa beside him from F1 to F9.",
    "<b>Staggered stall rows</b> that block sight, with cross aisles.",
    "<b>Him hurt:</b> shot twice in Mission 10, a day ago (how it shows in play is yours).",
  ],
  calls: [
    "The meeting upstairs in the carinderias: somewhere to sit, a view of the stair.",
    "A ring round the market that ends where it began, on the street.",
    "The wet section as the mid room.",
    "Her car on the street as the way out.",
    "No live vendors or shoppers.",
  ],
  open: [
    "How Isa fights beside him (an AI partner, scripted, both).",
    "The market's state: open (vendors in cutscenes only), closing (here) or shut.",
    "Where the meeting is (the carinderias here), and her car and where it waits.",
    "The safe house and Jun-Jun's scene: a cutscene before the level, or playable.",
    "Time of day.",
  ],
};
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
const CELL = 0.25, GX0 = -16, GY0 = -16, GX1 = 196, GY1 = 140, SOLID = 99, VOIDH = -99;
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
  for (const b of BARRIERS.filter(b => b.f === f && b.k !== "grille" && b.k !== "fence" && b.k !== "glass" && b.k !== "shutter")) rect(Math.min(b.a[0], b.b[0]) - 0.15, Math.min(b.a[1], b.b[1]) - 0.15, Math.max(b.a[0], b.b[0]) + 0.15, Math.max(b.a[1], b.b[1]) + 0.15, SOLID, 0);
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
const OVERHEARD = resolveOverheard(["F3","F6","F8"].map(fight => ({ fight })), FIGHTS,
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
    if (any && F.f === f && inView(...F.lab)) s += `<text x="${F.lab[0]}" y="${F.lab[1]}" class="t-w" text-anchor="middle" style="font-size:${fs(0.82)}px">${F.id} · ${F.kind === "boss" ? "boss" + (F.start ? " +" + F.start + (F.wave ? "+" + F.wave : "") : "") : F.kind === "survive" ? "hold out " + F.secs[0] / 60 + "–" + F.secs[1] / 60 + " min" : F.kind === "waves" ? "waves, kill " + F.killTo : F.start + (F.wave ? "+" + F.wave : "")}</text>`;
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
  for (const c of CUTS) { const prev = FIGHTS.filter(F => F._d !== undefined && F.trigger.includes(c.id)), d = prev.length ? prev[0]._d : routeD(c.f, c.x, c.y, (PROFILE.legStart.find(l => l.sec === c.sec) || { d: 0 }).d), p = PROFILE.pts.reduce((b, q) => Math.abs(q.d - d) < Math.abs(b.d - d) ? q : b); g += `<rect x="${r2(X(d) - 2.4)}" y="${r2(Y(p.h) - 2.4)}" width="4.8" height="4.8" rx="1" class="cut"/><text x="${X(d)}" y="${r2(Y(p.h) + 16)}" class="t-c" text-anchor="middle" style="font-size:5.6px">${c.id}</text>`; }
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
.gate { stroke: var(--wall); stroke-width: .7; } .shutter { stroke: var(--wall); stroke-width: .5; stroke-dasharray: .5 .15; } .plastic { stroke: var(--insp); stroke-width: .35; stroke-dasharray: .9 .25; opacity: .75; } .fence { stroke: var(--muted); stroke-width: .24; stroke-dasharray: .3 .2; } .grille { stroke: var(--wall); stroke-width: .3; stroke-dasharray: .15 .15; }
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
const waveFights = FIGHTS.filter(F => F.kind === "waves"), bossFights = FIGHTS.filter(F => F.kind === "boss");
const fightKinds = [waveFights.length ? `${waveFights.length} wave` : "", bossFights.length ? `${bossFights.length} boss` : ""].filter(Boolean).join(", ");

const orderList = `<ol class="order">${META.order.map(([id, how, fl]) => {
  const S = SECTIONS.find(S => S.id === id), foes = FIGHTS.filter(F => fl.includes(F.id)).reduce((n, F) => n + F.start + F.wave, 0);
  return `<li><b>${id}</b> ${esc(S.name)} <span class="small">(${esc(S.ground)}) · ${esc(how)}${fl.length ? ` · ${fl.join(" ")} (${foes})` : ""}</span></li>`;
}).join("")}</ol>`;
const floorPlan = f => plan(f, META.vb[f], { id: "f" + f, t: (META.t || {})[f] || 0.8, cls: "plan-s", connectors: true, sections: true, sight: SECTIONS.map(S => S.id), route: true,
  extra: "", aria: `${fName(f)}: plan` });

const sectionRows = SECTIONS.map(S => {
  const ids = list => list.filter(x => x.sec === S.id).map(x => x.id).join(", ") || "—";
  const outs = CONNECTORS.filter(c => c.from === S.id);
  return `<tr><td>${S.id}</td><td><b>${esc(S.name)}</b><br><span class="small">${esc(S.what)}</span></td><td>${esc(S.ground)}</td><td class="nw">${S.mins[0]}–${S.mins[1]}</td><td class="nw">${S.route_m}</td><td>${ids(FIGHTS)}</td><td>${ids(CHECKPOINTS)}</td><td>${outs.length ? outs.map(o => esc(o.note)).join("<br>") : esc(META.endNote)}</td><td class="nw">${sRow(S.id, "same")}</td></tr>`;
}).join("");
const gunCell = F => F.kind === "waves"
  ? `kill ${F.killTo}: ${F.waves.map(w => w.n).join(" + ")} (${F.max} at once)<br><span class="small">${F.waves.map((w, k) => `${k + 1}: ${esc(w.from)}`).join("<br>")}<br>then ${esc(F.opens)}</span>`
  : F.kind === "boss" ? `${esc(F.boss)}${F.start ? ` + ${F.start}${F.wave ? ` + ${F.wave}` : ""} (${F.max} at once)` : ""}<br><span class="small">${esc(F.phases)}</span>`
  : `${F.start}${F.wave ? ` + ${F.wave} (${F.max} at once)` : ""}`;
const fightRows = FIGHTS.map(F => `<tr><td>${F.id}</td><td>${F.sec} · ${esc(F.room)} <span class="small">(${fName(F.f)})</span>${F.kind === "waves" ? ` <span class="tag">waves</span>` : F.kind === "boss" ? ` <span class="tag">boss</span>` : ""}</td><td>${gunCell(F)}${F.foes.some(e => e[2] === "c") ? `<br><span class="small">${F.foes.filter(e => e[2] === "c").length} crouched</span>` : ""}</td><td>${esc(F.trigger)}</td><td class="small">${esc(F.note)}</td></tr>`).join("");
const cutRows = CUTS.map(c => `<tr><td>${c.id}</td><td>${c.sec}</td><td>${esc(c.at)}</td><td class="small">${esc(c.shows)} <span class="src${c.src === "scenario" ? "" : " sug"}">${c.src}</span></td></tr>`).join("");
const inspRows = INSPECTS.map(i => `<tr><td>${i.id}</td><td>${i.sec}</td><td><b>${esc(i.name)}</b>${i.req ? ' <span class="tag">needed</span>' : ""}</td><td class="small">${i.what ? esc(i.what) + (i.src === "scenario" ? ' <span class="src">scenario</span>' : "") : ""}${i.sug ? `${i.what ? "<br>" : ""}<i>${esc(i.sug)}</i> <span class="src sug">suggestion</span>` : ""}</td><td class="small">${esc(i.does) || "—"}</td></tr>`).join("");
const travRows = STAIRS.map(s => `<tr><td>stair, ${s.dir}</td><td>${s.sec}</td><td>${s.dir === "up" ? `${hName(s.h)} → ${hName(s.h + s.rise)}` : `${hName(s.h + s.rise)} → ${hName(s.h)}`}</td><td class="small">${esc(s.label)}</td></tr>`).join("");

const json = {
  name: `Mission ${META.mission}: ${META.subject}`, level: META.level, drafted: "2026-11-29",
  guides: "Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is followed.",
  time_model: { walk_m_s: WALK_MS, s_per_gunman: GUN_S, s_per_inspect: INSP_S, s_per_cutscene: CUT_S, route_m: routeAll, minutes: mins },
  route: ROUTE, order_played: META.order.map(([id, how]) => `${id} (${how})`),
  units: "m, x east, y south, from the NW corner; h = the height of the floor walked",
  sheets: Object.fromEntries(SHEETS.map(f => [String(f), fName(f)])),
  sections: SECTIONS.map(({ label, secs, ...S }) => S), connectors: CONNECTORS, streaming: STREAM_NOTE,
  areas: AREAS, openings: OPENINGS, barriers: BARRIERS, stairs: STAIRS, cover: COVER,
  arms: ARMS, fights: FIGHTS.map(({ _d, ...F }) => F), inspects: INSPECTS, overheard: OVERHEARD, cutscenes: CUTS, checkpoints: CHECKPOINTS,
  pickups: PICKUPS, civilians: CIVILIANS, start: START,
  sightlines_measured: Object.fromEntries(Object.entries(SIGHT).map(([s, v]) => [s, Object.fromEntries(["same"].filter(k => v[k].len).map(k => [k, { len: r2(v[k].len), sheet: v[k].f, a: v[k].a.map(r2), b: v[k].b.map(r2) }]))])),
};
fs.writeFileSync(OUT_JSON, JSON.stringify(json, null, 1));

const legend = `<div class="legend">
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="lane"/></svg>${esc(META.legendOpen)}</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="room-f"/><path d="M0 .1H2" class="wallx"/></svg>Room, wall</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="blk"/></svg>${esc(META.legendOff)}</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="void" fill="url(#hatchf${SHEETS[0]})"/><rect width="2" height="1.4" fill="none" stroke="var(--cover)" stroke-width=".1"/></svg>${esc(META.legendVoid)}</span>
  ${META.legendExtra || ""}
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
  <span><svg viewBox="-1 -1 2 2"><rect x="-.42" y="-.42" width=".84" height=".84" class="pick" transform="rotate(45)"/></svg>${esc(META.legendPick || "First aid")}</span>
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="conn"/></svg>Section border</span>
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="sight"/></svg>Longest sightline in the section</span>
</div>`;
const li = a => a.map(x => `<li>${x}</li>`).join("\n        ");

const html = `<title>${esc(META.h1)}</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Text:wght@500;700;800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600&display=swap">
<!-- Generated by Tools/LevelGen/${META.script}. Edit the script, not this file. -->
<style>
${STYLE}
.grid1 { display: grid; gap: 16px; }
.wall { stroke: var(--wall); stroke-width: .45; }
.glass { stroke: var(--insp); stroke-width: .22; opacity: .8; }
.rail { stroke: var(--wall); stroke-width: .14; stroke-dasharray: .25 .15; }
.lvl { font: 600 13px var(--mono); color: var(--trig); }
${OH_CSS}
</style>

<div class="wrap">
  <header>
    <div class="eyebrow">ProjectBopis · level layout · linear story level · mission ${META.mission} · ${esc(META.subject)} · ${esc(META.act)} · draft 2026-11-29</div>
    <h1>${esc(META.h1)}</h1>
    <div class="lvl">${META.level}</div>
    <p class="lede">${META.lede} <b>Longest sightline in a section: ${fightSame.toFixed(1)} m</b> (1.2 m-wide line). <b>Gunmen and pickups are rough guides; the layout is what gets built.</b></p>
    <div class="stats">
      <div><b>${mins[0]}–${mins[1]} min</b><span>estimated, first play</span></div>
      <div><b>${routeAll} m</b><span>walked</span></div>
      <div><b>${SECTIONS.length}</b><span>sections</span></div>
      <div><b>${SHEETS.length}</b><span>${esc(META.floorsStat)}</span></div>
      <div><b>${FIGHTS.length}</b><span>fights${fightKinds ? ", " + fightKinds : ""}</span></div>
      <div><b>${totalFoes}</b><span>gunmen</span></div>
      <div><b>${INSPECTS.length}</b><span>inspects, ${needed} needed</span></div>
      <div><b>${CHECKPOINTS.length}</b><span>checkpoints</span></div>
    </div>
  </header>

  <div class="sheet">
    <div class="sheet-head"><h2>${esc(META.sheetTitle)}</h2><span class="meta">metres from the NW corner (x east, y south) · grid 1.5 m · north up · ${esc(META.sheetMeta)}</span></div>
    ${legend}
    <div class="pad grid1">
      ${META.floors.map(([f, h, cap]) => `<figure><figcaption>${esc(h)} · ${esc(cap)}</figcaption>${floorPlan(f)}</figure>`).join("\n      ")}
    </div>
    <div class="pad"><p class="note">${META.sheetNote}</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>${esc(META.profTitle)}</h2><span class="meta">the height he's at, along the route walked · sections at the top · fights in red, cutscenes in purple</span></div>
    <div class="pad">
      <figure><figcaption>The height walked</figcaption>${profileSvg}</figure>
      <div class="grid2">
        <div><h3>The order played</h3>${orderList}<p class="note" style="margin-top:8px">${mins[0]}–${mins[1]} min · ${routeAll} m walked · ${FIGHTS.length} fights · ${totalFoes} gunmen</p></div>
        <div class="pad" style="padding:0;align-content:start">
          ${META.notes.map(n => `<p class="note">${n}</p>`).join("\n          ")}
        </div>
      </div>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Sections + streaming</h2><span class="meta">one persistent map, sections as tags until streaming is built (as Lvl_01_Slum)</span></div>
    <div class="pad">
      <p class="note"><b>Streaming:</b> ${esc(STREAM_NOTE)} A death reloads from the last checkpoint.</p>
      <div class="tw"><table><tr><th>#</th><th>Section</th><th>Level</th><th>Min</th><th>Route m</th><th>Fights</th><th>Checkpoints</th><th>Ways out</th><th>Longest sightline</th></tr>${sectionRows}</table></div>
      <p class="note"><b>The minutes are Mission 1's rough model:</b> the route walked at ${WALK_MS} m/s (${routeAll} m), ${GUN_S[0]}–${GUN_S[1]} s a gunman, ${INSP_S[0]}–${INSP_S[1]} s an inspect, ${CUT_S[0]}–${CUT_S[1]} s a cutscene${bossFights.length ? ", plus the boss's own minutes" : ""}, first play, no deaths.${META.minNote ? " " + META.minNote : ""}</p>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Stairs</h2><span class="meta">every change of level, in the order taken</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>From → to</th><th>Stair</th></tr>${travRows}</table></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Fights</h2><span class="meta">${totalFoes} gunmen · never more than 6 up at once · arms ${esc(ARMS)}</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Where</th><th>Gunmen</th><th>Starts on</th><th>Notes</th></tr>${fightRows}</table>
    <p class="note"><b>Rough guides (your call, 2026-11-12):</b> where the gunmen stand, how many and the pickups are starting points. ${esc(META.builtNote)}</p></div>
  </div>

${overheardSheet(OVERHEARD)}
  <div class="sheet">
    <div class="sheet-head"><h2>Cutscenes</h2><span class="meta">on a trigger (plan 53) · <span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Fires at</th><th>Shows</th></tr>${cutRows}</table>
    <p class="note">${META.cutNote}</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Inspects · story beats</h2><span class="meta"><span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine, yours to replace</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Inspect</th><th>What's there</th><th>Does</th></tr>${inspRows}</table></div>
  </div>

  <div class="lists">
    <section>
      <h2>The generator has to learn</h2>
      <ol>
        ${li(META.generator)}
      </ol>
    </section>
    <section>
      <h2>New gameplay it needs</h2>
      <ul>
        ${li(META.gameplay)}
      </ul>
      <h3 style="margin-top:12px">Layout calls I made</h3>
      <ul>
        ${li(META.calls)}
      </ul>
    </section>
    <section class="owned">
      <h2>Open — yours to call</h2>
      <ul>
        ${li(META.open)}
      </ul>
    </section>
  </div>
  <p class="note">Build data: <code>Design Document/${META.out}.json</code> (areas by level, openings, barriers, stairs, cover, fights, inspects, cutscenes, checkpoints, the route, measured sightlines). Drawing, JSON and measurements all come from <code>Tools/LevelGen/${META.script}</code>.</p>
</div>
`;
fs.writeFileSync(OUT_HTML, html);
console.log("sections:", SECTIONS.map(S => `S${S.id} ${S.route_m}m ${S.mins[0]}-${S.mins[1]}min ${S.id in SIGHT ? SIGHT[S.id].same.len.toFixed(1) : "-"}m`).join(", "));
console.log("secs:", secsAll.map(Math.round), "foes:", totalFoes, " mins:", mins, " route m:", routeAll, " html bytes:", html.length);
