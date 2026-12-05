// Paper layout for Mission 15, The Criminal's estate / compound, part II (the user's campaign breakdown, 2026-11-28; lore LEVEL
// SCENARIO — MISSION 15). Act III, chapter 5, the end of Act III; the epilogue follows as a cutscene. Level: Lvl_15_EstateFinale.
//   node Tools/LevelGen/layout_linear_estatefinale.mjs
// writes Design Document/Linear_EstateFinale_Layout.html and .json.
// Mission 14's estate (layout_linear_estate.mjs), the same copy of its geometry: that mission played the grounds and ended at the
// residence's front doors; this one starts there and plays the residence (two floors) and its east court.
// The scenario's shape: straight on from Mission 14; deeper, alone, through rooms of his private life and political power; Isa's
// sniper fire; she breaks away to cut off men coming from behind; the final boss, The Criminal, cornered; the execution
// (a cutscene); the epilogue (a cutscene). Isa is a working name (lore). The lead is "he" (Claude-Rules §7).
// Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is what gets built.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_EstateFinale_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_EstateFinale_Layout.json");

const SECMAP = { TER: 1, SALA: 1, GH: 2, DIN: 3, TRO: 4, COURT: 5, SUITE: 6, STUDY: 7, GALn: 8, GALe: 8 };
const PROF_SET = { h0: -1, scale: 5, lines: [0, 5], vy: 60 };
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
  { id: 1, name: "The front doors, the sala", ground: "ground", kind: "fight",
    what: "Straight on from Mission 14: through the front doors into the sala: sofas, columns, a piano.",
    label: { 0: [62, 48.6] } },
  { id: 2, name: "The great hall", ground: "ground", kind: "fight",
    what: "Double height: columns, a long table, a fireplace, a statue, the grand stair to the gallery. Crossed to the east door; he isn't here yet.",
    label: { 0: [62.6, 6.6] } },
  { id: 3, name: "The dining room", ground: "ground", kind: "fight",
    what: "The long dining table, the sideboard, the cabinets.",
    label: { 0: [86.6, 6.6] } },
  { id: 4, name: "The trophy room", ground: "ground", kind: "fight",
    what: "Trophy cases, a billiard table, a mounted boar; the stair up to the master suite.",
    label: { 0: [86.6, 46.6] } },
  { id: 5, name: "The east court", ground: "ground", kind: "cutscenes + fight",
    what: "Out the trophy room's side door: a fountain, a car, hedges. Isa's rifle (C1); more coming from behind; she breaks away (C2).",
    label: { 0: [106.6, 6.6] } },
  { id: 6, name: "The master suite", ground: "upper floor", kind: "fight",
    what: "Up the trophy room's stair: the bed, the wardrobes, the dressing room.",
    label: { 1: [86.6, 46.6] } },
  { id: 7, name: "His study", ground: "upper floor", kind: "fight",
    what: "Bookcases, his desk and his plans for office (I1), sofas; the door onto the gallery.",
    label: { 1: [86.6, 6.6] } },
  { id: 8, name: "The gallery", ground: "upper floor", kind: "fight + cutscene",
    what: "Round the great hall behind its balustrade. He's below (C3).",
    label: { 1: [62.6, 6.6] } },
  { id: 9, name: "The great hall: him", ground: "ground", kind: "boss fight + the end",
    what: "Down the grand stair into the great hall, from the other side: The Criminal (F9). The execution (C4); the epilogue (C5).",
    label: { 0: [62.6, 33] } },
];
const OPENINGS = [...OPEN_BASE];
const BARRIERS = [...RAILS,
  { f: 0, a: [106, 44], b: [122, 44], k: "gate", label: "the east court's gate, shut" }, { f: 0, a: [70, 44], b: [70, 50], k: "gate", label: "a hedge across the terrace" },
];
const STAIRS = STAIRS_BASE.map(s => ({ ...s, sec: s.id === "G" ? 9 : 6, dir: s.id === "G" ? "down" : "up" }));
const LADDERS = [], DROPS = [];
const COVER = [...COVER_GROUNDS, ...COVER_HOUSE];
const ROOFS = [];

