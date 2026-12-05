// Paper layout for Mission 9, the commercial fish port, part I (the user's campaign breakdown, 2026-11-28: "the level setups, Im ok
// to go with, the level types will not change"; lore LEVEL SCENARIO — MISSION 9). Act II, chapter 4. Level: Lvl_09_FishPort.
//   node Tools/LevelGen/layout_linear_fishport.mjs
// writes Design Document/Linear_FishPort_Layout.html and .json.
// Forked from layout_linear_hotel.mjs (Mission 8): the same raster with its horizon test, the profile and the checks. Metres
// from the NW corner, x east, y south. The port is shared with Mission 10 (layout_linear_fishportescape.mjs), which runs it the
// other way with routes of its own: the parts this mission doesn't play are drawn but not sectioned.
// The scenario's shape: the departure arranged after the hotel follows The Despot to a working fish port; a push through the
// complex to get the people in his care to a boat; the scale of the network shows; the blueprints unravel; The Criminal is
// revealed; a provisional frame-up; he is overpowered and taken. The lead is "he" here: no name in the build (Claude-Rules §7).
// Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is what gets built.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_FishPort_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_FishPort_Layout.json");

const SECMAP = { YARD: 1, GATE: 1, ICE: 2, CSR: 2, HALL: 3, GAL: 4, OFF1: 4, LND1: 4, BLN: 5, PKR: 5, BRN: 6, QE2: 6, ALA: 6, QE3: 7, CSW: 7, QX: 8, NETS: 8 };
const PROF_SET = null;
// ---------------------------------------------------------------------------------------------------------------
// The port (shared by Missions 9 and 10; layout_linear_fishport.mjs and layout_linear_fishportescape.mjs carry the same copy).
// Two sheets: 0 the ground (the quays at 0, the harbour open), 1 the auction hall's gallery and office (+5).
// Each mission gives the areas and stairs their sections (SECMAP); anything it leaves out is section 0: drawn, not played.
const STOREY = 5, SHEETS = [0, 1], FH = f => +(f * STOREY).toFixed(2);
const fName = f => (f === 0 ? "ground" : `the hall's gallery, +${FH(f)}`);
const hName = h => (h === 0 ? "ground" : h < 0 ? `${h}` : `+${String(+h.toFixed(1)).replace(/\.0$/, "")}`);
const TINT = [100, 101];
const PROF = PROF_SET || { h0: -1, scale: 5, lines: [0, 5], vy: 60 };
const BLD = [0, 0, 0, 0];
const A = (id, f, kind, x0, y0, x1, y1, label = "", o = {}) => ({ id, sec: SECMAP[id] || 0, f, kind, x0, y0, x1, y1, h: FH(f), label, ...o });
const OFF = (id, f, x0, y0, x1, y1, label = "sheds", h = FH(f) + 4) => A(id, f, "off", x0, y0, x1, y1, label, { h });
const AREAS = [
  // the harbour: open water, north and east
  A("WATERn", 0, "void", -14, -14, 152, 10, "the harbour"), A("WATERe", 0, "void", 140, 10, 152, 80),
  // the quays
  A("BW", 0, "flat", 0, -12, 6, 10, "breakwater"), A("QW", 0, "flat", 0, 10, 30, 26, "the landing ramps"),
  A("QE1", 0, "flat", 30, 10, 72, 22, "quay"), A("QE2", 0, "flat", 72, 10, 104, 22, "quay"), A("QE3", 0, "flat", 104, 10, 130, 22, "quay"),
  A("QX", 0, "flat", 130, 10, 140, 44, "east quay"), A("NETS", 0, "room", 130, 44, 140, 58, "net shed"),
  // the buildings
  A("CSR", 0, "room", 0, 26, 10, 46, "cold room"), OFF("ENG", 0, 0, 46, 10, 56, "plant"), A("ICE", 0, "room", 10, 26, 30, 56, "ice plant"),
  A("HALL", 0, "room", 30, 22, 72, 52, "auction hall"), OFF("BACK", 0, 30, 52, 72, 64, "stores"),
  A("ALA", 0, "flat", 72, 22, 76, 56, "alley"), A("BRN", 0, "room", 76, 22, 104, 40, "brine room"), A("PKR", 0, "room", 76, 40, 104, 64, "packing room"),
  A("CSW", 0, "room", 104, 22, 130, 52, "cold storage"), A("DOCK", 0, "flat", 104, 52, 130, 58, "loading dock"),
  // the yard, the back lane, the fuel depot
  A("YARD", 0, "flat", 0, 56, 30, 78, "truck yard"), A("GATE", 0, "flat", 10, 78, 20, 84, "the gate"),
  A("BLN", 0, "flat", 30, 64, 104, 72, "back lane"), OFF("SHEDS", 0, 30, 72, 104, 80, "net makers, stores"),
  A("FUEL", 0, "flat", 104, 58, 140, 78, "fuel depot"),
  // 1: the auction gallery over the hall, the auctioneers' office, the landing outside it
  A("HV", 1, "void", 30, 22, 72, 47, "the hall below"), A("GAL", 1, "flat", 40, 47, 72, 52, "gallery"),
  A("OFF1", 1, "room", 54, 52, 72, 60, "auctioneers' office"), A("LND1", 1, "flat", 72, 52, 76, 56),
];
const O = (f, ax, ay, bx, by, k = "door1") => ({ f, a: [ax, ay], b: [bx, by], k });
const OPEN_BASE = [
  O(0, 18, 56, 21, 56, "double"), O(0, 10, 30, 10, 31.2), O(0, 30, 40, 30, 43, "double"),
  O(0, 36, 22, 42, 22, "roller"), O(0, 60, 22, 66, 22, "roller"), O(0, 72, 30, 72, 33, "double"),
  O(0, 88, 64, 90.4, 64, "double"), O(0, 84, 40, 87, 40, "double"), O(0, 88, 22, 92, 22, "roller"),
  O(0, 108, 22, 112, 22, "roller"), O(0, 130, 40, 130, 43, "double"), O(0, 134, 44, 136.4, 44, "double"), O(0, 134, 58, 135.2, 58),
  O(1, 60, 52, 62.4, 52, "double"), O(1, 72, 53, 72, 54.2),
];
const STAIR_H = [34, 47, 40, 51];   // the hall's stair, up east to the gallery
const STAIR_O = [72, 56, 76, 64];   // the office's outside stair, up north to the landing
const STAIRS_BASE = [
  { id: "H", f: 0, r: STAIR_H, up: "E", h: 0, rise: STOREY, label: "the hall's stair, up to the auction gallery" },
  { id: "O", f: 0, r: STAIR_O, up: "N", h: 0, rise: STOREY, label: "the office's outside stair, between the landing and the back lane" },
];
const GLASS = [{ f: 1, a: [40, 47], b: [72, 47], k: "glass", label: "" }];
const C = (f, x0, y0, x1, y1, tall, label = "") => ({ f, r: [x0, y0, x1, y1], tall, label });
// the port as Mission 9 finds it: a working morning
const COVER_BASE = [
  // boats moored along the quays (in the water)
  C(0, 8, 3, 22, 9, true, "banca"), C(0, 34, 2, 52, 9.6, true, "fishing boat"), C(0, 58, 4, 70, 9.6, true, "fishing boat"),
  C(0, 78, 2, 96, 9.6, true, "fishing boat"), C(0, 108, 4, 122, 9.6, true, "carrier"), C(0, 141, 24, 148, 44, true, "the boat out"),
  // the landing ramps, the breakwater
  C(0, 6, 14, 10, 16, false, "tubs"), C(0, 16, 12, 22, 14.4, true, "crates"), C(0, 24, 20, 28, 24, false, "tubs"), C(0, 2, -6, 4, -4, false, "bollard"),
  // the quay
  C(0, 40, 14, 44, 16, false, "tubs"), C(0, 50, 11, 53, 19, true, "crate stack"), C(0, 56, 15, 59, 21.75, true, "ice truck"), C(0, 66, 12, 69, 14, false, "tubs"),
  C(0, 80, 12, 84, 14, false, "tubs"), C(0, 86, 15, 89, 21.75, true, "crate stack"), C(0, 94, 11, 97, 18, true, "truck"), C(0, 100, 16, 102, 18, false, "nets"),
  C(0, 110, 12, 114, 14, false, "tubs"), C(0, 107, 15, 112, 17, true, "ice boxes"), C(0, 116, 15, 119, 21.75, true, "container"), C(0, 124, 11, 127, 16, true, "crates"),
  C(0, 132, 16, 134, 22, true, "net pile"), C(0, 136, 21, 139.75, 24, true, "fish crates"), C(0, 136, 28, 139.75, 30, false, "bollards"), C(0, 131, 34, 134, 38, true, "drums"),
  // the net shed
  C(0, 131, 50, 134, 56, true, "nets"), C(0, 133.6, 46, 136.8, 47.6, true, "ice cart"), C(0, 136, 47, 139.75, 49, false, "bench"),
  // the cold room, the ice plant
  C(0, 2, 30, 8, 31.4, true, "fish racks"), C(0, 2, 37, 8, 38.4, true, "fish racks"), C(0, 2, 43, 6, 45.75, false, "boxes"),
  C(0, 13, 29, 19, 33, true, "ice crusher"), C(0, 23, 30, 29.75, 31.6, true, "ice chute"), C(0, 14, 38, 20, 39.4, false, "ice blocks"),
  C(0, 22, 42, 25, 48, true, "ice store"), C(0, 12, 47, 16, 50, false, "trolleys"), C(0, 25, 52, 29.75, 55.75, false, "sacks"),
  // the truck yard
  C(0, 3, 60, 9, 63, true, "truck"), C(0, 14, 62, 17, 68, true, "truck"), C(0, 22, 66, 28, 69, true, "truck"), C(0, 6, 70, 9, 72, false, "crates"),
  C(0, 20, 59, 23, 60.5, false, "pallets"), C(0, 1, 74, 6, 77.75, false, "drums"), C(0, 24, 74, 26, 76, false, "scale"),
  // the auction hall: fish tubs in rows, stacks of polystyrene boxes, the weigh station
  C(0, 34, 28, 42, 29.4, false, "tubs"), C(0, 34, 34, 42, 35.4, false, "tubs"), C(0, 46, 26, 48, 34, true, "box stack"),
  C(0, 50, 30, 58, 31.4, false, "tubs"), C(0, 52, 36, 56, 41, true, "weigh station"), C(0, 60, 26, 62, 32, true, "box stack"),
  C(0, 64, 34, 70, 35.4, false, "tubs"), C(0, 38, 40, 40, 46, true, "box stack"), C(0, 44, 42, 50, 43.4, false, "tubs"),
  C(0, 58, 44, 60, 50, true, "box stack"), C(0, 64, 42, 70, 43.4, false, "tubs"), C(0, 41.4, 36, 42.6, 37.2, true, "column"),
  C(0, 65.4, 47, 66.6, 48.2, true, "column"), C(0, 52, 22.25, 54, 25, true, "box stack"), C(0, 54, 31.5, 56, 35, true, "ice machine"), C(0, 63, 39, 65, 42, true, "box stack"), C(0, 62, 44, 64, 46, true, "box stack"), C(0, 47.4, 47, 48.6, 48.2, true, "column"),
  // the alley
  C(0, 72.25, 36, 74.6, 38, true, "crates"), C(0, 73.4, 46, 75.75, 48, true, "crates"), C(0, 72.25, 26, 74, 27.4, false, "drums"),
  // the brine room
  C(0, 80, 26, 88, 30, true, "brine tank"), C(0, 92, 26, 100, 30, true, "brine tank"), C(0, 80, 33, 86, 34.4, false, "tubs"), C(0, 94, 34, 100, 35.4, false, "tubs"),
  C(0, 89, 32, 91, 37, true, "pump"),
  // the packing room
  C(0, 79, 44, 92, 45.4, false, "packing tables"), C(0, 79, 50, 92, 51.4, false, "packing tables"), C(0, 95, 43, 96.4, 56, true, "conveyor, boxes"),
  C(0, 99, 46, 103.75, 50, true, "box stack"), C(0, 80, 56, 84, 60, true, "box stack"), C(0, 88, 58, 92, 59.4, false, "scales"), C(0, 98, 58, 103.75, 63.75, false, "pallets"),
  // the back lane
  C(0, 60, 65, 63, 70, true, "tricycle, crates"), C(0, 70, 68, 76, 71.75, true, "truck"), C(0, 82, 64.25, 85, 67, true, "drums"), C(0, 92, 67, 98, 71.75, true, "van"),
  // the cold storage: racks in aisles
  C(0, 106, 26, 108, 48, true, "racks"), C(0, 111, 26, 113, 36, true, "racks"), C(0, 111, 40, 113, 50, true, "racks"),
  C(0, 116, 30, 118, 48, true, "racks"), C(0, 121, 24.25, 123, 34, true, "racks"), C(0, 121, 38, 123, 50, true, "racks"),
  C(0, 126, 26, 128, 40, true, "racks"), C(0, 125, 46, 129.75, 51.75, false, "pallets"), C(0, 114, 37, 115.6, 39, false, "forklift"),
  // the loading dock, the fuel depot
  C(0, 106, 53, 112, 57, true, "reefer truck"), C(0, 120, 53, 126, 57, true, "reefer truck"),
  C(0, 108, 62, 116, 68, true, "fuel tank"), C(0, 122, 62, 130, 68, true, "fuel tank"), C(0, 134, 62, 138, 66, false, "drums"),
  C(0, 112, 72, 118, 74, false, "pumps"), C(0, 126, 72, 132, 76, true, "tanker"),
  // the gallery and the office
  C(1, 44, 50.6, 48, 51.75, false, "benches"), C(1, 56, 50.6, 60, 51.75, false, "benches"), C(1, 66, 47.25, 67.2, 48.4, true, "column"),
  C(1, 56, 54, 60, 56, false, "desk"), C(1, 64, 56, 68, 58, false, "desk"), C(1, 69, 57.6, 71.75, 59.75, true, "safe, files"), C(1, 54.25, 57, 56, 59.75, true, "cabinets"),
];

