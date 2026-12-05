// Paper layout for Mission 7, the drug den (the user's campaign breakdown, 2026-11-28: "the level setups, Im ok to go with, the
// level types will not change"; lore LEVEL SCENARIO — MISSION 7). Act II, chapter 2.
//   node Tools/LevelGen/layout_linear_drugden.mjs
// writes Design Document/Linear_DrugDen_Layout.html and Design Document/Linear_DrugDen_Layout.json.
// Forked from layout_linear_hq.mjs (Mission 6): the same raster with its horizon test, the profile and the checks. Metres from
// the NW corner, x east, y south. Two sheets: 0 (the ground) and 1 (upstairs, +3.5, the slum's storey).
// The scenario's shape: a drug operation hidden in a built-up neighbourhood; unremarkable structures and back rooms first, then a
// larger processing and storage operation; guards try to drive him off and it becomes a running shootout through the compound;
// street criminals give way to more professional men; at the core, evidence tying the management to the headquarters attack and
// the drug business to Act I's trafficking network; a reference to the hotel/casino fundraiser.
// The lead is "he" here: no name in the build (Claude-Rules §7).
// Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is what gets built.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_DrugDen_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_DrugDen_Layout.json");

const STOREY = 3.5, SHEETS = [0, 1], FH = f => +(f * STOREY).toFixed(2);
const fName = f => (f === 0 ? "ground" : `upstairs, +${FH(f)}`);
const hName = h => (h === 0 ? "ground" : h < 0 ? `${h}` : `+${String(+h.toFixed(1)).replace(/\.0$/, "")}`);
const TINT = [100, 101];      // both sheets drawn alike
const PROF = { h0: -1, scale: 8, lines: [0, 3.5], vy: 54 };
const BLD = [0, 0, 0, 0];

// ---------------------------------------------------------------------------------------------------------------
const SECTIONS = [
  { id: 1, name: "The eskinita", ground: "ground", kind: "cutscene + fight",
    what: "Off the street into a dead-end eskinita between houses: a tricycle, drums, a bench, washing overhead. The den's door is halfway up it. He asks for whoever's in charge; the lookouts tell him to go, then draw (C1).",
    label: { 0: [7.7, 18.6] } },
  { id: 2, name: "The den, downstairs", ground: "ground", kind: "fights",
    what: "Four knocked-together houses, nothing outside to say what they are: the front room (sofas, mattresses, a TV), the kitchen through a knocked-out wall, the bunk room, the back room with the stair up.",
    label: { 0: [22, 27.4] } },
  { id: 3, name: "The den, upstairs", ground: "upstairs", kind: "fights",
    what: "The same four houses upstairs, the other way round: the lookouts' room, the bedrooms behind plywood, the back rooms, the front room onto a balcony over the yard, and its outside stair down.",
    label: { 1: [22, 27.4] } },
  { id: 4, name: "The yard", ground: "ground", kind: "fight (twice)",
    what: "A walled yard behind the houses: a van, a pickup, a water tank on a stand, drums, a table under a tarp, a gate onto the street. Crossed west to east to the warehouse's side door (F6). The level's mid room: he's back in it from the north in S7.",
    label: { 0: [40.6, 50.8] } },
  { id: 5, name: "The processing hall", ground: "ground", kind: "fights",
    what: "The warehouse's south half: fluorescent tubes, work tables, drums, and bays of hanging plastic sheeting that hide a man but don't stop a bullet. The men here are different: better armed, calmer.",
    label: { 0: [67, 53.2] } },
  { id: 6, name: "Storage", ground: "ground", kind: "fights",
    what: "The warehouse's north half: racks in aisles, bagged and boxed stock, drums, a forklift, pallets (I2). Up the far aisle and back along the north wall to the garage.",
    label: { 0: [71, 7.2] } },
  { id: 7, name: "The garage, the yard again", ground: "ground", kind: "fight + wave encounter",
    what: "The loading garage under the office: vans, crates, a workbench. Out through its shutter into the yard from the north (C2), for their reinforcements off the street (F12, waves). Then the office stair.",
    label: { 0: [41, 7.2] } },
  { id: 8, name: "The office", ground: "upstairs", kind: "fights + the end",
    what: "Over the garage, up an outside stair: the outer office, the radio room, the counting room (I3), the manager's office (I4). The books, the reference to the hotel; the police (C3).",
    label: { 1: [44, 7.2] } },
];