const FIGHTS = [
  { id: "F1", sec: 1, room: "The sala", start: 6, wave: 2, max: 6, trigger: "through the front doors", f: 0,
    foes: [[66, 40], [82, 40, "c"], [68, 32.6], [80, 32.6], [64, 36.6], [84, 42]], waveDoors: [[74, 30.6]], lab: [74, 48.6],
    note: "Sofas low, columns and the piano full height. Two through the arch from the great hall." },
  { id: "F2", sec: 2, room: "The great hall, crossing it", start: 6, wave: 2, max: 6, trigger: "through the arch", f: 0,
    foes: [[68, 20], [76, 12, "c"], [84, 25], [70, 27], [80, 10.6], [65, 20]], waveDoors: [[65, 12.6]], lab: [74, 33],
    note: "Four columns and a long table; the grand stair on the west side. Two down the stair. He isn't here yet." },
  { id: "F3", sec: 3, room: "The dining room", start: 5, wave: 2, max: 5, trigger: "the hall's east door", f: 0,
    foes: [[96, 11], [102, 20, "c"], [90, 10], [100, 18.6], [104, 16]], waveDoors: [[95.2, 24.6]], lab: [96, 6.6],
    note: "The table is low, the sideboard and the cabinet full height. Two up from the trophy room." },
  { id: "F4", sec: 4, room: "The trophy room", start: 5, wave: 2, max: 5, trigger: "the dining room's door", f: 0,
    foes: [[92, 33, "c"], [98, 40], [88, 36], [104, 26], [93, 42]], waveDoors: [[105.4, 30.6]], lab: [96, 46.6],
    note: "Trophy cases in two rows. Two in from the court." },
  { id: "F5", sec: 5, room: "The east court", start: 6, wave: 3, max: 6, trigger: "C1 ends", f: 0,
    foes: [[112, 24], [118, 20, "c"], [120, 34], [110, 40], [116, 12], [108, 10]], waveDoors: [[114, 8.6]], lab: [114, 47],
    note: "Isa's rifle takes some of them from beyond the wall. Three more at the north end: C2." },
  { id: "F6", sec: 6, room: "The master suite", start: 5, wave: 2, max: 5, trigger: "top of the trophy room's stair", f: 1,
    foes: [[90, 40], [96, 38, "c"], [88.6, 35], [100, 34], [96, 27]], waveDoors: [[93.2, 24.6]], lab: [96, 46.6],
    note: "His bed, his wardrobes. Two out of the study." },
  { id: "F7", sec: 7, room: "His study", start: 5, wave: 2, max: 5, trigger: "the study door", f: 1,
    foes: [[100, 10], [94, 10, "c"], [102, 20], [90, 16], [98, 22]], waveDoors: [[86.6, 19.2]], lab: [96, 6.6],
    note: "His desk and his plans for office (I1). Two in off the gallery." },
  { id: "F8", sec: 8, room: "The gallery", start: 5, wave: 2, max: 5, trigger: "onto the gallery", f: 1,
    foes: [[84, 26], [76, 10.6, "c"], [70, 9], [83, 10.4], [64, 10]], waveDoors: [[65, 12.4]], lab: [72, 6.6],
    note: "Behind the balustrade, the hall below. Two up the grand stair. Then C3: him, below." },
  { id: "F9", sec: 9, room: "The great hall: The Criminal", kind: "boss", boss: "The Criminal", start: 3, wave: 3, max: 4, trigger: "C3 ends", f: 0,
    phases: "Not set (the scenario leaves the mechanics, arena and phases open). Reactive lines as he loses: \"You can't save them all.\", \"Once I'm in office, everyone will be in my pocket.\", \"Do you have any idea what you've cost me?\", \"All of this, just because you couldn't sit at home!\"", extraS: [120, 300],
    foes: [[78, 20], [72, 14, "c"], [84, 22], [70, 26]], waveDoors: [[74, 30.6], [86.6, 15.2]], lab: [74, 6.6],
    note: "The great hall from the grand stair: the third side. His last men with him. When he's down: C4." },
];
const INSPECTS = [
  { id: "I1", f: 1, x: 96, y: 15.6, sec: 7, name: "His plans", req: false,
    src: "scenario", what: "The spaces are tied to his private life and political power.", sug: "Campaign plans and lists of names on his desk: who he'll own once he's in office.", does: "" },
];
const CUTS = [
  { id: "C1", f: 0, x: 108, y: 30.6, sec: 5, at: "out into the east court", src: "scenario",
    shows: "Sniper fire takes down the men ahead of him: Isa is back, the victims safe. A breath after fighting alone. F5 starts as it ends.",
    path: [] },
  { id: "C2", f: 0, x: 112, y: 32, sec: 5, at: "F5 done", src: "scenario",
    shows: "\"More coming from behind. Keep moving. I'll cut them off.\" \"Go. I'll catch up.\" She breaks away; he goes on alone.",
    path: [[112, 32], [106.4, 30.6]] },
  { id: "C3", f: 1, x: 74, y: 10.6, sec: 8, at: "the gallery", src: "scenario",
    shows: "The Criminal below in the great hall: cornered in his own house, no public face left. F9 starts as it ends.",
    path: [] },
  { id: "C4", f: 0, x: 76, y: 24, sec: 9, at: "him down", src: "scenario",
    shows: "Wounded, he crawls away and begs: \"You are a cop! You can't shoot men like me in cold blood without trial!\" \"You are no man. You are exactly what you told me you are... a snake.\" BLAM. The weight of it, not a celebration.",
    path: [] },
  { id: "C5", f: 0, x: 72, y: 28, sec: 9, at: "the epilogue", src: "scenario",
    shows: "Dawn, on a hill over the city: Isa won't go back to the police (\"... unlike you, I can keep count\"); she drives off. He stays and watches the sun come up. The end of the game.",
    path: [] },
];
const CUT_S = [5, 12];
const CHECKPOINTS = [
  { id: "CP1", f: 0, x: 74, y: 46, sec: 1, at: "level start (the front doors)" },
  { id: "CP2", f: 0, x: 74, y: 31.6, sec: 2, at: "the arch, F1 done" },
  { id: "CP3", f: 0, x: 87.6, y: 15.2, sec: 3, at: "the dining room, F2 done" },
  { id: "CP4", f: 0, x: 95.2, y: 25.6, sec: 4, at: "the trophy room, F3 done" },
  { id: "CP5", f: 0, x: 104.4, y: 30.6, sec: 4, at: "the court door, F4 done (Checkpoint Before C1)" },
  { id: "CP6", f: 1, x: 103, y: 34.6, sec: 6, at: "the suite, after C2" },
  { id: "CP7", f: 1, x: 93.2, y: 22.6, sec: 7, at: "the study door, F6 done" },
  { id: "CP8", f: 1, x: 84, y: 18, sec: 8, at: "the gallery, F7 done" },
  { id: "CP9", f: 1, x: 68, y: 10.4, sec: 8, at: "top of the grand stair, after C3 (Checkpoint Before F9)" },
];
const PICKUPS = [
  { f: 0, x: 63, y: 31, label: "first aid" }, { f: 0, x: 85, y: 9, label: "first aid" }, { f: 0, x: 105, y: 22, label: "first aid" },
  { f: 0, x: 87, y: 25, label: "first aid" }, { f: 0, x: 107, y: 43, label: "first aid" }, { f: 1, x: 87, y: 43, label: "first aid" },
  { f: 1, x: 89, y: 22, label: "first aid" }, { f: 1, x: 85, y: 28, label: "first aid" }, { f: 0, x: 63, y: 27.6, label: "first aid" }, { f: 0, x: 85, y: 22, label: "first aid" },
];
const ARMS = "not set yet: his last men, the best left (armour likely); Isa's rifle from outside for F5";
const CIVILIANS = [];
const CONNECTORS = [
  { from: 1, to: 2, f: 0, a: [72, 30], b: [76, 30], note: "the arch into the great hall" },
  { from: 2, to: 3, f: 0, a: [86, 14], b: [86, 16.4], note: "the hall's east door" },
  { from: 3, to: 4, f: 0, a: [94, 24], b: [96.4, 24], note: "the dining room's door" },
  { from: 4, to: 5, f: 0, a: [106, 30], b: [106, 31.2], note: "out into the court" },
  { from: 5, to: 6, f: 0, a: [101, 36], b: [105, 36], note: "back in and up the trophy room's stair" },
  { from: 6, to: 7, f: 1, a: [92, 24], b: [94.4, 24], note: "the study door" },
  { from: 7, to: 8, f: 1, a: [86, 18], b: [86, 20.4], note: "onto the gallery" },
  { from: 8, to: 9, f: 0, a: [63, 12], b: [67, 12], note: "down the grand stair" },
];
const STREAM_NOTE = "The residence and its east court: the ground floor's front and east rooms (1 to 4), the court (5), the upper floor's east rooms and the gallery (6 to 8), the great hall (9). "
  + "The great hall is loaded for 2, 8 (seen from the gallery) and 9. The grounds are Mission 14's: shut outside the front doors and the court's gate.";