// ---------------------------------------------------------------------------------------------------------------
const SECTIONS = [
  { id: 1, name: "The gate, the truck yard", ground: "ground", kind: "cutscene + fight",
    what: "In through the port's gate with The Despot's cars (C1): the ice trucks, the pallets, the scale. The attack starts in the yard (F1).",
    label: { 0: [1, 82.6] } },
  { id: 2, name: "The ice plant, the cold room", ground: "ground", kind: "fights",
    what: "Crushers, the chute, the ice store; the cold room's racks of fish. Not a street gang's men (I1).",
    label: { 0: [-12.6, 22] } },
  { id: 3, name: "The auction hall", ground: "ground", kind: "cutscene + wave encounter",
    what: "The big covered floor: rows of fish tubs, stacks of polystyrene boxes, the weigh station, the gallery along the south wall. The Despot's people pinned in the office above (C2). Waves (F5).",
    label: { 0: [31, 25.6] } },
  { id: 4, name: "The gallery, the office", ground: "the hall's gallery", kind: "fight + cutscene",
    what: "Up the hall's stair: the auction gallery over the floor, the auctioneers' office. The Despot and his people (C3). The plans (I2).",
    label: { 1: [40.6, 45.8] } },
  { id: 5, name: "The back lane, the packing room", ground: "ground", kind: "fights",
    what: "Down the office's outside stair into the back lane (trucks, a tricycle, drums), then the packing room: tables, a conveyor, stacked boxes. The Despot's people behind him from here.",
    label: { 0: [55, 75.4] } },
  { id: 6, name: "The brine room, the quay", ground: "ground", kind: "fights",
    what: "The brine tanks and pumps, then out onto the quay: boats moored along it, crates, an ice truck, the alley's mouth.",
    label: { 0: [76, 0.6] } },
  { id: 7, name: "The cold storage", ground: "ground", kind: "fights",
    what: "The quay's east end, then the cold storage: aisles of racked pallets, frost, a forklift. A wounded gunman says who pays them (I3).",
    label: { 0: [104.6, 0.6] } },
  { id: 8, name: "The east quay, the boat", ground: "ground", kind: "fight + the end",
    what: "The east quay where the boat waits, the net shed. The ambush, the frame-up, the capture (C4).",
    label: { 0: [106, 84.6] } },
];
const OPENINGS = [...OPEN_BASE];
const BARRIERS = [...GLASS,
  { f: 0, a: [72, 10], b: [72, 22], k: "gate", label: "crates across the quay" },
  { f: 0, a: [54, 64], b: [54, 72], k: "gate", label: "crates across the lane" },
  { f: 0, a: [104, 64], b: [104, 72], k: "gate", label: "the depot's gate, chained" },
];
const STAIRS = STAIRS_BASE.map(s => ({ ...s, sec: s.id === "H" ? 3 : 5, dir: s.id === "H" ? "up" : "down" }));
const LADDERS = [], DROPS = [];
const COVER = COVER_BASE.map(c => c.label === "forklift" ? C(0, 113.6, 28, 115.6, 30, false, "forklift") : c);
const ROOFS = [];

