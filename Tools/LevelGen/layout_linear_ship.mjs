// Paper layout for Mission 13, the dockside / trafficking ship (the user's campaign breakdown, 2026-11-28; lore LEVEL SCENARIO —
// MISSION 13). Act III, chapter 3. Level: Lvl_13_Ship.
//   node Tools/LevelGen/layout_linear_ship.mjs
// writes Design Document/Linear_Ship_Layout.html and .json.
// Forked from layout_linear_hotel.mjs (Mission 8). Metres from the NW corner, x east, y south. Three sheets by depth: 0 the dock
// (0) and the ship's main deck (+3), 1 the lower deck (-1.5: crew quarters, the engine room), 2 the holds (-6).
// The scenario's shape: on land first, round dock houses, storage and the waterfront, the most professional enemies so far, Isa
// covering him with a rifle from outside; aboard, her view ends: a solo assault through steel corridors, crew quarters, machinery
// and the holds; the captives found and freed (nothing graphic); Isa takes them on; he goes back to the hideout.
// Isa is a working name (lore). The lead is "he" (Claude-Rules §7). Gunmen and pickups are rough guides (user, 2026-11-12).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_Ship_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_Ship_Layout.json");

const SHEETS = [0, 1, 2], FH = f => [0, -1.5, -6][f], DECK_H = 3;
const fName = f => ["the dock and the main deck", "the lower deck, -1.5", "the holds, -6"][f];
const hName = h => (h === 0 ? "the dock" : h < 0 ? `${h}` : `+${String(+h.toFixed(1)).replace(/\.0$/, "")}`);
const TINT = [100, 101];
const PROF = { h0: -7, scale: 4, lines: [-6, -1.5, 0, 3], vy: 58 };
const BLD = [0, 0, 0, 0];

