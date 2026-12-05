// Paper layout for Mission 14, The Criminal's estate / compound, part I (the user's campaign breakdown, 2026-11-28; lore LEVEL
// SCENARIO — MISSION 14). Act III, chapter 4. Level: Lvl_14_Estate.
//   node Tools/LevelGen/layout_linear_estate.mjs
// writes Design Document/Linear_Estate_Layout.html and .json.
// Forked from layout_linear_hotel.mjs (Mission 8). Metres from the NW corner, x east, y south. The estate is shared with Mission
// 15 (layout_linear_estatefinale.mjs): this mission plays the grounds, that one the residence.
// The scenario's shape: "Deal with the Devil" at the hideout (a cutscene); alone into the last stronghold, through its grounds,
// service buildings and ancillary structures; the opposition concentrating toward the main residence; the first half of one
// extended finale, unresolved: it ends at the residence. The lead is "he" (Claude-Rules §7). Gunmen and pickups are rough guides.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_Estate_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_Estate_Layout.json");

const SECMAP = { ROAD: 1, SY: 1, GAR: 2, STAFF: 3, KG: 3, BAR: 4, COCK: 5, WW: 5, GDNw: 6, DRV: 6, GDNe: 7, POOL: 8, PH: 9, TER: 10 };
const PROF_SET = { h0: -1, scale: 5, lines: [0], vy: 88 };
// ---------------------------------------------------------------------------------------------------------------
// The estate (shared by Missions 14 and 15; layout_linear_estate.mjs and layout_linear_estatefinale.mjs carry the same copy).
// Two sheets: 0 the grounds and the residence's ground floor, 1 the residence's upper floor (+5).
// Each mission gives the areas their sections (SECMAP); anything it leaves out is section 0: drawn, not played.
const STOREY = 5, SHEETS = [0, 1], FH = f => +(f * STOREY).toFixed(2);
const fName = f => (f === 0 ? "ground" : `the residence's upper floor, +${FH(f)}`);
const hName = h => (h === 0 ? "ground" : h < 0 ? `${h}` : `+${String(+h.toFixed(1)).replace(/\.0$/, "")}`);
const TINT = [100, 101];
const PROF = PROF_SET || { h0: -1, scale: 5, lines: [0, 5], vy: 60 };
const BLD = [0, 0, 0, 0];
const A = (id, f, kind, x0, y0, x1, y1, label = "", o = {}) => ({ id, sec: SECMAP[id] || 0, f, kind, x0, y0, x1, y1, h: FH(f), label, ...o });
const OFF = (id, f, x0, y0, x1, y1, label = "", h = FH(f) + 4) => A(id, f, "off", x0, y0, x1, y1, label, { h });
const AREAS = [
  // outside the wall
  A("ROAD", 0, "flat", 0, 100, 30, 106, "the road"), OFF("ROADe", 0, 30, 100, 140, 106, "the road, the wall", 3),
  // the service side (west)
  A("SY", 0, "flat", 2, 78, 40, 100, "service yard"), A("GAR", 0, "room", 2, 58, 24, 78, "motor pool"), A("STAFF", 0, "room", 24, 58, 40, 78, "staff quarters"),
  A("KG", 0, "flat", 2, 46, 44, 58, "kitchen garden"), A("BAR", 0, "room", 2, 22, 24, 46, "guards' barracks"), A("COCK", 0, "room", 24, 22, 44, 46, "the cockpit"),
  OFF("WL", 0, 2, 2, 44, 22, "the west lawn's trees, the generator house", 6), OFF("WWn", 0, 44, 2, 50, 36, "trees", 6), A("WW", 0, "flat", 44, 36, 50, 50, "west walk"),
  // the gardens, the pool, the terrace
  A("GDNw", 0, "flat", 44, 58, 75, 98, "the gardens"), A("GDNe", 0, "flat", 75, 58, 106, 98), A("DRV", 0, "flat", 44, 50, 106, 58, "the drive"),
  A("TERw", 0, "flat", 50, 44, 70, 50), A("TER", 0, "flat", 70, 44, 138, 50, "front terrace"), A("POOL", 0, "flat", 106, 50, 138, 80, "pool terrace"), A("POOLw", 0, "void", 112, 56, 130, 70, "the pool"),
  A("PH", 0, "room", 112, 80, 138, 98, "pool house"), OFF("GATEm", 0, 106, 80, 112, 100, "", 3),
  // the residence: the ground floor
  A("KIT", 0, "room", 50, 8, 62, 24, "kitchen"), A("SRV", 0, "room", 50, 24, 62, 44, "servants' hall"),
  A("GH", 0, "room", 62, 8, 86, 30, "great hall"), A("SALA", 0, "room", 62, 30, 86, 44, "sala"),
  A("DIN", 0, "room", 86, 8, 106, 24, "dining room"), A("TRO", 0, "room", 86, 24, 106, 44, "trophy room"),
  A("COURT", 0, "flat", 106, 8, 122, 44, "east court"), OFF("GST", 0, 122, 8, 138, 44, "guesthouse", 8),
  // 1: the upper floor
  A("GALn", 1, "flat", 62, 8, 86, 12, "gallery"), A("GALe", 1, "flat", 82, 12, 86, 30), A("GHv", 1, "void", 62, 12, 82, 30, "the great hall below"),
  A("LIB", 1, "room", 50, 8, 62, 24, "library"), A("UPW", 1, "room", 50, 24, 62, 44, "rooms"), A("UPC", 1, "room", 62, 30, 86, 44, "the upper landing"),
  A("STUDY", 1, "room", 86, 8, 106, 24, "his study"), A("SUITE", 1, "room", 86, 24, 106, 44, "the master suite"),
  // garden walls (2 m), last so they cut the open ground: the drive from the parterre, the parterre from the fountain court, that from the pool
  OFF("WALLd1", 0, 44, 57.6, 58, 58.4, "", 2), OFF("WALLd2", 0, 62, 57.6, 106, 58.4, "", 2),
  OFF("WALLg1", 0, 74.6, 58.4, 75.4, 78, "", 2), OFF("WALLg2", 0, 74.6, 82, 75.4, 98, "", 2), OFF("WALLv", 0, 74.6, 50, 75.4, 57.6, "", 2),
  OFF("WALLp1", 0, 105.6, 50, 106.4, 68, "", 2), OFF("WALLp2", 0, 105.6, 76, 106.4, 98, "", 2),
];
const O = (f, ax, ay, bx, by, k = "door1") => ({ f, a: [ax, ay], b: [bx, by], k });
const OPEN_BASE = [
  // the grounds' buildings
  O(0, 10, 78, 14, 78, "roller"), O(0, 24, 63, 24, 65, "double"), O(0, 36, 58, 38.4, 58, "double"), O(0, 12, 46, 14.4, 46, "double"),
  O(0, 24, 29, 24, 31, "double"), O(0, 44, 40, 44, 42, "double"), O(0, 112, 86, 112, 88.4, "double"), O(0, 132, 80, 134.4, 80, "double"), O(0, 124, 80, 126.4, 80, "double"),
  // the residence
  O(0, 72, 44, 76, 44, "front doors"), O(0, 50, 36, 50, 37.2, "side door"), O(0, 72, 30, 76, 30, "arch"), O(0, 62, 18, 62, 20.4, "double"),
  O(0, 86, 14, 86, 16.4, "double"), O(0, 94, 24, 96.4, 24, "double"), O(0, 54, 24, 55.2, 24), O(0, 106, 30, 106, 31.2, "double"),
  O(1, 92, 24, 94.4, 24, "double"), O(1, 86, 18, 86, 20.4, "double"), O(1, 72, 30, 74.4, 30, "double"),
];
const STAIR_G = [63, 12, 67, 26];    // the grand stair in the great hall, up north to the gallery
const STAIR_E = [101, 36, 105, 43.75];  // the trophy room's stair, up north to the master suite
const STAIRS_BASE = [
  { id: "G", f: 0, r: STAIR_G, up: "N", h: 0, rise: STOREY, label: "the grand stair, between the great hall and the gallery" },
  { id: "E", f: 0, r: STAIR_E, up: "N", h: 0, rise: STOREY, label: "the trophy room's stair, up to the master suite" },
];
const RAILS = [{ f: 1, a: [62, 12], b: [82, 12], k: "fence", label: "the gallery's balustrade" }, { f: 1, a: [82, 12], b: [82, 30], k: "fence", label: "" }];
const C = (f, x0, y0, x1, y1, tall, label = "") => ({ f, r: [x0, y0, x1, y1], tall, label });
const COVER_GROUNDS = [
  // the service yard
  C(0, 20, 84, 26, 87.5, true, "truck"), C(0, 30, 90, 35, 92.4, true, "SUV"), C(0, 4, 88, 8, 90, false, "fuel pump"), C(0, 30, 80, 34, 82, false, "drums"),
  C(0, 6, 94, 10, 96.6, true, "guard hut"), C(0, 20, 90, 23, 93, true, "water tower"), C(0, 28, 93, 31, 96, true, "pallets"), C(0, 36, 84, 39.75, 88, true, "generator"),
  // the motor pool
  C(0, 4, 62, 9, 67, true, "car"), C(0, 14, 62, 19, 67, true, "car"), C(0, 4, 70, 9, 75, true, "car"), C(0, 18, 70, 22, 74, true, "lift"), C(0, 2.25, 58.25, 8, 60, false, "workbench"),
  // the staff quarters
  C(0, 28, 66, 28.4, 77.75, true, "partition"), C(0, 32, 58.25, 32.4, 62, true, "partition"), C(0, 34, 70, 39.75, 72, false, "table"), C(0, 30, 74, 31.6, 77.75, true, "bunk"),
  // the kitchen garden
  C(0, 6, 50, 14, 52, false, "vegetable beds"), C(0, 22, 49, 30, 51, false, "vegetable beds"), C(0, 16, 54, 18, 56, true, "water tank"), C(0, 20, 48, 24, 52.4, true, "chicken coop"), C(0, 32, 52, 36, 56.4, true, "shed"),
  C(0, 40, 47, 43.75, 50, true, "trellis"),
  // the barracks
  C(0, 4, 24, 8, 30, true, "bunks"), C(0, 4, 38, 8, 44, true, "bunks"), C(0, 16, 32, 21, 34, true, "bunks"), C(0, 10, 36, 14, 38, false, "table"),
  C(0, 18, 22.25, 23.75, 24, true, "lockers"), C(0, 18, 40, 23.75, 42, true, "gun racks"),
  // the cockpit: tiered seats round a low-walled pit
  C(0, 27, 24, 41, 26, true, "seats"), C(0, 27, 42, 41, 43.75, true, "seats"), C(0, 40, 28, 42, 39, true, "seats"), C(0, 30, 30, 38, 38, false, "the pit's wall"),
  C(0, 24.25, 37, 26, 40, false, "cages"),
  // the gardens: hedged beds, a fountain, palms, the drive
  C(0, 56, 60.6, 64, 62.2, true, "hedge"), C(0, 46, 64, 54, 66, true, "hedge"), C(0, 48, 70, 50, 80, true, "hedge"), C(0, 54, 70, 64, 72, true, "hedge"),
  C(0, 56, 76, 58, 90, true, "hedge"), C(0, 46, 86, 54, 88, true, "hedge"), C(0, 60, 84, 70, 86, true, "hedge"), C(0, 62, 88, 64, 97.75, true, "hedge"), C(0, 70, 90, 74.4, 92, true, "hedge"), C(0, 80, 70, 88, 78, true, "fountain"),
  C(0, 84, 60, 86, 70, true, "hedge"), C(0, 75.4, 64, 80, 66, true, "hedge"), C(0, 75.4, 88, 79, 90, true, "hedge"), C(0, 102, 80, 105.6, 82, true, "hedge"), C(0, 90, 62, 100, 64, true, "hedge"), C(0, 92, 72, 102, 74, true, "hedge"), C(0, 84, 80, 86, 90, true, "hedge"),
  C(0, 90, 88, 100, 90, true, "hedge"), C(0, 78, 92, 84, 94, true, "hedge"), C(0, 66, 94, 70, 97.75, true, "gazebo"),
  C(0, 52, 52, 54, 54, true, "palm"), C(0, 66, 52, 68, 54, true, "palm"), C(0, 82, 52, 84, 54, true, "palm"), C(0, 96, 52, 98, 54, true, "palm"),
  C(0, 44.25, 46, 45.75, 47.5, true, "palm"), C(0, 79, 44.25, 81, 47.2, true, "potted palm"), C(0, 99, 44.25, 101, 47.2, true, "potted palm"), C(0, 119, 44.25, 121, 47.2, true, "potted palm"),
  C(0, 89, 46.8, 91, 49.75, true, "potted palm"), C(0, 109, 46.8, 111, 49.75, true, "potted palm"), C(0, 129, 46.8, 131, 49.75, true, "potted palm"),
  // the pool terrace, the pool house
  C(0, 108, 52, 111, 55, false, "loungers"), C(0, 132, 52, 136, 56, true, "cabana"), C(0, 108, 74, 112, 78, true, "bar"), C(0, 132, 72, 137.75, 77.5, true, "cabana"),
  C(0, 118, 72, 122, 74, false, "loungers"), C(0, 126, 52, 129, 54, false, "loungers"),
  C(0, 116, 84, 122, 86, false, "sofas"), C(0, 126, 88, 130, 96, true, "bar"), C(0, 114, 92, 118, 97.75, true, "changing rooms"), C(0, 132, 84, 137.75, 86, false, "table"),
];
const COVER_HOUSE = [
  // the sala
  C(0, 66, 34, 70, 36, false, "sofas"), C(0, 78, 34, 82, 36, false, "sofas"), C(0, 70.4, 38, 71.6, 39.2, true, "column"), C(0, 76.4, 38, 77.6, 39.2, true, "column"),
  C(0, 62.25, 40, 64, 43.75, true, "cabinet"), C(0, 84, 31, 85.75, 35, true, "piano"), C(0, 72, 31.4, 76, 32.6, false, "console"),
  // the great hall
  C(0, 70.4, 15, 71.6, 16.2, true, "column"), C(0, 78.4, 15, 79.6, 16.2, true, "column"), C(0, 70.4, 23, 71.6, 24.2, true, "column"), C(0, 78.4, 23, 79.6, 24.2, true, "column"),
  C(0, 73, 18, 77, 21, false, "long table"), C(0, 82, 10, 85.75, 12, true, "statue"), C(0, 82, 26, 85.75, 29.75, false, "sofas"), C(0, 68, 8.25, 72, 10, true, "fireplace"),
  // the dining room, the trophy room
  C(0, 90, 13, 102, 17, false, "dining table"), C(0, 104, 8.25, 105.75, 13, true, "sideboard"), C(0, 88, 20, 90, 23.75, true, "cabinet"),
  C(0, 90, 28, 96, 30, true, "trophy cases"), C(0, 90, 36, 96, 38, true, "trophy cases"), C(0, 86.25, 40, 88, 43.75, true, "mounted boar"), C(0, 97, 32, 99, 34, false, "billiards"),
  // the kitchen, the servants' hall
  C(0, 52, 12, 60, 14, true, "ranges"), C(0, 52, 18, 58, 20, false, "island"), C(0, 52, 30, 60, 32, false, "table"), C(0, 58, 38, 61.75, 43.75, true, "linen presses"),
  // the east court
  C(0, 110, 14, 114, 18, true, "fountain"), C(0, 116, 26, 121.75, 30, true, "car"), C(0, 108, 36, 112, 38, false, "planters"), C(0, 116, 38, 120, 43.75, true, "hedge"),
  C(0, 106.25, 22, 108, 26, false, "bench"), C(0, 118, 9, 121.75, 13, true, "garden shed"),
  // 1: the gallery, the study, the suite
  C(1, 84, 8.25, 85.75, 10, true, "statue"), C(1, 66, 8.25, 68, 9.6, false, "bench"), C(1, 82.25, 22, 83.6, 24, false, "chairs"),
  C(1, 92, 12, 100, 15, false, "his desk"), C(1, 86.25, 8.25, 88, 14, true, "bookcases"), C(1, 104, 8.25, 105.75, 16, true, "bookcases"), C(1, 96, 18, 100, 20, false, "sofas"),
  C(1, 90, 30, 98, 36, false, "the bed"), C(1, 86.25, 26, 88, 32, true, "wardrobes"), C(1, 100, 40, 105.75, 43.75, true, "dressing room"), C(1, 98, 26, 100, 28, false, "chairs"),
];