const FIGHTS = [
  { id: "F1", sec: 1, room: "The truck yard", start: 6, wave: 3, max: 6, trigger: "C1 ends", f: 0,
    foes: [[5, 66], [20, 62, "c"], [25, 72], [8, 58], [27, 60], [18, 74, "c"]], waveDoors: [[19.5, 56.6]], lab: [24, 82],
    note: "Trucks and pallets. Three out of the ice plant, the way on." },
  { id: "F2", sec: 2, room: "The ice plant", start: 5, wave: 2, max: 5, trigger: "through the ice plant door", f: 0,
    foes: [[16, 44], [24, 36, "c"], [27, 50], [12, 52, "c"], [20, 28]], waveDoors: [[29.4, 41.5]], lab: [20, 59],
    note: "The crusher, the chute and the ice store are full height; the ice blocks and trolleys low. Two in from the hall." },
  { id: "F3", sec: 2, room: "The cold room", start: 3, wave: 1, max: 4, trigger: "the cold room door", f: 0,
    foes: [[4, 34], [6, 41, "c"], [3, 28]], waveDoors: [[9.4, 30.6]], lab: [-6, 40],
    note: "Racks of fish in a small, cold room. I1 is here." },
  { id: "F4", sec: 3, room: "The auction hall", kind: "waves", start: 6, wave: 14, max: 6, killTo: 20, trigger: "C2", f: 0,
    waves: [{ n: 6, from: "on the floor, among the tubs and the boxes" }, { n: 7, from: "in through the quay's roller doors" }, { n: 7, from: "in from the alley" }],
    opens: "the hall's stair to the gallery",
    foes: [[44, 30], [56, 28], [64, 38], [48, 40, "c"], [61, 47.4, "c"], [36, 32]], waveDoors: [[39, 22.6], [63, 22.6], [71.4, 31.5]], lab: [51, 55.6],
    note: "The level's big fight: the tubs are low, the box stacks and the weigh station full height. The office above is what they're after. Kill 20, at most 6 up." },
  { id: "F5", sec: 4, room: "The gallery, the office", start: 5, wave: 2, max: 5, trigger: "top of the hall's stair", f: 1,
    foes: [[50, 49, "c"], [66, 49.6], [70, 50.4], [58, 57], [66, 55, "c"]], waveDoors: [[73.4, 54]], lab: [62, 62],
    note: "Benches and a column on the gallery, desks in the office. Two up the outside stair." },
  { id: "F6", sec: 5, room: "The back lane", start: 5, wave: 2, max: 5, trigger: "foot of the outside stair", f: 0,
    foes: [[66, 66], [80, 70, "c"], [88, 65.5], [100, 66], [96, 64.8, "c"]], waveDoors: [[103.4, 68]], lab: [80, 75],
    note: "Narrow, eight metres: a tricycle, a truck, drums, a van, staggered. Two over the depot's gate." },
  { id: "F7", sec: 5, room: "The packing room", start: 6, wave: 2, max: 5, trigger: "the packing room door", f: 0,
    foes: [[82, 48], [90, 47.6, "c"], [100, 44], [86, 54], [99, 54, "c"], [80, 62]], waveDoors: [[85.5, 40.6]], lab: [90, 38],
    note: "Rows of packing tables, the conveyor, stacked boxes. Two in from the brine room." },
  { id: "F8", sec: 6, room: "The brine room", start: 5, wave: 1, max: 5, trigger: "the brine room door", f: 0,
    foes: [[96, 32], [82, 36, "c"], [100, 38], [78, 24], [94, 24, "c"]], waveDoors: [[90, 22.6]], lab: [108, 30],
    note: "Two big tanks and a pump: full height. One in off the quay." },
  { id: "F9", sec: 6, room: "The quay", start: 6, wave: 2, max: 6, trigger: "out of the roller door", f: 0,
    foes: [[100, 13], [98, 19.6, "c"], [102, 14], [84, 17], [78, 12, "c"], [92, 12.5]], waveDoors: [[74, 23], [103.4, 12]], lab: [88, 6],
    note: "Waterside: the boats moored along it, a crate stack, a truck. One out of the alley, one from further along." },
  { id: "F10", sec: 7, room: "The quay's east end", start: 5, wave: 1, max: 5, trigger: "past the truck", f: 0,
    foes: [[114, 17], [122, 13], [128, 19, "c"], [120, 20.5], [108, 12]], waveDoors: [[110, 22.6]], lab: [117, 6],
    note: "A container and crates at the cold storage's doors. One out of the cold storage." },
  { id: "F11", sec: 7, room: "The cold storage", start: 6, wave: 3, max: 5, trigger: "into the cold storage", f: 0,
    foes: [[109.5, 32], [114.5, 44, "c"], [119.5, 28], [124.5, 46], [129, 30], [114.5, 26]], waveDoors: [[129.4, 41.6]], lab: [117, 56],
    note: "Aisles of racks: a man in the next aisle is out of sight until a cross gap. Three in from the east quay." },
  { id: "F12", sec: 8, room: "The east quay", start: 6, wave: 3, max: 6, trigger: "out of the cold storage", f: 0,
    foes: [[137, 20], [132, 26, "c"], [138, 36], [133, 14], [137, 42, "c"], [131, 30]], waveDoors: [[135.2, 44.6]], lab: [135, 6],
    note: "Between him and the boat: the net pile, the drums, the bollards. Three out of the net shed: the ambush is coming." },
];
const INSPECTS = [
  { id: "I1", f: 0, x: 5, y: 34, sec: 2, name: "The dead in the cold room", req: false,
    src: "scenario", what: "The men are not disconnected gang members: they belong to a larger criminal infrastructure.", sug: "The same rifles, the same radios, the same tattoo on two of them: paid men, not a gang.", does: "" },
  { id: "I2", f: 1, x: 66, y: 53.4, sec: 4, name: "The plans", req: false,
    src: "scenario", what: "The blueprints concerned The Despot's properties because The Criminal's organisation had been studying them.", sug: "On a dead attacker: a plan of this port with the office and the berth marked, from the same set as the construction site's sheets.", does: "" },
  { id: "I3", f: 0, x: 119.5, y: 44, sec: 7, name: "The wounded gunman", req: true,
    src: "scenario", what: "The Criminal is revealed as the figure behind the trafficking network and the armed attacks.", sug: "A gunman bleeding in the racks: who pays them, who wants The Despot dead, and why.", does: "the east door opens; F12 on the east quay" },
];
const CUTS = [
  { id: "C1", f: 0, x: 15, y: 80.4, sec: 1, at: "the level's start", src: "scenario",
    shows: "Before dawn: The Despot's cars through the port's gate for the boat arranged after the hotel. The feud has followed him: the first shots from the yard. F1 starts as it ends.",
    path: [[15, 85], [15, 78]] },
  { id: "C2", f: 0, x: 32, y: 41.5, sec: 3, at: "into the auction hall", src: "suggestion",
    shows: "The Despot and his people are pinned in the auctioneers' office above the hall, seen through the gallery's glass; the attackers are coming in to finish it. F4 starts as it ends.",
    path: [] },
  { id: "C3", f: 1, x: 62, y: 55, sec: 4, at: "into the office", src: "suggestion",
    shows: "He reaches them: The Despot, his security, a senior associate. The boat is moored at the east quay; the way round by the back lane is the only one. They follow him from here.",
    path: [[73, 54], [74, 60]] },
  { id: "C4", f: 0, x: 135, y: 28, sec: 8, at: "at the boat", src: "scenario",
    shows: "Provisional: men out of the net shed and off the carrier; he is overpowered, his pistol taken; one of The Despot's senior associates is shot with it while The Despot's boat pulls away. He is dragged into the net shed. The level ends.",
    path: [[136, 34], [135, 44]] },
];
const CUT_S = [5, 12];
const CHECKPOINTS = [
  { id: "CP1", f: 0, x: 12, y: 74, sec: 1, at: "level start (after C1)" },
  { id: "CP2", f: 0, x: 19.5, y: 54.4, sec: 2, at: "the ice plant door, F1 done" },
  { id: "CP3", f: 0, x: 11.6, y: 35.4, sec: 2, at: "out of the cold room, F3 done" },
  { id: "CP4", f: 0, x: 28.4, y: 41.5, sec: 2, at: "the hall's door, before C2 (Checkpoint Before)" },
  { id: "CP5", f: 1, x: 41.4, y: 49.4, sec: 4, at: "top of the hall's stair, F4 done" },
  { id: "CP6", f: 0, x: 74, y: 66.4, sec: 5, at: "foot of the outside stair, F5 done" },
  { id: "CP7", f: 0, x: 89.2, y: 62.4, sec: 5, at: "the packing room door, F6 done" },
  { id: "CP8", f: 0, x: 85.5, y: 38.4, sec: 6, at: "the brine room door, F7 done" },
  { id: "CP9", f: 0, x: 90, y: 20.4, sec: 6, at: "the quay, F8 done" },
  { id: "CP10", f: 0, x: 106, y: 20.4, sec: 7, at: "the quay's east end, F9 done" },
  { id: "CP11", f: 0, x: 110, y: 24, sec: 7, at: "the cold storage door, F10 done" },
  { id: "CP12", f: 0, x: 128.4, y: 41.6, sec: 7, at: "the east door, F11 done (I3)" },
];
const PICKUPS = [
  { f: 0, x: 2, y: 66, label: "first aid" }, { f: 0, x: 28.6, y: 27.6, label: "first aid" }, { f: 0, x: 8.6, y: 44.6, label: "first aid" },
  { f: 0, x: 31.6, y: 50.4, label: "first aid" }, { f: 0, x: 70.4, y: 24, label: "first aid" }, { f: 1, x: 70.6, y: 56, label: "first aid" },
  { f: 0, x: 76.6, y: 70.6, label: "first aid" }, { f: 0, x: 77.6, y: 63, label: "first aid" }, { f: 0, x: 102.6, y: 24, label: "first aid" },
  { f: 0, x: 103, y: 20.6, label: "first aid" }, { f: 0, x: 128.6, y: 24, label: "first aid" }, { f: 0, x: 139, y: 40, label: "first aid" },
];
const ARMS = "not set yet: the network's professional men (rifles likely) with the port's hired men";
const CIVILIANS = [];
const CONNECTORS = [
  { from: 1, to: 2, f: 0, a: [18, 56], b: [21, 56], note: "the ice plant door" },
  { from: 2, to: 3, f: 0, a: [30, 40], b: [30, 43], note: "into the auction hall" },
  { from: 3, to: 4, f: 0, a: [40, 47], b: [40, 51], note: "the hall's stair up" },
  { from: 4, to: 5, f: 0, a: [72, 56], b: [76, 56], note: "the office's outside stair down" },
  { from: 5, to: 6, f: 0, a: [84, 40], b: [87, 40], note: "the brine room door" },
  { from: 6, to: 7, f: 0, a: [104, 10], b: [104, 22], note: "along the quay" },
  { from: 7, to: 8, f: 0, a: [130, 40], b: [130, 43], note: "the cold storage's east door" },
];
const STREAM_NOTE = "One port, played west to east round the auction hall: the yard and the ice plant (1, 2), the hall and its gallery (3, 4), the back lane and the sheds (5, 6), the quay and the cold storage (7, 8). "
  + "The landing ramps, the west quay, the breakwater, the loading dock and the fuel depot are Mission 10's: shut off here by stacked crates and a chained gate.";
