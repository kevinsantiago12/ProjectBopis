// Paper layout for Mission 10, the commercial fish port, part II (the user's campaign breakdown, 2026-11-28; lore LEVEL SCENARIO —
// MISSION 10). Act II, chapter 5, the end of Act II. Level: Lvl_10_FishPortEscape.
//   node Tools/LevelGen/layout_linear_fishportescape.mjs
// writes Design Document/Linear_FishPortEscape_Layout.html and .json.
// Mission 9's port (layout_linear_fishport.mjs), the same copy of its geometry, run the other way: east to west, through the half
// Mission 9 kept shut (the fuel depot, the loading dock, the west quay, the landing ramps, the breakwater) and through the shared
// rooms from new sides. Damaged since: a burning boat, a burnt-out truck, fallen stacks.
// The scenario's shape: held to be killed; he breaks free; a desperate escape, isolated and hunted; he re-arms as he goes; face to
// face with The Criminal near the end; shot twice, into the harbour, cut to black. The lead is "he" here (Claude-Rules §7).
// Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is what gets built.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_FishPortEscape_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_FishPortEscape_Layout.json");

const SECMAP = { NETS: 1, FUEL: 2, DOCK: 3, CSW: 3, QE3: 3, QE2: 4, QE1: 5, HALL: 6, ICE: 7, QW: 8, BW: 9 };
const PROF_SET = { h0: -1, scale: 5, lines: [0], vy: 88 };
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
  { id: 1, name: "The net shed", ground: "ground", kind: "cutscene + fight",
    what: "Where they dragged him at the end of Mission 9: nets, an ice cart, a bench. He breaks free (C1) and takes a pistol.",
    label: { 0: [128, 61.4] } },
  { id: 2, name: "The fuel depot", ground: "ground", kind: "fights",
    what: "New: the port's fuel tanks, pumps, a tanker, drums, the captors' van (I1). Out the back of the net shed, away from the quay.",
    label: { 0: [104.6, 81.6] } },
  { id: 3, name: "The loading dock, the cold storage", ground: "ground", kind: "fights",
    what: "The reefer trucks at the dock, then the cold storage from the south through its dock doors, the other way from Mission 9, and out onto the quay.",
    label: { 0: [128.6, 50.6] } },
  { id: 4, name: "The quay", ground: "ground", kind: "fight",
    what: "West along the quay Mission 9 went east along: a burning boat, the truck, the crates.",
    label: { 0: [76, 0.6] } },
  { id: 5, name: "The west quay", ground: "ground", kind: "fight",
    what: "New: the crates that closed it in Mission 9 are knocked down; the quay in front of the auction hall, a burnt-out truck at its far end.",
    label: { 0: [31, 0.6] } },
  { id: 6, name: "The auction hall", ground: "ground", kind: "wave encounter",
    what: "From the north this time, through the quay's roller door: tubs overturned, stacks fallen, the gallery's glass shot out. Waves (F8). A dead man's radio (I2).",
    label: { 0: [31, 55.4] } },
  { id: 7, name: "The ice plant", ground: "ground", kind: "fight",
    what: "In by its east door and out by the chute's loading door to the north: the other way from Mission 9.",
    label: { 0: [-12.6, 40] } },
  { id: 8, name: "The landing ramps", ground: "ground", kind: "fight",
    what: "New: where the boats land the catch: tubs, crates, the ramps to the water.",
    label: { 0: [-12.6, 30] } },
  { id: 9, name: "The breakwater", ground: "ground", kind: "fight + the end",
    what: "New: the concrete arm out into the harbour. The Criminal at its end (C2).",
    label: { 0: [8, -10.4] } },
];
const OPENINGS = [...OPEN_BASE, O(0, 112, 52, 116, 52, "roller"), O(0, 122, 52, 126, 52, "roller"), O(0, 20, 26, 23, 26, "roller")];
const BARRIERS = [...GLASS,
  { f: 0, a: [30, 10], b: [30, 22], k: "gate", label: "a burnt-out truck across the quay" },
  { f: 0, a: [72, 22], b: [76, 22], k: "gate", label: "the alley, burning" },
  { f: 0, a: [104, 64], b: [104, 72], k: "gate", label: "the depot's gate, chained" },
  { f: 0, a: [88, 22], b: [92, 22], k: "shutter", label: "the brine room's roller door, down" },
  { f: 0, a: [134, 44], b: [136.4, 44], k: "shutter", label: "the net shed's quay door, padlocked" },
  { f: 0, a: [18, 56], b: [21, 56], k: "shutter", label: "the ice plant's yard door, jammed" },
];
const STAIRS = STAIRS_BASE.map(s => ({ ...s, sec: 0, dir: "up" }));
const LADDERS = [], DROPS = [];
const COVER = [
  ...COVER_BASE.filter(c => !(c.label === "fishing boat" && c.r[0] === 78) && !(c.label === "box stack" && c.r[0] === 46) && !(c.label === "box stack" && c.r[0] === 58)),
  C(0, 78, 2, 96, 9.6, true, "burning boat"), C(0, 45, 27, 49, 31, false, "fallen boxes"), C(0, 57, 45, 61, 49, false, "fallen boxes"),
  C(0, 136, 72, 139.75, 77, true, "the captors' van"), C(0, 26, 12, 29.75, 20, true, "burnt-out truck"),
  C(0, 40, 30, 42, 34.5, true, "ice boxes"), C(0, 46, 26, 48, 29, true, "half a stack"), C(0, 58, 44, 60, 47, true, "half a stack"), C(0, 50, 45, 52, 51.75, true, "overturned cart"),
];
const ROOFS = [];