const A = (id, sec, f, kind, x0, y0, x1, y1, label = "", o = {}) => ({ id, sec, f, kind, x0, y0, x1, y1, h: FH(f), label, ...o });
const OFF = (id, x0, y0, x1, y1, label = "houses", h = 7) => A(id, 0, 0, "off", x0, y0, x1, y1, label, { h });
const STAIR_UP = [31, 30, 33.4, 35.2];      // the den's stair, up north from the back room
const STAIR_BAL = [34.4, 36.4, 36.6, 41];   // the balcony's outside stair, up south to the balcony
const STAIR_OFF = [46, 22.2, 52, 24.6];     // the office's outside stair, up west along the yard's north wall
const AREAS = [
  // 0 the neighbourhood round it (not entered), the street, the eskinita
  OFF("Hw", 0, 14, 5.5, 52), OFF("Hn", 0, 2, 34, 14), OFF("Hn2", 5.5, 14, 34, 28), OFF("Hn3", 34, 2, 84, 8, "houses", 8.5), OFF("He", 80, 8, 84, 52, "houses", 8.5),
  OFF("Hs", 0, 57, 84, 62), OFF("Hse", 62, 52, 84, 57, "houses", 7),
  A("STR", 1, 0, "flat", 0, 52, 30, 57, "the street"), A("STRe", 1, 0, "flat", 30, 52, 62, 57), A("ESK", 1, 0, "flat", 5.5, 20, 10, 52, "eskinita"),
  // 0 the den: four houses knocked together
  A("NW0", 2, 0, "room", 10, 28, 22, 40, "front room"), A("SW0", 2, 0, "room", 10, 40, 22, 52, "kitchen"),
  A("SE0", 2, 0, "room", 22, 40, 34, 52, "bunk room"), A("NE0", 2, 0, "room", 22, 28, 34, 40, "back room"),
  // 0 the yard, the warehouse, the garage
  A("YARD", 4, 0, "flat", 34, 22, 54, 52, "the yard"),
  A("HALL", 5, 0, "room", 54, 30, 80, 52, "processing hall"), A("STO", 6, 0, "room", 54, 8, 80, 30, "storage"),
  A("GAR", 7, 0, "room", 34, 8, 54, 22, "garage"),
  // 1 the den upstairs, the balcony
  A("NE1", 3, 1, "room", 22, 28, 34, 40, "lookouts"), A("NW1", 3, 1, "room", 10, 28, 22, 40, "bedrooms"),
  A("SW1", 3, 1, "room", 10, 40, 22, 52, "back rooms"), A("SE1", 3, 1, "room", 22, 40, 34, 52, "front room"),
  A("BAL1", 3, 1, "flat", 34, 41, 37, 51, "balcony"), A("hUP", 3, 1, "void", ...STAIR_UP),
  // 1 the office over the garage, its landing
  A("LND1", 8, 1, "flat", 42.5, 22, 46.4, 25, "landing"), A("OUT1", 8, 1, "room", 34, 14, 46, 22, "outer office"), A("RAD1", 8, 1, "room", 46, 14, 54, 22, "radio room"),
  A("CNT1", 8, 1, "room", 44, 8, 54, 14, "counting room"), A("MGR1", 8, 1, "room", 34, 8, 44, 14, "manager"),
];
const O = (f, ax, ay, bx, by, k = "door1") => ({ f, a: [ax, ay], b: [bx, by], k });
const OPENINGS = [
  O(0, 10, 33, 10, 34.2), O(0, 13, 40, 16, 40, "knocked"), O(0, 22, 46, 22, 47.2), O(0, 28, 40, 29.2, 40),
  O(0, 54, 44, 54, 45.2), O(0, 74, 30, 76.4, 30, "double"), O(0, 54, 14, 54, 15.2), O(0, 40, 22, 44, 22, "shutter"),
  O(1, 22, 30, 22, 31.2), O(1, 14, 40, 15.2, 40), O(1, 22, 48, 22, 49.2), O(1, 34, 44, 34, 45.2, "door1"),
  O(1, 43.4, 22, 44.6, 22), O(1, 46, 17, 46, 18.2), O(1, 49, 14, 50.2, 14), O(1, 44, 10.4, 44, 11.6),
];
// plastic: hanging sheets, hides a man but doesn't stop a bullet; walked through at the slits on the route. shutter: rolls up.
// grille: a steel gate, seen through, locked.
const BARRIERS = [
  { f: 0, a: [5.5, 20], b: [10, 20], k: "wall", label: "" },
  { f: 0, a: [34, 52], b: [40, 52], k: "wall", label: "" }, { f: 0, a: [46, 52], b: [54, 52], k: "wall", label: "" },
  { f: 0, a: [40, 52], b: [46, 52], k: "gate", label: "yard gate" },
  { f: 0, a: [40, 22], b: [44, 22], k: "shutter", label: "" },
  { f: 0, a: [52.15, 22.2], b: [52.15, 24.6], k: "grille", label: "locked" },
  { f: 0, a: [62, 30.25], b: [62, 36], k: "plastic" }, { f: 0, a: [62, 37.4], b: [62, 45.8], k: "plastic" }, { f: 0, a: [62, 47.6], b: [62, 51.75], k: "plastic" },
  { f: 0, a: [71, 30.25], b: [71, 33], k: "plastic" }, { f: 0, a: [71, 34.4], b: [71, 40.8], k: "plastic" }, { f: 0, a: [71, 42.6], b: [71, 51.75], k: "plastic" },
  { f: 0, a: [62, 41], b: [66, 41], k: "plastic" }, { f: 0, a: [71, 46], b: [76, 46], k: "plastic" },
];
const STAIRS = [
  { f: 0, r: STAIR_UP, up: "N", h: 0, rise: STOREY, sec: 2, label: "the den's stair, up", dir: "up" },
  { f: 0, r: STAIR_BAL, up: "S", h: 0, rise: STOREY, sec: 4, label: "the balcony's outside stair, down", dir: "down" },
  { f: 0, r: STAIR_OFF, up: "W", h: 0, rise: STOREY, sec: 7, label: "the office's outside stair, up", dir: "up" },
];
const LADDERS = [], DROPS = [];