const START = { f: 0, x: 15, y: 82 };
const TRAIL_ON = false, PROF_START = "the gate";

const ROUTE = [
  { sec: 1, f: 0, pts: [[15, 82], [12, 74], [11, 66], [12, 58], [19.5, 57], [19.5, 56]] },
  { sec: 2, f: 0, pts: [[19.5, 56], [19.5, 51], [20, 44], [12, 41], [11, 33], [10.5, 30.6], [6, 33], [10.5, 30.6], [11.5, 35], [21, 35.5], [28, 36], [28, 41.5], [30, 41.5]] },
  { sec: 3, f: 0, pts: [[30, 41.5], [37, 37.5], [44, 38.5], [50.6, 40], [50.6, 46.6], [33, 46.6], [33, 49], [34, 49], [40, 49]] },
  { sec: 4, f: 1, pts: [[40.2, 49], [52, 49], [61.2, 49], [61.2, 52.6], [61, 55], [71, 53.6], [72, 53.6], [74, 54], [74, 55.8]] },
  { sec: 5, f: 0, pts: [[74, 56], [74, 64], [74, 66.5], [78, 67.5], [87, 68.5], [89.2, 66], [89.2, 63], [93, 60], [93, 53], [93.5, 42], [86, 41.6], [85.5, 40]] },
  { sec: 6, f: 0, pts: [[85.5, 40], [85.5, 39], [87, 36], [88, 31.5], [90, 31.5], [90, 23], [90, 21], [98, 20], [104, 20.5]] },
  { sec: 7, f: 0, pts: [[104, 20.5], [110, 20.5], [110, 23], [110, 50.6], [119.5, 50.6], [119.5, 36.6], [124.5, 36.6], [124.5, 41.6], [130, 41.6]] },
  { sec: 8, f: 0, pts: [[130, 41.6], [135, 41], [135, 31], [135, 28]] },
];