const FIGHTS = [
  { id: "F1", sec: 1, room: "The net shed", start: 3, wave: 2, max: 4, trigger: "C1 ends", f: 0,
    foes: [[138, 56], [132, 46], [138.5, 45.4, "c"]], waveDoors: [[134.6, 58.6]], lab: [145, 50],
    note: "A pistol off the man he killed in C1 and close quarters: nets and the ice cart. Two in from the depot, the way out." },
  { id: "F2", sec: 2, room: "The fuel depot", start: 6, wave: 3, max: 6, trigger: "out of the net shed", f: 0,
    foes: [[124, 60], [110, 70, "c"], [118, 76], [130, 70.6], [106, 60], [128, 77]], waveDoors: [[104.6, 68]], lab: [121, 81.6],
    note: "The tanks and the tanker are full height; the pumps low. A rifle in the van (I1). Three over the back lane's gate." },
  { id: "F3", sec: 3, room: "The loading dock", start: 4, wave: 2, max: 4, trigger: "past the tanks", f: 0,
    foes: [[108, 58.6], [114, 55, "c"], [128, 55], [119, 53]], waveDoors: [[124, 52.6]], lab: [134, 64.6],
    note: "Two reefer trucks backed onto the dock doors. Two out of the cold storage." },
  { id: "F4", sec: 3, room: "The cold storage, from the south", start: 6, wave: 2, max: 5, trigger: "through the dock doors", f: 0,
    foes: [[119.5, 30], [124.5, 44, "c"], [109.5, 30], [129, 44], [114.5, 28], [124.5, 28, "c"]], waveDoors: [[110, 22.6]], lab: [117, 57.4],
    note: "The aisles from the other end; the forklift left across aisle B since Mission 9. Two in from the quay." },
  { id: "F5", sec: 3, room: "The quay's east end", start: 5, wave: 2, max: 5, trigger: "out of the north door", f: 0,
    foes: [[106, 12], [118, 12, "c"], [126, 19], [114, 19.6], [122, 18.4]], waveDoors: [[128.6, 12]], lab: [117, 6],
    note: "Out of the door Mission 9 went in by, so the quay is met from the south. Two along from the east quay." },
  { id: "F6", sec: 4, room: "The quay, going west", start: 6, wave: 3, max: 6, trigger: "past the container", f: 0,
    foes: [[84, 18], [78, 12, "c"], [92, 12.5], [76, 20], [96, 20, "c"], [88, 11]], waveDoors: [[71.4, 16]], lab: [88, 6],
    note: "The burning boat lights it. The same crates and truck as Mission 9, from the east. Three from the west quay." },
  { id: "F7", sec: 5, room: "The west quay", start: 6, wave: 2, max: 6, trigger: "over the fallen crates", f: 0,
    foes: [[64, 19], [52, 21, "c"], [46, 13], [38, 18], [34, 12, "c"], [60, 11]], waveDoors: [[39, 22.6], [31, 16]], lab: [52, 6],
    note: "New ground: the crate stack and the ice truck, the burnt-out truck closing its end. Two out of the hall's door." },
  { id: "F8", sec: 6, room: "The auction hall, from the north", kind: "waves", start: 6, wave: 12, max: 6, killTo: 18, trigger: "into the hall", f: 0,
    waves: [{ n: 6, from: "on the floor, among the overturned tubs" }, { n: 6, from: "down the gallery stair" }, { n: 6, from: "in from the alley door, behind him" }],
    opens: "the ice plant door",
    foes: [[56, 28], [50, 36], [64, 30], [36, 32], [60, 40], [48, 46, "c"]], waveDoors: [[40.4, 49], [71.4, 31.5], [63, 22.6]], lab: [51, 57.4],
    note: "The mid room of the two missions, from its third side. Two of the box stacks have come down. Kill 18, at most 6 up." },
  { id: "F9", sec: 7, room: "The ice plant", start: 5, wave: 2, max: 5, trigger: "through the east door", f: 0,
    foes: [[16, 44], [26, 50, "c"], [12, 52], [16, 36], [27, 34]], waveDoors: [[19.5, 55.4]], lab: [20, 60],
    note: "From the east this time, out by the chute door north. Two through the jammed yard door." },
  { id: "F10", sec: 8, room: "The landing ramps", start: 6, wave: 2, max: 6, trigger: "out of the chute door", f: 0,
    foes: [[10, 12], [18, 16, "c"], [24, 14], [6, 22], [14, 24], [22, 20]], waveDoors: [[3, -2]], lab: [14, 6],
    note: "Tubs and crates, the water on one side. Two off the breakwater: The Criminal's own men." },
  { id: "F11", sec: 9, room: "The breakwater", start: 4, wave: 0, max: 4, trigger: "onto the breakwater", f: 0,
    foes: [[3, 4], [1.5, -2, "c"], [4.5, -8], [2, -10]], waveDoors: [], lab: [-8, 2],
    note: "Six metres wide, water both sides: nothing to hide behind but a bollard. Then him." },
];
const INSPECTS = [
  { id: "I1", f: 0, x: 135, y: 74.5, sec: 2, name: "The captors' van", req: false,
    src: "scenario", what: "He gradually recovers the means to defend himself.", sug: "A rifle and magazines in the back; the radio on: the police want him for the associate's murder.", does: "" },
  { id: "I2", f: 0, x: 66, y: 30, sec: 6, name: "A dead man's radio", req: false,
    src: "scenario", what: "The organisation understands his knowledge is a serious threat to its political ambitions.", sug: "The Criminal's voice on it: he's coming to see it finished himself, at the breakwater where his boat ties up.", does: "" },
];
const CUTS = [
  { id: "C1", f: 0, x: 137.5, y: 53, sec: 1, at: "the level's start", src: "scenario",
    shows: "In the net shed, tied, the gunmen getting ready to kill him and dispose of the body. He breaks free and takes one of their pistols. F1 starts as it ends.",
    path: [] },
  { id: "C2", f: 0, x: 4.4, y: -6, sec: 9, at: "the end of the breakwater", src: "scenario",
    shows: "The Criminal, furious: the network he's broken, a feud he never understood; the container he couldn't save, and two more loads going out in a couple of days. Shot twice, the shoulder and the side; into the harbour; the water closes over him. Cut to black. The end of Act II.",
    path: [[4.5, -9], [8, -11]] },
];
const CUT_S = [5, 12];
const CHECKPOINTS = [
  { id: "CP1", f: 0, x: 137.4, y: 51, sec: 1, at: "level start (after C1)" },
  { id: "CP2", f: 0, x: 133, y: 60.6, sec: 2, at: "out of the net shed, F1 done" },
  { id: "CP3", f: 0, x: 117.4, y: 57.4, sec: 3, at: "the loading dock, F2 done" },
  { id: "CP4", f: 0, x: 114.5, y: 50.6, sec: 3, at: "inside the dock door, F3 done" },
  { id: "CP5", f: 0, x: 110, y: 24, sec: 3, at: "the north door, F4 done" },
  { id: "CP6", f: 0, x: 103, y: 20.6, sec: 4, at: "the quay, F5 done" },
  { id: "CP7", f: 0, x: 73, y: 16, sec: 5, at: "the west quay, F6 done" },
  { id: "CP8", f: 0, x: 39, y: 24.6, sec: 6, at: "inside the hall's door, F7 done" },
  { id: "CP9", f: 0, x: 28.4, y: 41.5, sec: 7, at: "the ice plant, F8 done" },
  { id: "CP10", f: 0, x: 21.5, y: 24.6, sec: 8, at: "the chute door, F9 done" },
  { id: "CP11", f: 0, x: 3, y: 9, sec: 9, at: "the foot of the breakwater, F10 done" },
];
const PICKUPS = [
  { f: 0, x: 139, y: 57, label: "first aid" }, { f: 0, x: 138, y: 60, label: "first aid" }, { f: 0, x: 105, y: 76, label: "weapon: a shotgun" },
  { f: 0, x: 129.4, y: 56.6, label: "first aid" }, { f: 0, x: 104.6, y: 27, label: "first aid" }, { f: 0, x: 104.4, y: 12, label: "first aid" },
  { f: 0, x: 73, y: 20.6, label: "first aid" }, { f: 0, x: 31, y: 23.4, label: "first aid" }, { f: 0, x: 31, y: 50, label: "weapon: a rifle" },
  { f: 0, x: 11, y: 27.6, label: "first aid" }, { f: 0, x: 1.4, y: 24.4, label: "first aid" },
];
const ARMS = "not set yet: he starts with a captor's pistol and picks up more as he goes (I1, the shotgun in the depot, the rifle in the hall); they're the network's professional men";
const CIVILIANS = [];
const CONNECTORS = [
  { from: 1, to: 2, f: 0, a: [134, 58], b: [135.2, 58], note: "out the back of the net shed" },
  { from: 2, to: 3, f: 0, a: [104, 58], b: [130, 58], note: "onto the loading dock" },
  { from: 3, to: 4, f: 0, a: [104, 10], b: [104, 22], note: "along the quay" },
  { from: 4, to: 5, f: 0, a: [72, 10], b: [72, 22], note: "over the fallen crates" },
  { from: 5, to: 6, f: 0, a: [36, 22], b: [42, 22], note: "the hall's roller door" },
  { from: 6, to: 7, f: 0, a: [30, 40], b: [30, 43], note: "the ice plant's east door" },
  { from: 7, to: 8, f: 0, a: [20, 26], b: [23, 26], note: "the chute's loading door" },
  { from: 8, to: 9, f: 0, a: [0, 10], b: [6, 10], note: "onto the breakwater" },
];
const STREAM_NOTE = "Mission 9's port, east to west: the shed and the depot (1, 2), the cold storage and the quay (3, 4), the west quay and the hall (5, 6), the ice plant, the ramps and the breakwater (7 to 9). "
  + "The yard, the gallery, the back lane and the sheds Mission 9 used are shut off this time: a burning alley, a chained gate, roller doors down.";