const SECTIONS = [
  { id: 1, name: "The waterfront road", ground: "the dock", kind: "cutscene + fight",
    what: "In along the road behind the docks (C1): trucks, a container, a car. Isa is in position across the basin.",
    label: { 0: [1, 77.4] } },
  { id: 2, name: "The dock houses", ground: "the dock", kind: "fights",
    what: "Two dock houses and the yard round them: lockers, crates, net piles. Isa's rifle covers the open ground.",
    label: { 0: [1, 37] } },
  { id: 3, name: "The warehouse", ground: "the dock", kind: "fight",
    what: "Racked pallets and crates; out its north door onto the apron.",
    label: { 0: [47, 62.4] } },
  { id: 4, name: "The quay, the gangway", ground: "the dock", kind: "fight + cutscene",
    what: "Alongside the ship: a container stack, a crane leg, a forklift. Up the gangway, where her view ends (C2).",
    label: { 0: [55, 40.6] } },
  { id: 5, name: "The main deck", ground: "the main deck", kind: "fight",
    what: "Hatch covers, deck containers, winches, the mast houses; into the deckhouse and down its companionway.",
    label: { 0: [24, 4.4] } },
  { id: 6, name: "The crew quarters", ground: "the lower deck", kind: "fight",
    what: "Steel corridors, cabins, the mess and galley.",
    label: { 1: [12, 6.8] } },
  { id: 7, name: "The engine room", ground: "the lower deck", kind: "fight",
    what: "Two engines, a pump, the generators; the stair down into the after hold.",
    label: { 1: [31, 6.8] } },
  { id: 8, name: "The after hold", ground: "the holds", kind: "wave encounter",
    what: "The big compartment: containers stacked in it. Waves (F9).",
    label: { 2: [40, 6.8] } },
  { id: 9, name: "The forward hold", ground: "the holds", kind: "fight + cutscene",
    what: "Through the bulkhead: more containers, and the one they're in (I1, C3). The ladder up to the bow.",
    label: { 2: [70.6, 6.8] } },
  { id: 10, name: "The deck, from the bow", ground: "the main deck", kind: "fight + the end",
    what: "Up at the bow, back along the deck to the gangway, the other way from S5 (F11, C4).",
    label: { 0: [62, 4.4] } },
];
const A = (id, sec, f, kind, x0, y0, x1, y1, label = "", o = {}) => ({ id, sec, f, kind, x0, y0, x1, y1, h: FH(f), label, ...o });
const OFF = (id, f, x0, y0, x1, y1, label = "sheds", h = FH(f) + 4) => A(id, 0, f, "off", x0, y0, x1, y1, label, { h });
const STAIR_G = [40, 26, 43, 34];      // the gangway, up north from the quay to the deck (+3)
const STAIR_A = [14, 20, 20, 25];      // the deckhouse's companionway, the lower deck up west to the deckhouse
const STAIR_H = [40.25, 15, 44.25, 19]; // the engine room's stair, the after hold up west to the engine room
const STAIR_F = [84, 9, 88, 14];       // the forward hold's ladder-stair, up north to the bow
const AREAS = [
  A("WATER", 0, 0, "void", -14, -10, 110, 30, "the basin"),
  // the ship on the dock's sheet: its main deck (+3) and the deckhouse
  A("DECK", 5, 0, "flat", 24, 8, 88, 26, "main deck", { h: DECK_H }), A("SUP", 5, 0, "room", 12, 8, 24, 26, "deckhouse", { h: DECK_H }),
  OFF("BOW", 0, 88, 8, 94, 26, "the bow", DECK_H + 1), OFF("STERN", 0, 8, 8, 12, 26, "stern", DECK_H + 1),
  // the dock
  A("QYw", 0, 0, "flat", 0, 30, 36, 38, "quay"), A("QY", 4, 0, "flat", 36, 30, 80, 38, "quay"), A("QYe", 0, 0, "flat", 80, 30, 96, 38),
  A("DY", 2, 0, "flat", 0, 38, 46, 60, "dock yard"), A("DH1", 2, 0, "room", 8, 44, 22, 54, "dock house"), A("DH2", 2, 0, "room", 26, 44, 38, 54, "dock house"),
  A("EY", 3, 0, "flat", 46, 38, 80, 42, "apron"), OFF("EY2", 0, 80, 38, 96, 60, "the gatehouse, sheds"), A("WH", 3, 0, "room", 46, 42, 80, 60, "warehouse"),
  A("ROADw", 1, 0, "flat", 0, 60, 34, 74, "waterfront road"), A("ROADe", 0, 0, "flat", 34, 60, 96, 74), OFF("TOWN", 0, 0, 74, 96, 80, "sheds, the town"),
  // 1: the lower deck
  A("QTR", 6, 1, "room", 12, 8, 30, 26, "crew quarters"), A("ENG", 7, 1, "room", 30, 8, 52, 26, "engine room"), OFF("STO1", 1, 52, 8, 88, 26, "stores, tanks"),
  // 2: the holds
  A("HOLD1", 8, 2, "room", 40, 8, 70, 26, "after hold"), A("HOLD2", 9, 2, "room", 70, 8, 88, 26, "forward hold"),
];
const O = (f, ax, ay, bx, by, k = "door1") => ({ f, a: [ax, ay], b: [bx, by], k });
const OPENINGS = [
  O(0, 14, 54, 15.2, 54), O(0, 18, 44, 19.2, 44), O(0, 26, 48, 26, 49.2), O(0, 38, 50, 38, 51.2), O(0, 46, 50, 46, 52.4, "double"), O(0, 70, 42, 72.4, 42, "double"),
  O(0, 24, 16, 24, 17.2, "watertight door"),
  O(1, 30, 16, 30, 17.2, "watertight door"),
  O(2, 70, 16.6, 70, 17.8, "watertight door"),
];
const BARRIERS = [
  { f: 0, a: [0, 38], b: [46, 38], k: "fence", label: "the quay's fence" }, { f: 0, a: [46, 38], b: [68, 38], k: "fence", label: "" }, { f: 0, a: [74, 38], b: [96, 38], k: "fence", label: "" },
  { f: 0, a: [36, 30], b: [36, 38], k: "gate", label: "the quay's gate, shut" }, { f: 0, a: [80, 30], b: [80, 38], k: "gate", label: "" }, { f: 0, a: [34, 60], b: [34, 74], k: "gate", label: "the road's gate" },
];
const STAIRS = [
  { f: 0, r: STAIR_G, up: "N", h: 0, rise: DECK_H, sec: 5, label: "the gangway, up to the main deck", dir: "up" },
  { f: 1, r: STAIR_A, up: "W", h: FH(1), rise: DECK_H - FH(1), sec: 6, label: "the deckhouse's companionway, down to the lower deck", dir: "down" },
  { f: 2, r: STAIR_H, up: "W", h: FH(2), rise: FH(1) - FH(2), sec: 8, label: "the engine room's stair, down into the after hold", dir: "down" },
  { f: 2, r: STAIR_F, up: "N", h: FH(2), rise: DECK_H - FH(2), sec: 9, label: "the forward hold's ladder-stair, up to the bow (9 m)", dir: "up" },
];
const LADDERS = [], DROPS = [];