const START = { f: 0, x: 74, y: 47 };
const TRAIL_ON = false, PROF_START = "the front doors";

const ROUTE = [
  { sec: 1, f: 0, pts: [[74, 47], [74, 44], [74, 40.4], [74, 33.4], [74, 30]] },
  { sec: 2, f: 0, pts: [[74, 30], [74, 26.6], [80.6, 19.6], [84, 15.2], [86, 15.2]] },
  { sec: 3, f: 0, pts: [[86, 15.2], [92, 19], [95.2, 22], [95.2, 24]] },
  { sec: 4, f: 0, pts: [[95.2, 24], [97, 26.6], [100, 30.6], [106, 30.6]] },
  { sec: 5, f: 0, pts: [[106, 30.6], [110, 30], [114, 22], [115, 20], [114, 24], [112, 32], [107, 32], [106, 30.6]] },
  { sec: 6, f: 0, pts: [[106, 30.6], [100.4, 33], [100, 42], [103, 43.4], [103, 36]] },
  { sec: 6, f: 1, pts: [[103, 35.6], [100, 30], [93.2, 26], [93.2, 24]] },
  { sec: 7, f: 1, pts: [[93.2, 24], [92, 20], [88, 19.2], [86, 19.2]] },
  { sec: 8, f: 1, pts: [[86, 19.2], [84, 19], [84, 13], [80, 10], [66, 10], [65, 12]] },
  { sec: 9, f: 0, pts: [[65, 12], [65, 26], [68, 28], [76, 22], [78, 20]] },
];