const START = { f: 0, x: 137.5, y: 53 };
const TRAIL_ON = false, PROF_START = "the net shed";

const ROUTE = [
  { sec: 1, f: 0, pts: [[137.5, 53], [135.6, 56.5], [134.6, 57.4], [134.6, 58]] },
  { sec: 2, f: 0, pts: [[134.6, 58], [134.6, 59], [132.6, 61], [132, 70], [120, 70], [118.5, 60], [117, 58]] },
  { sec: 3, f: 0, pts: [[117, 58], [117, 56], [114, 53], [114, 52], [114.5, 49], [114.5, 41], [110, 38], [110, 24], [110, 22], [110, 20.5], [104, 20.5]] },
  { sec: 4, f: 0, pts: [[104, 20.5], [98, 20.4], [92.6, 20.4], [90.5, 14.6], [80, 15.5], [72, 16]] },
  { sec: 5, f: 0, pts: [[72, 16], [60, 13.5], [54.5, 13], [54.5, 20.5], [45, 20.5], [39, 21], [39, 22]] },
  { sec: 6, f: 0, pts: [[39, 22], [39, 24], [44, 26], [44, 37.8], [36, 38.5], [31, 41.5], [30, 41.5]] },
  { sec: 7, f: 0, pts: [[30, 41.5], [28, 41.5], [28, 36], [21.5, 35.5], [21.5, 27], [21.5, 26]] },
  { sec: 8, f: 0, pts: [[21.5, 26], [21.5, 24.5], [12, 20], [3, 18], [3, 10]] },
  { sec: 9, f: 0, pts: [[3, 10], [3, -3], [5, -5], [5, -8]] },
];

