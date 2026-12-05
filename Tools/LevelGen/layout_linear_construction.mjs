// Paper layout for Mission 3, the construction site (user's scenario 2026-11-25).
// One source for the drawing, the measured sightlines and the build data:
//   node Tools/LevelGen/layout_linear_construction.mjs
// writes Design Document/Linear_Construction_Layout.html and Design Document/Linear_Construction_Layout.json.
// Forked from layout_linear_restaurant.mjs (Mission 2), same conventions: metres from the NW corner, x east, y south; the frame on a
// 6 m column grid, partitions and openings may sit off it. Floors 0 (ground) to 4 (the top deck), 3.5 m a storey (Lvl_01_Slum's, user
// 2026-11-08: "the interiors are too tall").
// The scenario's shape: in at the gate, up through the unfinished building (stairs, timber walkways, scaffold), the foreman's office near
// the top, then back down "through part of the route he previously climbed" with the gunmen in new places. The climb is the west half,
// the way down is the east half, so every fight on the way down meets its floor from a new side (Claude-Rules §8, loops, 2026-11-12:
// "a reverse run is an option AS LONG AS the reverse run give s a uniquely different angle"). The yard is met twice, from the gate and
// from the ramp.
// The lead is "he" here: no name in the build (Claude-Rules §7).
// Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is what gets built.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_Construction_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_Construction_Layout.json");

const STOREY = 3.5, FLOORS = [0, 1, 2, 3, 4];
const fName = f => (f ? `+${(f * STOREY).toFixed(1).replace(/\.0$/, "")}` : "ground");
// The frame: 36 x 24 m, columns every 6 m
const BLD = [18, 12, 54, 36];

// ---------------------------------------------------------------------------------------------------------------
// Sections (streamed). label: { floor: [x, y] }
const SECTIONS = [
  { id: 1, name: "The street", ground: "0", kind: "walk-around",
    what: "A road at the edge of the city along the site's hoarding: corrugated sheets on a timber frame, the gate halfway along. He walks in looking for whoever took the delivery. The end comes back here.",
    label: { 0: [1, 67.6] } },
  { id: 2, name: "The yard", ground: "0", kind: "wave encounter · loop",
    what: "Inside the gate: the guard hut, material storage (rebar, hollow blocks, cement under a shed, sand and gravel), the workers' bunkhouse, a container, a dump truck, a mixer. It looks like any site until they realise what he's asking about (C1). Met twice: north from the gate, then from the ramp at the end.",
    label: { 0: [10, 60.6] } },
  { id: 3, name: "The ground floor", ground: "0", kind: "fights",
    what: "The unfinished ground floor: a lobby with no glass in its front, the equipment store, and a hall of bare concrete and shoring props under the first floor's slab, open to the sky in the middle (the atrium). The west stair goes up from its corner.",
    label: { 0: [18.2, 11] } },
  { id: 4, name: "Floor 1", ground: "+3.5", kind: "fight",
    what: "Half-built hollow-block walls and stacks of materials. The atrium is a hole in the slab with a plank walkway across it, and they shoot down from floor 2's edge above. The west stair stops here (the next flight isn't poured), so the way up is a timber stair the workers built.",
    label: { 1: [18.2, 10.6] } },
  { id: 5, name: "Floor 2 + the scaffold", ground: "+7", kind: "fights",
    what: "Bare slab under a forest of shoring props holding floor 3's fresh concrete. Out of the slab's north edge onto the scaffold along the facade, west along it, and up a ladder to the next lift.",
    label: { 2: [18.2, 9.9] } },
  { id: 6, name: "Floor 3", ground: "+10.5", kind: "fight",
    what: "In off the scaffold onto floor 3's west side: rebar, formwork and hollow-block stacks. A plywood wall with a barred door cuts it off from the site office in the east wing, so the way on is up the west stair to the top.",
    label: { 3: [18.2, 9.9] } },
  { id: 7, name: "The top deck", ground: "+14", kind: "fight",
    what: "The open top of the frame, rebar standing out of the column heads, formwork for the next floor, the tower crane's mast. Across it to the east stair's head and down into the office wing.",
    label: { 4: [18.2, 10.6] } },
  { id: 8, name: "The site office", ground: "+10.5", kind: "fight + a wave encounter",
    what: "The east wing of floor 3, finished first and used as the project's office: records, a meeting room somebody has taken over, and the foreman's office, where the paperwork, the blueprints and the voicemail are. Then the rest of them come for the records (C2).",
    label: { 3: [42.2, 9.9] } },
  { id: 9, name: "The way down", ground: "+10.5 to 0", kind: "fights",
    what: "Down the east stair, caught between floors; across floor 2's east side, which the climb never touched; down a scaffold stair tower on the east face to floor 1's workers' quarters; out onto the material ramp down to the yard.",
    label: { 2: [42.2, 9.9], 1: [42.2, 10.6] } },
];

// Walkable areas. kind: open (outside), cov (outside, roofed), room (walled), slab (inside the frame, no walls: partitions are
// barriers and cover), void (no floor: seen through, not stood on), off (walkable but out of bounds).
const A = (id, sec, f, kind, x0, y0, x1, y1, label = "", o = {}) => ({ id, sec, f, kind, x0, y0, x1, y1, label, ...o });
// Stair flights in the two cores (1.8 m wide, 4.2 m run, a 0.9 m landing at each end). West core [18,12,24,18], east [48,12,54,18].
const WA = [18.6, 12.9, 20.4, 17.1], WB = [21.6, 12.9, 23.4, 17.1], EA = [48.6, 12.9, 50.4, 17.1], EB = [51.6, 12.9, 53.4, 17.1];
const AREAS = [
  // 1 The street, outside the hoarding
  A("ST", 1, 0, "open", 0, 61.5, 60, 69, "street"),
  // 2 The yard (the ramp's foot cuts the strip in front of the building)
  A("Y1", 2, 0, "open", 9, 38.4, 57, 61.5, "site yard"),
  A("Y2", 2, 0, "open", 9, 36, 37.5, 38.4, ""),
  A("GH", 2, 0, "room", 45, 57, 48.75, 61.5, "guard"),
  // 3 The ground floor
  A("GSC0", 3, 0, "room", 18, 12, 24, 18, "west stair"),
  A("GEC0", 3, 0, "room", 48, 12, 54, 18, "east stair"),          // the east stair starts at floor 2: nothing here, no way in
  A("HN", 3, 0, "slab", 24, 12, 48, 21, "ground floor hall · shoring"),
  A("HW", 3, 0, "slab", 18, 18, 24, 27, ""),
  A("HSW", 3, 0, "slab", 24, 21, 30, 27, ""),
  A("ATR", 3, 0, "open", 30, 21, 42, 27, "atrium (open above)"),
  A("HSE", 3, 0, "slab", 42, 21, 48, 27, ""),
  A("HE", 3, 0, "slab", 48, 18, 54, 27, ""),
  A("SU", 3, 0, "room", 18, 27, 27, 36, "shop unit"),
  A("LOB", 3, 0, "room", 27, 27, 42, 36, "lobby"),
  A("EQ", 3, 0, "room", 42, 27, 54, 36, "equipment store"),
  // 4 Floor 1 (+3.5), west half
  A("GSC1", 4, 1, "room", 18, 12, 24, 18, "west stair"),
  A("H1WA", 4, 1, "void", ...WA, ""),
  A("T1", 4, 1, "slab", 24, 12, 42, 21, "floor 1"),
  A("W1", 4, 1, "slab", 18, 18, 24, 36, ""),
  A("SW1", 4, 1, "slab", 24, 21, 30, 36, ""),
  A("S1", 4, 1, "slab", 30, 27, 42, 36, ""),
  A("V1A", 4, 1, "void", 30, 21, 35.25, 27, ""),
  A("WK", 4, 1, "open", 35.25, 21, 36.75, 27, "planks"),
  A("V1B", 4, 1, "void", 36.75, 21, 42, 27, ""),
  // 9 Floor 1, east half (the way down)
  A("GEC1", 9, 1, "room", 48, 12, 54, 18, "east stair"),
  A("E1", 9, 1, "slab", 42, 12, 48, 27, ""),
  A("E1B", 9, 1, "slab", 48, 18, 54, 27, ""),
  A("QR", 9, 1, "room", 42, 27, 54, 36, "workers' quarters"),
  A("TP1", 9, 1, "open", 54, 29.4, 57, 31.5, ""),
  A("LDG", 9, 1, "open", 51, 36, 54, 38.4, ""),
  // 5 Floor 2 (+7), west half, and the north scaffold
  A("GSC2", 5, 2, "room", 18, 12, 24, 18, "west stair"),          // shut: no flight in or out at this floor
  A("T2", 5, 2, "slab", 24, 12, 42, 21, "floor 2 · shoring"),
  A("H2T", 5, 2, "void", 25.2, 18.6, 30, 20.4, ""),               // the timber stair's hole
  A("W2", 5, 2, "slab", 18, 18, 24, 36, ""),
  A("SW2", 5, 2, "slab", 24, 21, 30, 36, ""),
  A("S2", 5, 2, "slab", 30, 27, 42, 36, ""),
  A("V2", 5, 2, "void", 30, 21, 42, 27, ""),
  A("SC2", 5, 2, "open", 18, 10.5, 36, 12, "scaffold"),
  // 9 Floor 2, east half
  A("EC2", 9, 2, "room", 48, 12, 54, 18, "east stair"),
  A("E2", 9, 2, "slab", 42, 12, 48, 27, ""),
  A("E2B", 9, 2, "slab", 48, 18, 54, 27, ""),
  A("E2C", 9, 2, "slab", 42, 27, 54, 36, ""),
  A("TP2", 9, 2, "open", 54, 22.5, 57, 24.6, ""),
  // 6 Floor 3 (+10.5), west side, and the scaffold's top lift
  A("SC3", 6, 3, "open", 18, 10.5, 30, 12, "scaffold"),
  A("H3L", 6, 3, "void", 19.5, 10.5, 21, 11.1, ""),               // the ladder's hole
  A("GSC3", 6, 3, "room", 18, 12, 24, 18, "west stair"),
  A("T3", 6, 3, "slab", 24, 12, 42, 36, "floor 3"),
  A("W3", 6, 3, "slab", 18, 18, 24, 36, ""),
  // 8 Floor 3, the east wing: the site office
  A("EC3", 8, 3, "room", 48, 12, 54, 18, "east stair"),
  A("H3EA", 8, 3, "void", ...EA, ""),
  A("MR", 8, 3, "room", 42, 18, 48, 24, "meeting room"),
  A("RR", 8, 3, "room", 48, 18, 54, 24, "records"),
  A("CO", 8, 3, "room", 42, 24, 54, 27, ""),
  A("FO", 8, 3, "room", 42, 27, 51, 36, "foreman's office"),
  A("PT", 8, 3, "room", 51, 27, 54, 36, "pantry"),
  // 7 The top deck (+14)
  A("GSC4", 7, 4, "room", 18, 12, 24, 18, "stair head"),
  A("H4WA", 7, 4, "void", ...WA, ""),
  A("D1", 7, 4, "open", 24, 12, 48, 18, "top deck"),
  A("D2", 7, 4, "open", 18, 18, 54, 36, ""),
  A("EC4", 7, 4, "room", 48, 12, 54, 18, "stair head"),
  A("H4EB", 7, 4, "void", ...EB, ""),
];