const C = (f, x0, y0, x1, y1, tall, label = "") => ({ f, r: [x0, y0, x1, y1], tall, label });
const COVER = [
  // the street, the eskinita
  C(0, 22, 52.6, 27.6, 54.6, true, "jeepney, parked"), C(0, 56, 52.6, 61.8, 55, true, "truck, parked"), C(0, 13, 55.4, 16, 56.8, false, "stalls"), C(0, 28, 55.2, 29.6, 56.9, true, "tricycle, parked"), C(0, 54, 55.4, 55.6, 56.9, true, "a cart"),
  C(0, 5.7, 44, 7.2, 46.6, true, "tricycle"), C(0, 5.6, 37, 7, 38.4, false, "drums"), C(0, 8.6, 30, 9.8, 32.4, false, "bench"),
  C(0, 5.7, 24, 7.2, 26, false, "motorbike"), C(0, 8.4, 21, 9.8, 22.4, true, "water drums"), C(0, 8.6, 47.4, 9.8, 48.6, false, "stool, crates"),
  // the den downstairs
  C(0, 16, 28.25, 16.4, 35, true, "plywood"), C(0, 11, 36.5, 12.4, 39.5, false, "sofa"), C(0, 17, 30, 21, 32, false, "mattresses"),
  C(0, 20.6, 34, 21.75, 36, true, "cabinet, TV"), C(0, 13.4, 30, 15, 31.4, false, "table"),
  C(0, 10.25, 47, 14, 48.4, false, "counter"), C(0, 16, 43, 18, 44.6, false, "table"), C(0, 20.6, 48, 21.75, 51.75, true, "fridge"), C(0, 11, 41, 12.4, 42.4, false, "drums"),
  C(0, 23, 41, 24.6, 44, true, "bunks"), C(0, 30, 43.6, 33.75, 45.2, true, "bunks"), C(0, 26, 49.6, 30, 51.75, true, "bunks"), C(0, 30.4, 48, 32.4, 49.4, false, "table"),
  C(0, 23, 29, 25, 31, true, "crates"), C(0, 26, 33.6, 26.4, 39.75, true, "plywood"), C(0, 23.5, 36, 25, 38, false, "drums"), C(0, 28, 30, 30, 31.4, false, "table"),
  // the den upstairs
  C(1, 23, 36, 27, 38, false, "mattresses"), C(1, 28, 32, 28.4, 39.75, true, "plywood"), C(1, 30, 37, 32, 38.6, false, "chairs"),
  C(1, 16, 28.25, 16.4, 32, true, "plywood"), C(1, 10.25, 36, 13, 36.4, true, "plywood"), C(1, 10.5, 29, 13.5, 31, false, "mattresses"), C(1, 18.6, 36.4, 21.75, 39, false, "beds"),
  C(1, 10.25, 48, 11.4, 51.75, true, "wardrobe"), C(1, 16.6, 40.25, 17, 45, true, "plywood"), C(1, 11.6, 43, 13.4, 44.4, false, "table"), C(1, 18, 50, 21.75, 51.6, false, "sofa"),
  C(1, 23, 41, 24.4, 43, true, "cabinet, TV"), C(1, 26, 41, 30, 42.4, false, "sofa"), C(1, 24.6, 45, 26.6, 46.4, false, "table"), C(1, 31, 49, 33.75, 51.75, true, "crates"),
  C(1, 36, 49, 37, 51, false, "pots"),
  // the yard
  C(0, 38, 27, 40.2, 32, true, "van"), C(0, 47, 27, 49.2, 32.4, true, "pickup"), C(0, 50, 46, 53, 49, true, "water tank on a stand"),
  C(0, 44, 34, 46, 35.4, false, "drums"), C(0, 40, 44, 42.4, 45.4, false, "pallets"), C(0, 46, 39.6, 50, 41, false, "table under a tarp"),
  C(0, 44, 48, 46, 50, false, "motorbikes"), C(0, 36.4, 46, 38, 49, true, "drums, stacked"), C(0, 51.4, 35, 53.75, 37, true, "crates"),
  // the processing hall
  C(0, 56, 34, 60, 35.4, false, "work table"), C(0, 56, 39, 60, 40.4, false, "work table"), C(0, 64, 34, 69, 35.4, false, "work table"), C(0, 64, 38, 69, 39.4, false, "work table"),
  C(0, 64, 49, 69, 50.4, false, "work table"), C(0, 56, 49.6, 58, 51.6, false, "drums"), C(0, 77, 47.4, 79.75, 51.75, true, "shelves, packing"),
  C(0, 73, 48, 75.6, 50, false, "generator"), C(0, 74, 36, 77, 38, true, "sacks, stacked"), C(0, 56, 44.6, 57.4, 46.4, true, "drums, stacked"), C(0, 77.6, 33, 79.75, 35, false, "drums"),
  // storage
  C(0, 58, 12.4, 59.2, 25, true, "racks"), C(0, 64, 12.4, 65.2, 25, true, "racks"), C(0, 70, 12.4, 71.2, 25, true, "racks"),
  C(0, 66.4, 26, 68.4, 28.6, true, "forklift"), C(0, 72, 27, 74, 28.4, false, "drums"), C(0, 60, 26.6, 63, 28, false, "sacks"), C(0, 77, 17, 79.6, 18.4, false, "pallets"),
  C(0, 77.4, 22, 79.75, 25, true, "boxes, stacked"), C(0, 55, 24, 57, 26, false, "drums"), C(0, 66, 8.25, 69, 9.4, false, "boxes"),
  // the garage
  C(0, 37, 10, 39.2, 15, true, "van"), C(0, 42, 9, 44.2, 14, true, "van"), C(0, 48, 8.25, 52, 10.6, true, "crates"), C(0, 36, 19, 40, 20.4, false, "workbench"),
  C(0, 50, 18, 52, 20, false, "drums"), C(0, 47, 13, 49, 15, false, "crates"),
  // the office
  C(1, 36, 16, 40, 17.4, false, "desks"), C(1, 36, 19, 39, 20.4, false, "desk"), C(1, 34.25, 15, 35.2, 18, true, "filing"), C(1, 40.6, 14.25, 43.6, 15.6, false, "sofa"),
  C(1, 51, 15, 53.75, 16.4, false, "radio table"), C(1, 53, 18, 53.75, 21.75, true, "lockers"), C(1, 47, 20, 50, 21.6, false, "cot"),
  C(1, 46, 9, 50, 10.4, false, "counting tables"), C(1, 52.4, 8.25, 53.75, 10, true, "safe"), C(1, 51, 12, 53.6, 13.6, false, "boxes"),
  C(1, 37, 10, 40, 11.4, false, "his desk"), C(1, 34.25, 8.25, 36, 9.2, true, "cabinets"), C(1, 41, 12.4, 43.6, 13.75, false, "sofa"),
];
const ROOFS = [];