const META = {
  mission: 10, subject: "the commercial fish port, part II", act: "act II, chapter 5, the end of act II", level: "Lvl_10_FishPortEscape",
  script: "layout_linear_fishportescape.mjs", out: "Linear_FishPortEscape_Layout", h1: "Fish Port Escape Linear Layout",
  lede: "Mission 10 from your campaign breakdown: <b>held in the net shed to be killed</b>, framed for a murder, he <b>breaks free</b> (C1, F1) and runs. <b>Mission 9's port the other way</b>, east to west, through <b>the half it kept shut</b>: <b>the fuel depot</b>, where he re-arms (F2, I1), <b>the loading dock and the cold storage from the south</b> (F3 to F5), <b>the quay going west</b> past a burning boat (F6), <b>the west quay</b> (F7), <b>the auction hall from its third side</b> (F8, waves), <b>the ice plant</b> east to north (F9), <b>the landing ramps</b> (F10), and <b>the breakwater</b>, where The Criminal is waiting (F11, C2): shot twice and into the harbour, cut to black.",
  floorsStat: "level: the ground (the gallery shut)",
  sheetTitle: "The port, the other way", sheetMeta: "about 140 × 90 m with the harbour · Mission 9's port, damaged",
  vb: { 0: [-14, -14, 166, 100] }, t: { 0: 1.1 },
  floors: [
    [0, "Ground", "S1 the net shed (C1, F1) · S2 the fuel depot (F2, I1) · S3 the dock and the cold storage (F3, F4, F5) · S4 the quay (F6) · S5 the west quay (F7) · S6 the hall (F8, I2) · S7 the ice plant (F9) · S8 the landing ramps (F10) · S9 the breakwater (F11, C2)"],
  ],
  legendOpen: "Open ground (the quays, the depot, the breakwater)", legendOff: "Not entered (sheds, stores, the plant)", legendVoid: "Water (the harbour)",
  legendPick: "First aid, weapons",
  sheetNote: "The same port as Mission 9, so the same pieces build both. What's changed: the boat moored off the quay is burning, a burnt-out truck closes the west quay, two of the hall's box stacks have come down, the forklift is left across a cold storage aisle, and the crates that closed the west quay are knocked down. The yard, the gallery, the alley, the back lane and the sheds (no section here) are shut this time.",
  profTitle: "Out of the port",
  order: [
    [1, "C1, the net shed", ["F1"]], [2, "the fuel depot, the van (I1)", ["F2"]], [3, "the dock, the cold storage from the south, the quay's east end", ["F3", "F4", "F5"]],
    [4, "the quay going west", ["F6"]], [5, "the west quay", ["F7"]], [6, "the hall from the north (waves), the radio (I2)", ["F8"]],
    [7, "the ice plant, east to north", ["F9"]], [8, "the landing ramps", ["F10"]], [9, "the breakwater, C2", ["F11"]],
  ],
  notes: [
    "<b>Familiar, not identical, as the scenario asks.</b> Four of the nine sections are spaces Mission 9 never opened (the depot, the dock, the west quay, the ramps and the breakwater); the other four are shared rooms met from new sides.",
    "<b>Not a reverse run (your rule).</b> The cold storage is crossed south to north (Mission 9: north door, west aisle, east door); the quay is met coming out of a door Mission 9 went in by; the hall from its north door (Mission 9: the west door, then the gallery); the ice plant east to north (Mission 9: south to east). Only the stretch of quay in S4 is the same ground the other way, and its fight comes at it from the east with a burning boat beside it.",
    "<b>Re-arming.</b> He starts with a captor's pistol (C1) and picks up more as he goes: the van's rifle (I1), a shotgun in the depot, a rifle in the hall. The fights grow with what he has.",
    "<b>Alone.</b> Nobody follows him and nobody helps: no Isa (she isn't in Act II), no Despot's people. The radio (I2) tells him who's waiting at the end.",
  ],
  endNote: "the end (C2)",
  minNote: "S9 ends on C2.",
  builtNote: "The port is Mission 9's.",
  cutNote: "C2 ends the level and Act II: its arrow is him going into the water. No rescue is shown (the scenario).",
  generator: [
    "<b>The port's other half:</b> a fuel depot (tanks, pumps, a tanker), a loading dock with reefer trucks, landing ramps, a concrete breakwater out into the harbour.",
    "<b>Damage states</b> on Mission 9's pieces: a burning boat, a burnt-out truck, fallen box stacks, a forklift left across an aisle, crates knocked down.",
  ],
  gameplay: [
    "<b>A start with almost nothing:</b> a captor's pistol, then pickups through the level (the van, the depot, the hall).",
    "<b>Fire as light</b> (the burning boat) on a night or pre-dawn quay.",
    "<b>The end in a cutscene:</b> shot, into the water (whether he can be seen going under is your call).",
  ],
  calls: [
    "The net shed as the start (where Mission 9 left him).",
    "The breakwater as the end: The Criminal's boat ties up there, and the water is right there.",
    "The hall again as the mid room of the two missions.",
    "No Isa, nobody following, no live workers.",
  ],
  open: [
    "Where he's held and how he breaks free (the net shed and a cutscene here).",
    "How he re-arms (a captor's pistol, the van, pickups here).",
    "Whether The Criminal is a fight, a standoff or a cutscene (a cutscene here, after his men on the breakwater).",
    "Time of day (the same night as Mission 9 here, before dawn).",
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
const OVERHEARD = resolveOverheard(["F3","F7","F10"].map(fight => ({ fight })), FIGHTS,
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