// Openings (segments on a room's wall). k: door1 (1-1.2 m), door (2.25 m), knock, front (an open front), open (a doorway, no door).
const O = (f, ax, ay, bx, by, k) => ({ f, a: [ax, ay], b: [bx, by], k });
const OPENINGS = [
  O(0, 45, 58.5, 45, 59.6, "door1"),        // the guard hut
  O(0, 31.5, 36, 37.5, 36, "front"),        // the yard -> the lobby: no glass in yet (2|3)
  O(0, 42, 30.75, 42, 33, "door"),          // lobby -> equipment store
  O(0, 34.5, 27, 36.75, 27, "open"),        // lobby -> the hall, under the atrium
  O(0, 27, 31, 27, 33.25, "door"),          // lobby -> shop unit
  O(0, 18.6, 18, 20.4, 18, "open"),         // the hall -> the west stair (the flight's foot)
  O(1, 20.4, 18, 21.6, 18, "door1"),        // floor 1: out of the west stair
  O(1, 43.5, 27, 45.75, 27, "door"),        // floor 1 east: quarters -> the slab
  O(1, 54, 29.85, 54, 30.95, "door1"),      // quarters -> the scaffold stair tower's foot (9)
  O(1, 51.75, 36, 52.85, 36, "door1"),      // quarters -> the ramp's landing (9)
  O(2, 48.6, 18, 50.4, 18, "open"),         // floor 2: out of the east stair (the flight's foot)
  O(3, 18.6, 18, 20.4, 18, "open"),         // floor 3: into the west stair (the flight's foot)
  O(3, 50.4, 18, 51.6, 18, "door1"),        // east stair -> records
  O(3, 48, 19.5, 48, 21.75, "door"),        // records -> meeting room
  O(3, 49.5, 24, 51.75, 24, "door"),        // records -> corridor
  O(3, 43.5, 24, 45.75, 24, "door"),        // meeting room -> corridor
  O(3, 46.5, 27, 48.75, 27, "door"),        // corridor -> the foreman's office
  O(3, 52.4, 27, 53.5, 27, "door1"),        // corridor -> pantry
  O(3, 42, 30, 42, 32.25, "door"),          // the office's plywood door onto floor 3 west (barred: F10's second wave breaks it)
  O(4, 20.4, 18, 21.6, 18, "door1"),        // the top deck: out of the west stair head
  O(4, 50.4, 18, 51.6, 18, "door1"),        // the top deck: into the east stair head
];
// Closed barriers (block movement and sight). Inside the frame, partitions are barriers too.
const BARRIERS = [
  // the hoarding (the yard's fence), the gate open
  { f: 0, a: [9, 61.5], b: [39, 61.5], k: "wall", label: "" }, { f: 0, a: [45, 61.5], b: [57, 61.5], k: "wall", label: "" },
  { f: 0, a: [9, 36], b: [9, 61.5], k: "wall", label: "" }, { f: 0, a: [57, 38.4], b: [57, 61.5], k: "wall", label: "" },
  { f: 0, a: [30, 12], b: [30, 17], k: "wall", label: "" },          // ground floor: a half-built hollow-block wall
  { f: 0, a: [42, 12], b: [42, 16.5], k: "wall", label: "" },
  // floor 1: a half-built wall, the west/east partition
  { f: 1, a: [24, 27], b: [28.5, 27], k: "wall", label: "" },
  { f: 1, a: [42, 12], b: [42, 21], k: "wall", label: "plywood" },
  // floor 2: plywood hoarding between the halves (the atrium between them is open)
  { f: 2, a: [42, 12], b: [42, 21], k: "wall", label: "" }, { f: 2, a: [42, 27], b: [42, 36], k: "wall", label: "" },
  { f: 2, a: [30, 30], b: [30, 36], k: "wall", label: "" },
  // floor 3: the office's plywood door, barred
  { f: 3, a: [42, 30], b: [42, 32.25], k: "gate", label: "barred (F10's 2nd wave)" },
  { f: 3, a: [33, 24], b: [38, 24], k: "wall", label: "" },
];
// Stairs: r on base floor f, up = direction you face going up. Flights are 1.8 m wide, 4.2 m run (steep kit flights, as TRAP_Stair3).
const STAIRS = [
  { f: 0, r: WA, up: "N", rise: 3.5, label: "concrete" },                    // west stair 0 -> 1
  { f: 1, r: [25.2, 18.6, 30, 20.4], up: "W", rise: 3.5, label: "timber" },  // floor 1 -> 2, built by the workers
  { f: 2, r: [19.5, 10.5, 21, 11.1], up: "E", rise: 3.5, label: "ladder" },  // the scaffold, lift 2 -> 3
  { f: 3, r: WA, up: "N", rise: 3.5, label: "concrete" },                    // west stair 3 -> 4
  { f: 3, r: EB, up: "S", rise: 3.5, label: "concrete" },                    // east stair 3 -> 4 (walked down)
  { f: 2, r: EA, up: "N", rise: 3.5, label: "concrete" },                    // east stair 2 -> 3 (walked down)
  { f: 1, r: [54.6, 24.6, 56.4, 29.4], up: "N", rise: 3.5, label: "scaffold tower" },   // the east face, 1 -> 2 (walked down)
  { f: 0, r: [37.5, 36.6, 51, 38.4], up: "E", rise: 3.5, label: "ramp" },    // the material ramp, 1:4, yard -> floor 1 (walked down)
];
const LANDINGS = [];
// Cover: low = dive past, tall = blocks sight
const C = (f, x0, y0, x1, y1, tall, label = "") => ({ f, r: [x0, y0, x1, y1], tall, label });
const COVER = [
  // street
  C(0, 6, 62.5, 10.5, 64.7, true, "jeepney"),
  C(0, 22, 66.6, 26.5, 68.6, true, "truck"),
  C(0, 46, 62.4, 50.5, 64.4, true, "his car"),
  C(0, 27, 63.6, 31.5, 65.8, true, "jeepney"),
  C(0, 14, 66.8, 18, 68.6, true, "van"),
  C(0, 52, 66.6, 57, 68.6, true, "truck"),
  C(0, 38, 66.4, 42, 68.4, true, "jeepney"),
  // the yard
  C(0, 10.5, 40.5, 21, 46.5, true, "bunkhouse"),
  C(0, 25, 54, 28, 57.5, true, "cement"),
  C(0, 30, 54, 32.5, 56, true, "cement"),
  C(0, 36, 44.6, 42.1, 47, true, "container"),
  C(0, 48, 47.5, 55.5, 50, true, "dump truck"),
  C(0, 33.5, 39.8, 35.5, 41.8, false, "mixer"),
  C(0, 23, 40.6, 31, 41.6, false, "rebar"),
  C(0, 43, 41, 51, 42, false, "rebar"),
  C(0, 27, 47.5, 31.5, 50, true, "plywood"),
  C(0, 39, 52.5, 41, 54.5, true, "blocks"),
  C(0, 50, 54.5, 52, 56.5, true, "blocks"),
  C(0, 12, 51, 18, 57, true, "sand"),
  C(0, 18.5, 56, 22, 59.5, false, "gravel"),
  C(0, 14, 37, 16, 38, false, "drums"),
  C(0, 22, 37, 24, 40.4, true, "water tank"),
  C(0, 23.5, 44.5, 26, 46.5, true, "blocks"),
  C(0, 27.5, 41.8, 32.5, 44.4, true, "formwork"),
  C(0, 33.6, 61.7, 36, 63.4, true, "food stall"),
  C(0, 34, 49.8, 36.5, 52.5, true, "portalets"),
  C(0, 45, 52, 47, 53.4, false, "wheelbarrows"),
  C(0, 43.6, 45.4, 47, 47.4, true, "shed"),
  C(0, 47, 38.6, 49.4, 40.2, true, "water tank"),
  C(0, 44, 54.6, 46.6, 56.6, true, "blocks"),
  // the ground floor
  C(0, 25.5, 13.5, 28.5, 16.5, true, "props"),
  C(0, 32.5, 13.5, 35.5, 16.5, true, "props"),
  C(0, 43.5, 17.5, 46.5, 20.5, true, "props"),
  C(0, 19.5, 21, 22.5, 24, true, "props"),
  C(0, 44, 22.5, 47, 25.5, true, "props"),
  C(0, 37.5, 13.5, 41, 14.7, false, "scaffold frames"),
  C(0, 37, 19.8, 40, 21.4, true, "blocks"),
  C(0, 26, 22.5, 27.5, 24, false, "mixer"),
  C(0, 49.5, 20.4, 52.5, 22.2, true, "pipe rack"),
  C(0, 38.5, 28.5, 40.5, 30.5, true, "crates"),
  C(0, 29, 31, 31, 32.5, false, "tiles"),
  C(0, 33, 30.6, 37.4, 32, true, "tile pallets"),
  C(0, 33.5, 33.5, 36, 34.7, false, "sacks"),
  C(0, 43, 28, 48, 29, true, "shelves"),
  C(0, 49.5, 31, 51.5, 32.5, false, "generator"),
  C(0, 51, 33.5, 53.5, 35.5, true, "crates"),
  C(0, 44, 33, 46, 34.5, false, "cartons"),
  C(0, 19.5, 30, 22, 31.2, false, "tiles"),
  // floor 1
  C(1, 31.5, 13.5, 34.5, 16.5, true, "props"),
  C(1, 37.5, 14, 40, 16, true, "blocks"),
  C(1, 26, 14, 29, 15, false, "rebar"),
  C(1, 18.2, 26.9, 22.5, 27.1, true, ""),
  C(1, 25.5, 29, 28.5, 32, true, "props"),
  C(1, 32, 31, 35, 32.2, false, "tiles"),
  C(1, 37.5, 32, 40.5, 34, true, "blocks"),
  C(1, 21, 32, 22.5, 33.5, false, "drum"),
  C(1, 31.4, 29.4, 32.8, 31, true, "blocks"),
  C(1, 25, 22.5, 28.5, 25.6, true, "props"),
  C(1, 43, 22.5, 46.5, 25.6, true, "blocks"),
  C(1, 43.5, 14, 46.5, 17, true, "props"),
  C(1, 49.5, 21, 52.5, 24, true, "blocks"),
  C(1, 43.4, 32.5, 47.6, 34, false, "bunks"),
  C(1, 48.4, 28.4, 52.6, 29.9, false, "bunks"),
  C(1, 50, 33, 52, 35, true, "lockers"),
  // floor 2
  C(2, 19.5, 22.5, 22.5, 26, true, "props"),
  C(2, 25.5, 24.5, 28.5, 28.5, true, "props"),
  C(2, 32, 29, 35.5, 32.5, true, "props"),
  C(2, 37.5, 31.5, 41, 34.5, true, "props"),
  C(2, 31.5, 14, 35, 17, true, "props"),
  C(2, 37, 13.5, 40, 15.5, false, "rebar"),
  C(2, 26, 13.5, 29, 14.5, false, "rebar"),
  C(2, 19.5, 30, 22.5, 33, true, "props"),
  C(2, 23, 10.6, 23.6, 11.9, false, "brace"),
  C(2, 29, 10.6, 29.6, 11.9, false, "brace"),
  C(2, 43.5, 13.5, 46.5, 16.5, true, "props"),
  C(2, 49.5, 20, 52.5, 23, true, "props"),
  C(2, 44, 29.5, 47, 32.5, true, "props"),
  C(2, 49.5, 31, 53, 33, false, "plywood"),
  C(2, 43, 21.6, 46, 26.4, true, "props"),
  C(2, 19.5, 14, 22.5, 16, true, "formwork"),
  C(2, 19.6, 19.4, 22.6, 21.4, true, "formwork"),
  // floor 3
  C(3, 26, 15, 29, 17, true, "formwork"),
  C(3, 33, 13, 36, 14.5, false, "rebar"),
  C(3, 37, 17, 40, 20, true, "blocks"),
  C(3, 27, 22, 30, 25, true, "props"),
  C(3, 33.5, 27.5, 37, 30.5, true, "props"),
  C(3, 26, 30, 29.5, 33, true, "plywood"),
  C(3, 37.5, 31, 40.5, 33, false, "drums"),
  C(3, 20, 25, 22.5, 28, true, "blocks"),
  C(3, 19.5, 31.5, 21.5, 33.5, false, "cement"),
  C(3, 24.6, 10.6, 25.2, 11.9, false, "brace"),
  C(3, 43.5, 19.8, 46.5, 22.2, false, "table"),
  C(3, 52.6, 18.6, 53.6, 23.4, true, "shelves"),
  C(3, 48.6, 20.2, 50.4, 21.6, false, "files"),
  C(3, 43.5, 28.5, 46.5, 30, false, "desk"),
  C(3, 47.5, 31.5, 50.5, 33, false, "plan table"),
  C(3, 42.6, 34.2, 43.8, 35.6, true, "cabinet"),
  // the top deck
  C(4, 26, 19.2, 29.5, 21.5, true, "formwork"),
  C(4, 39, 14, 44, 15, false, "rebar"),
  C(4, 41, 27, 44, 30, true, "plywood"),
  C(4, 30, 31, 31.5, 32.5, false, "bucket"),
  C(4, 21, 29, 25, 33, true, "shed"),
  C(4, 45.5, 19, 47.5, 22.4, true, "tanks"),
  C(4, 27, 33.5, 30, 34.5, false, "rebar"),
  C(4, 33, 15, 35, 17, true, "blocks"),
  C(4, 48.5, 26, 51.5, 28, true, "cement"),
  C(4, 34.5, 22.5, 37.5, 25.5, true, "crane mast"),
  C(4, 36, 32.5, 39, 35.4, true, "plywood"),
  C(4, 38, 25, 40.5, 27.5, true, "formwork"),
  C(4, 30, 21, 32.5, 23.4, true, "formwork"),
  C(4, 39.5, 30.6, 41.5, 32.4, true, "rebar cages"),
  C(4, 46, 33, 48.4, 35, true, "rebar cages"),
  C(4, 25.5, 25.5, 28.5, 27.5, true, "formwork"),
];
// Columns, 0.5 m, on the 6 m grid: wherever a grid point is on a floor and not in a room's wall, a hole or the atrium. They're real
// cover inside the frame (on the top deck, their formwork and starter bars).
for (const f of FLOORS) for (let x = BLD[0]; x <= BLD[2]; x += 6) for (let y = BLD[1]; y <= BLD[3]; y += 6) {
  const on = AREAS.filter(a => a.f === f && x >= a.x0 - 0.01 && x <= a.x1 + 0.01 && y >= a.y0 - 0.01 && y <= a.y1 + 0.01);
  if (!on.length || on.some(a => a.kind === "void" && x > a.x0 && x < a.x1 && y > a.y0 && y < a.y1)) continue;
  if (on.some(a => a.kind === "room")) continue;
  if (x > 30 && x < 42 && y > 21 && y < 27) continue;
  COVER.push(C(f, x - 0.25, y - 0.25, x + 0.25, y + 0.25, true, ""));
}
const ROOFS = [
  { f: 0, r: [24, 52.5, 34.5, 58.5], label: "cement shed" },
];