const C = (f, x0, y0, x1, y1, tall, label = "") => ({ f, r: [x0, y0, x1, y1], tall, label });
const COVER = [
  // the road
  C(0, 14, 66, 20, 69, true, "truck"), C(0, 26, 62, 33.75, 64.6, true, "container"), C(0, 26, 69, 30, 71, true, "car"), C(0, 22, 60.25, 25, 63, true, "pallets"), C(0, 22, 70, 24, 72, false, "drums"), C(0, 4, 62, 7, 64, false, "forklift"),
  // the dock yard and the dock houses
  C(0, 24, 38.25, 26, 41, true, "crates"), C(0, 40, 40, 42, 43, true, "net pile"), C(0, 22.5, 55, 25, 59.75, true, "net pile"), C(0, 30, 41, 32, 43.75, true, "crates"), C(0, 2, 48, 5, 51, true, "crates"),
  C(0, 8.25, 44.25, 10, 49, true, "lockers"), C(0, 12, 48, 16, 50, false, "table"), C(0, 30, 44.25, 33, 47, true, "crates"), C(0, 32, 50, 35, 52, false, "table"),
  C(0, 40, 54, 43, 56, false, "drums"), C(0, 4, 56, 8, 58, false, "pallets"),
  // the warehouse, the apron
  C(0, 50, 44, 62, 46, true, "pallet racks"), C(0, 50, 54, 58, 56, true, "pallet racks"), C(0, 64, 50, 76, 52, true, "pallet racks"), C(0, 66, 56, 74, 58, true, "pallet racks"),
  C(0, 76, 44, 79, 48, true, "crates"), C(0, 77.6, 38.25, 79.75, 41.75, true, "container"),
  // the quay
  C(0, 46, 30.25, 56, 34, true, "container stack"), C(0, 64, 30.25, 70, 33, true, "truck"), C(0, 74, 34.6, 78, 37.75, true, "forklift, pallets"), C(0, 56, 35.2, 62, 37.75, true, "pallets"),
  C(0, 37, 30.25, 39, 32, true, "crane leg"), C(0, 44, 30.25, 45, 31, false, "bollard"), C(0, 68, 30.25, 69, 31, false, "bollard"),
  // the main deck (+3)
  C(0, 50, 12, 66, 22, true, "hatch covers"), C(0, 70, 13, 82, 20, true, "hatch covers"), C(0, 72, 8.25, 84, 11, true, "deck containers"), C(0, 68, 22.5, 80, 25.75, true, "deck containers"),
  C(0, 44, 15.8, 46.4, 18.2, true, "crane pedestal"), C(0, 28, 8.25, 31, 10, true, "winch"), C(0, 28, 24, 31, 25.75, true, "winch"),
  C(0, 46, 8.25, 49, 11, true, "mast house"), C(0, 46, 23, 49, 25.75, true, "mast house"), C(0, 36, 9, 37, 10, false, "bitts"), C(0, 84, 22, 87.75, 25.75, false, "liferaft"), C(0, 56, 23.6, 58, 25.75, true, "liferaft cradle"), C(0, 56, 8.25, 58, 10.4, true, "ventilator"),
  // the deckhouse
  C(0, 12.25, 8.25, 16, 12, true, "lockers"), C(0, 18, 10, 22, 12, false, "chart table"),
  // the crew quarters
  C(1, 12.25, 8.25, 17, 14, true, "cabins"), C(1, 18, 8.25, 23, 14, true, "cabins"), C(1, 22, 19.4, 29.75, 25.75, true, "cabins"), C(1, 26, 8.25, 29.75, 10, true, "galley"),
  C(1, 24.5, 11, 28, 13, false, "mess tables"),
  // the engine room
  C(1, 33, 10.25, 48, 14.6, true, "engine"), C(1, 33, 19.4, 48, 23.5, true, "engine"), C(1, 40, 14.6, 42, 16.4, true, "pump"), C(1, 49, 8.25, 51.75, 11, true, "generators"),
  C(1, 49, 22, 51.75, 25.75, false, "workbench"),
  // the after hold
  C(2, 42, 9, 50, 12.6, true, "containers"), C(2, 42, 21.4, 50, 25, true, "containers"), C(2, 52, 14, 58, 20, true, "containers"),
  C(2, 60, 8.25, 69.75, 12, true, "containers"), C(2, 60, 21, 69.75, 25.75, true, "containers"),
  // the forward hold
  C(2, 78, 17, 84, 21, true, "their container"), C(2, 72, 9, 76, 13, true, "containers"), C(2, 72, 22, 77, 25.75, true, "containers"), C(2, 79, 9, 82, 11.4, false, "crates"),
];
const ROOFS = [];