// ---------------------------------------------------------------------------------------------------------------
const SECTIONS = [
  { id: 1, name: "The road, the service yard", ground: "ground", kind: "cutscenes + fight",
    what: "The hideout scene first (C1). Then in alone by the service gate (C2): a truck, an SUV, the guard hut, a generator.",
    label: { 0: [1, 108.4] } },
  { id: 2, name: "The motor pool", ground: "ground", kind: "fight",
    what: "His cars under a roof, a lift, a workbench; a campaign van (I1).",
    label: { 0: [-11, 64] } },
  { id: 3, name: "The staff quarters, the kitchen garden", ground: "ground", kind: "fights",
    what: "Rooms the staff left in a hurry; the vegetable beds, a water tank, a shed.",
    label: { 0: [24.6, 82.4] } },
  { id: 4, name: "The guards' barracks", ground: "ground", kind: "wave encounter",
    what: "Bunks, lockers, gun racks: what's left of his men live here. Waves (F5).",
    label: { 0: [-11, 34] } },
  { id: 5, name: "The cockpit, the west walk", ground: "ground", kind: "fight",
    what: "His private sabungan: tiered seats round a low-walled pit, the cages. Out to the walk along the residence's west wall.",
    label: { 0: [24.6, 19.4] } },
  { id: 6, name: "The gardens, the west side", ground: "ground", kind: "fight",
    what: "The drive and the hedged gardens: palms, beds, the fountain ahead.",
    label: { 0: [44.6, 101.4] } },
  { id: 7, name: "The fountain court", ground: "ground", kind: "fight",
    what: "Through the garden wall to the fountain and the hedges of the gardens' east side.",
    label: { 0: [86, 101.4] } },
  { id: 8, name: "The pool terrace", ground: "ground", kind: "fight",
    what: "Through the wall to the pool terrace: loungers, a bar, cabanas; along the pool's south side.",
    label: { 0: [107, 52.6] } },
  { id: 9, name: "The pool house", ground: "ground", kind: "fight",
    what: "Sofas, a bar, the changing rooms.",
    label: { 0: [112, 101.4] } },
  { id: 10, name: "The front terrace", ground: "ground", kind: "fight + the end",
    what: "Up the pool's east side and along the front terrace, between its potted palms, to the residence's doors (C3).",
    label: { 0: [76, 42.4] } },
];
const OPENINGS = [...OPEN_BASE];
const BARRIERS = [...RAILS,
  { f: 0, a: [2, 100], b: [10, 100], k: "gate", label: "the wall" }, { f: 0, a: [16, 100], b: [30, 100], k: "gate", label: "" },
  { f: 0, a: [106, 44], b: [122, 44], k: "gate", label: "the east court's gate, shut" }, { f: 0, a: [70, 44], b: [70, 50], k: "gate", label: "a hedge across the terrace" },
];
const STAIRS = STAIRS_BASE.map(s => ({ ...s, sec: 0, dir: "up" }));
const LADDERS = [], DROPS = [];
const COVER = [...COVER_GROUNDS, ...COVER_HOUSE];
const ROOFS = [];