// Fights: enemies [x, y, "c" crouched, floor if not the fight's], wave doors, label position
const FIGHTS = [
  { id: "F1", sec: 2, room: "The yard", kind: "waves", start: 4, wave: 6, max: 5, killTo: 10, trigger: "C1, as they realise what he's asking about", f: 0,
    waves: [{ n: 4, from: "in the yard, at the container, the plywood and the rebar" }, { n: 3, from: "out of the bunkhouse" }, { n: 3, from: "out of the lobby's open front" }],
    opens: "nothing: the lobby front is open, and the last wave comes out of it, the way in",
    foes: [[30, 45.5], [24, 43.6, "c"], [44.5, 44], [52, 46, "c"]], waveDoors: [[21.6, 44], [34.5, 36.8]], lab: [38.6, 50.2],
    note: "The first firefight (\"around the lower construction areas\"). A wave encounter in the yard among the materials: the container, the plywood stacks and the dump truck are full cover, the rebar and the mixer low. Kill 10; at most 5 up at once." },
  { id: "F2", sec: 3, room: "Lobby + equipment store", start: 5, wave: 1, max: 5, trigger: "the lobby's open front", f: 0,
    foes: [[31, 29.6, "c"], [37, 33], [40.6, 31.6], [45, 30.6], [50, 34, "c"]], waveDoors: [[35.6, 27.2]], lab: [34.5, 38.6],
    note: "An unfinished lobby, nine columns' worth of bare concrete and stacks of tiles and crates, and the equipment store through its side door. One more comes in from the hall." },
  { id: "F3", sec: 3, room: "The hall, under the atrium", start: 6, wave: 0, max: 6, trigger: "the doorway into the hall", f: 0,
    foes: [[34, 23], [27, 19.6, "c"], [44.6, 21.4, "c"], [21, 25.4], [33, 20.4, "", 1], [39, 27.6, "", 1]], lab: [36, 18.6],
    note: "Under the shoring props, round the open atrium. Two are up on floor 1's edge, shooting down through it: the first fire from above, and the first sign the building goes up." },
  { id: "F4", sec: 4, room: "Floor 1, the walkway", start: 6, wave: 1, max: 6, trigger: "out of the west stair", f: 1,
    foes: [[22, 29.6, "c"], [28, 34], [38, 29.6, "c"], [33, 18.6], [33, 20.6, "", 2], [39, 27.6, "", 2]], waveDoors: [[29.4, 19.5]], lab: [36, 38.4],
    note: "Down the west side, east along the south, then north over the plank walkway across the atrium with nothing either side of it. Two shoot down from floor 2's edge; the last one comes down the timber stair, which is the way up." },
  { id: "F5", sec: 5, room: "Floor 2, the props", start: 5, wave: 2, max: 5, trigger: "the top of the timber stair", f: 2,
    foes: [[22, 28.6], [27, 22.6, "c"], [34, 33.6], [40, 30, "c"], [36, 18.4]], waveDoors: [[34, 12.3]], lab: [36, 38.4],
    note: "A forest of props under floor 3's fresh slab: short lanes, nothing longer than the gaps between them. Two climb in off the scaffold, the way on." },
  { id: "F6", sec: 5, room: "The scaffold", start: 5, wave: 0, max: 5, trigger: "stepping out onto the scaffold", f: 2,
    foes: [[24.6, 11.25, "c"], [28.4, 11.25], [21.6, 11.25, "c"], [26, 11.25, "", 3], [27.6, 13.6, "", 3]], lab: [27, 9.6],
    note: "A 1.5 m plank deck outside the north face, bracing every few metres, and two on the lift above firing down. West along it to the ladder." },
  { id: "F7", sec: 6, room: "Floor 3, west", start: 5, wave: 2, max: 5, trigger: "stepping in off the scaffold", f: 3,
    foes: [[28, 18.4, "c"], [34, 21], [38, 26.4, "c"], [25, 27.6], [22, 33.6, "c"]], waveDoors: [[19.5, 18.4]], lab: [30, 38.4],
    note: "Formwork, rebar and block stacks. The plywood wall to the office wing has its door barred from their side, so the way on is the west stair to the top. The last two come down it." },
  { id: "F8", sec: 7, room: "The top deck", start: 5, wave: 2, max: 5, trigger: "the stair head's door", f: 4,
    foes: [[27, 23, "c"], [33, 19.4], [40, 25], [46, 30.6, "c"], [30, 30]], waveDoors: [[51, 18.4]], lab: [36, 38.4],
    note: "Open sky, the city round it, column formwork and starter bars standing up across the deck, the crane's mast in the middle. Two come up the east stair: that's the way down into the office." },
  { id: "F9", sec: 8, room: "Records + the meeting room", start: 4, wave: 0, max: 4, trigger: "the east stair's door into the records room", f: 3,
    foes: [[45, 21, "c"], [44.4, 25.6], [52, 21.4], [49, 25.6, "c"]], lab: [48, 38.4],
    note: "The wing's finished: plastered walls, a fluorescent tube, filing. Four holding the records, the meeting room and the corridor in front of the foreman's office." },
  { id: "F10", sec: 8, room: "The foreman's office", kind: "waves", start: 4, wave: 7, max: 5, killTo: 11, trigger: "C2, after the voicemail (I6)", f: 3,
    waves: [{ n: 4, from: "up the east stair, into the records room and the corridor" }, { n: 4, from: "through the office's plywood door, off floor 3" }, { n: 3, from: "down the east stair from the deck" }],
    opens: "the way down: the last wave came down the east stair, and with them dead it's clear",
    foes: [[47.6, 25.6], [52, 25.6, "c"], [44, 25.6, "c"], [50.6, 21]], waveDoors: [[51, 18.6], [41.6, 31.1]], lab: [46.5, 38.4],
    note: "The remaining gunmen converge on the office to get rid of the records and keep him from leaving with them (the scenario). He holds the office: the desk and the plan table are low cover, the cabinet full. Kill 11; at most 5 up." },
  { id: "F11", sec: 9, room: "The east stair, between floors", start: 4, wave: 0, max: 4, trigger: "back into the east stair", f: 3,
    foes: [[50.6, 17.6, "", 2], [52.6, 14.6, "c", 2], [50, 17.6, "", 4], [53, 17.6, "", 4]], lab: [51, 10.4],
    note: "Trapped between floors (the scenario): two waiting at the foot of the flight below, two coming down from the deck behind him." },
  { id: "F12", sec: 9, room: "Floor 2, east", start: 5, wave: 2, max: 5, trigger: "the foot of the east stair", f: 2,
    foes: [[45, 22, "c"], [44, 31], [51, 30, "c"], [52, 24.4], [46, 14], [31, 21.6, "", 2]], waveDoors: [[55.5, 23.4]], lab: [48, 38.4],
    note: "The side of floor 2 the climb never saw, the same props, and the atrium from the other side: one across it on the west slab where he fought F5. Two come up the scaffold stair tower, the way down." },
  { id: "F13", sec: 9, room: "Floor 1, the workers' quarters", start: 5, wave: 2, max: 5, trigger: "in off the tower", f: 1,
    foes: [[45, 30, "c"], [50, 32.4], [52.6, 31.4, "c"], [45, 22], [51, 22.4, "c"]], waveDoors: [[52.3, 36.6]], lab: [48, 40.2],
    note: "Plywood rooms with bunks and lockers where the workers sleep, and floor 1's east slab through the door. The walkway he crossed is in sight across the atrium. Two come up the ramp from the yard: the way down." },
  { id: "F14", sec: 2, room: "The yard, from the ramp", kind: "waves", start: 4, wave: 8, max: 6, killTo: 12, trigger: "C3, at the top of the ramp", f: 0,
    waves: [{ n: 4, from: "in the yard, moved in among the materials" }, { n: 4, from: "out of the van at the gate" }, { n: 4, from: "out of the lobby, behind him" }],
    opens: "the gate: the last of them came in by it",
    foes: [[30, 51.4, "c"], [44.5, 50.6], [23, 47.6], [50, 52, "c"]], waveDoors: [[42, 60.2], [34.5, 36.8]], lab: [36, 63.6],
    note: "Loop: the yard again, from the north-east corner down the ramp, with the gate he came in by at the far end. Reinforcements arrive by van (C3). Kill 12, at most 6 up; then out through the gate." },
];
// Inspects: req = the route waits on it. src: scenario = the user's text, suggestion = mine.
const INSPECTS = [
  { id: "I1", f: 0, x: 47, y: 59.4, sec: 2, name: "The guard hut", req: false,
    src: "scenario", what: "Vehicles have been arriving outside normal working hours.", sug: "The guard's logbook: trucks and vans in after ten at night, plate numbers but no supplier.", does: "" },
  { id: "I2", f: 0, x: 45, y: 33.7, sec: 3, name: "The equipment store", req: false,
    src: "scenario", what: "Packages and paperwork that don't belong with the building materials.", sug: "Taped cartons among the tool crates, waybills with no supplier, a bundle of courier slips.", does: "" },
  { id: "I3", f: 3, x: 45, y: 22.8, sec: 8, name: "The meeting room", req: false,
    src: "scenario", what: "A room taken over for meetings and deliveries.", sug: "Monobloc chairs round the table, full ashtrays, a cot, a wall calendar with nights circled.", does: "" },
  { id: "I4", f: 3, x: 45, y: 29.4, sec: 8, name: "The delivery paperwork", req: true,
    src: "scenario", what: "The paperwork for the forged passports from Mission 2: they were delivered here, then moved somewhere else. Among the delivery notes, again and again, \"2 loads\", with no explanation.", sug: "", does: "" },
  { id: "I5", f: 3, x: 49, y: 32.4, sec: 8, name: "The blueprints", req: true,
    src: "scenario", what: "Spread on the desks and pinned to the walls: plans of several buildings associated with Politician A, \"The Despot\". Entrances circled, service access highlighted, security positions, parking entrances and maintenance routes marked. He takes it that The Despot owns or controls the site.", sug: "", does: "" },
  { id: "I6", f: 3, x: 44.4, y: 33.8, sec: 8, name: "The voicemail", req: true,
    src: "scenario", what: "Very short: no names, no address, nothing about what's being moved. Only a specific time.", sug: "On the office phone's answering machine.", does: "Saves CP12, then C2: F10 starts." },
  { id: "I7", f: 0, x: 44.6, y: 63.4, sec: 1, name: "The way out", req: true,
    src: "suggestion", what: "", sug: "Out through the gate to his car with the documents.", does: "Ends the level (ALevelExitTrigger::Fire)." },
];
// Cutscenes on a trigger (plan 53's ACutsceneTrigger). Each fires once (x, y: the trigger), then starts its fight.
const CUTS = [
  { id: "C1", f: 0, x: 40.4, y: 52, sec: 2, at: "in the yard, once he starts asking about the delivery", src: "scenario",
    shows: "They realise he's investigating the delivery, and the men in the yard are not construction security. Who he asks, and how it turns, is yours. F1 starts as it ends.",
    path: [] },
  { id: "C2", f: 3, x: 46.6, y: 33, sec: 8, at: "the voicemail played (I6)", src: "scenario",
    shows: "The remaining gunmen converging on the office: men on the east stair, the plywood door shaking, to destroy the records and stop him leaving with them. F10 starts as it ends.",
    path: [] },
  { id: "C3", f: 1, x: 53, y: 37.4, sec: 9, at: "the top of the ramp", src: "suggestion",
    shows: "A van turns in at the gate and more of them get out. F14 starts as it ends.",
    path: [[42, 67.5], [42, 61.5], [42, 58]] },
];
const CUT_S = [5, 12];   // a short cutscene each, for the time model
const CHECKPOINTS = [
  { id: "CP1", f: 0, x: 3, y: 65.25, sec: 1, at: "level start" },
  { id: "CP2", f: 0, x: 42, y: 59.4, sec: 2, at: "through the gate" },
  { id: "CP3", f: 0, x: 34.5, y: 37.4, sec: 2, at: "the lobby front, F1 done" },
  { id: "CP4", f: 0, x: 35.6, y: 28.4, sec: 3, at: "the doorway into the hall, F2 done" },
  { id: "CP5", f: 1, x: 21, y: 19.2, sec: 4, at: "floor 1: out of the west stair" },
  { id: "CP6", f: 2, x: 24.4, y: 19.5, sec: 5, at: "floor 2: the top of the timber stair" },
  { id: "CP7", f: 2, x: 33, y: 11.25, sec: 5, at: "out on the scaffold" },
  { id: "CP8", f: 3, x: 27, y: 13.2, sec: 6, at: "floor 3: in off the scaffold" },
  { id: "CP9", f: 4, x: 21, y: 19.2, sec: 7, at: "the top deck: out of the stair head" },
  { id: "CP10", f: 3, x: 51, y: 19.2, sec: 8, at: "the office wing: down the east stair" },
  { id: "CP11", f: 3, x: 47.6, y: 28.2, sec: 8, at: "the foreman's office, F9 done" },
  { id: "CP12", f: 3, x: 47, y: 34.6, sec: 8, at: "the voicemail heard (I6), before C2" },
  { id: "CP13", f: 2, x: 49.5, y: 19.2, sec: 9, at: "floor 2 east: the foot of the east stair, F11 done" },
  { id: "CP14", f: 1, x: 55.5, y: 30.4, sec: 9, at: "the foot of the tower, F12 done" },
  { id: "CP15", f: 1, x: 52.6, y: 37.6, sec: 9, at: "the ramp's landing, before C3" },
  { id: "CP16", f: 0, x: 40, y: 59.4, sec: 2, at: "the gate, F14 done" },
];
// First aid only, as Missions 1 and 2 (an assumption: the arms and pickups for this level are open). Rough guides.
const PICKUPS = [
  { f: 0, x: 20.4, y: 33.6, label: "first aid" },
  { f: 0, x: 52.6, y: 29.6, label: "first aid" },
  { f: 1, x: 19.4, y: 34.6, label: "first aid" },
  { f: 2, x: 40.6, y: 35.2, label: "first aid" },
  { f: 3, x: 19.4, y: 34.6, label: "first aid" },
  { f: 3, x: 52.6, y: 34, label: "first aid" },
  { f: 1, x: 43.2, y: 35, label: "first aid" },
  { f: 0, x: 11.4, y: 59.4, label: "first aid" },
];
const ARMS = "not set yet: Mission 1's .45 pistols, revolvers and shotguns assumed";
// No live civilians, as Mission 2 (user, 2026-11-13). Set at night (user, 2026-11-26); whether anyone else is on site is open.
const CIVILIANS = [];
// Section borders
const CONNECTORS = [
  { from: 1, to: 2, f: 0, a: [39, 61.5], b: [45, 61.5], door: false, note: "the site gate (open)" },
  { from: 2, to: 3, f: 0, a: [31.5, 36], b: [37.5, 36], door: false, note: "the lobby's open front" },
  { from: 3, to: 4, f: 0, a: WA.slice(0, 2), b: [WA[2], WA[1]], door: false, note: "the west stair (a stairwell, not a door)" },
  { from: 4, to: 5, f: 1, a: [25.2, 18.6], b: [25.2, 20.4], door: false, note: "the timber stair" },
  { from: 5, to: 6, f: 2, a: [19.5, 10.5], b: [21, 10.5], door: false, note: "the scaffold ladder" },
  { from: 6, to: 7, f: 3, a: WA.slice(0, 2), b: [WA[2], WA[1]], door: false, note: "the west stair" },
  { from: 7, to: 8, f: 4, a: [50.4, 18], b: [51.6, 18], door: true, note: "the east stair head's door" },
  { from: 8, to: 9, f: 3, a: [50.4, 18], b: [51.6, 18], door: true, note: "back into the east stair" },
  { from: 9, to: 2, f: 0, a: [37.5, 36.6], b: [37.5, 38.4], door: false, note: "the ramp's foot, into the yard" },
];
const STREAM_NOTE = "One building, stacked: every section but the street and the yard is a floor or part of one, so most borders are stairs. "
  + "Loaded is the section you're in and every section it borders, plus, inside the frame, the floors straight above and below wherever an opening looks between them (the atrium joins 3, 4 and 5; the scaffold joins 5 and 6). "
  + "The way down (9) shares floors 1 and 2 with sections 4 and 5, split by plywood hoarding; it's one section because it's one run. "
  + "A section remembers what's done: the yard is fought twice, and F14 must not bring back F1's dead.";