const FIGHTS = [
  { id: "F1", sec: 1, room: "The waterfront road", start: 5, wave: 2, max: 5, trigger: "C1 ends", f: 0,
    foes: [[24, 66], [31, 71.6, "c"], [31, 67], [18, 62], [28, 60.8]], waveDoors: [[14.6, 55.4]], lab: [30, 77.4],
    note: "Isa's rifle takes some of them from across the basin. Two out of the dock house." },
  { id: "F2", sec: 2, room: "The first dock house, the yard", start: 5, wave: 2, max: 5, trigger: "the dock house door", f: 0,
    foes: [[12, 51.6], [19, 52, "c"], [4, 46], [16, 40], [22, 42]], waveDoors: [[25.4, 48.6]], lab: [-8, 50],
    note: "In through the dock house, out its north door into the yard: open ground she covers. Two from the second house." },
  { id: "F3", sec: 2, room: "The second dock house", start: 5, wave: 2, max: 5, trigger: "the second house's door", f: 0,
    foes: [[32, 51.6], [36, 46, "c"], [42, 44], [44, 56], [40, 58]], waveDoors: [[45.4, 51.2]], lab: [32, 58.4],
    note: "Crates and a table; out the east door. Two out of the warehouse." },
  { id: "F4", sec: 3, room: "The warehouse", start: 6, wave: 2, max: 6, trigger: "the warehouse door", f: 0,
    foes: [[56, 48], [62, 53], [70, 48], [78, 55], [54, 58], [72, 54, "c"]], waveDoors: [[71.2, 42.6]], lab: [63, 62.4],
    note: "Pallet racks in rows: indoors, so she can't help. Two in off the apron." },
  { id: "F5", sec: 4, room: "The quay", start: 6, wave: 2, max: 6, trigger: "through the quay's gate", f: 0,
    foes: [[52, 36], [62, 33.4], [48, 36.6, "c"], [40, 34], [74, 33], [70, 37]], waveDoors: [[41.5, 28]], lab: [64, 41],
    note: "Her last help: the quay is open to her. Two down the gangway. Then C2." },
  { id: "F6", sec: 5, room: "The main deck", start: 6, wave: 2, max: 6, trigger: "top of the gangway", f: 0,
    foes: [[36, 12], [44, 22, "c"], [48, 14], [32, 22], [40, 10], [26, 20]], waveDoors: [[24.6, 16.6]], lab: [38, 4.4],
    note: "The aft end of the deck: winches, the crane pedestal, the mast houses. Two out of the deckhouse." },
  { id: "F7", sec: 6, room: "The crew quarters", start: 5, wave: 2, max: 5, trigger: "foot of the companionway", f: 1,
    foes: [[16, 17], [26, 14.4, "c"], [13, 16.2], [28, 18], [21, 14.8]], waveDoors: [[29.4, 16.6]], lab: [21, 28.4],
    note: "Steel corridor between cabins; the mess. Two in from the engine room." },
  { id: "F8", sec: 7, room: "The engine room", start: 6, wave: 2, max: 6, trigger: "the watertight door", f: 1,
    foes: [[38, 17], [47, 16], [50, 18], [34, 24.5], [50, 13], [44, 9]], waveDoors: [[44.6, 17.4]], lab: [41, 28.4],
    note: "Between the engines: a lane five metres wide. Two up from the hold." },
  { id: "F9", sec: 8, room: "The after hold", kind: "waves", start: 6, wave: 10, max: 6, killTo: 16, trigger: "foot of the stair", f: 2,
    waves: [{ n: 6, from: "among the containers" }, { n: 5, from: "through the bulkhead from the forward hold" }, { n: 5, from: "down the stair behind him" }],
    opens: "the bulkhead door",
    foes: [[46, 14], [56, 22, "c"], [64, 14, "c"], [50, 18], [68, 19], [58, 10]], waveDoors: [[69.4, 17.2], [45, 17]], lab: [55, 28.4],
    note: "The big steel compartment: containers stacked in it. Kill 16, at most 6 up." },
  { id: "F10", sec: 9, room: "The forward hold", start: 6, wave: 2, max: 6, trigger: "through the bulkhead", f: 2,
    foes: [[76, 16], [82, 13.6], [86, 20, "c"], [72, 19], [84, 24], [78, 24]], waveDoors: [[86, 14.6]], lab: [79, 28.4],
    note: "Their guards. Two down the ladder from the bow. Then the container (I1)." },
  { id: "F11", sec: 10, room: "The deck, from the bow", start: 6, wave: 3, max: 6, trigger: "C3 ends", f: 0,
    foes: [[60, 24], [50, 10], [44, 13], [36, 20], [30, 14], [68, 10]], waveDoors: [[24.6, 16.6]], lab: [56, 28.6],
    note: "Up at the bow and back along the deck to the gangway, the other way: past the hatches and the containers from their far side. Three out of the deckhouse." },
];
const INSPECTS = [
  { id: "I1", f: 2, x: 81, y: 22.4, sec: 9, name: "Their container", req: true,
    src: "scenario", what: "The captives found and freed: the people who disappeared in Act I and the further captives. No graphic exploitation.", sug: "The container's doors, chained; he cuts them.", does: "C3" },
];
const CUTS = [
  { id: "C1", f: 0, x: 4, y: 70, sec: 1, at: "the level's start", src: "scenario",
    shows: "Night. Isa on the crane across the basin with a rifle, on his radio. The ship alongside, guarded by The Criminal's best men. F1 starts as it ends.",
    path: [[0, 72], [6, 72]] },
  { id: "C2", f: 0, x: 41.5, y: 30, sec: 4, at: "the gangway", src: "scenario",
    shows: "Up the gangway: once he's inside, she can't see him. \"You're on your own from here.\"",
    path: [[41.5, 33], [41.5, 27]] },
  { id: "C3", f: 2, x: 81, y: 15.4, sec: 9, at: "the container open", src: "scenario",
    shows: "The captives: the people from Act I and the others; found, alive, frightened. Nothing graphic. He calls Isa: she'll take them on. F11 starts as it ends.",
    path: [] },
  { id: "C4", f: 0, x: 41.5, y: 23.6, sec: 10, at: "the gangway, going down", src: "scenario",
    shows: "Isa's people get them off the ship; she stays with them, to hand them over to people who'll protect them. He goes back to the hideout for his things. The level ends.",
    path: [[41.5, 27], [41.5, 34]] },
];
const CUT_S = [5, 12];
const CHECKPOINTS = [
  { id: "CP1", f: 0, x: 8, y: 70, sec: 1, at: "level start (after C1)" },
  { id: "CP2", f: 0, x: 14.6, y: 57, sec: 2, at: "the dock house door, F1 done" },
  { id: "CP3", f: 0, x: 24.6, y: 47, sec: 2, at: "the second house's door, F2 done" },
  { id: "CP4", f: 0, x: 44, y: 51, sec: 3, at: "the warehouse door, F3 done" },
  { id: "CP5", f: 0, x: 71.2, y: 40, sec: 4, at: "the apron, F4 done" },
  { id: "CP6", f: 0, x: 41.5, y: 25, sec: 5, at: "top of the gangway, F5 done" },
  { id: "CP7", f: 1, x: 20.6, y: 21, sec: 6, at: "foot of the companionway, F6 done" },
  { id: "CP8", f: 1, x: 31.4, y: 16.6, sec: 7, at: "the engine room door, F7 done" },
  { id: "CP9", f: 2, x: 45.4, y: 18.4, sec: 8, at: "foot of the stair, F8 done (Checkpoint Before F9)" },
  { id: "CP10", f: 2, x: 71.6, y: 17.2, sec: 9, at: "the forward hold, F9 done" },
  { id: "CP11", f: 0, x: 86, y: 13, sec: 10, at: "the bow, after C3" },
];
const PICKUPS = [
  { f: 0, x: 1, y: 66, label: "first aid" }, { f: 0, x: 9, y: 52.6, label: "first aid" }, { f: 0, x: 37, y: 53, label: "first aid" },
  { f: 0, x: 79, y: 59, label: "first aid" }, { f: 0, x: 38, y: 36.6, label: "first aid" }, { f: 0, x: 25, y: 25, label: "first aid" },
  { f: 1, x: 13, y: 18.6, label: "first aid" }, { f: 1, x: 51, y: 19, label: "first aid" }, { f: 2, x: 41, y: 25, label: "first aid" },
  { f: 2, x: 87, y: 25, label: "first aid" }, { f: 0, x: 87, y: 17, label: "first aid" },
];
const ARMS = "not set yet: The Criminal's most professional men (rifles, armour likely); Isa's rifle from outside until the gangway";
const CIVILIANS = [];
const CONNECTORS = [
  { from: 1, to: 2, f: 0, a: [14, 54], b: [15.2, 54], note: "the dock house door" },
  { from: 2, to: 3, f: 0, a: [46, 50], b: [46, 52.4], note: "the warehouse door" },
  { from: 3, to: 4, f: 0, a: [70, 42], b: [72.4, 42], note: "out onto the apron and the quay" },
  { from: 4, to: 5, f: 0, a: [40, 26], b: [43, 26], note: "up the gangway" },
  { from: 5, to: 6, f: 0, a: [14, 20], b: [14, 25], note: "down the deckhouse's companionway" },
  { from: 6, to: 7, f: 1, a: [30, 16], b: [30, 17.2], note: "the watertight door" },
  { from: 7, to: 8, f: 1, a: [40.25, 15], b: [40.25, 19], note: "down into the after hold" },
  { from: 8, to: 9, f: 2, a: [70, 16.6], b: [70, 17.8], note: "the bulkhead door" },
  { from: 9, to: 10, f: 2, a: [84, 9], b: [88, 9], note: "up the ladder-stair to the bow" },
];
const STREAM_NOTE = "Land, then ship: the road, the dock houses, the warehouse and the quay (1 to 4), then the ship from the top down and back up: the deck (5), the lower deck (6, 7), the holds (8, 9) and the deck again from the bow (10). "
  + "The ship is loaded whole once he's at the gangway; the dock is loaded again for C4.";