const FIGHTS = [
  { id: "F1", sec: 1, room: "The eskinita", start: 5, wave: 2, max: 5, trigger: "C1 ends", f: 0,
    foes: [[7.6, 40], [9, 35.4, "c"], [6.6, 28], [8, 22.6], [7.4, 48.6, "c"]], waveDoors: [[11.2, 33.6]], lab: [2.7, 44],
    note: "Lookouts and the den's guards in a 4.5 m alley: the tricycle and the water drums the only full cover. Two more out of the den's door." },
  { id: "F2", sec: 2, room: "The front room", start: 4, wave: 3, max: 5, trigger: "in the den's door", f: 0,
    foes: [[13, 32.6], [18, 33, "c"], [15, 37], [20, 38.6, "c"]], waveDoors: [[14.5, 41.4]], lab: [16, 26.2],
    note: "Sofas, mattresses, a plywood wall: point-blank. Three come through the knocked-out wall from the kitchen." },
  { id: "F3", sec: 2, room: "The kitchen, the bunk room", start: 6, wave: 4, max: 5, trigger: "through the knocked-out wall", f: 0,
    foes: [[12.4, 45], [19, 42, "c"], [25.4, 46.4], [28, 47, "c"], [32, 47], [31.6, 42.2]], waveDoors: [[28.6, 38.8]], lab: [22, 54.2],
    note: "Room to room through doorways, the bunks full height. Four come through the back room at him." },
  { id: "F4", sec: 3, room: "The lookouts, the bedrooms", start: 6, wave: 3, max: 5, trigger: "top of the stair", f: 1,
    foes: [[25, 30, "c"], [24, 34], [19, 30.6], [13, 33], [18.6, 35, "c"], [12, 38.4]], waveDoors: [[14.6, 41.4]], lab: [16, 26.2],
    note: "Over the rooms he just cleared, the other way round. Plywood walls a shot goes through. Three up from the back rooms." },
  { id: "F5", sec: 3, room: "The back rooms, the front room", start: 6, wave: 3, max: 5, trigger: "into the back rooms", f: 1,
    foes: [[12.4, 46], [15, 50, "c"], [20, 44], [26.4, 44], [30, 47, "c"], [32, 43]], waveDoors: [[35.5, 46]], lab: [22, 54.2],
    note: "Three come up the outside stair from the yard onto the balcony. From the balcony the yard is in sight: the first look at what the place is." },
  { id: "F6", sec: 4, room: "The yard", start: 7, wave: 5, max: 6, trigger: "on the balcony", f: 0,
    foes: [[40, 38], [43, 30, "c"], [48, 36], [51, 42], [45, 46.4, "c"], [39, 50], [51, 26]], waveDoors: [[53, 44.6]], lab: [44, 59.4],
    note: "Started from the balcony, 3.5 m up, then down the outside stair into it. Five come out of the warehouse's side door, his way on." },
  { id: "F7", sec: 5, room: "The hall, the west bay", start: 6, wave: 4, max: 6, trigger: "in the side door", f: 0,
    foes: [[56.4, 37, "c"], [59, 42], [60.4, 32], [58.4, 47.6], [60, 50.6, "c"], [64.6, 36.4]], waveDoors: [[66.5, 32]], lab: [58, 54.2],
    note: "The first of the professional men: better armed, they don't shout. The sheeting hides them until they move; shots go through it both ways." },
  { id: "F8", sec: 5, room: "The hall, the east bays", start: 6, wave: 4, max: 6, trigger: "through the first sheets", f: 0,
    foes: [[66, 46], [69.6, 36.6, "c"], [73, 44], [78, 41, "c"], [76, 34], [72.6, 50.6]], waveDoors: [[75, 28.8]], lab: [72, 54.2],
    note: "Bay to bay through the slits. Four come out of storage." },
  { id: "F9", sec: 6, room: "Storage, the south end", start: 7, wave: 4, max: 6, trigger: "into storage", f: 0,
    foes: [[72, 26.4], [68, 22, "c"], [61.6, 25.4, "c"], [76.6, 21], [73.4, 16], [67, 15], [62, 20]], waveDoors: [[56, 14.6]], lab: [62, 32],
    note: "Racks in aisles: a man in the next aisle is out of sight until the gap. Four come in from the garage." },
  { id: "F10", sec: 6, room: "Storage, the north aisle", start: 6, wave: 4, max: 6, trigger: "the far aisle", f: 0,
    foes: [[76, 12, "c"], [68, 10.4, "c"], [61, 11], [56, 20], [62.4, 16], [67.6, 18.6]], waveDoors: [[52.6, 14.6]], lab: [74, 6],
    note: "Along the north wall to the garage door: the long aisle, the racks' ends to duck behind." },
  { id: "F11", sec: 7, room: "The garage", start: 5, wave: 2, max: 5, trigger: "the garage door", f: 0,
    foes: [[48, 12.4, "c"], [44, 17], [40, 17.4, "c"], [36, 12.4], [46, 20.6]], waveDoors: [[42, 23.4]], lab: [36, 6],
    note: "Vans and crates, close. Two in from the yard under the shutter." },
  { id: "F12", sec: 7, room: "The yard, again", kind: "waves", start: 5, wave: 13, max: 6, killTo: 18, trigger: "C2", f: 0,
    waves: [{ n: 5, from: "in the yard, round the van, the pickup and the tank" }, { n: 7, from: "in through the street gate: two vans ram it" }, { n: 6, from: "down the office stair: the grille's left open behind them" }],
    opens: "the office stair, its grille open",
    foes: [[40, 36, "c"], [46, 30.4], [50, 38.6], [38.6, 43], [47, 46.6, "c"]], waveDoors: [[43, 51], [49.4, 23.4]], lab: [44, 59.4],
    note: "The yard he crossed from the balcony, now from the north, out of the shutter, with the gate in front of him. Their reinforcements off the street. Kill 18, at most 6 up." },
  { id: "F13", sec: 8, room: "The office", start: 6, wave: 4, max: 5, trigger: "up the stair", f: 1,
    foes: [[38, 18.4, "c"], [42, 20.6], [36, 21], [51, 19, "c"], [48, 16.4], [49, 11.4]], waveDoors: [[44.6, 11]], lab: [48, 26.2],
    note: "The outer office and the radio room. Four come out of the manager's office through the counting room." },
  { id: "F14", sec: 8, room: "The manager's office", start: 3, wave: 0, max: 3, trigger: "the counting room", f: 1,
    foes: [[38, 12.6, "c"], [42, 9.4], [35.6, 11.6]], lab: [38, 6],
    note: "Whoever's in charge and two of his men. Who runs the den is yours: a boss, a capture, or an empty chair." },
];
const INSPECTS = [
  { id: "I1", f: 1, x: 24.6, y: 37.4, sec: 3, name: "The rifles", req: false,
    src: "suggestion", what: "", sug: "Rifles in a bag under a mattress: the kind the attackers carried at the headquarters.", does: "" },
  { id: "I2", f: 0, x: 76.4, y: 19.6, sec: 6, name: "The supply", req: false,
    src: "scenario", what: "Indications that the drug business overlaps with the network that supplied Act I's trafficking.", sug: "Crates with the same marks or the same shipping papers as the pier's.", does: "" },
  { id: "I3", f: 1, x: 48, y: 11.6, sec: 8, name: "The books", req: true,
    src: "scenario", what: "Evidence that the management helped finance or support the violence around the headquarters attack.", sug: "A ledger: payments out, dated round the attack.", does: "" },
  { id: "I4", f: 1, x: 38.6, y: 11.8, sec: 8, name: "The hotel", req: true,
    src: "scenario", what: "A reference to a planned operation at a luxury hotel and casino: incomplete.", sug: "A floor plan or a note with a date on the manager's desk.", does: "C3 fires after it" },
];
const CUTS = [
  { id: "C1", f: 0, x: 8, y: 50.4, sec: 1, at: "the level's start", src: "scenario",
    shows: "He walks into the eskinita looking for the people responsible. The lookouts and guards try to drive him off; it turns into a fight. The people in the front room are gone out the back before the first shot. F1 starts as it ends.",
    path: [[14, 55.2], [8, 51]] },
  { id: "C2", f: 0, x: 42, y: 23.6, sec: 7, at: "out of the garage's shutter", src: "suggestion",
    shows: "Two vans ram the yard gate; men in better clothes with rifles get out and spread like soldiers. F12 starts as it ends.",
    path: [[43, 56], [43, 48]] },
  { id: "C3", f: 1, x: 37.6, y: 12.8, sec: 8, at: "after I4", src: "scenario",
    shows: "The reference to the hotel and casino: he remembers The Despot is due at a fundraiser there. Another attack is coming. The police chief is unusually keen on what he's found, and wants it in his crackdown. The level ends.",
    path: [[44, 11], [44, 20]] },
];
const CUT_S = [5, 12];
const CHECKPOINTS = [
  { id: "CP1", f: 0, x: 12.4, y: 54.4, sec: 1, at: "level start (after C1)" },
  { id: "CP2", f: 0, x: 11.4, y: 34.8, sec: 2, at: "the den's door, F1 done" },
  { id: "CP3", f: 0, x: 14.6, y: 43, sec: 2, at: "the kitchen, F2 done" },
  { id: "CP4", f: 1, x: 31, y: 29.4, sec: 3, at: "top of the stair, F3 done" },
  { id: "CP5", f: 1, x: 14.6, y: 42, sec: 3, at: "the back rooms, F4 done" },
  { id: "CP6", f: 0, x: 36.6, y: 35, sec: 4, at: "foot of the balcony stair, F5 done" },
  { id: "CP7", f: 0, x: 55.4, y: 43.2, sec: 5, at: "in the side door, F6 done" },
  { id: "CP8", f: 0, x: 63.4, y: 47.6, sec: 5, at: "through the first sheets, F7 done" },
  { id: "CP9", f: 0, x: 75.2, y: 28.6, sec: 6, at: "into storage, F8 done" },
  { id: "CP10", f: 0, x: 76.6, y: 13, sec: 6, at: "the far aisle, F9 done" },
  { id: "CP11", f: 0, x: 52.6, y: 16, sec: 7, at: "the garage, F10 done" },
  { id: "CP12", f: 0, x: 42, y: 20.8, sec: 7, at: "the shutter, F11 done, before C2 (Checkpoint Before)" },
  { id: "CP13", f: 1, x: 44.6, y: 24, sec: 8, at: "the office landing, F12 done" },
  { id: "CP14", f: 1, x: 49.6, y: 12.6, sec: 8, at: "the counting room, F13 done" },
];
const PICKUPS = [
  { f: 0, x: 6.4, y: 21.4, label: "first aid" }, { f: 0, x: 12, y: 50.6, label: "first aid" }, { f: 0, x: 32.6, y: 38.4, label: "first aid" },
  { f: 1, x: 11.6, y: 33, label: "first aid" }, { f: 1, x: 32.6, y: 46.6, label: "first aid" }, { f: 0, x: 36, y: 24, label: "first aid" },
  { f: 0, x: 55.6, y: 31.4, label: "first aid" }, { f: 0, x: 78.6, y: 44, label: "first aid" }, { f: 0, x: 56, y: 10, label: "first aid" },
  { f: 0, x: 35.4, y: 9.6, label: "first aid" }, { f: 0, x: 53, y: 50.6, label: "first aid" }, { f: 1, x: 52.6, y: 20.4, label: "first aid" },
];
const ARMS = "not set yet: Mission 1's .45 pistols, revolvers and shotguns for the den's guards; the professional men from S5 on better armed (rifles likely)";
const CIVILIANS = [];
const CONNECTORS = [
  { from: 1, to: 2, f: 0, a: [10, 33], b: [10, 34.2], note: "the den's door" },
  { from: 2, to: 3, f: 0, a: [31, 30], b: [33.4, 30], note: "the stair up" },
  { from: 3, to: 4, f: 1, a: [34.4, 41], b: [36.6, 41], note: "the balcony's outside stair down" },
  { from: 4, to: 5, f: 0, a: [54, 44], b: [54, 45.2], note: "the warehouse's side door" },
  { from: 5, to: 6, f: 0, a: [74, 30], b: [76.4, 30], note: "the double door to storage" },
  { from: 6, to: 7, f: 0, a: [54, 14], b: [54, 15.2], note: "the door to the garage" },
  { from: 7, to: 8, f: 0, a: [46, 22.2], b: [46, 24.6], note: "the office's outside stair up" },
];
const STREAM_NOTE = "One compound, small enough to keep the den (2, 3) and the yard (4) loaded together, then the yard, the warehouse (5, 6) and the garage and office (7, 8). The yard stays loaded from 3 to 8: it's seen from the balcony and come back to from the garage. "
  + "The houses round it and the street are a low-detail backdrop.";