const START = [3, 65.25];

// The route walked, leg by leg in the order played. A stair counts by its run. f: the floor the leg starts on.
const ROUTE = [
  { sec: 1, pts: [[3, 65.25], [24, 66.8], [34, 66.8], [42, 64], [42, 61.5]] },
  { sec: 2, pts: [[42, 61.5], [44, 59.1], [46.4, 59.1], [44, 59.1], [41, 53], [43.2, 49], [43.2, 43], [36, 39.4], [34.5, 36]] },
  { sec: 3, pts: [[34.5, 36], [32, 33.4], [38, 33.4], [42, 31.9], [45, 33], [42, 31.9], [38, 29.8], [35.6, 28], [35.6, 27], [35, 23], [29, 19.6], [23, 19.6], [19.5, 18], [19.5, 17.1], [19.5, 12.9]] },
  { sec: 4, pts: [[19.5, 12.9], [21, 12.5], [21, 18], [21, 26], [24, 28.4], [33, 28.4], [36, 27], [36, 21], [30, 19.5], [25.2, 19.5]] },
  { sec: 5, pts: [[25.2, 19.5], [24.4, 19.5], [24.4, 16], [33, 13], [33, 11.25], [21.6, 11.25], [21.6, 10.8], [19.5, 10.8], [21, 10.8]] },
  { sec: 6, pts: [[21, 10.8], [27, 11.25], [27, 13], [30, 20], [24, 24], [21, 20], [19.5, 18], [19.5, 17.1], [19.5, 12.9]] },
  { sec: 7, pts: [[19.5, 12.9], [21, 12.5], [21, 18], [30, 23.4], [42, 24], [48, 20], [51, 18], [51, 17.5], [52.5, 17.5], [52.5, 12.9]] },
  { sec: 8, pts: [[52.5, 12.9], [51, 12.5], [51, 18], [51, 21], [46, 21], [45, 22.8], [46, 24.6], [47.6, 25.5], [47.6, 27], [45, 29.4], [49, 32.4], [44.4, 33.8],
      [47.6, 27.5], [47.6, 25.5], [51, 24], [51, 18], [51, 13], [49.5, 12.5], [49.5, 12.9]] },
  { sec: 9, pts: [[49.5, 12.9], [49.5, 17.1], [49.5, 18], [49.5, 20], [45, 22], [45, 31], [51, 31], [52, 24], [55.5, 23.6], [55.5, 24.6], [55.5, 29.4],
      [55.5, 30.4], [54, 30.4], [48, 31], [45, 28], [45, 27], [45, 28], [50, 33], [52.3, 35], [52.3, 36], [52, 37.5], [51, 37.5], [37.5, 37.5]] },
  { sec: 2, pts: [[37.5, 37.5], [37, 40], [43.2, 43], [43.2, 49], [41, 53], [42, 58], [42, 61.5]] },
  { sec: 1, pts: [[42, 61.5], [44.6, 63]] },
];
const pathLen = p => p.slice(1).reduce((n, q, k) => n + Math.hypot(q[0] - p[k][0], q[1] - p[k][1]), 0);
// Time, first play with no deaths (Mission 1's model): 2.5 m/s walking, 12-20 s a gunman, 15-45 s an inspect.
const WALK_MS = 2.5, GUN_S = [12, 20], INSP_S = [15, 45];
const half = (v, up) => (up ? Math.ceil(v * 2) : Math.floor(v * 2)) / 2;
for (const S of SECTIONS) {
  const len = ROUTE.filter(L => L.sec === S.id).reduce((n, L) => n + pathLen(L.pts), 0);
  const foes = FIGHTS.filter(F => F.sec === S.id).reduce((n, F) => n + F.start + F.wave, 0);
  const insp = INSPECTS.filter(i => i.sec === S.id).length;
  const cuts = CUTS.filter(c => c.sec === S.id).length;
  S.route_m = Math.round(len);
  S.secs = [0, 1].map(k => len / WALK_MS + foes * GUN_S[k] + insp * INSP_S[k] + cuts * CUT_S[k]);
  S.mins = S.secs.map((v, k) => half(v / 60, k === 1));
}
const secsAll = SECTIONS.reduce((m, S) => [m[0] + S.secs[0], m[1] + S.secs[1]], [0, 0]);
const routeAll = SECTIONS.reduce((n, S) => n + S.route_m, 0);

// ---------------------------------------------------------------------------------------------------------------
// Raster for sightlines (0.25 m cells). 0 solid, 1 open (stand + see), 2 see-through only (void, out of bounds)
const CELL = 0.25, GX0 = -6, GY0 = 0, GX1 = 82, GY1 = 80;
const NX = Math.round((GX1 - GX0) / CELL), NY = Math.round((GY1 - GY0) / CELL);
function rasterFloor(f) {
  const g = new Uint8Array(NX * NY), sec = new Uint8Array(NX * NY);
  const rect = (x0, y0, x1, y1, v, s) => {
    const i0 = Math.max(0, Math.round((x0 - GX0) / CELL)), i1 = Math.min(NX, Math.round((x1 - GX0) / CELL));
    const j0 = Math.max(0, Math.round((y0 - GY0) / CELL)), j1 = Math.min(NY, Math.round((y1 - GY0) / CELL));
    for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) { g[j * NX + i] = v; if (s !== undefined) sec[j * NX + i] = s; }
  };
  const areas = AREAS.filter(a => a.f === f);
  for (const a of areas) rect(a.x0, a.y0, a.x1, a.y1, a.kind === "void" || a.kind === "off" ? 2 : 1, a.kind === "void" || a.kind === "off" ? 0 : a.sec);
  const W = 0.25;
  for (const a of areas.filter(a => a.kind === "room")) {
    rect(a.x0, a.y0, a.x1, a.y0 + W, 0); rect(a.x0, a.y1 - W, a.x1, a.y1, 0);
    rect(a.x0, a.y0, a.x0 + W, a.y1, 0); rect(a.x1 - W, a.y0, a.x1, a.y1, 0);
  }
  for (const o of OPENINGS.filter(o => o.f === f)) {
    const [ax, ay] = o.a, [bx, by] = o.b;
    if (ax === bx) for (const a of areas) { if (a.kind === "void") continue; if (ax >= a.x0 - 0.01 && ax <= a.x1 + 0.01 && Math.max(ay, a.y0) < Math.min(by, a.y1)) rect(ax - 0.3, Math.max(ay, a.y0 + W), ax + 0.3, Math.min(by, a.y1 - W), 1); }
    else for (const a of areas) { if (a.kind === "void") continue; if (ay >= a.y0 - 0.01 && ay <= a.y1 + 0.01 && Math.max(ax, a.x0) < Math.min(bx, a.x1)) rect(Math.max(ax, a.x0 + W), ay - 0.3, Math.min(bx, a.x1 - W), ay + 0.3, 1); }
  }
  for (const b of BARRIERS.filter(b => b.f === f)) rect(Math.min(b.a[0], b.b[0]) - 0.15, Math.min(b.a[1], b.b[1]) - 0.15, Math.max(b.a[0], b.b[0]) + 0.15, Math.max(b.a[1], b.b[1]) + 0.15, 0);
  for (const c of COVER.filter(c => c.f === f && c.tall)) rect(...c.r, 0);
  return { g, sec };
}
function longestSightlines(f) {
  const { g, sec } = rasterFloor(f);
  const see = (x, y) => { const i = Math.floor((x - GX0) / CELL), j = Math.floor((y - GY0) / CELL); return i >= 0 && j >= 0 && i < NX && j < NY && g[j * NX + i] > 0; };
  const best = {};
  const DIRS = 180, STEP = 0.25, HALF = 0.6;
  for (let y = GY0 + 0.375; y < GY1; y += 0.75) for (let x = GX0 + 0.375; x < GX1; x += 0.75) {
    const i = Math.floor((x - GX0) / CELL), j = Math.floor((y - GY0) / CELL), k = j * NX + i;
    if (g[k] !== 1 || !sec[k]) continue;
    const s = sec[k];
    for (let d = 0; d < DIRS; d++) {
      const t = (d / DIRS) * 2 * Math.PI, dx = Math.cos(t), dy = Math.sin(t), px = -dy * HALF, py = dx * HALF;
      if (!see(x + px, y + py) || !see(x - px, y - py)) continue;
      let L = 0;
      while (L < 120) { const nx = x + dx * (L + STEP), ny = y + dy * (L + STEP); if (!see(nx, ny) || !see(nx + px, ny + py) || !see(nx - px, ny - py)) break; L += STEP; }
      if (!best[s] || L > best[s].len) best[s] = { len: L, a: [x, y], b: [x + dx * L, y + dy * L], f };
    }
  }
  return best;
}
const SIGHT = {};
for (const f of FLOORS) { const b = longestSightlines(f); for (const s in b) if (!SIGHT[s] || b[s].len > SIGHT[s].len) SIGHT[s] = b[s]; }
// longest in a fight space: every floor, the street excluded
const fightMax = Math.max(...Object.entries(SIGHT).filter(([s]) => +s >= 2).map(([, v]) => v.len));