const START = { f: 0, x: 4, y: 72 };
const TRAIL_ON = false, PROF_START = "the road";

const ROUTE = [
  { sec: 1, f: 0, pts: [[4, 72], [10, 66], [12, 60], [14.6, 57], [14.6, 54]] },
  { sec: 2, f: 0, pts: [[14.6, 54], [14.6, 49], [18.6, 46], [18.6, 44], [18.6, 41.4], [24, 42.4], [24, 48.6], [26, 48.6], [32, 48.6], [37, 50.6], [38, 50.6], [41, 50.6], [46, 51.2]] },
  { sec: 3, f: 0, pts: [[46, 51.2], [52, 51.2], [60, 48], [70, 48.4], [71.2, 46], [71.2, 42]] },
  { sec: 4, f: 0, pts: [[71.2, 42], [71.2, 38], [71, 36], [64, 34.6], [56, 34.6], [45, 34.6], [41.5, 34], [41.5, 26]] },
  { sec: 5, f: 0, pts: [[41.5, 26], [41.5, 21], [34, 18], [24.4, 16.6], [24, 16.6], [20, 16.6], [15, 21], [14, 22.5]] },
  { sec: 6, f: 1, pts: [[14, 22.5], [20, 22.5], [21, 17], [26, 14.6], [29, 15.6], [29, 16.6], [30, 16.6]] },
  { sec: 7, f: 1, pts: [[30, 16.6], [36, 17.4], [40.25, 17]] },
  { sec: 8, f: 2, pts: [[40.25, 17], [44.25, 17], [50, 20.6], [59, 20.4], [66, 18], [70, 17.2]] },
  { sec: 9, f: 2, pts: [[70, 17.2], [76, 16], [81, 15.6], [84.6, 16], [86, 15], [86, 14], [86, 9]] },
  { sec: 10, f: 0, pts: [[86, 9], [86, 12], [84.5, 21.5], [67, 22.25], [48, 22.25], [43, 22.5], [41.5, 25.6]] },
];