const META = {
  mission: 15, subject: "The Criminal's estate, part II", act: "act III, chapter 5, the end of act III", level: "Lvl_15_EstateFinale",
  script: "layout_linear_estatefinale.mjs", out: "Linear_EstateFinale_Layout", h1: "Estate Finale Linear Layout",
  lede: "Mission 15 from your campaign breakdown, <b>straight on from Mission 14</b>: in through <b>the residence's front doors</b>, alone. <b>The sala</b> and <b>the great hall</b> (F1, F2), <b>the dining room</b> and <b>the trophy room</b> (F3, F4), then <b>the east court</b>, where <b>Isa's rifle</b> starts taking them down (C1, F5) and <b>she breaks away</b> to cut off the men behind him (C2). Up to <b>the master suite</b> and <b>his study</b> (F6, F7, I1), round <b>the gallery</b> over the great hall (F8), and <b>down the grand stair to The Criminal</b> (C3, F9, boss). <b>The execution</b> (C4) and <b>the epilogue at dawn</b> (C5).",
  floorsStat: "levels: the ground floor, the upper floor",
  sheetTitle: "The residence", sheetMeta: "5 m a floor · the house about 56 × 36 m, with its east court · Mission 14's estate",
  vb: { 0: [46, 4, 80, 48], 1: [46, 4, 64, 42] }, t: { 0: 0.65, 1: 0.6 },
  floors: [
    [1, "Upper floor · +5", "S6 the master suite (F6) · S7 his study (F7, I1) · S8 the gallery (F8, C3)"],
    [0, "Ground", "S1 the sala (F1) · S2 the great hall (F2) · S3 the dining room (F3) · S4 the trophy room (F4) · S5 the east court (C1, F5, C2) · S9 the great hall: him (F9, C4, C5)"],
  ],
  legendOpen: "Open ground (the terrace, the court, the gallery)", legendOff: "Not entered (the guesthouse)", legendVoid: "Open to the great hall below",
  legendExtra: `<span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="fence"/></svg>The gallery's balustrade (seen through)</span>`,
  sheetNote: "The residence of Mission 14's estate, two floors at 5 m. The great hall is double height, with the gallery round two sides behind a balustrade and the grand stair up its west side. The west wing (the kitchen, the servants' hall, the library) has no section here: the assault takes the front and the east side, his rooms.",
  profTitle: "Through the house",
  order: [
    [1, "the front doors, the sala", ["F1"]], [2, "the great hall, crossing it", ["F2"]], [3, "the dining room", ["F3"]], [4, "the trophy room", ["F4"]],
    [5, "the east court: C1 (Isa), C2", ["F5"]], [6, "back in, up the stair: the master suite", ["F6"]], [7, "his study (I1)", ["F7"]],
    [8, "the gallery, C3", ["F8"]], [9, "down the grand stair: The Criminal, C4, C5", ["F9"]],
  ],
  notes: [
    "<b>One long assault (the scenario).</b> It starts at the doors Mission 14 ended on, and the house is the same estate's: no new place, no new mystery.",
    "<b>His private life and his power:</b> the sala and the great hall are for show, the trophy room and the suite are his, the study holds his plans for office (I1).",
    "<b>The great hall three times (your loop rule).</b> Crossed from the sala to the east door (F2); looked down on from the gallery (F8, C3); fought in from the grand stair, the third side (F9).",
    "<b>Isa's return and her exit, both given a place.</b> The east court is open to the sky, so her rifle can reach it (C1, F5); the men coming from behind are her reason to stay out there (C2). The boss is his alone.",
    "<b>The boss is a room, not yet a fight.</b> The scenario leaves the mechanics, arena and phases open: the great hall gives it columns, a long table, the stair and the gallery to use. His lines are in F9's row.",
  ],
  endNote: "the end (C4, C5)",
  minNote: "S9 includes the boss's own 2 to 5 minutes and ends on C4 and C5.",
  builtNote: "The residence is Mission 14's estate's.",
  cutNote: "CP9 is just before the boss. C4 (the execution) and C5 (the epilogue at dawn, on a hill over the city, not in this map) end the game.",
  generator: [
    "<b>A residence of two floors:</b> a double-height great hall with a gallery and a grand stair, a sala, a dining room, a trophy room, a master suite, a study (and the west wing, not played).",
    "<b>An east court</b> open to the sky: a fountain, a car, hedges, a garden shed.",
  ],
  gameplay: [
    "<b>The final boss</b> in the great hall (mechanics, arena use and phases open), with reactive lines.",
    "<b>Isa's sniper fire</b> in the east court (as Mission 13).",
    "<b>The execution and the epilogue</b> as cutscenes.",
  ],
  calls: [
    "The east court as where Isa can reach him.",
    "The boss in the great hall, come at from the gallery and the grand stair.",
    "The study as the room for his politics (I1).",
  ],
  open: [
    "The boss fight's mechanics, arena use and phases.",
    "How Isa's return plays, and where she fires from.",
    "His backstory, and where the snake line is first said.",
    "The epilogue's hill: a separate scene (as here) or a small map.",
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
const OVERHEARD = resolveOverheard(["F2","F4","F7"].map(fight => ({ fight })), FIGHTS,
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