const FIGHTS = [
  { id: "F1", sec: 1, room: "The service yard", start: 6, wave: 2, max: 6, trigger: "C2 ends", f: 0,
    foes: [[24, 92], [30, 84, "c"], [36, 95], [18, 80], [8, 84], [38, 80]], waveDoors: [[12, 78.6]], lab: [30, 97.6],
    note: "A truck, an SUV, the guard hut. Two out of the motor pool." },
  { id: "F2", sec: 2, room: "The motor pool", start: 5, wave: 2, max: 5, trigger: "under the roller door", f: 0,
    foes: [[11.6, 64], [20, 60, "c"], [6, 68.5], [16, 76], [22, 70]], waveDoors: [[23.4, 64]], lab: [-6, 70],
    note: "Cars and a lift: close. Two in from the staff quarters." },
  { id: "F3", sec: 3, room: "The staff quarters", start: 4, wave: 2, max: 4, trigger: "the staff door", f: 0,
    foes: [[34, 66], [30, 60, "c"], [38, 75], [26, 74]], waveDoors: [[37.2, 58.6]], lab: [32, 80.4],
    note: "Partitions and bunks. Two in from the garden." },
  { id: "F4", sec: 3, room: "The kitchen garden", start: 5, wave: 2, max: 5, trigger: "out of the staff quarters", f: 0,
    foes: [[26, 53], [18, 48, "c"], [8, 55], [40, 54], [30, 48]], waveDoors: [[13.2, 46.6]], lab: [24, 60.4],
    note: "Low beds, a water tank and a shed. Two out of the barracks." },
  { id: "F5", sec: 4, room: "The guards' barracks", kind: "waves", start: 6, wave: 10, max: 6, killTo: 16, trigger: "the barracks door", f: 0,
    waves: [{ n: 6, from: "among the bunks" }, { n: 5, from: "in from the cockpit" }, { n: 5, from: "in behind him from the garden" }],
    opens: "the cockpit's door",
    foes: [[6, 34], [15, 28, "c"], [20, 37], [11, 42], [3, 22.6], [21, 30]], waveDoors: [[23.4, 30], [13.2, 45.4]], lab: [13, 48.4],
    note: "His men's own building: they fight hardest here. Kill 16, at most 6 up." },
  { id: "F6", sec: 5, room: "The cockpit", start: 6, wave: 2, max: 6, trigger: "through the cockpit door", f: 0,
    foes: [[34, 28], [34, 34, "c"], [26.6, 33], [36, 40.6], [42.6, 26], [43, 44]], waveDoors: [[44.6, 41]], lab: [34, 49],
    note: "The seats are full height round the pit; the pit's wall is low. Two in from the walk." },
  { id: "F7", sec: 6, room: "The gardens, the west side", start: 6, wave: 2, max: 6, trigger: "off the west walk", f: 0,
    foes: [[54, 68], [66, 64, "c"], [52, 80], [64, 74], [51, 84], [68, 92]], waveDoors: [[60, 98.6]], lab: [52, 98.4],
    note: "Hedges, palms and beds: lanes between them. Two from the main gate's side." },
  { id: "F8", sec: 7, room: "The fountain, the east side", start: 6, wave: 3, max: 6, trigger: "at the fountain", f: 0,
    foes: [[82, 66], [88, 68.6, "c"], [96, 80], [102, 68], [92, 94], [100, 60]], waveDoors: [[60, 57]], lab: [94, 98.4],
    note: "More of them now: the residence is close. Three in behind him through the parterre." },
  { id: "F9", sec: 8, room: "The pool terrace", start: 6, wave: 2, max: 6, trigger: "onto the pool terrace", f: 0,
    foes: [[110, 60], [116, 74.6, "c"], [124, 76], [134, 66], [128, 54], [136, 78]], waveDoors: [[125.2, 80.6]], lab: [121, 49],
    note: "The pool is open water: nothing but loungers on its edge, the bar and the cabanas. Two out of the pool house." },
  { id: "F10", sec: 9, room: "The pool house", start: 5, wave: 2, max: 5, trigger: "into the pool house", f: 0,
    foes: [[118, 90], [124, 84, "c"], [132, 92], [120, 96], [136, 88]], waveDoors: [[133.2, 80.6]], lab: [125, 101.4],
    note: "Sofas, a bar, the changing rooms. Two in off the pool's east side." },
  { id: "F11", sec: 10, room: "The front terrace", start: 6, wave: 3, max: 6, trigger: "up the pool's east side", f: 0,
    foes: [[134, 60], [114, 46, "c"], [104, 48.4], [94, 45.6], [84, 48.6], [77, 46.6, "c"]], waveDoors: [[74, 43.4]], lab: [90, 42],
    note: "The most of them so far, between him and the front doors: portico columns, planters. Three out of the doors. Then C3." },
];
const INSPECTS = [
  { id: "I1", f: 0, x: 11.6, y: 60.8, sec: 2, name: "The campaign van", req: false,
    src: "suggestion", what: "", sug: "His face on its side and a slogan: the political power the money bought.", does: "" },
];
const CUTS = [
  { id: "C1", f: 0, x: 4, y: 103, sec: 1, at: "before the level", src: "scenario",
    shows: "Deal with the Devil: the hideout; a man in a clean suit for The Despot's interests. The murder case cleared, Isa back in the police, if he removes The Criminal. He refuses the man and the side; \"You know this guy will keep kidnapping and selling people unless you get rid of him, right?\" He goes anyway, alone.",
    path: [] },
  { id: "C2", f: 0, x: 13, y: 101.4, sec: 1, at: "the service gate", src: "scenario",
    shows: "Night. The estate's wall, the service gate: the last stronghold. F1 starts as it ends.",
    path: [[4, 103], [12, 101]] },
  { id: "C3", f: 0, x: 74, y: 46, sec: 8, at: "the front doors", src: "scenario",
    shows: "The doors of the residence. The assault is underway and goes on inside: the level ends unresolved (Mission 15 starts here).",
    path: [[74, 46], [74, 41]] },
];
const CUT_S = [5, 12];
const CHECKPOINTS = [
  { id: "CP1", f: 0, x: 13, y: 96, sec: 1, at: "level start (after C2)" },
  { id: "CP2", f: 0, x: 12, y: 76.4, sec: 2, at: "the motor pool, F1 done" },
  { id: "CP3", f: 0, x: 25.6, y: 64, sec: 3, at: "the staff door, F2 done" },
  { id: "CP4", f: 0, x: 37.2, y: 56.6, sec: 3, at: "the garden, F3 done" },
  { id: "CP5", f: 0, x: 13.2, y: 47.6, sec: 4, at: "the barracks door, F4 done (Checkpoint Before F5)" },
  { id: "CP6", f: 0, x: 25.6, y: 30, sec: 5, at: "the cockpit door, F5 done" },
  { id: "CP7", f: 0, x: 47, y: 47, sec: 6, at: "the west walk, F6 done" },
  { id: "CP8", f: 0, x: 74.8, y: 81.6, sec: 7, at: "the fountain, F7 done" },
  { id: "CP9", f: 0, x: 108, y: 71, sec: 8, at: "the pool terrace, F8 done" },
  { id: "CP10", f: 0, x: 125.2, y: 81.6, sec: 9, at: "the pool house door, F9 done" },
  { id: "CP11", f: 0, x: 131, y: 76, sec: 10, at: "the pool's east side, F10 done (Checkpoint Before F11)" },
];
const PICKUPS = [
  { f: 0, x: 3, y: 98, label: "first aid" }, { f: 0, x: 23, y: 77, label: "first aid" }, { f: 0, x: 39, y: 77, label: "first aid" },
  { f: 0, x: 3, y: 57, label: "first aid" }, { f: 0, x: 3, y: 45, label: "first aid" }, { f: 0, x: 43, y: 23, label: "first aid" },
  { f: 0, x: 45, y: 37.5, label: "first aid" }, { f: 0, x: 46, y: 97, label: "first aid" }, { f: 0, x: 105, y: 97, label: "first aid" },
  { f: 0, x: 137, y: 51, label: "first aid" }, { f: 0, x: 137, y: 97, label: "first aid" }, { f: 0, x: 111, y: 49, label: "first aid" },
];
const ARMS = "not set yet: the remaining gunmen and his security, the best left to him; the residence's guard heaviest";
const CIVILIANS = [];
const CONNECTORS = [
  { from: 1, to: 2, f: 0, a: [10, 78], b: [14, 78], note: "the motor pool's roller door" },
  { from: 2, to: 3, f: 0, a: [24, 63], b: [24, 65], note: "the staff door" },
  { from: 3, to: 4, f: 0, a: [12, 46], b: [14.4, 46], note: "the barracks door" },
  { from: 4, to: 5, f: 0, a: [24, 29], b: [24, 31], note: "the cockpit door" },
  { from: 5, to: 6, f: 0, a: [44, 50], b: [50, 50], note: "off the walk onto the drive" },
  { from: 6, to: 7, f: 0, a: [75, 58], b: [75, 98], note: "past the fountain" },
  { from: 7, to: 8, f: 0, a: [106, 68], b: [106, 76], note: "through the wall to the pool" },
  { from: 8, to: 9, f: 0, a: [124, 80], b: [126.4, 80], note: "the pool house door" },
  { from: 9, to: 10, f: 0, a: [132, 80], b: [134.4, 80], note: "out by its north door" },
];
const STREAM_NOTE = "Round the grounds to the house: the service side (1 to 3), the barracks and the cockpit (4, 5), the gardens (6, 7), the pool house and the terrace (8). "
  + "The residence is drawn but shut: Mission 15 plays it, from the front doors this level ends at.";