// Auto mass: built-up ground (0.75 m cells) within 7.5 m of any ground-floor walkable area, merged into rectangles
function autoMass() {
  const C2 = 0.75, mx0 = -6, my0 = -1.5, mnx = Math.round(88 / C2), mny = Math.round(83.25 / C2);
  const walk = new Uint8Array(mnx * mny);
  for (const a of AREAS.filter(a => a.f === 0)) {
    for (let j = Math.round((a.y0 - my0) / C2); j < Math.round((a.y1 - my0) / C2); j++)
      for (let i = Math.round((a.x0 - mx0) / C2); i < Math.round((a.x1 - mx0) / C2); i++) walk[j * mnx + i] = 1;
  }
  const R = 10, m = new Uint8Array(mnx * mny);
  for (let j = 0; j < mny; j++) for (let i = 0; i < mnx; i++) {
    if (walk[j * mnx + i]) continue;
    let near = false;
    for (let dj = -R; dj <= R && !near; dj++) for (let di = -R; di <= R; di++) {
      const ii = i + di, jj = j + dj; if (ii >= 0 && jj >= 0 && ii < mnx && jj < mny && walk[jj * mnx + ii]) { near = true; break; }
    }
    if (near) m[j * mnx + i] = 1;
  }
  const rects = [], open = {};
  for (let j = 0; j <= mny; j++) {
    const runs = [];
    if (j < mny) for (let i = 0; i < mnx;) { if (!m[j * mnx + i]) { i++; continue; } let e = i; while (e < mnx && m[j * mnx + e]) e++; runs.push([i, e]); i = e; }
    const next = {};
    for (const [i, e] of runs) { const key = i + ":" + e; if (open[key]) { next[key] = open[key]; delete open[key]; } else next[key] = { i, e, j0: j }; }
    for (const key in open) { const r = open[key]; rects.push([mx0 + r.i * C2, my0 + r.j0 * C2, mx0 + r.e * C2, my0 + j * C2]); }
    Object.keys(open).forEach(k => delete open[k]); Object.assign(open, next);
  }
  return rects;
}
const MASS = autoMass();

// ---------------------------------------------------------------------------------------------------------------
// Drawing (as Mission 1's)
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
// Overheard conversations (user, 2026-12-05): gunmen talking before a fight, heard unseen; interruptible, so not in the minutes.
const OVERHEARD = resolveOverheard(["F3","F7","F12"].map(fight => ({ fight })), FIGHTS,
  F => { const on = L => (L.f ?? F.f) === F.f, a = ROUTE.filter(L => on(L) && (L.sec === F.sec || L.sec === F.sec - 1)); return (a.length ? a : ROUTE.filter(L => on(L) && L.sec <= F.sec)).flatMap(L => L.pts); });