const META = {
  mission: 9, subject: "the commercial fish port, part I", act: "act II, chapter 4", level: "Lvl_09_FishPort",
  script: "layout_linear_fishport.mjs", out: "Linear_FishPort_Layout", h1: "Fish Port Linear Layout",
  lede: "Mission 9 from your campaign breakdown: the boat arranged after the hotel is meant to take The Despot away, and <b>the feud follows him to a working fish port</b>. He pushes through it to get the people in his care to the boat: <b>the truck yard and the ice plant</b> (C1, F1 to F3), <b>the auction hall</b>, the level's big fight, with The Despot pinned in the office above (C2, F4, waves), <b>the gallery and the office</b> (F5, C3), then round by <b>the back lane, the packing and brine rooms and the quay</b> with them behind him (F6 to F9), and <b>the cold storage</b>, where a wounded gunman names The Criminal (F10, F11, I3). At <b>the east quay</b> the boat is waiting, and so is the ambush (F12, C4).",
  floorsStat: "levels: the ground, the hall's gallery",
  sheetTitle: "The port", sheetMeta: "5 m to the gallery · about 140 × 90 m with the harbour · the shared port (Mission 10 plays the rest)",
  vb: { 0: [-14, -14, 166, 100], 1: [28, 44, 50, 18] }, t: { 0: 1.1, 1: 0.6 },
  floors: [
    [1, "The hall's gallery · +5", "S4 the auction gallery and the auctioneers' office (F5, C3, I2)"],
    [0, "Ground", "S1 the gate and the yard (C1, F1) · S2 the ice plant (F2, F3, I1) · S3 the auction hall (C2, F4) · S5 the back lane and the packing room (F6, F7) · S6 the brine room and the quay (F8, F9) · S7 the cold storage (F10, F11, I3) · S8 the east quay (F12, C4)"],
  ],
  legendOpen: "Open ground (the quays, the yard, the lane)", legendOff: "Not entered (sheds, stores, the plant)", legendVoid: "Water (the harbour) / open to the hall below",
  sheetNote: "Everything but the hall's gallery is on the ground: the quays are a metre over the water, and the boats moored along them are full-height cover in it. The pale spaces without a section (the landing ramps, the west quay, the breakwater, the loading dock, the fuel depot) are the port's other half: Mission 10 runs through them. Crates, a chained gate and the cold storage's shut dock doors close them off here.",
  profTitle: "Through the port",
  order: [
    [1, "C1, the yard", ["F1"]], [2, "the ice plant, the cold room (I1)", ["F2", "F3"]], [3, "C2, the hall (waves)", ["F4"]],
    [4, "the gallery, the office, C3, I2", ["F5"]], [5, "the outside stair down, the back lane, the packing room", ["F6", "F7"]],
    [6, "the brine room, the quay", ["F8", "F9"]], [7, "the quay's east end, the cold storage (I3)", ["F10", "F11"]], [8, "the east quay, C4", ["F12"]],
  ],
  notes: [
    "<b>Industrial, narrow and waterside, as the scenario asks.</b> The auction hall (42 × 30 m) and the cold storage are the big interiors; the alley and the back lane are the narrow passages; the quay and the yard are the exterior work areas, with the harbour along one side. Nothing here looks like the casino, and the Act I pier warehouses were sheds on piles, not a working port with ice and auction.",
    "<b>The hall twice.</b> F4 is fought on its floor from the ice plant's side; F5 looks down on it from the gallery, the other way. It's the level's mid room.",
    "<b>The people in his care.</b> The Despot and his people are pinned in the office (C2), reached in C3, then follow him from the back lane to the boat, as The Despot did out of the hotel: following, not a separate escort. Nobody else is placed.",
    "<b>Three steps to the truth.</b> I1 says the network is bigger than a gang, I2 that the blueprints were the attackers' (the port's own plan among them), I3 (needed) who pays them. Then C4 takes it all away from him.",
    "<b>Mission 10 runs the other way.</b> The port is one map for both: the half this mission closes off is where the escape goes, so the second time through meets the shared rooms from new sides.",
  ],
  endNote: "the end (C4)",
  minNote: "S8 ends on C4.",
  builtNote: "The port is what gets built, for both halves.",
  cutNote: "C2 has a checkpoint just before it (CP4). C3's arrow is the way round they take with him; C4's is him dragged into the net shed, where Mission 10 starts. The frame-up in C4 is the breakdown's provisional beat, not locked.",
  generator: [
    "<b>A working fish port:</b> quays a metre over the water with boats moored along them (full-height cover in the water), crates, tubs, ice trucks, bollards and net piles.",
    "<b>An auction hall:</b> a big covered floor with rows of tubs, stacked polystyrene boxes, a weigh station, and a gallery and office along one wall behind glass.",
    "<b>Port buildings:</b> an ice plant (crushers, a chute, an ice store), a cold room, a brine room, a packing room, a racked cold storage, a net shed.",
    "<b>Narrow ways:</b> an alley between the buildings and a back lane, with trucks, tricycles and drums staggered along them.",
  ],
  gameplay: [
    "<b>Him with The Despot's people behind him</b> from F6 to F12 (as Mission 8's way out).",
    "<b>Racked aisles</b> that block sight, with cross gaps (the cold storage).",
    "<b>Breakable stacks</b> of polystyrene boxes and tubs, ice and fish on the floor (wet, slippery is your call).",
  ],
  calls: [
    "The auction hall as the big fight, with The Despot pinned above it: the reason to be there.",
    "The way round by the back lane, so the quay comes late and the boat last.",
    "The Criminal named by a wounded gunman (I3): one way of several.",
    "The capture at the boat, in a cutscene.",
    "No live civilians or workers (as Missions 2 to 8): a port before dawn.",
  ],
  open: [
    "Time of day (before dawn here: the auction's hour) and how they arrive (by car through the gate here).",
    "Who is murdered, how his gun is used, and how The Despot gets away (C4: provisional).",
    "How The Criminal is revealed (a wounded gunman here: or seen, overheard, a document).",
    "How he is overpowered (a cutscene ambush here).",
    "Whether The Despot's people fight beside him or only follow.",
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
const OVERHEARD = resolveOverheard(["F3","F8","F11"].map(fight => ({ fight })), FIGHTS,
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