const START = { f: 0, x: 4, y: 103 };
const TRAIL_ON = false, PROF_START = "the road";

const ROUTE = [
  { sec: 1, f: 0, pts: [[4, 103], [13, 101], [13, 92], [17, 82.6], [12, 79], [12, 78]] },
  { sec: 2, f: 0, pts: [[12, 78], [12, 68.5], [20, 68.5], [23, 64], [24, 64]] },
  { sec: 3, f: 0, pts: [[24, 64], [30, 64], [35, 60], [37.2, 59], [37.2, 58], [37.2, 57.4], [28, 57.2], [20, 53], [13.2, 48], [13.2, 46]] },
  { sec: 4, f: 0, pts: [[13.2, 46], [13.2, 40], [10, 35], [10, 27], [17, 27], [23, 30], [24, 30]] },
  { sec: 5, f: 0, pts: [[24, 30], [28.6, 28], [28.6, 40], [39, 40.6], [43, 41], [44, 41], [47, 43], [47, 49]] },
  { sec: 6, f: 0, pts: [[47, 49], [47, 56], [60, 58.6], [66, 59.6], [70, 64], [70, 76], [72, 80], [74.8, 80]] },
  { sec: 7, f: 0, pts: [[74.8, 80], [82, 79.5], [89, 78.6], [104, 77], [106, 71]] },
  { sec: 8, f: 0, pts: [[106, 71], [110, 71], [124, 71.6], [130, 77], [125.2, 79], [125.2, 80]] },
  { sec: 9, f: 0, pts: [[125.2, 80], [124, 87], [132, 82], [133.2, 80.6], [133.2, 80]] },
  { sec: 10, f: 0, pts: [[133.2, 80], [131, 78], [131, 58], [126, 51], [124, 48.6], [115, 48.6], [113, 45.4], [105, 45.4], [103, 48.6], [95, 48.6], [93, 45.4], [85, 45.4], [83, 48.4], [76, 48.4], [74, 45], [74, 44]] },
];