const META = {
  mission: 13, subject: "the dockside / trafficking ship", act: "act III, chapter 3", level: "Lvl_13_Ship",
  script: "layout_linear_ship.mjs", out: "Linear_Ship_Layout", h1: "Trafficking Ship Linear Layout",
  lede: "Mission 13 from your campaign breakdown: the ship meant to take the victims overseas, alongside in a guarded dock. <b>On land first</b>, with <b>Isa covering him with a rifle</b> from across the basin: <b>the road, the dock houses, the warehouse and the quay</b> (C1, F1 to F5). Up the gangway <b>her view ends</b> (C2), and it's <b>a solo assault through the ship</b>: <b>the main deck</b> (F6), <b>the crew quarters</b> and <b>the engine room</b> below it (F7, F8), <b>the after hold</b> (F9, waves), and <b>the forward hold</b>, where <b>the captives</b> are (F10, I1, C3). Up the bow's ladder and <b>back along the deck</b> to the gangway (F11, C4).",
  floorsStat: "levels: the dock and deck, the lower deck, the holds",
  sheetTitle: "The dock and the ship", sheetMeta: "the dock at 0, the main deck +3, the lower deck -1.5, the holds -6 · a coaster about 80 × 18 m alongside",
  vb: { 0: [-4, 2, 104, 79], 1: [10, 5.4, 44, 24], 2: [38, 5.4, 52, 24] }, t: { 0: 0.9, 1: 0.55, 2: 0.55 },
  floors: [
    [0, "The dock and the main deck", "S1 the road (C1, F1) · S2 the dock houses (F2, F3) · S3 the warehouse (F4) · S4 the quay (F5, C2) · S5 the main deck (F6) · S10 the deck from the bow (F11, C4)"],
    [1, "The lower deck · -1.5", "S6 the crew quarters (F7) · S7 the engine room (F8)"],
    [2, "The holds · -6", "S8 the after hold (F9) · S9 the forward hold, the captives (F10, I1, C3)"],
  ],
  legendOpen: "Open ground (the dock, the deck)", legendOff: "Not entered (sheds, stores, the bow, tanks)", legendVoid: "Water (the basin)",
  legendExtra: `<span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="fence"/></svg>Fence (seen through)</span>`,
  sheetNote: "The ship lies along the quay, its deck three metres over it: from the dock you can't see onto the deck, and the deck looks down on the dock. Below the deck, the lower deck (crew quarters aft, the engine room) and the two holds, six metres down, joined by a watertight bulkhead door. The containers on deck and in the holds, the hatch covers and the engines are full height.",
  profTitle: "Down through the ship",
  order: [
    [1, "C1, the road (Isa covering)", ["F1"]], [2, "the dock houses, the yard", ["F2", "F3"]], [3, "the warehouse", ["F4"]], [4, "the quay, C2, up the gangway", ["F5"]],
    [5, "the main deck, the deckhouse", ["F6"]], [6, "the crew quarters", ["F7"]], [7, "the engine room", ["F8"]], [8, "the after hold (waves)", ["F9"]],
    [9, "the forward hold, the captives (I1), C3", ["F10"]], [10, "the deck from the bow, C4", ["F11"]],
  ],
  notes: [
    "<b>Land, with Isa; ship, alone (the scenario).</b> F1, F2, F3 and F5 are on open ground she can see; the warehouse (F4) is indoors, a taste of what's coming. From the gangway on (C2) she can't see him.",
    "<b>Enclosed against big (the scenario's rhythm).</b> Corridors and cabins (F7), the engine room's lane (F8), then the after hold, the biggest room aboard (F9, waves), then the forward hold.",
    "<b>The deck twice (your loop rule).</b> Boarded amidships from the gangway and crossed aft to the deckhouse (F6); come back onto at the bow from the forward hold and crossed the whole way aft (F11), from the other side of the hatches.",
    "<b>The captives, not an escort.</b> They're found in their container (I1) and freed in C3; Isa's people take them off in C4. Nobody follows him, and nothing graphic is shown.",
  ],
  endNote: "the end (C4)",
  minNote: "S10 ends on C4.",
  builtNote: "The dock and the ship are what gets built.",
  cutNote: "CP9 is just before the after hold's waves. C3 is the rescue; C4 ends the level (and opens Mission 14's hideout scene).",
  generator: [
    "<b>A dock:</b> a waterfront road, dock houses in a yard, a warehouse, a quay with a crane leg and container stacks, a fence along it.",
    "<b>A ship alongside:</b> a coaster about 80 × 18 m: the main deck (hatch covers, deck containers, winches, mast houses, a deckhouse), a lower deck (cabins, a mess, the engine room), two holds with a watertight bulkhead.",
    "<b>Steel interiors:</b> corridors, watertight doors, ladder-stairs.",
  ],
  gameplay: [
    "<b>Sniper support:</b> Isa's rifle on the open ground of S1 to S4 (scripted kills, marked targets, or both: yours).",
    "<b>Levels on a ship:</b> the deck over the dock, decks below.",
    "<b>A rescue in a cutscene</b> (C3), with no escort.",
  ],
  calls: [
    "Isa on a crane across the basin.",
    "Down through the ship from the top, back up at the bow.",
    "The captives in a container in the forward hold (the Act I callback).",
    "The deck as the loop: aft from amidships, then the whole length from the bow.",
  ],
  open: [
    "How Isa's support plays (scripted kills, marked targets, the player's call).",
    "The ship's type and size (a coaster here; a ferry or a cargo ship are bigger).",
    "How many captives and how their release is shown (a cutscene here).",
    "Time of day (night here).",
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
const OVERHEARD = resolveOverheard(["F3","F6","F9"].map(fight => ({ fight })), FIGHTS,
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