const START = { f: 0, x: 26, y: 55.6 };
const TRAIL_ON = false, PROF_START = "the street";

const ROUTE = [
  { sec: 1, f: 0, pts: [[26, 55.6], [14, 55.2], [8.4, 52], [8.4, 44], [8.2, 40], [7.8, 36], [9.4, 33.6], [10, 33.6]] },
  { sec: 2, f: 0, pts: [[10, 33.6], [13, 34], [14.5, 38], [14.5, 42], [18.6, 46.6], [22, 46.6], [25.6, 46.6], [28.6, 43], [28.6, 37], [32.2, 35.6], [32.2, 30]] },
  { sec: 3, f: 1, pts: [[32.2, 29.4], [27, 29.4], [22, 30.6], [18, 31], [14, 35.4], [14.6, 38.6], [14.6, 42], [15.6, 47], [19, 48.6], [22, 48.6], [26, 48.6], [30, 45], [33, 44.6], [35.5, 44.6], [35.5, 41]] },
  { sec: 4, f: 0, pts: [[35.5, 41], [35.5, 36.4], [37, 35], [43, 38], [48.6, 43], [53.6, 44.6], [54, 44.6]] },
  { sec: 5, f: 0, pts: [[54, 44.6], [58, 43.4], [61, 46.7], [63, 46.7], [66, 44], [70, 41.7], [72, 41.7], [73, 40], [73.4, 32], [75, 30.4], [75, 30]] },
  { sec: 6, f: 0, pts: [[75, 30], [75.4, 26.4], [76, 20], [76, 11], [70, 10.6], [60, 10.6], [56.6, 11.6], [55.6, 14.6], [54, 14.6]] },
  { sec: 7, f: 0, pts: [[54, 14.6], [50, 16], [46, 17], [42, 19.4], [42, 22], [42, 25], [44, 33], [41, 42], [46, 44], [50.6, 34], [52.6, 26], [52.6, 23.4], [46, 23.4]] },
  { sec: 8, f: 1, pts: [[46, 23.4], [44, 23.4], [44, 22], [44, 19], [45, 17.6], [47, 17.6], [49.6, 15.6], [49.6, 13], [47, 11], [44, 11], [40.4, 12.2]] },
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
const OVERHEARD = resolveOverheard(["F3","F6","F9","F13"].map(fight => ({ fight })), FIGHTS,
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
  for (const c of CUTS) { const prev = FIGHTS.filter(F => F._d !== undefined && F.trigger.includes(c.id)), d = prev.length ? prev[0]._d : routeD(c.f, c.x, c.y), p = PROFILE.pts.reduce((b, q) => Math.abs(q.d - d) < Math.abs(b.d - d) ? q : b); g += `<rect x="${r2(X(d) - 2.4)}" y="${r2(Y(p.h) - 2.4)}" width="4.8" height="4.8" rx="1" class="cut"/><text x="${X(d)}" y="${r2(Y(p.h) + 16)}" class="t-c" text-anchor="middle" style="font-size:5.6px">${c.id}</text>`; }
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
const waveFights = FIGHTS.filter(F => F.kind === "waves");

const ORDER = [
  [1, "C1: the lookouts, the den's door", ["F1"]], [2, "front room, kitchen, bunk room, back room, the stair up", ["F2", "F3"]],
  [3, "the same houses the other way round, the balcony", ["F4", "F5"]], [4, "from the balcony, then across it", ["F6"]],
  [5, "bay to bay through the sheeting", ["F7", "F8"]], [6, "up the far aisle, back along the north wall", ["F9", "F10"]],
  [7, "the garage, C2, the yard from the north", ["F11", "F12"]], [8, "the office, I3, I4, C3", ["F13", "F14"]],
];
const orderList = `<ol class="order">${ORDER.map(([id, how, fl]) => {
  const S = SECTIONS.find(S => S.id === id), foes = FIGHTS.filter(F => fl.includes(F.id)).reduce((n, F) => n + F.start + F.wave, 0);
  return `<li><b>${id}</b> ${esc(S.name)} <span class="small">(${esc(S.ground)}) · ${esc(how)} · ${fl.join(" ")} (${foes})</span></li>`;
}).join("")}</ol>`;
const floorPlan = f => plan(f, f === 0 ? [-1, 1, 86, 62] : [8, 5, 48, 51], { id: "f" + f, t: f === 0 ? 0.8 : 0.62, cls: "plan-s", connectors: true, sections: true, sight: SECTIONS.map(S => S.id), route: true,
  extra: "", aria: `${fName(f)}: plan` });
const FLOORS_SHOWN = [
  [0, "Ground", "S1 the eskinita (C1, F1) · S2 the den (F2, F3) · S4 the yard (F6, then F12) · S5 the hall (F7, F8) · S6 storage (F9, F10, I2) · S7 the garage (F11, C2)"],
  [1, "Upstairs · +3.5", "S3 the den upstairs (F4, F5, I1) · S8 the office (F13, F14, I3, I4, C3)"],
];

const sectionRows = SECTIONS.map(S => {
  const ids = list => list.filter(x => x.sec === S.id).map(x => x.id).join(", ") || "—";
  const outs = CONNECTORS.filter(c => c.from === S.id);
  return `<tr><td>${S.id}</td><td><b>${esc(S.name)}</b><br><span class="small">${esc(S.what)}</span></td><td>${esc(S.ground)}</td><td class="nw">${S.mins[0]}–${S.mins[1]}</td><td class="nw">${S.route_m}</td><td>${ids(FIGHTS)}</td><td>${ids(CHECKPOINTS)}</td><td>${outs.length ? outs.map(o => esc(o.note)).join("<br>") : "the end (C3)"}</td><td class="nw">${sRow(S.id, "same")}</td></tr>`;
}).join("");
const fightRows = FIGHTS.map(F => `<tr><td>${F.id}</td><td>${F.sec} · ${esc(F.room)} <span class="small">(${fName(F.f)})</span>${F.kind === "waves" ? ` <span class="tag">waves</span>` : ""}</td><td>${F.kind === "waves" ? `kill ${F.killTo}: ${F.waves.map(w => w.n).join(" + ")} (${F.max} at once)<br><span class="small">${F.waves.map((w, k) => `${k + 1}: ${esc(w.from)}`).join("<br>")}<br>then ${esc(F.opens)}</span>` : `${F.start}${F.wave ? ` + ${F.wave} (${F.max} at once)` : ""}`}${F.foes.some(e => e[2] === "c") ? `<br><span class="small">${F.foes.filter(e => e[2] === "c").length} crouched</span>` : ""}</td><td>${esc(F.trigger)}</td><td class="small">${esc(F.note)}</td></tr>`).join("");
const cutRows = CUTS.map(c => `<tr><td>${c.id}</td><td>${c.sec}</td><td>${esc(c.at)}</td><td class="small">${esc(c.shows)} <span class="src${c.src === "scenario" ? "" : " sug"}">${c.src}</span></td></tr>`).join("");
const inspRows = INSPECTS.map(i => `<tr><td>${i.id}</td><td>${i.sec}</td><td><b>${esc(i.name)}</b>${i.req ? ' <span class="tag">needed</span>' : ""}</td><td class="small">${i.what ? esc(i.what) + (i.src === "scenario" ? ' <span class="src">scenario</span>' : "") : ""}${i.sug ? `${i.what ? "<br>" : ""}<i>${esc(i.sug)}</i> <span class="src sug">suggestion</span>` : ""}</td><td class="small">${esc(i.does) || "—"}</td></tr>`).join("");
const travRows = STAIRS.map(s => `<tr><td>stair, ${s.dir}</td><td>${s.sec}</td><td>${s.dir === "up" ? "ground → upstairs" : "upstairs → ground"}</td><td class="small">${esc(s.label)}</td></tr>`).join("");

const json = {
  name: "Mission 7: The drug den", drafted: "2026-11-29",
  guides: "Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is followed.",
  time_model: { walk_m_s: WALK_MS, s_per_gunman: GUN_S, s_per_inspect: INSP_S, s_per_cutscene: CUT_S, route_m: routeAll, minutes: mins },
  route: ROUTE, order_played: ORDER.map(([id, how]) => `${id} (${how})`),
  units: "m, x east, y south, from the NW corner; h = the height of the floor walked",
  sheets: Object.fromEntries(SHEETS.map(f => [String(f), fName(f)])), storey_m: STOREY,
  sections: SECTIONS.map(({ label, secs, ...S }) => S), connectors: CONNECTORS, streaming: STREAM_NOTE,
  areas: AREAS, openings: OPENINGS, barriers: BARRIERS, stairs: STAIRS, cover: COVER,
  arms: ARMS, fights: FIGHTS.map(({ _d, ...F }) => F), inspects: INSPECTS, overheard: OVERHEARD, cutscenes: CUTS, checkpoints: CHECKPOINTS,
  pickups: PICKUPS, civilians: CIVILIANS, start: START,
  sightlines_measured: Object.fromEntries(Object.entries(SIGHT).map(([s, v]) => [s, Object.fromEntries(["same"].filter(k => v[k].len).map(k => [k, { len: r2(v[k].len), sheet: v[k].f, a: v[k].a.map(r2), b: v[k].b.map(r2) }]))])),
};
fs.writeFileSync(OUT_JSON, JSON.stringify(json, null, 1));

const legend = `<div class="legend">
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="lane"/></svg>Open ground, the yard</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="room-f"/><path d="M0 .1H2" class="wallx"/></svg>Room, wall</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="blk"/></svg>Houses round it (not entered)</span>
  <span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="plastic" style="stroke-width:.3"/></svg>Hanging plastic (hides, doesn't stop a bullet)</span>
  <span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="gate"/></svg>Shut gate</span>
  <span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="shutter"/></svg>Shutter (rolls up)</span>
  <span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="grille"/></svg>Grille gate (locked, see-through)</span>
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
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="sight"/></svg>Longest sightline in the section</span>
</div>`;

const html = `<title>Drug Den Linear Layout</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Text:wght@500;700;800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600&display=swap">
<!-- Generated by Tools/LevelGen/layout_linear_drugden.mjs. Edit the script, not this file. -->
<style>
${STYLE}
.grid1 { display: grid; gap: 16px; }
.wall { stroke: var(--wall); stroke-width: .45; }
${OH_CSS}
</style>

<div class="wrap">
  <header>
    <div class="eyebrow">ProjectBopis · level layout · linear story level · mission 7 · the drug den · act II, chapter 2 · draft 2026-11-29</div>
    <h1>Drug Den Linear Layout</h1>
    <p class="lede">Mission 7 from your campaign breakdown: <b>a drug operation hidden in a built-up neighbourhood</b>, fought as <b>a running shootout through the compound</b>, as the scenario has it. It starts <b>unremarkable</b>: an eskinita off the street and <b>four ordinary houses knocked together</b>, downstairs one way round and upstairs the other (C1, F1 to F5). From their balcony he sees <b>the yard</b> behind them, and crosses it to the warehouse: <b>the processing hall</b>, in bays of hanging plastic, and <b>storage</b>, in aisles of racks. That's where <b>the professional men</b> start. Out through the garage he's in <b>the yard again from the other side</b> for their reinforcements off the street (F12, waves), then up to <b>the office</b>: the books (I3) and <b>the reference to the hotel</b> (I4). <b>Longest sightline in a section: ${fightSame.toFixed(1)} m</b> (1.2 m-wide line). <b>Gunmen and pickups are rough guides; the layout is what gets built.</b></p>
    <div class="stats">
      <div><b>${mins[0]}–${mins[1]} min</b><span>estimated, first play</span></div>
      <div><b>${routeAll} m</b><span>walked</span></div>
      <div><b>${SECTIONS.length}</b><span>sections</span></div>
      <div><b>2</b><span>levels, ground and upstairs</span></div>
      <div><b>${FIGHTS.length}</b><span>fights, ${waveFights.length} wave encounter</span></div>
      <div><b>${totalFoes}</b><span>gunmen</span></div>
      <div><b>${INSPECTS.length}</b><span>inspects, ${needed} needed</span></div>
      <div><b>${CHECKPOINTS.length}</b><span>checkpoints</span></div>
    </div>
  </header>

  <div class="sheet">
    <div class="sheet-head"><h2>The compound</h2><span class="meta">metres from the NW corner (x east, y south) · grid 1.5 m · north up · 3.5 m a storey · the compound is about 70 × 44 m inside the houses round it</span></div>
    ${legend}
    <div class="pad grid1">
      ${FLOORS_SHOWN.map(([f, h, cap]) => `<figure><figcaption>${h} · ${cap}</figcaption>${floorPlan(f)}</figure>`).join("\n      ")}
    </div>
    <div class="pad"><p class="note">The den is four houses with their party walls knocked through, two storeys; the warehouse is one tall storey; the office sits over the garage. Outside the compound, every block is ordinary houses (about 7 m to the roofs), seen and never entered.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Through the compound</h2><span class="meta">the height he's at, along the route walked · sections at the top · fights in red, cutscenes in purple</span></div>
    <div class="pad">
      <figure><figcaption>The height walked</figcaption>${profileSvg}</figure>
      <div class="grid2">
        <div><h3>The order played</h3>${orderList}<p class="note" style="margin-top:8px">${mins[0]}–${mins[1]} min · ${routeAll} m walked · ${FIGHTS.length} fights · ${totalFoes} gunmen</p></div>
        <div class="pad" style="padding:0;align-content:start">
          <p class="note"><b>Outer den to core, as the scenario has it.</b> Houses, then a yard, then the warehouse, then the office: each one more controlled than the last. The den's guards are street criminals; from the processing hall on, they're the professional men.</p>
          <p class="note"><b>The yard twice.</b> It's the level's mid room (your loop rule): F6 starts from the balcony, 3.5 m above its west side, and crosses it to the warehouse; F12 is fought in it from the north, out of the garage's shutter, facing the street gate the reinforcements come through.</p>
          <p class="note"><b>The den the other way round.</b> Downstairs runs front room, kitchen, bunk room, back room; upstairs runs the other way over them. These are different rooms on another storey, not a reverse run.</p>
          <p class="note"><b>Nobody who isn't fighting.</b> The scenario says civilians and addicts aren't targets. As in Missions 2 to 6, they're gone in C1 (out the back as it starts), and nobody is placed. The mattresses and sofas say who was there.</p>
          <p class="note"><b>Atmosphere, not process.</b> The hall is tables, drums, sheeting and tubes; storage is racks and bagged stock. Nothing on the plan shows how anything is made.</p>
        </div>
      </div>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Sections + streaming</h2><span class="meta">one persistent map, sections as tags until streaming is built (as Lvl_01_Slum)</span></div>
    <div class="pad">
      <p class="note"><b>Streaming:</b> ${esc(STREAM_NOTE)} A death reloads from the last checkpoint.</p>
      <div class="tw"><table><tr><th>#</th><th>Section</th><th>Level</th><th>Min</th><th>Route m</th><th>Fights</th><th>Checkpoints</th><th>Ways out</th><th>Longest sightline</th></tr>${sectionRows}</table></div>
      <p class="note"><b>The minutes are Mission 1's rough model:</b> the route walked at ${WALK_MS} m/s (${routeAll} m), ${GUN_S[0]}–${GUN_S[1]} s a gunman, ${INSP_S[0]}–${INSP_S[1]} s an inspect, ${CUT_S[0]}–${CUT_S[1]} s a cutscene, first play, no deaths. S7's minutes include F12, fought in the yard (S4's area).</p>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Stairs</h2><span class="meta">every change of level, in the order taken</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>From → to</th><th>Stair</th></tr>${travRows}</table></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Fights</h2><span class="meta">${totalFoes} gunmen · never more than 6 up at once · arms ${esc(ARMS)}</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Where</th><th>Gunmen</th><th>Starts on</th><th>Notes</th></tr>${fightRows}</table>
    <p class="note"><b>Rough guides (your call, 2026-11-12):</b> where the gunmen stand, how many and the pickups are starting points. The houses, the yard, the warehouse and the office are what gets built.</p></div>
  </div>

${overheardSheet(OVERHEARD)}
  <div class="sheet">
    <div class="sheet-head"><h2>Cutscenes</h2><span class="meta">on a trigger (plan 53) · <span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Fires at</th><th>Shows</th></tr>${cutRows}</table>
    <p class="note">C2 has a checkpoint just before it (CP12). C3 ends the level from its After list. C2's arrow is the vans through the street gate.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Inspects · story beats</h2><span class="meta"><span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine, yours to replace</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Inspect</th><th>What's there</th><th>Does</th></tr>${inspRows}</table></div>
  </div>

  <div class="lists">
    <section>
      <h2>The generator has to learn</h2>
      <ol>
        <li><b>Knocked-together houses:</b> four slum houses, two storeys, with their party walls broken through (the rubble rule from Lvl_01_Slum applies), plywood partitions inside, a balcony and an outside stair.</li>
        <li><b>A walled yard</b> with a street gate, behind the houses.</li>
        <li><b>A warehouse:</b> one tall storey, a processing hall and a storage half with racks in aisles.</li>
        <li><b>Hanging plastic sheeting</b> in lines, with slits to walk through.</li>
        <li><b>An office over a garage</b>, up an outside stair, with a roller shutter onto the yard.</li>
      </ol>
    </section>
    <section>
      <h2>New gameplay it needs</h2>
      <ul>
        <li><b>Plastic sheeting</b> that hides a man, moves when he passes and lets shots through.</li>
        <li><b>Shooting through plywood</b> in the den's partitions.</li>
        <li><b>Two kinds of gunmen</b>: the den's street guards, and the professional men from S5 on (better arms, a calmer manner).</li>
        <li>A gate rammed open by vans, for F12's second wave.</li>
      </ul>
      <h3 style="margin-top:12px">Layout calls I made</h3>
      <ul>
        <li>The outer den as ordinary houses, so nothing outside says what the place is.</li>
        <li>The yard as the mid room: from the balcony first, from the garage after.</li>
        <li>The professional men start in the hall, where the operation gets bigger.</li>
        <li>Both needed inspects in the office at the end: the books (I3) and the hotel (I4).</li>
        <li>No live civilians or addicts (as Missions 2 to 6).</li>
      </ul>
    </section>
    <section class="owned">
      <h2>Open — yours to call</h2>
      <ul>
        <li><b>Settled:</b> the level is <code>Lvl_07_DrugDen</code> (your call, 2026-11-29: "for all the levels Name them Lvl_01_LevelName").</li>
        <li>Time of day, and how he gets in (walks in off the street here).</li>
        <li>Who runs the den, and what happens in the manager's office (F14): a boss fight, a capture, or nobody there.</li>
        <li>What the evidence is: the books (I3), the supply (I2), the hotel reference (I4).</li>
        <li>How the people who aren't fighting are shown, and whether he can hurt them.</li>
        <li>Whether the chief and Salcedo appear in this level (C3 has the chief) or only after it.</li>
      </ul>
    </section>
  </div>
  <p class="note">Build data: <code>Design Document/Linear_DrugDen_Layout.json</code> (areas by level, openings, sheeting, gates, stairs, cover, fights, inspects, cutscenes, checkpoints, the route, measured sightlines). Drawing, JSON and measurements all come from <code>Tools/LevelGen/layout_linear_drugden.mjs</code>.</p>
</div>
`;
fs.writeFileSync(OUT_HTML, html);
console.log("sections:", SECTIONS.map(S => `S${S.id} ${S.route_m}m ${S.mins[0]}-${S.mins[1]}min ${S.id in SIGHT ? SIGHT[S.id].same.len.toFixed(1) : "-"}m`).join(", "));
console.log("secs:", secsAll.map(Math.round), "foes:", totalFoes, " mins:", mins, " route m:", routeAll, " html bytes:", html.length);