const META = {
  mission: 14, subject: "The Criminal's estate, part I", act: "act III, chapter 4", level: "Lvl_14_Estate",
  script: "layout_linear_estate.mjs", out: "Linear_Estate_Layout", h1: "Estate Linear Layout",
  lede: "Mission 14 from your campaign breakdown: <b>Deal with the Devil</b> at the hideout (C1), then <b>alone into The Criminal's estate</b>, his last stronghold (C2). <b>The service yard and the motor pool</b> (F1, F2, I1), <b>the staff quarters and the kitchen garden</b> (F3, F4), <b>the guards' barracks</b> (F5, waves), <b>his cockpit</b> (F6), then <b>the gardens</b> and <b>the fountain</b> (F7, F8), <b>the pool terrace and the pool house</b> (F9, F10), and <b>the front terrace</b>, the most of them so far, to <b>the residence's doors</b> (F11, C3). It ends there, unresolved: Mission 15 goes in.",
  floorsStat: "level: the grounds (the house is Mission 15's)",
  sheetTitle: "The estate", sheetMeta: "about 140 × 100 m inside its wall · the shared estate (Mission 15 plays the residence)",
  vb: { 0: [-14, 0, 156, 110] }, t: { 0: 1.1 },
  floors: [
    [0, "Ground", "S1 the service yard (C1, C2, F1) · S2 the motor pool (F2, I1) · S3 the staff quarters, the garden (F3, F4) · S4 the barracks (F5) · S5 the cockpit (F6) · S6 the parterre (F7) · S7 the fountain court (F8) · S8 the pool terrace (F9) · S9 the pool house (F10) · S10 the front terrace (F11, C3)"],
  ],
  legendOpen: "Open ground (the yards, the gardens, the terraces)", legendOff: "Not entered (the guesthouse, trees, the wall)", legendVoid: "Water (the pool)",
  sheetNote: "One estate inside a wall. The service side to the west (yard, motor pool, staff quarters, barracks, his cockpit), the gardens and the pool to the south and east, the residence in the middle. The residence and the east court have no section here: they're Mission 15's, shut behind the front doors and the court's gate. Hedges, palms, the fountain, the cabanas and the cockpit's seats are full height.",
  profTitle: "Round the grounds",
  order: [
    [1, "C1 (the hideout), C2, the service yard", ["F1"]], [2, "the motor pool (I1)", ["F2"]], [3, "the staff quarters, the kitchen garden", ["F3", "F4"]],
    [4, "the barracks (waves)", ["F5"]], [5, "the cockpit, the west walk", ["F6"]], [6, "the drive, the gardens' west side", ["F7"]],
    [7, "the fountain court", ["F8"]], [8, "the pool terrace", ["F9"]], [9, "the pool house", ["F10"]], [10, "the pool's east side, the front terrace, C3", ["F11"]],
  ],
  notes: [
    "<b>Concentrating toward the house (the scenario).</b> The service side has his ordinary men; the barracks are his own; from the fountain on there are more at once (F8 and F11 take three reinforcements), and the front terrace is the biggest fight outside a wave.",
    "<b>Grounds, service buildings, ancillary structures:</b> the motor pool, the staff quarters and the barracks are the service; the cockpit, the pool house and the gazebo the ancillary; the gardens and the terraces the grounds. The wealth shows in all of it.",
    "<b>The pool twice, from two sides.</b> Crossed along its south edge going east (F9), then up its east side going north from the pool house (F11): a new side each time, not a reverse run.",
    "<b>Unresolved (the scenario).</b> No boss and no reveal: it ends on the residence's doors, and Mission 15 starts there.",
    "<b>Alone.</b> No Isa (she's with the victims until Mission 15), no staff placed.",
  ],
  endNote: "the end (C3)",
  minNote: "S10 ends on C3.",
  builtNote: "The estate is what gets built, for both halves.",
  cutNote: "C1 is the opening scene at the hideout, before the level's first frame; C2 brings him to the gate. C3 ends the level at the residence's doors.",
  generator: [
    "<b>A walled estate:</b> a service yard and a motor pool, staff quarters, a guards' barracks, a private cockpit (tiered seats round a pit), a kitchen garden.",
    "<b>Formal grounds:</b> a drive with palms, hedged gardens, a fountain, a gazebo; a pool terrace with a bar and cabanas, a pool house.",
    "<b>The residence's front:</b> a terrace with portico columns and planters (the house itself is Mission 15's).",
  ],
  gameplay: [
    "<b>Big open grounds</b> broken into lanes by hedges (they block sight; whether they stop bullets is yours).",
    "<b>More at once</b> toward the house: heavier reinforcements from F8 on.",
  ],
  calls: [
    "In by the service gate, round the service side first.",
    "His cockpit as the ancillary building that says who he is.",
    "The pool as the late loop.",
    "The end on the residence's doors.",
  ],
  open: [
    "The representative's name; the hideout and whether its scene is playable (a cutscene here).",
    "Where the estate is (a gated village, a hacienda in the province) and how he gets in (the service gate here).",
    "Whether the cockpit fits him (my suggestion).",
    "Time of day (night here, with Mission 15's dawn after).",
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
const OVERHEARD = resolveOverheard(["F3","F6","F8","F10"].map(fight => ({ fight })), FIGHTS,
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