function plan(f, vb, opt = {}) {
  const [vx, vy, vw, vh] = vb, t = opt.t || 1, fs = n => r2(n * t);
  const inView = (x, y) => x >= vx - 1 && x <= vx + vw + 1 && y >= vy - 1 && y <= vy + vh + 1;
  let s = `<svg class="${opt.cls || "plan"}" viewBox="${vx} ${vy} ${vw} ${vh}" role="img" aria-label="${esc(opt.aria || "plan")}" style="--t:${t}">`;
  s += `<defs><pattern id="g1${opt.id}" width="1.5" height="1.5" patternUnits="userSpaceOnUse"><path d="M1.5 0V1.5H0" class="g1" fill="none"/></pattern>`
    + `<pattern id="g5${opt.id}" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="url(#g1${opt.id})"/><path d="M6 0V6H0" class="g5" fill="none"/></pattern>`
    + `<pattern id="hatch${opt.id}" width=".7" height=".7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2=".7" class="hl"/></pattern>`
    + `<marker id="ch${opt.id}" viewBox="0 0 4 4" refX="3" refY="2" markerWidth="3" markerHeight="3" orient="auto"><path d="M0 0L4 2L0 4z" class="chh"/></marker>`
    + `<pattern id="roof${opt.id}" width="1.2" height="1.2" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="1.2" class="rl"/></pattern></defs>`;
  s += `<rect x="${vx}" y="${vy}" width="${vw}" height="${vh}" fill="url(#g5${opt.id})"/>`;
  if (f === 0) for (const [x0, y0, x1, y1] of MASS) s += `<rect x="${r2(x0)}" y="${r2(y0)}" width="${r2(x1 - x0)}" height="${r2(y1 - y0)}" class="blk"/>`;
  else for (const a of AREAS.filter(a => a.f === f - 1 && a.kind !== "void" && a.x0 >= BLD[0] - 3.1 && a.x1 <= BLD[2] + 3.1 && a.y0 >= BLD[1] - 1.6 && a.y1 <= BLD[3] + 2.5)) s += `<rect x="${a.x0}" y="${a.y0}" width="${r2(a.x1 - a.x0)}" height="${r2(a.y1 - a.y0)}" class="below"/>`;
  const areas = AREAS.filter(a => a.f === f);
  for (const a of areas) {
    const cls = { open: "lane", cov: "lane", room: "room-f", slab: "room-f", void: "void", off: "offl" }[a.kind];
    s += `<rect x="${a.x0}" y="${a.y0}" width="${r2(a.x1 - a.x0)}" height="${r2(a.y1 - a.y0)}" class="${cls}"${a.kind === "void" ? ` fill="url(#hatch${opt.id})"` : ""}/>`;
  }
  for (const rf of ROOFS.filter(r => r.f === f)) { const [x0, y0, x1, y1] = rf.r; s += `<rect x="${x0}" y="${y0}" width="${r2(x1 - x0)}" height="${r2(y1 - y0)}" fill="url(#roof${opt.id})" class="roofo"/>`; }
  for (const a of areas.filter(a => a.kind === "void")) s += `<rect x="${a.x0}" y="${a.y0}" width="${r2(a.x1 - a.x0)}" height="${r2(a.y1 - a.y0)}" class="rail"/>`;
  // the roof's parapet and the plank's edges (upper floor, open areas)
  if (f >= 1) s += `<rect x="${BLD[0]}" y="${BLD[1]}" width="${BLD[2] - BLD[0]}" height="${BLD[3] - BLD[1]}" class="edge"/>`;
  if (f >= 1) for (const a of areas.filter(a => a.kind === "open" && (a.x0 < BLD[0] || a.x1 > BLD[2] || a.y0 < BLD[1] || a.y1 > BLD[3]))) s += `<rect x="${a.x0}" y="${a.y0}" width="${r2(a.x1 - a.x0)}" height="${r2(a.y1 - a.y0)}" class="parapet"/>`;
  for (const st of STAIRS.filter(st => st.f === f)) s += stairSvg(st, t);
  for (const c of COVER.filter(c => c.f === f)) { const [x0, y0, x1, y1] = c.r; s += `<rect x="${x0}" y="${y0}" width="${r2(x1 - x0)}" height="${r2(y1 - y0)}" class="${c.tall ? "tall" : "cover"}"/>`; }
  for (const a of areas.filter(a => a.kind === "room")) for (const [x0, y0, x1, y1] of wallSegments(a, f)) s += `<line x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}" class="wallx"/>`;
  for (const o of OPENINGS.filter(o => o.f === f)) if (o.k === "knock") s += `<line x1="${o.a[0]}" y1="${o.a[1]}" x2="${o.b[0]}" y2="${o.b[1]}" class="knockl"/>`;
  for (const b of BARRIERS.filter(b => b.f === f)) s += `<line x1="${b.a[0]}" y1="${b.a[1]}" x2="${b.b[0]}" y2="${b.b[1]}" class="${b.k === "wall" ? "wallx" : "gate"}"/>`;
  if (opt.connectors) for (const c of CONNECTORS.filter(c => c.f === f)) {
    const mx = (c.a[0] + c.b[0]) / 2, my = (c.a[1] + c.b[1]) / 2;
    s += `<line x1="${c.a[0]}" y1="${c.a[1]}" x2="${c.b[0]}" y2="${c.b[1]}" class="conn"/>`;
    s += `<g transform="translate(${mx} ${my})"><rect x="${fs(-1.55)}" y="${fs(-0.62)}" width="${fs(3.1)}" height="${fs(1.24)}" rx="${fs(0.62)}" class="connb"/><text y="${fs(0.27)}" class="t-conn" text-anchor="middle" style="font-size:${fs(0.78)}px">${c.from}↔${c.to}</text></g>`;
  }
  const drawn = [], near = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 3;
  if (opt.sight) for (const [sid, v] of Object.entries(SIGHT)) {
    if (v.f !== f || !opt.sight.includes(+sid)) continue;
    if (drawn.some(d => (near(d.a, v.a) && near(d.b, v.b)) || (near(d.a, v.b) && near(d.b, v.a)))) continue;
    drawn.push(v);
    s += `<line x1="${r2(v.a[0])}" y1="${r2(v.a[1])}" x2="${r2(v.b[0])}" y2="${r2(v.b[1])}" class="sight"/>`;
    const mx = (v.a[0] + v.b[0]) / 2, my = (v.a[1] + v.b[1]) / 2;
    s += `<text x="${r2(mx)}" y="${r2(my - 0.5 * t)}" class="t-a" text-anchor="middle" style="font-size:${fs(0.8)}px">${v.len.toFixed(1)} m</text>`;
  }
  for (const a of areas) if (a.label && a.kind !== "void") {
    const cx = (a.x0 + a.x1) / 2, cy = (a.y0 + a.y1) / 2, w = a.x1 - a.x0;
    const size = Math.min(0.78 * t, w / Math.max(4, a.label.length) * 1.9);
    s += `<text x="${r2(cx)}" y="${r2(a.kind === "room" ? a.y0 + 1.15 * t : cy)}" class="t-sub" text-anchor="middle" style="font-size:${r2(size)}px">${esc(a.label)}</text>`;
  }
  for (const c of (f === 0 ? CIVILIANS : [])) if (inView(...c)) s += `<circle cx="${c[0]}" cy="${c[1]}" r="${fs(0.42)}" class="civ"/>`;
  for (const p of PICKUPS.filter(p => p.f === f)) s += `<rect x="${r2(p.x - 0.42 * t)}" y="${r2(p.y - 0.42 * t)}" width="${fs(0.84)}" height="${fs(0.84)}" class="pick" transform="rotate(45 ${p.x} ${p.y})"/><text x="${p.x}" y="${r2(p.y + 1.45 * t)}" class="t-p" text-anchor="middle" style="font-size:${fs(0.66)}px">${esc(p.label)}</text>`;
  for (const F of FIGHTS) {
    let any = false;
    for (const e of F.foes) { const ef = e[3] !== undefined ? e[3] : F.f; if (ef !== f) continue; any = true;
      s += e[2] === "c" ? `<circle cx="${e[0]}" cy="${e[1]}" r="${fs(0.5)}" class="foe-c"/><circle cx="${e[0]}" cy="${e[1]}" r="${fs(0.2)}" class="spawn-d"/>` : `<circle cx="${e[0]}" cy="${e[1]}" r="${fs(0.5)}" class="spawn-d"/>`; }
    if (F.f === f) for (const w of F.waveDoors || []) { s += `<circle cx="${w[0]}" cy="${w[1]}" r="${fs(0.8)}" class="spawn"/>`; any = true; }
    if (any && (F.f === f)) s += `<text x="${F.lab[0]}" y="${F.lab[1]}" class="t-w" text-anchor="middle" style="font-size:${fs(0.82)}px">${F.id} · ${F.start}${F.wave ? "+" + F.wave : ""}</text>`;
    else if (any) { const e = F.foes.find(e => (e[3] ?? F.f) === f); s += `<text x="${r2(e[0] + 0.75 * t)}" y="${r2(e[1] + 1.25 * t)}" class="t-w" style="font-size:${fs(0.62)}px">${F.id}</text>`; }
  }
  for (const c of CUTS.filter(c => c.f === f)) {
    if (c.path.length) s += `<path d="${c.path.map((q, k) => (k ? "L" : "M") + q[0] + " " + q[1]).join("")}" class="chase" marker-end="url(#ch${opt.id})"/>`;
    s += `<g transform="translate(${c.x} ${c.y})"><rect x="${fs(-0.6)}" y="${fs(-0.6)}" width="${fs(1.2)}" height="${fs(1.2)}" rx="${fs(0.2)}" class="cut"/><path d="M${fs(-0.22)} ${fs(-0.34)}L${fs(0.32)} 0L${fs(-0.22)} ${fs(0.34)}z" class="cutp"/><text x="${fs(0.95)}" y="${fs(1.35)}" class="t-c" style="font-size:${fs(0.66)}px">${c.id}</text></g>`;
  }
  s += overheardSvg(OVERHEARD, f, fs);
  for (const i of INSPECTS.filter(i => i.f === f)) s += `<g transform="translate(${i.x} ${i.y})"><circle r="${fs(0.62)}" class="insp${i.req ? " req" : ""}"/><line x1="${fs(0.44)}" y1="${fs(0.44)}" x2="${fs(0.95)}" y2="${fs(0.95)}" class="insp-h"/><text x="${fs(1.15)}" y="${fs(-0.5)}" class="t-i" style="font-size:${fs(0.72)}px">${i.id}</text></g>`;
  for (const c of CHECKPOINTS.filter(c => c.f === f)) s += `<g transform="translate(${c.x} ${c.y})"><path d="M0 ${fs(0.7)}V${fs(-0.85)}l${fs(1)} ${fs(0.35)}l${fs(-1)} ${fs(0.35)}" class="cp"/><text x="${fs(-0.3)}" y="${fs(1.55)}" class="t-cp" text-anchor="middle" style="font-size:${fs(0.6)}px">${c.id}</text></g>`;
  if (f === 0 && inView(...START)) s += `<circle cx="${START[0]}" cy="${START[1]}" r="${fs(0.6)}" class="start"/><text x="${START[0] + 1.2 * t}" y="${START[1] + 2.4 * t}" class="t-a" style="font-size:${fs(0.74)}px">START</text>`;
  if (opt.sections) for (const S of SECTIONS) if (opt.sections.includes(S.id) && S.label[f]) s += `<text x="${S.label[f][0]}" y="${S.label[f][1]}" class="t-sec" style="font-size:${fs(1.5)}px">${S.id} ${esc(S.name.toUpperCase())}</text>`;
  if (opt.extra) s += opt.extra;
  return s + "</svg>";
}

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
.lede { max-width: 78ch; margin: 4px 0 0; color: var(--muted); }
.lede b { color: var(--ink); font-weight: 600; }
.stats { display: flex; flex-wrap: wrap; gap: 10px 28px; margin-top: 8px; }
.stats div { display: grid; }
.stats b { font: 700 28px/1 var(--display); }
.stats span { font: 500 11px var(--mono); text-transform: uppercase; letter-spacing: .06em; color: var(--muted); }
.sheet { background: var(--sheet); border: 1px solid var(--line); min-width: 0; }
.sheet-head { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px 20px; align-items: baseline; padding: 12px 16px; border-bottom: 1px solid var(--line); }
.sheet-head .meta { font: 500 12px var(--mono); color: var(--muted); }
.scroll { overflow-x: auto; }
.plan { display: block; width: 100%; min-width: 1300px; height: auto; }
.plan-s { display: block; width: 100%; height: auto; }
.pad { padding: 12px 16px 16px; display: grid; gap: 10px; }
.note { font-size: 13px; color: var(--muted); margin: 0; }
.note b { color: var(--ink); font-weight: 600; }
.grid2 { display: grid; grid-template-columns: 1.15fr 1fr; gap: 16px 20px; align-items: start; }
.grid2 figure { margin: 0; display: grid; gap: 4px; }
.sbox { fill: var(--floor); stroke: var(--wall); stroke-width: .25; } .sbox.end { fill: var(--insp); } .sbox.fl { stroke: var(--insp); stroke-width: .45; }
.t-sb { font: 600 1.9px var(--mono); fill: var(--ink); } .t-sbs { font: 400 1.4px var(--body); fill: var(--muted); } .sbox.end + .t-sb, .sbox.end + .t-sb + .t-sbs { fill: var(--sheet); }
.ahd { fill: var(--trig); }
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
.tag.back { background: var(--trig); }
td.nw { white-space: nowrap; }
.src { font: 600 10px var(--mono); text-transform: uppercase; color: var(--insp); }
.src.sug { color: var(--accent); }
.lists { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 28px; }
.lists section { display: grid; gap: 8px; align-content: start; min-width: 0; }
.lists ul, .lists ol { margin: 0; padding-left: 18px; display: grid; gap: 6px; font-size: 14px; }
.lists .owned { border-left: 3px solid var(--trig); padding-left: 14px; }
code { font: 500 .9em var(--mono); }
.tw { overflow-x: auto; }
/* drawing (user units are metres) */
.g1 { stroke: var(--grid); stroke-width: .05; } .g5 { stroke: var(--grid2); stroke-width: .09; }
.blk { fill: var(--mass); }
.below { fill: var(--mass); opacity: .45; }
.lane { fill: var(--lane); } .room-f { fill: var(--floor); }
.void { stroke: none; } .hl { stroke: var(--cover); stroke-width: .12; }
.rail { fill: none; stroke: var(--muted); stroke-width: .12; stroke-dasharray: .3 .2; }
.parapet { fill: none; stroke: var(--wall); stroke-width: .14; }
.offl { fill: var(--lane); opacity: .55; }
.roofo { stroke: var(--muted); stroke-width: .08; stroke-dasharray: .4 .3; } .rl { stroke: var(--grid2); stroke-width: .14; }
.wallx { stroke: var(--wall); stroke-width: .3; stroke-linecap: square; }
.knockl { stroke: var(--accent); stroke-width: .22; stroke-dasharray: .25 .2; }
.gate { stroke: var(--wall); stroke-width: .7; }
.stair { fill: var(--floor); stroke: var(--wall); stroke-width: .1; } .tread { stroke: var(--muted); stroke-width: .07; }
.arrowhead { fill: var(--accent); }
.cover { fill: var(--cover); } .tall { fill: var(--tall); }
.spawn { fill: none; stroke: var(--foe); stroke-width: .22; stroke-dasharray: .35 .25; } .spawn-d { fill: var(--foe); }
.foe-c { fill: var(--sheet); stroke: var(--foe); stroke-width: .2; }
.civ { fill: none; stroke: var(--muted); stroke-width: .16; }
.pick { fill: var(--pick); } .start { fill: var(--accent); }
.insp { fill: var(--sheet); stroke: var(--insp); stroke-width: .2; } .insp.req { fill: var(--insp); } .insp-h { stroke: var(--insp); stroke-width: .25; stroke-linecap: round; }
.cp { fill: var(--cp); stroke: var(--cp); stroke-width: .14; stroke-linejoin: round; }
.conn { stroke: var(--trig); stroke-width: .5; stroke-dasharray: .5 .3; } .connb { fill: var(--trig); } .t-conn { font-family: var(--mono); font-weight: 600; fill: var(--sheet); }
.chase { fill: none; stroke: var(--foe); stroke-width: .16; stroke-dasharray: .35 .3; } .chh { fill: var(--foe); }
.cut { fill: var(--trig); } .cutp { fill: var(--sheet); } .t-c { font-family: var(--mono); font-weight: 600; fill: var(--trig); }
.sight { fill: none; stroke: var(--accent); stroke-width: .24; stroke-dasharray: .9 .5; stroke-linecap: round; }
.route { fill: none; stroke: var(--trig); stroke-width: .5; stroke-linecap: round; }
.stack { width: 100%; height: auto; display: block; }
.t-sub { font-family: var(--body); fill: var(--muted); }
.t-w { font-family: var(--mono); font-weight: 600; fill: var(--foe); }
.t-p { font-family: var(--body); font-weight: 500; fill: var(--pick); }
.t-a { font-family: var(--mono); font-weight: 600; fill: var(--accent); }
.t-r { font-family: var(--mono); font-weight: 600; fill: var(--trig); }
.t-i { font-family: var(--mono); font-weight: 600; fill: var(--insp); }
.t-cp { font-family: var(--mono); font-weight: 600; fill: var(--cp); }
.t-dim { font-family: var(--mono); font-weight: 500; fill: var(--muted); }
.t-sec { font: 800 1.5px var(--display); fill: var(--trig); letter-spacing: .06px; opacity: .85; }
@media (max-width: 900px) { .lists, .grid2 { grid-template-columns: 1fr; } }
.edge { fill: none; stroke: var(--wall); stroke-width: .14; stroke-dasharray: .5 .35; }
.gl { stroke: var(--wall); stroke-width: .5; } .slabl { stroke: var(--wall); stroke-width: .7; } .coll { stroke: var(--cover); stroke-width: .5; }
.atr { fill: var(--lane); stroke: var(--muted); stroke-width: .15; stroke-dasharray: .6 .4; } .office { fill: var(--insp); opacity: .18; stroke: var(--insp); stroke-width: .25; }
.route2 { fill: none; stroke: var(--foe); stroke-width: .5; stroke-linecap: round; stroke-dasharray: 1.2 .7; } .ahf { fill: var(--foe); }
.grid2 { grid-template-columns: 1fr 1fr; }
`;
// Page
const totalFoes = FIGHTS.reduce((n, F) => n + F.start + F.wave, 0);
const mins = [Math.floor(secsAll[0] / 60), Math.ceil(secsAll[1] / 60)];
const needed = INSPECTS.filter(i => i.req).length;
const sightRow = s => SIGHT[s] ? `${SIGHT[s].len.toFixed(1)} m${SIGHT[s].f ? ` (${fName(SIGHT[s].f)})` : ""}` : "—";
const yardLen = SIGHT[2] ? SIGHT[2].len : 0;
const insideMax = Math.max(...Object.entries(SIGHT).filter(([s]) => +s >= 3).map(([, v]) => v.len));

// The order played, written into the plan's empty west margin
const ORDER = [
  [1, "", []], [2, "north from the gate", ["F1"]], [3, "", ["F2", "F3"]], [4, "", ["F4"]], [5, "", ["F5", "F6"]], [6, "", ["F7"]], [7, "", ["F8"]],
  [8, "", ["F9", "F10"]], [9, "down the east side", ["F11", "F12", "F13"]], [2, "again, down the ramp", ["F14"]], [1, "out", []],
];
const routeBox = (() => {
  const X = -29;
  let y = 12, s = `<text x="${X}" y="${y}" class="t-sec" style="font-size:1.5px">THE ORDER PLAYED</text>`;
  for (const [id, how, fl] of ORDER) {
    const S = SECTIONS.find(S => S.id === id);
    const foes = FIGHTS.filter(F => fl.includes(F.id)).reduce((n, F) => n + F.start + F.wave, 0);
    y += 2.2;
    s += `<text x="${X}" y="${y}" class="t-dim" style="font-size:1px"><tspan class="t-r">${id}</tspan>  ${esc(S.name)} (${esc(S.ground)})${how ? " · " + how : ""}${fl.length ? ` · ${fl.join(" ")} (${foes})` : ""}</text>`;
  }
  y += 2.6;
  s += `<text x="${X}" y="${y}" class="t-dim" style="font-size:1px">${mins[0]}–${mins[1]} min · ${routeAll} m walked</text>`;
  s += `<text x="${X}" y="${y + 1.5}" class="t-dim" style="font-size:1px">${FIGHTS.length} fights · ${totalFoes} gunmen</text>`;
  return s;
})();
const overview = plan(0, [-31, 8, 93, 62.5], { id: "o", connectors: true, sections: [1, 2, 3], extra: routeBox, sight: [1, 2, 3], aria: "Top-down ground plan: the street, the site yard and the ground floor of the frame" });
const UV = [15.5, 8, 44, 34];
const up = f => plan(f, UV, { id: "u" + f, t: 0.7, cls: "plan-s", connectors: true, sections: SECTIONS.filter(S => S.label[f]).map(S => S.id), sight: SECTIONS.map(S => S.id),
  aria: `Floor ${f} at ${fName(f)} m` });
const UPPER = [
  [1, "Floor 1 · +3.5 m", "S4 the west half, the walkway (F4) · S9 the quarters (F13), the tower's foot, the ramp's landing"],
  [2, "Floor 2 · +7 m", "S5 the props (F5), the scaffold (F6) · S9 the east half (F12)"],
  [3, "Floor 3 · +10.5 m", "S6 the west side (F7) · S8 the site office (F9, F10, I3–I6)"],
  [4, "The top deck · +14 m", "S7 (F8): open, column formwork and starter bars"],
];

// The climb and the way down, as a section through the frame (schematic)
const elevSvg = (() => {
  const fy = f => 46 - f * 9;   // slab level of floor f
  let g = `<svg viewBox="0 0 100 56" class="stack" role="img" aria-label="Schematic section through the frame: up the west side, across the top, down the east side and the ramp to the yard"><defs><marker id="ah" viewBox="0 0 4 4" refX="3" refY="2" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L4 2L0 4z" class="ahd"/></marker><marker id="ahd" viewBox="0 0 4 4" refX="3" refY="2" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L4 2L0 4z" class="ahf"/></marker></defs>`;
  g += `<line x1="0" y1="${fy(0)}" x2="100" y2="${fy(0)}" class="gl"/>`;
  for (const f of [1, 2, 3, 4]) g += `<line x1="24" y1="${fy(f)}" x2="84" y2="${fy(f)}" class="slabl"/>`;
  for (const x of [24, 34, 44, 54, 64, 74, 84]) g += `<line x1="${x}" y1="${fy(4)}" x2="${x}" y2="${fy(0)}" class="coll"/>`;
  g += `<rect x="44" y="${fy(2)}" width="20" height="${2 * 9}" class="atr"/><text x="54" y="${fy(1) + 4}" class="t-sbs" text-anchor="middle">atrium</text>`;
  g += `<rect x="64" y="${fy(3) - 6.4}" width="20" height="6.4" class="office"/><text x="74" y="${fy(3) - 3.4}" class="t-sb" text-anchor="middle">site office</text><text x="74" y="${fy(3) - 1.2}" class="t-sbs" text-anchor="middle">F9 · I4–I6 · F10</text>`;
  const t = (x, y, s, cls = "t-sbs", a = "middle") => `<text x="${x}" y="${y}" class="${cls}" text-anchor="${a}">${s}</text>`;
  for (const f of FLOORS) g += t(22.5, fy(f) - 0.8, f ? fName(f) : "0", "t-sbs", "end");
  // the climb (west)
  const up = (pts, cls = "route", m = "ah") => `<path d="${pts.map((p, k) => (k ? "L" : "M") + p[0] + " " + p[1]).join("")}" class="${cls}" fill="none" marker-end="url(#${m})"/>`;
  g += up([[3, fy(0) - 1.5], [12, fy(0) - 1.5]]) + t(8, fy(0) - 3.2, "yard F1");
  g += up([[16, fy(0) - 1.5], [26, fy(0) - 1.5], [27, fy(1) - 1.2]]) + t(36, fy(0) - 3.2, "F2 · F3");
  g += up([[28, fy(1) - 1.5], [44, fy(1) - 1.5], [47, fy(2) - 1.2]]) + t(36, fy(1) - 3.2, "F4 walkway");
  g += up([[44, fy(2) - 1.5], [30, fy(2) - 1.5], [21, fy(2) - 1.5], [21, fy(3) - 1.5], [27, fy(3) - 1.5]]) + t(36, fy(2) - 3.2, "F5 props") + t(14.5, fy(2) - 4, "F6 scaffold");
  g += up([[30, fy(3) - 1.5], [44, fy(3) - 1.5], [28, fy(3) - 3.4], [27, fy(4) - 1.2]]) + t(52, fy(3) - 3.2, "F7");
  g += up([[30, fy(4) - 1.5], [78, fy(4) - 1.5]]) + t(54, fy(4) - 3.2, "F8 top deck");
  // the way down (east)
  g += up([[80, fy(4) - 1], [80, fy(3) - 7.6]], "route2", "ahd");
  g += up([[66, fy(3) - 1], [80.5, fy(3) - 1], [80.5, fy(2) - 1.5]], "route2", "ahd") + t(91, fy(3) + 4, "F11 stair", "t-sbs", "middle");
  g += up([[79, fy(2) - 1.5], [66, fy(2) - 1.5], [86, fy(2) - 1.5], [88, fy(1) - 1.5]], "route2", "ahd") + t(70, fy(2) - 3.2, "F12");
  g += up([[84, fy(1) - 1.5], [68, fy(1) - 1.5]], "route2", "ahd") + t(76, fy(1) - 3.2, "F13 quarters");
  g += up([[66, fy(1) + 2], [40, fy(0) - 1.2], [8, fy(0) + 3.2]], "route2", "ahd") + t(52, fy(0) + 5.6, "the ramp, then the yard again: F14, out by the gate");
  g += t(3, 4, "up the west side", "t-sb", "start") + `<line x1="3" y1="6" x2="9" y2="6" class="route"/>` + t(30, 4, "down the east side", "t-sb", "start") + `<line x1="30" y1="6" x2="36" y2="6" class="route2"/>`;
  return g + "</svg>";
})();

const sectionRows = SECTIONS.map(S => {
  const ids = list => list.filter(x => x.sec === S.id).map(x => x.id).join(", ") || "—";
  const outs = CONNECTORS.filter(c => c.from === S.id);
  return `<tr><td>${S.id}</td><td><b>${esc(S.name)}</b><br><span class="small">${esc(S.what)}</span></td><td>${esc(S.ground)}</td><td class="nw">${S.mins[0]}–${S.mins[1]}</td><td class="nw">${S.route_m}</td><td>${ids(FIGHTS)}</td><td>${ids(CHECKPOINTS)}</td><td>${outs.length ? outs.map(o => esc(o.note)).join("<br>") : "the end (I7)"}</td><td>${sightRow(S.id)}</td></tr>`;
}).join("");
const fightRows = FIGHTS.map(F => `<tr><td>${F.id}</td><td>${F.sec} · ${esc(F.room)} <span class="small">(${fName(F.f)})</span>${F.id === "F14" ? ' <span class="tag back">the loop</span>' : ""}${F.kind === "waves" ? ' <span class="tag">waves</span>' : ""}</td><td>${F.kind === "waves" ? `kill ${F.killTo}: ${F.waves.map(w => w.n).join(" + ")} (${F.max} at once)<br><span class="small">${F.waves.map((w, k) => `${k + 1}: ${esc(w.from)}`).join("<br>")}<br>opens ${esc(F.opens)}</span>` : `${F.start}${F.wave ? ` + ${F.wave} (${F.max} at once)` : ""}`}${F.foes.some(e => e[2] === "c") ? `<br><span class="small">${F.foes.filter(e => e[2] === "c").length} crouched</span>` : ""}${F.foes.some(e => e[3] !== undefined && e[3] !== F.f) ? `<br><span class="small">${F.foes.filter(e => e[3] !== undefined && e[3] !== F.f).length} on another floor</span>` : ""}</td><td>${esc(F.trigger)}</td><td class="small">${esc(F.note)}</td></tr>`).join("");
const cutRows = CUTS.map(c => `<tr><td>${c.id}</td><td>${c.sec}</td><td>${esc(c.at)}</td><td class="small">${esc(c.shows)} <span class="src${c.src === "scenario" ? "" : " sug"}">${c.src}</span></td></tr>`).join("");
const inspRows = INSPECTS.map(i => `<tr><td>${i.id}</td><td>${i.sec}</td><td><b>${esc(i.name)}</b>${i.req ? ' <span class="tag">needed</span>' : ""}</td><td class="small">${i.what ? esc(i.what) + (i.src === "scenario" ? ' <span class="src">scenario</span>' : "") : ""}${i.sug ? `${i.what ? "<br>" : ""}<i>${esc(i.sug)}</i> <span class="src sug">suggestion</span>` : ""}</td><td class="small">${esc(i.does) || "—"}</td></tr>`).join("");

const json = {
  name: "Mission 3: the construction site", drafted: "2026-11-25",
  guides: "Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is followed.",
  time_model: { walk_m_s: WALK_MS, s_per_gunman: GUN_S, s_per_inspect: INSP_S, s_per_cutscene: CUT_S, route_m: routeAll, minutes: mins },
  route: ROUTE, order_played: ORDER.map(([id, how]) => (how ? `${id} (${how})` : String(id))),
  units: "m, x east, y south, from the NW corner",
  floors: Object.fromEntries(FLOORS.map(f => [String(f), fName(f)])), storey_m: STOREY, frame: { rect: BLD, grid_m: 6, column_m: 0.5 },
  sections: SECTIONS.map(({ label, secs, ...S }) => S), connectors: CONNECTORS, streaming: STREAM_NOTE,
  areas: AREAS, openings: OPENINGS, barriers: BARRIERS, stairs: STAIRS, landings: LANDINGS, cover: COVER, roofs: ROOFS,
  arms: ARMS, mass_auto: MASS.map(r => r.map(r2)), fights: FIGHTS, inspects: INSPECTS, overheard: OVERHEARD, cutscenes: CUTS, checkpoints: CHECKPOINTS, pickups: PICKUPS,
  civilians: CIVILIANS, start: START,
  sightlines_measured: Object.fromEntries(Object.entries(SIGHT).map(([s, v]) => [s, { len: r2(v.len), floor: v.f, a: v.a.map(r2), b: v.b.map(r2) }])),
};
fs.writeFileSync(OUT_JSON, JSON.stringify(json, null, 1));

const legend = `<div class="legend">
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="blk"/></svg>Buildings round the site (not entered)</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="lane"/></svg>Street, yard, deck, scaffold</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="room-f"/></svg>Inside the frame (bare slab)</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="room-f"/><path d="M0 .1H2" class="wallx"/></svg>Room, wall, partition</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" fill="url(#hatchL)"/></svg>No floor: atrium, stair hole</span>
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="edge"/></svg>Slab edge, open (upper floors)</span>
  <span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="gate"/></svg>Barred door</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="cover"/></svg>Low cover (dive past)</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="tall"/></svg>Full height (blocks sight); dots are columns</span>
  <span><svg viewBox="-1 -1 2 2"><circle r=".5" class="spawn-d"/></svg>Gunman</span>
  <span><svg viewBox="-1 -1 2 2"><circle r=".5" class="foe-c"/><circle r=".2" class="spawn-d"/></svg>Gunman, crouched</span>
  <span><svg viewBox="-1 -1 2 2"><circle r=".8" class="spawn"/></svg>Wave door</span>
  <span><svg viewBox="-1.2 -1.2 2.6 2.6"><circle r=".62" class="insp req"/><line x1=".44" y1=".44" x2=".95" y2=".95" class="insp-h"/></svg>Inspect (filled = needed)</span>
  <span><svg viewBox="-1.2 -1 2.6 2"><path d="M-.95 -.6h1.9v1h-1.1l-.5 .45v-.45h-.3z" class="oh-b"/></svg>Overheard: gunmen talking, heard unseen</span>
  <span><svg viewBox="-1 -1 2.4 2"><path d="M0 .7V-.85l1 .35l-1 .35" class="cp"/></svg>Checkpoint</span>
  <span><svg viewBox="-1 -1 2 2"><rect x="-.6" y="-.6" width="1.2" height="1.2" rx=".2" class="cut"/><path d="M-.22 -.34L.32 0L-.22 .34z" class="cutp"/></svg>Cutscene trigger</span>
  <span><svg viewBox="-1 -1 2 2"><rect x="-.42" y="-.42" width=".84" height=".84" class="pick" transform="rotate(45)"/></svg>Pickup</span>
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="conn"/></svg>Section border</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="stair"/><path d="M.67 0V1.4M1.33 0V1.4" class="tread"/></svg>Stair, ladder, ramp (arrow points up)</span>
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="sight"/></svg>Longest sightline, measured</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="lane"/><rect width="2" height="1.4" fill="url(#roofL)" class="roofo"/></svg>Roofed over</span>
</div>`;

const html = `<title>Construction Site Linear Layout</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Text:wght@500;700;800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600&display=swap">
<!-- Generated by Tools/LevelGen/layout_linear_construction.mjs. Edit the script, not this file. -->
<style>
${STYLE}
${OH_CSS}
</style>
<svg width="0" height="0" style="position:absolute"><defs><pattern id="roofL" width=".6" height=".6" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2=".6" class="rl"/></pattern><pattern id="hatchL" width=".5" height=".5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2=".5" class="hl"/></pattern></defs></svg>

<div class="wrap">
  <header>
    <div class="eyebrow">ProjectBopis · level layout · linear story level · mission 3 · the construction site · draft 2026-11-25</div>
    <h1>Construction Site Linear Layout</h1>
    <p class="lede">Mission 3, laid out from your scenario as <b>${SECTIONS.length} streamed sections</b>: the street, the site yard, then <b>a five-level concrete frame</b> (ground floor to the top deck, 3.5 m a storey) that he climbs, and then fights back down. <b>The climb is the west half:</b> the west stair to floor 1, a plank walkway across the open atrium, a timber stair the workers built where the concrete stair stops, the scaffold on the north face and its ladder, the west stair again to the top deck. <b>The site office is near the top:</b> floor 3's east wing, finished first, where the foreman's office holds the paperwork, the blueprints and the voicemail. <b>The way down is the east half:</b> the east stair (caught between floors), floor 2's east side, a scaffold stair tower on the east face, the workers' quarters on floor 1 and the material ramp to the yard. That follows your reverse-run rule: <b>every fight on the way down meets its floor from a side the climb didn't see</b>, and the atrium lets him look across at where he fought on the way up. The yard is the loop, met from the gate and then from the ramp. <b>Height does the work:</b> in ${FIGHTS.filter(F => F.foes.some(e => e[3] !== undefined && e[3] !== F.f)).length} fights some of them are on another floor, shooting down through the atrium, off the scaffold's next lift or down a stairwell. <b>The longest sightline inside the frame is ${insideMax.toFixed(1)} m</b>, the yard's ${yardLen.toFixed(1)} m (measured on each floor with a 1.2 m-wide line). <b>Gunmen and pickups are rough guides; the layout is what gets built.</b></p>
    <div class="stats">
      <div><b>${mins[0]}–${mins[1]} min</b><span>estimated, first play</span></div>
      <div><b>${routeAll} m</b><span>walked</span></div>
      <div><b>${SECTIONS.length}</b><span>sections</span></div>
      <div><b>5</b><span>levels, 0 to +14 m</span></div>
      <div><b>${FIGHTS.length}</b><span>fights, 3 wave encounters</span></div>
      <div><b>${totalFoes}</b><span>gunmen</span></div>
      <div><b>${INSPECTS.length}</b><span>inspects, ${needed} needed</span></div>
      <div><b>${CHECKPOINTS.length}</b><span>checkpoints</span></div>
    </div>
  </header>

  <div class="sheet">
    <div class="sheet-head"><h2>Plan · ground</h2><span class="meta">metres from the NW corner (x east, y south) · grid 1.5 m, heavy line every 6 m · north up · scrolls sideways</span></div>
    ${legend}
    <div class="scroll">${overview}</div>
    <div class="pad"><p class="note">The frame is 36 × 24 m on a 6 m column grid, its north face to the back of the site, the yard between it and the road. Gunmen on the floors above (F3's two) are drawn on their floor's sheet. The site is walled by the hoarding; the gate is the only way in from the street. Buildings around the site are drawn as one built-up mass.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>The floors above</h2><span class="meta">3.5 m a storey · grey = the floor below · dashed = an open slab edge · the scaffold and deck are open</span></div>
    <div class="pad grid2">
      ${UPPER.map(([f, h, cap]) => `<figure><figcaption>${h} · ${cap}</figcaption>${up(f)}</figure>`).join("\n      ")}
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Up, across, down</h2><span class="meta">a section through the frame, schematic, looking north</span></div>
    <div class="pad grid2">
      <figure><figcaption>The order played</figcaption>${elevSvg}</figure>
      <div class="pad" style="padding:0;align-content:start">
        <p class="note"><b>Every way up is a different piece of the site.</b> Concrete to floor 1. The west stair's next flight isn't poured, so floor 1 to 2 is a timber stair the workers knocked up, reached across the atrium on a plank walkway (F4) with two of them shooting down from floor 2's edge. Floor 2 to 3 is outside: off the slab's north edge onto the scaffold (F6), west along it with two firing from the lift above, and up its ladder. Floor 3's west side (F7) is cut off from the office by a plywood wall with a barred door, so the way on is the west stair to the top deck (F8), across it in the open, and down the east stair into the office wing.</p>
        <p class="note"><b>The office (S8).</b> The finished east wing of floor 3: records, a meeting room somebody has taken over (I3), and the foreman's office: the delivery paperwork and "2 loads" (I4), the blueprints (I5), the voicemail (I6). The voicemail ends on C2: the rest of them converge on the office from three sides (F10, waves, kill 11), up the east stair, through the plywood door off floor 3, and down from the deck.</p>
        <p class="note"><b>The way down (S9) is all new ground.</b> The east stair, caught between floors (F11): two below, two coming down behind. Floor 2's east side (F12): the same props, and across the atrium the slab where he fought F5. A scaffold stair tower down the east face to floor 1's workers' quarters (F13), and the material ramp to the yard. <b>Loop:</b> the yard again (F14), from the ramp in its north-east corner, with a van of reinforcements at the gate (C3), and out by the gate he came in.</p>
        <p class="note"><b>Vertical sightlines aren't measured.</b> The sightlines above are per floor. Across floors, the atrium (12 × 6 m, open from the ground to floor 2's ceiling) and the scaffold give the long looks up and down: F3, F4, F6 and F12 use them. The tops of the props, the slab edges and the safety netting limit them in the build.</p>
      </div>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Sections + streaming</h2><span class="meta">one persistent map, sections as tags until streaming is built (as Lvl_01_Slum)</span></div>
    <div class="pad">
      <p class="note"><b>Streaming:</b> ${esc(STREAM_NOTE)} A death reloads from the last checkpoint.</p>
      <div class="tw"><table><tr><th>#</th><th>Section</th><th>Level</th><th>Min</th><th>Route m</th><th>Fights</th><th>Checkpoints</th><th>Ways out</th><th>Longest sightline</th></tr>${sectionRows}</table></div>
      <p class="note"><b>The minutes are Mission 1's rough model:</b> the route walked at ${WALK_MS} m/s through the doors and up the stairs (${routeAll} m, the yard twice), ${GUN_S[0]}–${GUN_S[1]} s a gunman, ${INSP_S[0]}–${INSP_S[1]} s an inspect, ${CUT_S[0]}–${CUT_S[1]} s a cutscene, first play, no deaths. Your target is 30–45.</p>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Fights</h2><span class="meta">${totalFoes} gunmen · never more than 6 in a room fight · F1, F10 and F14 wave encounters · arms ${ARMS}</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Where</th><th>Gunmen</th><th>Starts on</th><th>Notes</th></tr>${fightRows}</table>
    <p class="note"><b>Rough guides (your call, 2026-11-12):</b> where the gunmen stand, how many and the pickups are starting points. The floors, stairs, the walkway, the scaffold, the tower and the ramp are what gets built. <b>Arms are not set for this level:</b> the plan assumes Mission 1's (.45 pistols, revolvers, shotguns, nothing placed, first aid the only pickup).</p></div>
  </div>

${overheardSheet(OVERHEARD)}
  <div class="sheet">
    <div class="sheet-head"><h2>Cutscenes</h2><span class="meta">on a trigger (plan 53) · a few seconds each · <span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Fires at</th><th>Shows</th></tr>${cutRows}</table>
    <p class="note">Each ends straight into its fight, the gunmen already placed (plan 53's hand-over). C2 is the voicemail's: a checkpoint just before it (CP12, <i>Checkpoint Before</i>) lets a death in F10 replay from the voicemail.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Inspects · story beats</h2><span class="meta"><span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine, yours to replace</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Inspect</th><th>What's there</th><th>Does</th></tr>${inspRows}</table>
    <p class="note">Kept few, as Mission 2: three on the route that the story needs in the office, three short optional ones on the way that show the site's other use (the scenario's late vehicles, the packages, the taken-over room), and the way out.</p></div>
  </div>

  <div class="lists">
    <section>
      <h2>The generator has to learn</h2>
      <ol>
        <li><b>A concrete frame:</b> slabs per storey on a 6 m column grid, bare columns, slab edges open (rebar, netting, toe boards). Slabs are areas with no walls; partitions (hollow-block walls half built, plywood hoarding) are placed separately.</li>
        <li><b>Holes in slabs:</b> the atrium through floors 1 and 2, and a hole over every flight.</li>
        <li><b>Stair cores with missing flights:</b> the west stair has flights 0→1 and 3→4 only, the east stair 2→3 and 3→4.</li>
        <li><b>Shoring:</b> forests of coco-lumber props under a fresh slab (floors 0 and 2, some on 1 and 3), dense enough to block sight.</li>
        <li><b>Scaffold:</b> a plank lift along a facade with bracing and a ladder; a stair tower on the east face.</li>
        <li><b>A timber stair and a plank walkway</b> across the atrium, and the <b>material ramp</b> (1:4, 13.5 m) from the yard to floor 1.</li>
        <li><b>A site yard:</b> hoarding with a gate, a guard hut, a plywood bunkhouse, a cement shed, sand and gravel heaps, rebar and block stacks, a container, a dump truck, a mixer, portalets.</li>
        <li><b>The top deck:</b> column formwork and starter bars on every column, a tower crane's mast, the city round it.</li>
        <li><b>A finished wing:</b> plastered rooms, a site office's furniture: desks, a plan table, filing cabinets, blueprints on the walls, an answering machine.</li>
        <li>Check the packs (Megapack, AsiaSlum, Philippines_Markets) for props, rebar, formwork, scaffold and cement bags before modelling any.</li>
      </ol>
    </section>
    <section>
      <h2>New gameplay it needs</h2>
      <ul>
        <li><b>Gunmen on another floor:</b> spawns and cover on the slab edges and the scaffold above the fight, and AI that holds them and fires down (their navmesh is a different floor's).</li>
        <li><b>Falling:</b> open slab edges, the atrium, the scaffold. Fall damage, or edges you can't walk off (netting, kerbs); your call.</li>
        <li><b>Climbing a ladder</b> (the scaffold), unless it's a steep stair.</li>
        <li><b>Three wave encounters</b> (plan 53's waves): F1, F10 and F14.</li>
        <li><b>A door broken through by the enemy</b> (the office's plywood door, F10's second wave).</li>
        <li><b>A voicemail inspect:</b> a sound played as the inspect, then a cutscene (C2).</li>
        <li><b>Stacked streaming:</b> floors above and below loaded where an opening joins them.</li>
      </ul>
      <h3 style="margin-top:12px">Layout calls I made</h3>
      <ul>
        <li>The site office is on floor 3, near the top, so the climb leads to it and the escape is downward, as the scenario has it.</li>
        <li>Up the west half, down the east: the reverse run never meets a fight from the same side.</li>
        <li>Each way up is a different construction feature (concrete stair, walkway and timber stair, scaffold and ladder, the west stair to the top).</li>
        <li>The plywood wall on floor 3 makes the climb go over the top and come down into the office.</li>
        <li>The reinforcements of F14 arrive by van (C3): the scenario's vehicles, and a reason the yard isn't empty the second time.</li>
        <li>The yard is the loop; the end is out through the gate.</li>
        <li>No live civilians (as Mission 2).</li>
      </ul>
    </section>
    <section class="owned">
      <h2>Open — yours to call</h2>
      <ul>
        <li><b>Settled:</b> the level is <code>Lvl_03_Construction</code> (your call, 2026-11-29: "for all the levels Name them Lvl_01_LevelName").</li>
        <li><s>Time of day</s>: <b>night</b> (your call, 2026-11-26). The site is lit by its own work lights and floods.</li>
        <li>Whether anyone besides the gunmen is on site at night (a watchman, workers sleeping in their quarters), and how they're got out.</li>
        <li>C1: who he asks about the delivery, and what gives him away.</li>
        <li>The voicemail: the time it gives, whose voice, and what it's on (an answering machine is my suggestion).</li>
        <li>Which of The Despot's buildings are in the blueprints.</li>
        <li>The site's developer or project name (the gate's sign stays blank until then).</li>
        <li>Arms for this level, and whether anything is placed.</li>
        <li>The end: out by the gate to his car (my suggestion), or on a cutscene.</li>
        <li>What I1–I3 show (my suggestions are marked).</li>
      </ul>
    </section>
  </div>
  <p class="note">Build data: <code>Design Document/Linear_Construction_Layout.json</code> (areas, openings, barriers, stairs, cover with the columns, fights, inspects, cutscenes, checkpoints, the route, the auto mass, measured sightlines). Drawing, JSON and measurements all come from <code>Tools/LevelGen/layout_linear_construction.mjs</code>.</p>
</div>
`;
fs.writeFileSync(OUT_HTML, html);
console.log("sightlines:", Object.entries(SIGHT).map(([s, v]) => `S${s} ${v.len.toFixed(1)}m f${v.f} (${v.a.map(r2)} -> ${v.b.map(r2)})`).join("\n  "));
console.log("sections:", SECTIONS.map(S => `S${S.id} ${S.route_m}m ${S.mins[0]}-${S.mins[1]}min`).join(", "));
console.log("mass rects:", MASS.length, " foes:", totalFoes, " mins:", mins, " route m:", routeAll, " html bytes:", html.length);
