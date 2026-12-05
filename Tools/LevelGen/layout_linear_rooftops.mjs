// Paper layout for Mission 4, the rooftop chase (replaces the apartment-complex draft of the same day).
// The user, 2026-11-28, on the first draft's length: "legthen it, make it so that its a rooftop only chase. like this, dont follow
// the arrow", with a concept sheet: night, wet roofs, rooftop rooms, a water tank on a steel stand, antennas and dishes, laundry,
// corrugated tin, ladders, plank walkways, the city's towers beyond. The route here is drawn fresh, not the sheet's arrow.
//   node Tools/LevelGen/layout_linear_rooftops.mjs
// writes Design Document/Linear_Rooftops_Layout.html and Design Document/Linear_Rooftops_Layout.json.
// Conventions as Missions 1-3: metres from the NW corner, x east, y south, 3.5 m a storey. Two sheets: f0 is every roof (each area
// carries its height h), f1 is his building's top floor (+10.5), where it opens. The chase is on the roofs from the moment the
// leader goes up his building's stair: nothing at street level is walked.
// The scenario's shape (lore, Mission 4): the hit squad at his home, the leader wounded and running, followed by his blood, cornered,
// the pier warehouse, the leader shot by an unseen woman (Isa). The lead is "he" here: no name in the build (Claude-Rules §7).
// Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is what gets built.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_Rooftops_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_Rooftops_Layout.json");

const STOREY = 3.5, SHEETS = [0, 1];
const fName = f => (f === 1 ? "his floor, +10.5" : "the roofs");
const hName = h => `+${String(+h.toFixed(1)).replace(/\.0$/, "")}`;

// ---------------------------------------------------------------------------------------------------------------
// Sections (streamed). label: { sheet: [x, y] }
const SECTIONS = [
  { id: 1, name: "His flat", ground: "+10.5", kind: "cutscene + fight",
    what: "The top floor of his building, a four-storey walk-up: a front room with his table and the papers from the construction site, a bedroom, a kitchen with the CR. It opens on the hit squad already at him (C1). The leader goes out of the front door wounded; the rest stay.",
    label: { 1: [24.4, 79.4] } },
  { id: 2, name: "The corridor and the stair", ground: "+10.5 to +14", kind: "fight",
    what: "The top floor's corridor to the west stair, a neighbour's door open on the way. The leader goes up, not down: the squad's van is in the street, so the roof is the only way left to him. Two of them come down the stair at him.",
    label: { 1: [6.2, 60.6] } },
  { id: 3, name: "His roof", ground: "+14", kind: "fight",
    what: "His building's flat roof: the stair head, a rooftop room somebody lives in, a water tank on a steel stand, laundry, plastic chairs. The blood goes to the east parapet and over: a 2 m drop onto the tin roofs next door.",
    label: { 0: [6.4, 59.6] } },
  { id: 4, name: "The tin roofs", ground: "+12 to +9", kind: "fights",
    what: "A row of two- and three-storey houses built wall to wall, each roof a different height: corrugated tin, a concrete roof terrace, one roof a storey higher than its neighbours that the squad holds. Down the steps of the roofs to the low one, up on the drums at its end, and over the plank across the eskinita.",
    label: { 0: [37, 54.6] } },
  { id: 5, name: "The water-tank roof", ground: "+10.5", kind: "fight, then the wave encounter",
    what: "The big flat roof of a three-storey commercial building, the neighbourhood's open ground in the air: the water tank on its stand, a pigeon coop, laundry frames, the tambayan's tarp and bench, rooftop rooms. Crossed once from the west (F6), up the ladder to the roof above; come back to from the east (C2, F13), dropping off the roofs he has gone round by, and left by the footbridge south.",
    label: { 0: [100.6, 99.3] } },
  { id: 6, name: "The rooftop village", ground: "+14", kind: "fights",
    what: "A four-storey building whose roof has become a street of its own: rooms of hollow block, plywood and tin built on it, lanes between them, laundry, dishes and aerials. East through it, and through one family's room (I3).",
    label: { 0: [77.4, 26.6] } },
  { id: 7, name: "The high roof", ground: "+17.5", kind: "fight",
    what: "The tallest roof on the plan, up a ladder: a billboard frame along its north edge, a cell site's cabinets and mast, aerials, tanks, the stair head. He looks down on everything he's crossed. The blood goes down the steel fire escape at its south edge.",
    label: { 0: [150, 14.6] } },
  { id: 8, name: "The east roofs", ground: "+14 to +12", kind: "fights",
    what: "South and back west: a four-storey roof, a drop to the tin roofs, a plank over the eskinita, and the long tin roof of the block that backs onto the water-tank roof, a storey and a half above it.",
    label: { 0: [153, 99.3] } },
  { id: 9, name: "The roofs on the main road", ground: "+10.5 to +14", kind: "fights + the end",
    what: "Across the footbridge to the row along the main road: down a step, up a ladder, up another to a four-storey roof with a sign frame on its edge over the road. The road is too wide to cross. The leader has nowhere left to go (C3).",
    label: { 0: [94.4, 117.4] } },
];

// Areas. kind: flat (concrete roof), tin (corrugated, a shallow pitch, walkable), room (walled, walkable), plank (a plank, a
// footbridge, a fire escape's landing), void (no floor: the streets and eskinitas below), off (a roof not walked: its height
// still blocks or doesn't). h: the height of the floor walked, in m. Order matters: later areas draw and raster over earlier ones.
const A = (id, sec, f, kind, x0, y0, x1, y1, h, label = "") => ({ id, sec, f, kind, x0, y0, x1, y1, h, label });
const OFF = (id, x0, y0, x1, y1, h, label = "") => A(id, 0, 0, "off", x0, y0, x1, y1, h, label);
const VOID = (id, x0, y0, x1, y1, label = "") => A(id, 0, 0, "void", x0, y0, x1, y1, -1, label);
// stair flights (steep kit flights as TRAP_Stair3): r, the floor it starts on (h), up = the way you face going up
const ST1 = [7.2, 64.2, 10.8, 68.4];        // his building's west stair, +10.5 to +14 (up south)
const FE = [169, 50, 171.5, 54.2];          // the high roof's fire escape, +14 to +17.5 (up north)
const AREAS = [
  // the town round it, not walked: heights as the roofs they are
  OFF("XW", -10, 28, 0, 118, 10.5), OFF("XN1", 0, 28, 30, 52, 10.5), OFF("XN2", 30, 28, 60, 52, 17.5, "a five-storey"), OFF("XN3", 60, 28, 76, 52, 12),
  OFF("XN4", 70, 0, 110, 24, 10.5), OFF("XN5", 110, 0, 146, 24, 17.5, "a five-storey"), OFF("XN6", 146, 0, 196, 14, 14), OFF("XE", 182, 14, 196, 118, 10.5),
  OFF("XB0n", 0, 56, 36, 62, 9), OFF("XB0w", 0, 62, 6, 76, 9), OFF("XB0s", 0, 76, 36, 100, 9), OFF("XT3", 36, 72, 46, 92, 9), OFF("XS4s", 36, 92, 72, 100, 9),
  OFF("XSw", 0, 100, 60, 118, 9), OFF("XSz", 60, 100, 94, 116, 9), OFF("XSe", 166, 100, 182, 118, 12),
  OFF("XRS", -10, 132, 196, 140, 14, "across the main road"), OFF("XIsa", 150, 132, 172, 140, 24, "a seven-storey"),
  VOID("RD", -10, 118, 196, 132, "the main road"), VOID("E0", 0, 52, 76, 56, ""), VOID("Ec", 70, 24, 148, 28, ""), VOID("Ek", 146, 14, 196, 16, ""),
  VOID("E1", 72, 56, 76, 100, "eskinita"), VOID("E6", 76, 96, 152, 100, ""), VOID("E7", 112, 56, 148, 58, ""), VOID("E8", 148, 50, 152, 100, ""),
  VOID("E9", 180, 16, 182, 100, ""), VOID("E10", 152, 50, 180, 52, ""), VOID("E11", 152, 96, 182, 100, ""), VOID("E12", 60, 116, 166, 118, ""),
  // 1-2 his building's top floor (sheet 1, +10.5)
  A("COR", 2, 1, "room", 12, 62, 36, 64.5, 10.5, "corridor"),
  A("SC", 2, 1, "room", 6, 62, 12, 76, 10.5, "west stair"),
  A("NB", 2, 1, "room", 12, 64.5, 24, 76, 10.5, "a neighbour's"),
  A("LV", 1, 1, "room", 24, 64.5, 36, 70, 10.5, "front room"),
  A("BD", 1, 1, "room", 24, 70, 30, 76, 10.5, "bedroom"),
  A("KT", 1, 1, "room", 30, 70, 36, 76, 10.5, "kitchen · CR"),
  // 3 his roof
  A("R0", 3, 0, "flat", 6, 62, 36, 76, 14, "his roof"),
  A("SH", 3, 0, "room", 6, 62, 12, 72, 14, "stair head"),
  A("SHh", 3, 0, "void", ...ST1, -1, ""),
  // 4 the tin roofs
  A("T1", 4, 0, "tin", 36, 56, 46, 72, 12, "tin"),
  A("T2", 4, 0, "flat", 46, 56, 58, 66, 10.5, "terrace"),
  A("T4", 4, 0, "tin", 58, 56, 72, 70, 12, "tin, theirs"),
  A("T5", 4, 0, "tin", 46, 66, 58, 92, 9, "tin, the low one"),
  A("T6", 4, 0, "flat", 58, 70, 72, 92, 10.5, "roof"),
  A("P1", 4, 0, "plank", 72, 75, 76, 76.2, 10.5, ""),
  // 5 the water-tank roof
  A("H", 5, 0, "flat", 76, 56, 112, 96, 10.5, "the water-tank roof"),
  A("FB", 9, 0, "plank", 97, 96, 99, 100, 10.5, ""),
  // 6 the rooftop village
  A("C", 6, 0, "flat", 76, 28, 148, 56, 14, ""),
  A("CR4", 6, 0, "room", 108, 36, 118, 44, 14, "a family's room"),
  // 7 the high roof
  A("K", 7, 0, "flat", 148, 16, 180, 50, 17.5, "the high roof"),
  // 8 the east roofs
  A("E1r", 8, 0, "flat", 152, 52, 180, 70, 14, ""),
  A("E2r", 8, 0, "tin", 152, 70, 166, 96, 12, "tin"),
  A("E3r", 8, 0, "flat", 166, 70, 180, 96, 10.5, ""),
  A("P3", 8, 0, "plank", 148, 88, 152, 89.2, 12, ""),
  A("D", 8, 0, "tin", 112, 58, 148, 96, 12, "the long tin roof"),
  // 9 the roofs on the main road
  A("Sa", 9, 0, "flat", 94, 100, 112, 116, 10.5, ""),
  A("Sb", 9, 0, "tin", 112, 100, 128, 116, 9, "tin"),
  A("Sc", 9, 0, "flat", 128, 100, 144, 116, 10.5, ""),
  A("Sd", 9, 0, "flat", 144, 100, 166, 116, 14, "the last roof"),
];

// Openings (segments on a room's wall). k: door1 (1-1.2 m), open (a doorway, no door).
const O = (f, ax, ay, bx, by, k) => ({ f, a: [ax, ay], b: [bx, by], k });
const OPENINGS = [
  O(1, 29, 64.5, 30.1, 64.5, "door1"),      // his front door, kicked in (1|2)
  O(1, 26, 70, 27.1, 70, "door1"),          // front room -> bedroom
  O(1, 32, 70, 33.1, 70, "door1"),          // front room -> kitchen
  O(1, 17, 64.5, 18.1, 64.5, "door1"),      // the neighbour's door, open (I2)
  O(1, 12, 62.6, 12, 63.8, "door1"),        // corridor -> the west stair
  O(0, 12, 69, 12, 70.1, "door1"),          // the stair head's roof door (2|3)
  O(0, 108, 39, 108, 40.1, "door1"),        // the family's room, in (west) ...
  O(0, 118, 41, 118, 42.1, "door1"),        // ... and out (east)
];
// Closed barriers: gate (a locked gate or door: blocks movement and sight), grille (blocks movement, not sight)
const BARRIERS = [
  { f: 0, a: [97, 96], b: [99, 96], k: "grille", label: "the footbridge's gate, padlocked" },
];
// Stairs: r, the sheet, the height it starts at, up = the way you face going up, rise
const STAIRS = [
  { f: 1, r: ST1, up: "S", h: 10.5, rise: 3.5, sec: 2, label: "up to the roof" },
  { f: 0, r: FE, up: "N", h: 14, rise: 3.5, sec: 8, label: "fire escape" },
];
// Ladders (climbed both ways) and drops (one way down: they can't be climbed back). at: [x, y], from/to: heights.
const LADDERS = [
  { id: "L1", at: [58, 88.6], from: 9, to: 10.5, sec: 4, label: "up on the drums" },
  { id: "L2", at: [100, 56], from: 10.5, to: 14, sec: 5, label: "ladder" },
  { id: "L3", at: [148, 44], from: 14, to: 17.5, sec: 6, label: "ladder" },
  { id: "L4", at: [128, 108], from: 9, to: 10.5, sec: 9, label: "ladder" },
  { id: "L5", at: [144, 104], from: 10.5, to: 14, sec: 9, label: "ladder" },
];
const DROPS = [
  { id: "D1", a: [36, 68.5], b: [36, 71.5], from: 14, to: 12, sec: 3 },
  { id: "D2", a: [46, 58], b: [46, 62], from: 12, to: 10.5, sec: 4 },
  { id: "D3", a: [50, 66], b: [55, 66], from: 10.5, to: 9, sec: 4 },
  { id: "D4", a: [154, 70], b: [162, 70], from: 14, to: 12, sec: 8 },
  { id: "D5", a: [112, 78], b: [112, 84], from: 12, to: 10.5, sec: 8 },
  { id: "D6", a: [112, 106], b: [112, 110], from: 10.5, to: 9, sec: 9 },
];

// Cover: low = dive past, tall = blocks sight (rooftop rooms not entered, tanks on stands, laundry, coops, frames).
const C = (f, x0, y0, x1, y1, tall, label = "") => ({ f, r: [x0, y0, x1, y1], tall, label });
const COVER = [
  // his flat and the neighbour's (sheet 1)
  C(1, 30.5, 67.6, 32.5, 69.2, false, "his table"), C(1, 25, 64.9, 27.5, 65.9, false, "sofa"), C(1, 34.5, 64.7, 35.8, 66.5, true, "cabinet"),
  C(1, 24.5, 72.5, 27.5, 75.5, false, "bed"), C(1, 35.2, 74.8, 35.9, 75.9, true, "fridge"), C(1, 30.4, 70.4, 34, 71, false, "counter"),
  C(1, 14, 69, 16.5, 70.5, false, "table"), C(1, 12.2, 73.5, 13.4, 75.8, true, "cabinet"), C(1, 21, 65, 23.5, 65.6, true, "TV"),
  C(1, 22, 63.9, 23.2, 64.4, false, "shoes"), C(1, 32.5, 62.1, 34, 62.7, false, "bike"),
  // 3 his roof
  C(0, 26, 62, 36, 67.5, true, "rooftop room"), C(0, 18, 62.6, 21.6, 66.2, true, "tank on its stand"),
  C(0, 14, 71.6, 22, 72, true, "laundry"), C(0, 23, 73.4, 31, 73.8, true, "laundry"), C(0, 26.5, 69.4, 27.5, 70.4, false, "chair"),
  C(0, 31, 69.5, 33, 70.5, false, "drums"), C(0, 13, 64, 14, 65, false, "aerial"), C(0, 33.5, 74, 35.8, 75.8, false, "crates"),
  // 4 the tin roofs
  C(0, 38, 57, 42, 60, true, "rooftop room"), C(0, 38, 62, 41, 63.2, false, "patched tin"), C(0, 42.5, 65, 45.5, 67, true, "tank on its stand"), C(0, 47, 56.4, 53, 56.8, true, "laundry"),
  C(0, 54, 60, 57.6, 63, true, "terrace room"), C(0, 47, 62.5, 49.5, 63.5, false, "plants"),
  C(0, 61, 58, 65, 61, true, "rooftop room"), C(0, 67, 63, 71.5, 67, true, "rooftop room"), C(0, 60, 66, 62.5, 67, false, "drums"), C(0, 58.6, 62.6, 60.4, 65.4, true, "tank on its stand"),
  C(0, 47, 73, 50, 74, false, "tyres"), C(0, 53.5, 76, 57.6, 79.5, true, "lean-to"), C(0, 46.4, 82, 50, 82.4, true, "laundry"), C(0, 52, 86, 54, 87.5, false, "drums"),
  C(0, 60, 72, 64, 75, true, "tank on its stand"), C(0, 62, 82, 70, 90, true, "rooftop room"), C(0, 66, 72.5, 71.6, 72.9, true, "laundry"), C(0, 58.4, 79, 60, 80.5, false, "plants"),
  // 5 the water-tank roof
  C(0, 76, 56, 84, 63, true, "rooftop room"), C(0, 100, 58, 107, 63, true, "pigeon coop"), C(0, 90, 70, 96, 76, true, "the water tank"),
  C(0, 86, 57, 89, 60, true, "tank"), C(0, 108.4, 59, 111.6, 62.4, true, "tanks"),
  C(0, 80, 68, 88, 68.4, true, "laundry"), C(0, 98, 70, 106, 70.4, true, "laundry"), C(0, 79, 82, 87, 82.4, true, "laundry"), C(0, 99, 86, 108, 86.4, true, "laundry"),
  C(0, 104, 90, 112, 96, true, "rooftop room"), C(0, 76.4, 87, 78.4, 94, false, "plants"), C(0, 85, 89.4, 91, 90.4, false, "bench"), C(0, 84, 93, 92, 93.4, true, "tarp wall"),
  C(0, 81.5, 75.5, 83, 77, false, "chairs"), C(0, 98, 76, 101.6, 79, true, "pump shed"), C(0, 101, 81, 103.4, 83, false, "table"), C(0, 108, 74, 110, 76, false, "drums"), C(0, 94, 59.6, 95, 60.6, false, "aerial"),
  C(0, 92, 84.6, 95, 87.4, true, "tank on its stand"), C(0, 86, 74, 87.4, 75.4, false, "chairs"),
  // 6 the rooftop village
  C(0, 76, 48, 96, 56, true, "rooms"), C(0, 104, 50, 120, 56, true, "rooms"), C(0, 126, 49, 140, 56, true, "rooms"), C(0, 140, 51, 148, 56, true, "room"),
  C(0, 76, 28, 92, 38, true, "rooms"), C(0, 96, 28, 104, 34, true, "room"), C(0, 122, 28, 134, 36, true, "rooms"), C(0, 140, 28, 148, 36, true, "room"),
  C(0, 98, 40, 101, 43, true, "tank on its stand"), C(0, 84, 44, 94, 44.4, true, "laundry"), C(0, 122, 43.6, 134, 44, true, "laundry"), C(0, 138, 40, 141.6, 43.6, true, "tank on its stand"),
  C(0, 130, 38, 132, 40, false, "dish"), C(0, 126, 38.4, 129, 41.4, true, "tank on its stand"), C(0, 92, 40.5, 94, 41.5, false, "drums"), C(0, 96.6, 35, 99.4, 37.6, true, "tank on its stand"), C(0, 104, 36, 105, 37, false, "aerial"), C(0, 86, 39.5, 89, 40.5, false, "bench"),
  C(0, 113, 36.4, 117.6, 37.8, false, "cot"), C(0, 108.4, 42.4, 110, 43.6, true, "altar"), C(0, 118, 30, 121, 33, true, "tank on its stand"), C(0, 136, 46.4, 139, 47.6, false, "drums"),
  C(0, 104, 44.4, 106, 50, true, "lean-to"), C(0, 114, 46, 117, 49, true, "tank on its stand"), C(0, 143, 38, 145, 40, false, "crates"),
  // 7 the high roof
  C(0, 150, 16, 178, 17.4, true, "billboard frame"), C(0, 160, 26, 166, 30, true, "cell site"), C(0, 168, 40, 176, 48, true, "stair head"),
  C(0, 152, 40, 155, 43, true, "tank"), C(0, 174, 20, 177.4, 23.4, true, "tanks"), C(0, 156.4, 34.4, 157.4, 35.4, false, "aerial"), C(0, 153, 30, 156, 33, true, "AC plant"), C(0, 170, 30, 172.4, 31.4, false, "AC units"),
  C(0, 152, 24, 154, 26, false, "aerial"), C(0, 161, 36, 164, 39, true, "tank on its stand"), C(0, 176, 30, 179.6, 33, true, "room"),
  // 8 the east roofs
  C(0, 158, 55, 161, 58, true, "tank on its stand"), C(0, 170, 60, 180, 70, true, "rooftop room"), C(0, 153, 62, 157, 62.4, true, "laundry"), C(0, 162, 64, 164, 65.4, false, "drums"), C(0, 173.6, 56.4, 177, 59.4, true, "tank on its stand"),
  C(0, 152, 70, 156, 86, true, "rooftop rooms"), C(0, 152.4, 89.8, 155.6, 96, true, "lean-to"), C(0, 160.4, 74, 165.6, 74.4, true, "laundry"), C(0, 172, 76, 176, 80, true, "tanks"), C(0, 168, 87, 178, 87.4, true, "laundry"),
  C(0, 134, 60, 146, 69.6, true, "rooftop rooms"), C(0, 118, 84, 128, 94, true, "rooftop room"), C(0, 120, 61, 123, 64, true, "tank on its stand"),
  C(0, 126, 78, 140, 78.4, true, "laundry"), C(0, 114, 70, 122, 70.4, true, "laundry"), C(0, 138, 84, 140, 86, true, "water drums, stacked"), C(0, 130, 88, 134, 89, false, "patched tin"),
  C(0, 142, 74, 146.6, 78, true, "lean-to"), C(0, 140, 92.6, 146, 96, true, "rooftop room"), C(0, 128.4, 82, 131, 84.6, true, "lean-to"), C(0, 132, 92.4, 136, 96, true, "lean-to"), C(0, 166.4, 82, 169, 86.6, true, "tank on its stand"), C(0, 132, 80.6, 135, 83.6, true, "tank on its stand"), C(0, 136, 70.4, 139, 73.4, true, "tank on its stand"),
  // 9 the roofs on the main road
  C(0, 94, 108, 100, 116, true, "rooftop room"), C(0, 106, 101, 109, 104, true, "tank on its stand"), C(0, 101, 105.6, 110, 106, true, "laundry"), C(0, 108, 111.6, 111, 114.6, true, "tank on its stand"),
  C(0, 116, 103.6, 126, 104, true, "laundry"), C(0, 119, 112, 121, 114, false, "patched tin"), C(0, 124, 110.6, 127, 113.6, true, "tank on its stand"), C(0, 113.4, 106.6, 115, 108.4, true, "water drums, stacked"), C(0, 110, 108.6, 111.8, 111.4, true, "water drums, stacked"), C(0, 117, 104.4, 120, 107.4, true, "lean-to"),
  C(0, 132, 103, 135, 106, true, "tank on its stand"), C(0, 128.4, 100, 132, 103, true, "rooftop room"), C(0, 144.2, 100, 146, 102.6, true, "water drums, stacked"), C(0, 138, 110, 144, 116, true, "rooftop room"), C(0, 130, 112, 131.6, 113.6, false, "drums"),
  C(0, 146, 115, 162, 116, true, "sign frame"), C(0, 146, 100, 152, 106, true, "stair head"), C(0, 156, 102, 159, 105, true, "tank on its stand"), C(0, 157, 108, 158, 109, false, "aerial"),
  C(0, 150, 110, 152, 111.6, false, "crates"), C(0, 152, 107, 155, 110, true, "tank on its stand"), C(0, 140, 108, 142.6, 110, true, "tank on its stand"),
];
// Roofed over (a tarp, a lean-to roof): drawn hatched
const ROOFS = [{ f: 0, r: [84, 88, 92, 94], label: "the tambayan's tarp" }];

// Fights: enemies [x, y, "c" crouched, sheet if not the fight's], wave doors, label position
const FIGHTS = [
  { id: "F1", sec: 1, room: "His flat", start: 4, wave: 0, max: 4, trigger: "C1 ends", f: 1,
    foes: [[31.4, 66.6], [33.6, 68.6, "c"], [28.2, 63.3], [22.6, 63.2, "c"]], lab: [33, 78.2],
    note: "Point-blank: two in the front room with him, two in the corridor outside the kicked-in door. The table and the sofa are low cover, the cabinet and the fridge full." },
  { id: "F2", sec: 2, room: "The corridor and the stair", start: 5, wave: 2, max: 5, trigger: "out of his front door", f: 1,
    foes: [[20, 63.4], [14.5, 63.2, "c"], [16, 72], [9, 72.5], [7.2, 74.6, "c"]], waveDoors: [[9, 69.2]], lab: [18, 79.4],
    note: "West along the corridor after the blood, one waiting in the neighbour's open flat, two at the stair's foot. Two more come down from the roof door: the way on is up." },
  { id: "F3", sec: 3, room: "His roof", start: 6, wave: 2, max: 6, trigger: "the roof door", f: 0,
    foes: [[16, 67.5], [20.5, 74.6, "c"], [24.5, 70.6], [29.4, 75], [33.6, 71.6, "c"], [40, 63]], waveDoors: [[44, 58]], lab: [24, 79.2],
    note: "The squad's lookouts on his roof, among the laundry and the tank stand; one already over on the tin roof east, a storey lower. Two more come over the tin from the north. The way on is the east parapet and the drop." },
  { id: "F4", sec: 4, room: "The tin roofs", start: 5, wave: 2, max: 5, trigger: "the drop onto the tin", f: 0,
    foes: [[43, 62, "c"], [50, 59], [52.5, 64.4, "c"], [62, 62.6], [66, 61.4]], waveDoors: [[41, 57.4]], lab: [66, 54.8],
    note: "Down the roofs: the tin, the terrace a step below. Two shoot down from the higher tin roof east (theirs): it's a storey and a half above the terrace and can't be climbed, so he fights it from below. Two more come over the tin behind him from the houses north." },
  { id: "F5", sec: 4, room: "The low roof", start: 6, wave: 2, max: 6, trigger: "the drop onto the low roof", f: 0,
    foes: [[50.5, 72.6], [55.6, 81.4, "c"], [48.4, 88.6], [63.4, 68.6], [69.6, 68.6], [66, 78, "c"]], waveDoors: [[61, 89]], lab: [52, 95.4],
    note: "The lowest roof in the row, with gunmen above on two sides: the high tin roof to the north-east, the concrete roof to the east. Up on the drums at its south end, onto that roof, and over the plank. Two come out of its rooftop room." },
  { id: "F6", sec: 5, room: "The water-tank roof", start: 7, wave: 2, max: 6, trigger: "over the plank", f: 0,
    foes: [[80, 71.6], [84.6, 78.4, "c"], [87, 86.6], [98.4, 65.6], [104, 74, "c"], [102.6, 82.6], [108.4, 88]], waveDoors: [[100, 57]], lab: [94, 80.6],
    note: "The first crossing, west to north: the water tank on its stand in the middle, the coop, the laundry frames, the tambayan. The blood goes up the ladder at the north wall to the roof a storey above, and two come down it at him." },
  { id: "F7", sec: 6, room: "The rooftop village, west", start: 6, wave: 2, max: 6, trigger: "the top of the ladder", f: 0,
    foes: [[98.4, 45.6], [92, 42.6, "c"], [84, 46.4], [100, 36.4], [106.4, 31, "c"], [86, 41.6]], waveDoors: [[103, 34.6]], lab: [94, 25.8],
    note: "Up into the lanes between the rooftop rooms: tanks on stands, laundry, a bench. Short lines round corners. Two come out of the north rooms." },
  { id: "F8", sec: 6, room: "A family's room", start: 4, wave: 0, max: 4, trigger: "the room's west door", f: 0,
    foes: [[111.4, 38.4], [115.6, 42.4, "c"], [114, 39.6], [116.6, 37.4, "c"]], lab: [113, 46.2],
    note: "The blood goes in at one door of somebody's home and out of the other. Four inside, point-blank, among the cot, the altar, the family's things. I3 is here." },
  { id: "F9", sec: 6, room: "The rooftop village, east", start: 6, wave: 2, max: 6, trigger: "out of the family's room", f: 0,
    foes: [[124, 41.4], [130, 46.6, "c"], [137, 38.6], [134.6, 37.2], [142.6, 46.4, "c"], [145.6, 42]], waveDoors: [[146.6, 37]], lab: [128, 25.8],
    note: "The east lanes to the high roof's wall. The way up is a ladder he has to climb in the open; one of them shoots down from the high roof's edge once he's on it (F10's)." },
  { id: "F10", sec: 7, room: "The high roof", start: 7, wave: 3, max: 6, trigger: "the top of the ladder", f: 0,
    foes: [[152.6, 36], [156.6, 29.6, "c"], [162, 22], [166.4, 34], [172, 26.4, "c"], [177, 38], [158, 45.4]], waveDoors: [[167.4, 44]], lab: [163, 14.8],
    note: "The top of the plan: the billboard frame, the cell site, tanks, aerials, the stair head (three come out of it). He comes up a ladder into it. The blood goes down the fire escape at the south edge." },
  { id: "F11", sec: 8, room: "The four-storey roof and the tin", start: 6, wave: 2, max: 6, trigger: "the foot of the fire escape", f: 0,
    foes: [[160, 60.4], [154.6, 65.6, "c"], [167.6, 62.6], [158.6, 79.6], [162.6, 90, "c"], [173.4, 84]], waveDoors: [[169.6, 66]], lab: [166, 101.8],
    note: "South over the four-storey roof, down to the tin. One shoots up from the lower concrete roof east. Two come out of the rooftop room. The way on is the plank west across the eskinita." },
  { id: "F12", sec: 8, room: "The long tin roof", start: 6, wave: 2, max: 6, trigger: "over the plank", f: 0,
    foes: [[141, 71.6], [134.6, 84.4, "c"], [127, 66.6], [121.4, 80], [116.4, 74, "c"], [144, 70]], waveDoors: [[129, 92]], lab: [130, 54.8],
    note: "West along the tin roof that backs onto the water-tank roof: rooftop rooms, a tank stand, laundry. At its end, the water-tank roof a storey and a half below: the drop back in (C2)." },
  { id: "F13", sec: 5, room: "The water-tank roof, again", kind: "waves", start: 5, wave: 9, max: 6, killTo: 14, trigger: "C2, dropping in from the east", f: 0,
    waves: [{ n: 5, from: "on the roof, round the water tank and the coop" }, { n: 5, from: "over the parapet from the rooftop village above, down the ladder" }, { n: 4, from: "across the footbridge from the south roofs" }],
    opens: "the footbridge's gate: the last of them came across it, and the blood goes over it",
    foes: [[96.4, 80.6], [90, 66], [84, 84.6, "c"], [100.4, 75.2], [104.4, 65, "c"]], waveDoors: [[100, 55], [98, 98.6]], lab: [94, 88.4],
    note: "The mid room from its other side: he left it by the ladder at the north wall and drops back in at the east. Kill 14, at most 6 up. The footbridge's gate south was padlocked on the first crossing; the third wave comes over it." },
  { id: "F14", sec: 9, room: "The road roofs, west", start: 6, wave: 2, max: 6, trigger: "over the footbridge", f: 0,
    foes: [[103.6, 103.6], [105.6, 113.6, "c"], [110.6, 101.4], [116, 110], [120, 106.6, "c"], [101, 113.4]], waveDoors: [[96, 104]], lab: [106, 120.4],
    note: "The row along the main road: a concrete roof, a step down to tin. Two come out of the rooftop room behind him." },
  { id: "F15", sec: 9, room: "The road roofs, middle", start: 6, wave: 2, max: 6, trigger: "the drop onto the tin", f: 0,
    foes: [[124.6, 111.4], [132.6, 108], [136, 112.4, "c"], [140, 106], [147.6, 107.6], [150.4, 113]], waveDoors: [[141, 108.6]], lab: [134, 120.4],
    note: "Up a ladder onto the next concrete roof, with two above on the last roof, a storey up. Two come out of the rooftop room on the corner." },
  { id: "F16", sec: 9, room: "The last roof", start: 6, wave: 2, max: 6, trigger: "the top of the second ladder", f: 0,
    foes: [[150.4, 104], [155.6, 112.4, "c"], [160.6, 106.6], [162.6, 110], [153.6, 101.4, "c"], [164.4, 103]], waveDoors: [[149, 106.6]], lab: [156, 120.4],
    note: "The last of the squad round the leader: the sign frame over the road, the stair head (two come out of it), a tank stand. The leader is past them, at the corner over the road, with nowhere left to go." },
];
// Inspects: req = the route waits on it. src: scenario = the user's text, suggestion = mine.
const INSPECTS = [
  { id: "I1", f: 1, x: 31.6, y: 68.6, sec: 1, name: "His table", req: true,
    src: "scenario", what: "The papers from the construction site, which he was trying to make sense of: what they mean, and how to find the missing victims.", sug: "He gathers them up: they go with him.", does: "" },
  { id: "I2", f: 1, x: 16, y: 67.6, sec: 2, name: "The neighbour's flat", req: false,
    src: "scenario", what: "Residents try to escape or shelter from the gunfight.", sug: "Dinner left on the table, the TV still on, the CR door locked and somebody breathing behind it.", does: "" },
  { id: "I3", f: 0, x: 112.2, y: 41, sec: 6, name: "The family's room", req: false,
    src: "scenario", what: "The signs of the wounded man's passage.", sug: "Somebody's home on a roof: the cot, the altar, a dropped magazine, his blood on both door frames.", does: "" },
];
// Cutscenes on a trigger (plan 53's ACutsceneTrigger). Each fires once (x, y: the trigger), then starts its fight.
const CUTS = [
  { id: "C1", f: 1, x: 30.4, y: 66.4, sec: 1, at: "the level's start", src: "scenario",
    shows: "The hit squad comes for him at home. The struggle in the front room: he wounds the leader in the leg and the torso, and the leader gets out of the door while his men keep up the attack. How they get in is yours. F1 starts as it ends.",
    path: [] },
  { id: "C2", f: 0, x: 113.4, y: 81, sec: 8, at: "the edge above the water-tank roof, F12 done", src: "suggestion",
    shows: "From the edge he sees the water-tank roof he crossed filling up again: the squad's last men coming over the parapet from the rooftop village and across the footbridge from the road. The reason it's a wave fight. F13 starts as it ends, when he drops.",
    path: [[98, 112], [98, 100], [98, 94]] },
  { id: "C3", f: 0, x: 163, y: 112.6, sec: 9, at: "the corner of the last roof, F16 done", src: "scenario",
    shows: "He corners the leader at the edge over the main road and demands to know why they want him dead and where the victims were taken. The leader gives up the pier warehouse. Then he's shot by an unseen woman: the lead catches sight of the sniper, Isa, on the roof across the road, and she's gone. Sirens, late. The level ends on it.",
    path: [] },
];
const CUT_S = [5, 12];
const CHECKPOINTS = [
  { id: "CP1", f: 1, x: 29, y: 67.6, sec: 1, at: "level start (after C1)" },
  { id: "CP2", f: 1, x: 29.6, y: 63.4, sec: 2, at: "out of the flat, F1 done" },
  { id: "CP3", f: 0, x: 13.2, y: 69.6, sec: 3, at: "out of the roof door, F2 done" },
  { id: "CP4", f: 0, x: 38.4, y: 69.4, sec: 4, at: "after the drop, F3 done" },
  { id: "CP5", f: 0, x: 52.6, y: 68.2, sec: 4, at: "the low roof, F4 done" },
  { id: "CP6", f: 0, x: 73.4, y: 75.6, sec: 4, at: "the plank, F5 done" },
  { id: "CP7", f: 0, x: 100, y: 53.6, sec: 6, at: "the top of the ladder, F6 done" },
  { id: "CP8", f: 0, x: 106.6, y: 39.6, sec: 6, at: "the family's door, F7 done" },
  { id: "CP9", f: 0, x: 119.6, y: 41.6, sec: 6, at: "out of the family's room, F8 done" },
  { id: "CP10", f: 0, x: 146.6, y: 45.4, sec: 6, at: "the foot of the ladder, F9 done" },
  { id: "CP11", f: 0, x: 170.2, y: 48.6, sec: 7, at: "the fire escape, F10 done" },
  { id: "CP12", f: 0, x: 150, y: 88.6, sec: 8, at: "the plank west, F11 done" },
  { id: "CP13", f: 0, x: 114.6, y: 82.6, sec: 8, at: "F12 done, before C2 (Checkpoint Before)" },
  { id: "CP14", f: 0, x: 98, y: 101.4, sec: 9, at: "over the footbridge, F13 done" },
  { id: "CP15", f: 0, x: 113.6, y: 108, sec: 9, at: "the drop onto the tin, F14 done" },
  { id: "CP16", f: 0, x: 146, y: 104.6, sec: 9, at: "the top of the second ladder, F15 done" },
  { id: "CP17", f: 0, x: 160.4, y: 108.4, sec: 9, at: "F16 done, before C3 (Checkpoint Before)" },
];
// First aid only, as Missions 1-3 (an assumption: the arms and pickups are open). Rough guides.
const PICKUPS = [
  { f: 1, x: 35.4, y: 72.4, label: "first aid" }, { f: 0, x: 34.6, y: 64.4, label: "first aid" }, { f: 0, x: 56.6, y: 90.6, label: "first aid" },
  { f: 0, x: 110.6, y: 64.4, label: "first aid" }, { f: 0, x: 116.4, y: 38, label: "first aid" }, { f: 0, x: 154, y: 47.4, label: "first aid" },
  { f: 0, x: 178.6, y: 54, label: "first aid" }, { f: 0, x: 114.6, y: 92.4, label: "first aid" }, { f: 0, x: 78, y: 65, label: "first aid" },
  { f: 0, x: 126, y: 114.4, label: "first aid" }, { f: 0, x: 164.6, y: 101.4, label: "first aid" },
];
const ARMS = "not set yet: what he keeps at home, then Mission 1's .45 pistols, revolvers and shotguns assumed";
const CIVILIANS = [];
// Section borders
const CONNECTORS = [
  { from: 1, to: 2, f: 1, a: [29, 64.5], b: [30.1, 64.5], note: "his front door (kicked in)" },
  { from: 2, to: 3, f: 0, a: [12, 69], b: [12, 70.1], note: "the roof door" },
  { from: 3, to: 4, f: 0, a: [36, 68.5], b: [36, 71.5], note: "the drop onto the tin (D1)" },
  { from: 4, to: 5, f: 0, a: [76, 75], b: [76, 76.2], note: "the plank over the eskinita" },
  { from: 5, to: 6, f: 0, a: [99, 56], b: [101, 56], note: "the ladder up (L2)" },
  { from: 6, to: 7, f: 0, a: [148, 43], b: [148, 45], note: "the ladder up (L3)" },
  { from: 7, to: 8, f: 0, a: [169, 50], b: [171.5, 50], note: "the fire escape" },
  { from: 8, to: 5, f: 0, a: [112, 78], b: [112, 84], note: "the drop back in (D5)" },
  { from: 5, to: 9, f: 0, a: [97, 98], b: [99, 98], note: "the footbridge (locked until F13)" },
];
const STREAM_NOTE = "Rooftops see a long way, so streaming here is about the town round the route more than the route itself. "
  + "Loaded is the section you're in, every section it borders, and every roof you can see from it: the water-tank roof (5) is seen from the rooftop village (6), the long tin roof (8) and the road roofs (9), so it stays loaded from 5 to the end. "
  + "The town past the plan (the roofs round it and the towers beyond) is a low-detail backdrop, always loaded.";
const START = { f: 1, x: 30.4, y: 67.4 };

// The route walked, leg by leg in the order played (sheet f). A stair counts by its run.
const ROUTE = [
  { sec: 1, f: 1, pts: [[30.4, 67.4], [31, 69.6], [29.6, 66.2], [29.55, 64.5]] },
  { sec: 2, f: 1, pts: [[29.55, 64.5], [29.55, 63.25], [17.55, 63.25], [17.55, 67], [17.55, 63.25], [12, 63.2], [9, 63.2], [9, 64.2], [9, 68.4]] },
  { sec: 3, f: 0, pts: [[9, 68.6], [10.6, 69.55], [12, 69.55], [15, 69], [18, 70.6], [22.6, 70.8], [25, 68.4], [29.6, 68.6], [33, 72.4], [35.4, 70], [36, 70]] },
  { sec: 4, f: 0, pts: [[36, 70], [38, 70], [40, 66], [44, 61], [46, 60], [49, 61.6], [52.5, 65], [52.5, 66], [52, 70], [49, 76], [52, 82], [56, 88.6], [58, 88.6],
      [60, 88], [61, 80], [65.6, 77.6], [71, 75.6], [76, 75.6]] },
  { sec: 5, f: 0, pts: [[76, 75.6], [80, 74], [85, 79], [88.6, 85], [94, 83], [97, 78], [98.6, 68], [96.6, 64.6], [100, 60.6], [100, 56]] },
  { sec: 6, f: 0, pts: [[100, 56], [100, 47], [102.6, 45.4], [106, 40], [108, 39.55], [112, 40], [118, 41.55], [121, 45.6], [128, 47], [134, 41], [140, 38.6], [146, 44], [148, 44]] },
  { sec: 7, f: 0, pts: [[148, 44], [152, 46], [156, 38], [158.6, 30], [166, 22.6], [172.6, 28.6], [170, 36], [166, 44.6], [170.25, 48.6], [170.25, 50], [170.25, 54.2]] },
  { sec: 8, f: 0, pts: [[170.25, 54.2], [168, 58], [164, 63], [158, 67.6], [158, 70], [157, 76], [161, 82], [156, 88.6], [148, 88.6], [142, 86], [136, 80],
      [130, 72], [124, 76], [116, 80], [112, 81]] },
  { sec: 5, f: 0, pts: [[112, 81], [108, 80], [104, 78], [100.6, 84], [98, 92], [98, 96]] },
  { sec: 9, f: 0, pts: [[98, 96], [98, 100], [100, 103], [104, 108], [112, 108], [116, 111.6], [122, 108], [128, 108], [134, 111.6], [140, 107], [144, 104],
      [148, 108], [154, 110], [160, 106], [163, 112.6]] },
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
  S.secs = [0, 1].map(k => len / WALK_MS + foes * GUN_S[k] + insp * INSP_S[k] + cuts * CUT_S[k]);
  S.mins = S.secs.map((v, k) => half(v / 60, k === 1));
}
const secsAll = SECTIONS.reduce((m, S) => [m[0] + S.secs[0], m[1] + S.secs[1]], [0, 0]);
const routeAll = SECTIONS.reduce((n, S) => n + S.route_m, 0);

// The blood trail: every 6 m along the route from his front door, off the inspect detour into the neighbour's
const TRAIL = (() => {
  const out = []; let acc = 0;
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
  for (const b of BARRIERS.filter(b => b.f === f && b.k !== "grille")) rect(Math.min(b.a[0], b.b[0]) - 0.15, Math.min(b.a[1], b.b[1]) - 0.15, Math.max(b.a[0], b.b[0]) + 0.15, Math.max(b.a[1], b.b[1]) + 0.15, SOLID, 0);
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
      let L = 0, Ls = 0, Ld = 0, Lv = 0;
      while (L < MAXL) {
        const nx = x + dx * (L + STEP), ny = y + dy * (L + STEP);
        if (!ok(nx, ny) || !ok(nx + px, ny + py) || !ok(nx - px, ny - py)) break;
        L += STEP;
        const q = cellAt(f, nx, ny);
        if (sec[q]) { Lv = L; if (sec[q] === s) { if (Math.abs(H[q] - h0) < 0.01) Ls = L; else Ld = L; } }
      }
      const b = best[s] || (best[s] = { same: { len: 0 }, down: { len: 0 }, view: { len: 0 } });
      if (Ls > b.same.len) b.same = { len: Ls, a: [x, y], b: [x + dx * Ls, y + dy * Ls], f, h: h0 };
      if (Ld > b.down.len) b.down = { len: Ld, a: [x, y], b: [x + dx * Ld, y + dy * Ld], f, h: h0 };
      if (Lv > b.view.len) b.view = { len: Lv, a: [x, y], b: [x + dx * Lv, y + dy * Lv], f, h: h0 };
    }
  }
  return best;
}
const SIGHT = {};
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
  if (f === 1) return 10.5;
  const k = cellAt(0, x, y); if (k < 0 || !RAST[0].sec[k]) return null;
  return RAST[0].H[k] < SOLID ? RAST[0].H[k] : null;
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
const tint = h => r2(Math.max(0, Math.min(1, (h - 7) / 12)));   // darker = higher
// Overheard conversations (user, 2026-12-05): gunmen talking before a fight, heard unseen; interruptible, so not in the minutes.
const OVERHEARD = resolveOverheard(["F3","F6","F10","F15"].map(fight => ({ fight })), FIGHTS,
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
    if (f === 0 && a.kind !== "room" && a.kind !== "plank") s += `<rect ${R} class="hgt" style="opacity:${r2(tint(a.h) * 0.3)}"/><rect ${R} class="parapet"/>`;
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
    const txt = f === 0 && a.kind !== "room" ? `${a.label} · ${hName(a.h)}` : a.label;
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
    if (any && F.f === f && inView(...F.lab)) s += `<text x="${F.lab[0]}" y="${F.lab[1]}" class="t-w" text-anchor="middle" style="font-size:${fs(0.82)}px">${F.id} · ${F.kind === "waves" ? "waves, kill " + F.killTo : F.start + (F.wave ? "+" + F.wave : "")}</text>`;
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
  const D = PROFILE.total, W = D + 30, X = d => r2(d + 22), Y = h => r2(112 - (h - 6) * 6);
  let g = `<svg viewBox="0 0 ${r2(W)} 132" class="stack" role="img" aria-label="The height he's at along the route, from his flat to the last roof">`;
  for (const h of [9, 10.5, 12, 14, 17.5]) g += `<line x1="${X(0)}" y1="${Y(h)}" x2="${X(D)}" y2="${Y(h)}" class="g5" style="stroke-width:.4"/><text x="${X(-2)}" y="${r2(Y(h) + 2.2)}" class="t-dim" text-anchor="end" style="font-size:6px">${hName(h)}</text>`;
  for (const { d, sec } of PROFILE.legStart) g += `<line x1="${X(d)}" y1="${Y(19.5)}" x2="${X(d)}" y2="${Y(6)}" class="conn" style="stroke-width:.6"/><text x="${r2(X(d) + 1.5)}" y="${Y(19.2)}" class="t-r" style="font-size:6px">${sec}</text>`;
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
  g += `<text x="${X(D)}" y="128" class="t-dim" text-anchor="end" style="font-size:6px">${Math.round(D)} m walked</text><text x="${X(0)}" y="128" class="t-dim" style="font-size:6px">his flat</text>`;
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
.gate { stroke: var(--wall); stroke-width: .7; } .grille { stroke: var(--wall); stroke-width: .3; stroke-dasharray: .15 .15; }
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
const sameMax = Math.max(...Object.values(SIGHT).map(v => v.same.len));
const roofSame = Math.max(...Object.entries(SIGHT).filter(([s]) => +s >= 3).map(([, v]) => v.same.len));
const downMax = Math.max(...Object.values(SIGHT).map(v => v.down.len));
const heights = [...new Set(AREAS.filter(a => a.f === 0 && a.sec && a.kind !== "void").map(a => a.h))].sort((a, b) => a - b);

const ORDER = [
  [1, "C1", ["F1"]], [2, "west and up", ["F2"]], [3, "the drop", ["F3"]], [4, "down the roofs, over the plank", ["F4", "F5"]],
  [5, "west to north, up the ladder", ["F6"]], [6, "through a family's room", ["F7", "F8", "F9"]], [7, "up the ladder, down the fire escape", ["F10"]],
  [8, "south and back west", ["F11", "F12"]], [5, "C2, the drop back in: waves", ["F13"]], [9, "over the footbridge, C3, the end", ["F14", "F15", "F16"]],
];
const orderList = `<ol class="order">${ORDER.map(([id, how, fl]) => {
  const S = SECTIONS.find(S => S.id === id), foes = FIGHTS.filter(F => fl.includes(F.id)).reduce((n, F) => n + F.start + F.wave, 0);
  return `<li><b>${id}</b> ${esc(S.name)} <span class="small">(${esc(S.ground)}) · ${esc(how)} · ${fl.join(" ")} (${foes})</span></li>`;
}).join("")}</ol>`;
const overview = plan(0, [-10, -2, 206, 142], { id: "o", t: 1.5, connectors: true, sections: true, sight: SECTIONS.map(S => S.id), route: true,
  aria: "Top-down plan of the roofs: his building in the west, the tin roofs, the water-tank roof in the middle, the rooftop village and the high roof to the north and north-east, the east roofs, and the roofs on the main road in the south" });
const inner = plan(1, [4, 58.6, 34, 22], { id: "i", t: 0.6, cls: "plan-s", connectors: true, sections: true, sight: [1, 2], aria: "His building's top floor at +10.5 m: the west stair, the corridor, a neighbour's flat and his" });

const sectionRows = SECTIONS.map(S => {
  const ids = list => list.filter(x => x.sec === S.id).map(x => x.id).join(", ") || "—";
  const outs = CONNECTORS.filter(c => c.from === S.id);
  return `<tr><td>${S.id}</td><td><b>${esc(S.name)}</b><br><span class="small">${esc(S.what)}</span></td><td>${esc(S.ground)}</td><td class="nw">${S.mins[0]}–${S.mins[1]}</td><td class="nw">${S.route_m}</td><td>${ids(FIGHTS)}</td><td>${ids(CHECKPOINTS)}</td><td>${outs.length ? outs.map(o => esc(o.note)).join("<br>") : "the end (C3)"}</td><td class="nw">${sRow(S.id, "same")}</td><td class="nw">${sRow(S.id, "down")}</td></tr>`;
}).join("");
const fightRows = FIGHTS.map(F => `<tr><td>${F.id}</td><td>${F.sec} · ${esc(F.room)}${F.kind === "waves" ? ' <span class="tag">waves</span>' : ""}</td><td>${F.kind === "waves" ? `kill ${F.killTo}: ${F.waves.map(w => w.n).join(" + ")} (${F.max} at once)<br><span class="small">${F.waves.map((w, k) => `${k + 1}: ${esc(w.from)}`).join("<br>")}<br>opens ${esc(F.opens)}</span>` : `${F.start}${F.wave ? ` + ${F.wave} (${F.max} at once)` : ""}`}${F.foes.some(e => e[2] === "c") ? `<br><span class="small">${F.foes.filter(e => e[2] === "c").length} crouched</span>` : ""}</td><td>${esc(F.trigger)}</td><td class="small">${esc(F.note)}</td></tr>`).join("");
const cutRows = CUTS.map(c => `<tr><td>${c.id}</td><td>${c.sec}</td><td>${esc(c.at)}</td><td class="small">${esc(c.shows)} <span class="src${c.src === "scenario" ? "" : " sug"}">${c.src}</span></td></tr>`).join("");
const inspRows = INSPECTS.map(i => `<tr><td>${i.id}</td><td>${i.sec}</td><td><b>${esc(i.name)}</b>${i.req ? ' <span class="tag">needed</span>' : ""}</td><td class="small">${i.what ? esc(i.what) + (i.src === "scenario" ? ' <span class="src">scenario</span>' : "") : ""}${i.sug ? `${i.what ? "<br>" : ""}<i>${esc(i.sug)}</i> <span class="src sug">suggestion</span>` : ""}</td><td class="small">${esc(i.does) || "—"}</td></tr>`).join("");
const travRows = [...LADDERS.map(l => `<tr><td>${l.id}</td><td>${l.sec}</td><td>ladder ${hName(l.from)} ↔ ${hName(l.to)}</td><td class="small">${esc(l.label)}</td></tr>`),
  ...DROPS.map(d => `<tr><td>${d.id}</td><td>${d.sec}</td><td>drop ${hName(d.from)} → ${hName(d.to)}</td><td class="small">one way: it can't be climbed back</td></tr>`),
  ...STAIRS.map(s => `<tr><td>stair</td><td>${s.sec}</td><td>${hName(s.h)} ↔ ${hName(s.h + s.rise)}</td><td class="small">${esc(s.label)}</td></tr>`),
  `<tr><td>planks</td><td>4, 8, 9</td><td>over the eskinitas</td><td class="small">a plank 1.2 m wide over a 4 m gap (4, 8); a steel footbridge with a gate (9)</td></tr>`].join("");

const json = {
  name: "Mission 4: the rooftop chase", drafted: "2026-11-28", replaces: "Linear_Apartment_Layout (the same day's first draft)",
  guides: "Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is followed.",
  time_model: { walk_m_s: WALK_MS, s_per_gunman: GUN_S, s_per_inspect: INSP_S, s_per_cutscene: CUT_S, route_m: routeAll, minutes: mins },
  route: ROUTE, order_played: ORDER.map(([id, how]) => `${id} (${how})`),
  units: "m, x east, y south, from the NW corner; h = the height of the floor walked",
  sheets: { 0: "the roofs", 1: "his building's top floor, +10.5" }, storey_m: STOREY,
  sections: SECTIONS.map(({ label, secs, ...S }) => S), connectors: CONNECTORS, streaming: STREAM_NOTE,
  areas: AREAS, openings: OPENINGS, barriers: BARRIERS, stairs: STAIRS, ladders: LADDERS, drops: DROPS, cover: COVER, roofs: ROOFS,
  arms: ARMS, fights: FIGHTS.map(({ _d, ...F }) => F), inspects: INSPECTS, overheard: OVERHEARD, trail: TRAIL, cutscenes: CUTS, checkpoints: CHECKPOINTS,
  pickups: PICKUPS, civilians: CIVILIANS, start: START,
  sightlines_measured: Object.fromEntries(Object.entries(SIGHT).map(([s, v]) => [s, Object.fromEntries(["same", "down"].filter(k => v[k].len).map(k => [k, { len: r2(v[k].len), sheet: v[k].f, from_h: v[k].h, a: v[k].a.map(r2), b: v[k].b.map(r2) }]))])),
};
fs.writeFileSync(OUT_JSON, JSON.stringify(json, null, 1));

const legend = `<div class="legend">
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="blk"/></svg>A roof not walked (darker = higher)</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="lane"/><rect width="2" height="1.4" class="parapet"/></svg>Concrete roof, its parapet</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="lane"/><rect width="2" height="1.4" fill="url(#tinL)"/></svg>Tin roof</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" fill="url(#hatchL)"/></svg>No floor: the street, an eskinita</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="plank"/></svg>Plank or footbridge</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="room-f"/><path d="M0 .1H2" class="wallx"/></svg>Room, wall</span>
  <span><svg viewBox="0 0 3.2 1.4"><path d="M0 .7H3.2" class="drop"/></svg>Drop, one way (↓ m)</span>
  <span><svg viewBox="-1 -1 2 2"><rect x="-.5" y="-.5" width="1" height="1" class="lad"/><path d="M-.5 -.17H.5M-.5 .17H.5" class="ladr"/></svg>Ladder (↑ m)</span>
  <span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="grille"/></svg>Gate, padlocked, see-through</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="cover"/></svg>Low cover (dive past)</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="tall"/></svg>Full height (blocks sight)</span>
  <span><svg viewBox="-1 -1 2 2"><circle r=".5" class="spawn-d"/></svg>Gunman</span>
  <span><svg viewBox="-1 -1 2 2"><circle r=".5" class="foe-c"/><circle r=".2" class="spawn-d"/></svg>Gunman, crouched</span>
  <span><svg viewBox="-1 -1 2 2"><circle r=".8" class="spawn"/></svg>Wave door</span>
  <span><svg viewBox="-1 -1 2 2"><circle r=".3" class="trail"/></svg>The leader's blood trail</span>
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

const html = `<title>Rooftop Chase Linear Layout</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Text:wght@500;700;800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600&display=swap">
<!-- Generated by Tools/LevelGen/layout_linear_rooftops.mjs. Edit the script, not this file. -->
<style>
${STYLE}
${OH_CSS}
</style>
<svg width="0" height="0" style="position:absolute"><defs><pattern id="hatchL" width=".5" height=".5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2=".5" class="hl"/></pattern><pattern id="tinL" width=".35" height=".35" patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2=".35" class="tl"/></pattern></defs></svg>

<div class="wrap">
  <header>
    <div class="eyebrow">ProjectBopis · level layout · linear story level · mission 4 · the rooftop chase · draft 2026-11-28</div>
    <h1>Rooftop Chase Linear Layout</h1>
    <p class="lede">Mission 4 as <b>a chase over the roofs</b>, from your concept sheet (its look, not its arrow). It opens in <b>his flat</b> on the top floor of a four-storey walk-up, the hit squad already there (C1). The wounded leader runs <b>up, not down</b>, and from his roof on it's roofs only: <b>${SECTIONS.length - 2} rooftop sections</b> at ${heights.map(hName).join(", ")} m, joined by <b>drops</b> that can't be climbed back, <b>ladders</b>, <b>planks</b> over the eskinitas, a fire escape and a footbridge. Nothing at street level is walked. <b>His blood is the trail</b> the whole way. <b>The water-tank roof is the middle:</b> crossed once west to north (F6), then come back to from the east, dropping off the roofs he went round by, as a wave fight (F13), and left by the footbridge it was padlocked from the first time. It ends on <b>the last roof over the main road</b>, too wide to cross (C3). <b>Longest sightline on one level: ${roofSame.toFixed(1)} m</b> on the roofs; <b>looking down from a higher roof: ${downMax.toFixed(1)} m</b> (measured with a 1.2 m-wide line; a higher roof blocks a lower one's view). <b>Gunmen and pickups are rough guides; the layout is what gets built.</b></p>
    <div class="stats">
      <div><b>${mins[0]}–${mins[1]} min</b><span>estimated, first play</span></div>
      <div><b>${routeAll} m</b><span>walked</span></div>
      <div><b>${SECTIONS.length}</b><span>sections</span></div>
      <div><b>${heights.length}</b><span>roof heights</span></div>
      <div><b>${FIGHTS.length}</b><span>fights, 1 wave encounter</span></div>
      <div><b>${totalFoes}</b><span>gunmen</span></div>
      <div><b>${INSPECTS.length}</b><span>inspects, ${needed} needed</span></div>
      <div><b>${CHECKPOINTS.length}</b><span>checkpoints</span></div>
    </div>
  </header>

  <div class="sheet">
    <div class="sheet-head"><h2>Plan · the roofs</h2><span class="meta">metres from the NW corner (x east, y south) · grid 1.5 m, heavy line every 6 m · north up · darker = higher · scrolls sideways</span></div>
    ${legend}
    <div class="scroll">${overview}</div>
    <div class="pad"><p class="note">Every roof is labelled with its height above the street. A drop (↓) is a one-way step down onto the next roof; a ladder (↑) goes both ways. Every other edge is a parapet or a wall going up, and has to stop him (see the gameplay list). The streets and eskinitas below are seen, never walked.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Up, over, round, back, out</h2><span class="meta">the height he's at, along the route walked · sections at the top · fights in red, cutscenes in purple</span></div>
    <div class="pad">
      <figure><figcaption>The height walked</figcaption>${profileSvg}</figure>
      <div class="grid2">
        <div><h3>The order played</h3>${orderList}<p class="note" style="margin-top:8px">${mins[0]}–${mins[1]} min · ${routeAll} m walked · ${FIGHTS.length} fights · ${totalFoes} gunmen</p></div>
        <div class="pad" style="padding:0;align-content:start">
          <p class="note"><b>Height is the cover.</b> Every roof is at a different height from its neighbour, and a wall going up stops a line of sight. So most fights are against gunmen on roofs above or below him, not across a flat open roof, and the drops make him give up height to go on.</p>
          <p class="note"><b>Drops commit him.</b> Every step down is one way. He can't go back up to his roof, or climb back from the low tin roof except by the drums at its end; and the long tin roof east of the water-tank roof is a storey and a half above it, so the way back in (D5) can only be taken from the east, at the end of the loop.</p>
          <p class="note"><b>The loop.</b> The water-tank roof is the mid room (your loop rule): F6 meets it from the west, F13 from the east, after the rooftop village, the high roof and the east roofs. The footbridge south is padlocked the first time; the last wave comes over it, and that's the way on.</p>
          <p class="note"><b>Homes on the roofs.</b> Rooftop rooms, a family's room he goes through (F8, I3), laundry, plants, chairs: people live up here. Nobody is placed (as Missions 2 and 3); they're shown by what they left.</p>
        </div>
      </div>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Where it opens · his floor</h2><span class="meta">+10.5 m · the west stair goes up to the roof's stair head</span></div>
    <div class="pad grid2">
      <figure><figcaption>Top floor · S1 his flat (F1, I1) · S2 the corridor and the stair (F2, I2)</figcaption>${inner}</figure>
      <div class="pad" style="padding:0;align-content:start">
        <p class="note"><b>Up, not down.</b> In the first draft the leader ran down and out. Here he goes up the west stair to the roof: the squad's van is in the street (my reason, yours to change), so the roofs are the only way left. That turns the whole level into the chase you asked for.</p>
        <p class="note">The corridor is the old draft's gallery made an inside corridor (a four-storey walk-up, one flat deep each side would be another option). Two of them come down the stair from the roof door; the rest of his floor is shut doors.</p>
      </div>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Sections + streaming</h2><span class="meta">one persistent map, sections as tags until streaming is built (as Lvl_01_Slum)</span></div>
    <div class="pad">
      <p class="note"><b>Streaming:</b> ${esc(STREAM_NOTE)} A death reloads from the last checkpoint.</p>
      <div class="tw"><table><tr><th>#</th><th>Section</th><th>Height</th><th>Min</th><th>Route m</th><th>Fights</th><th>Checkpoints</th><th>Ways out</th><th>Sightline, one level</th><th>Looking down</th></tr>${sectionRows}</table></div>
      <p class="note"><b>The minutes are Mission 1's rough model:</b> the route walked at ${WALK_MS} m/s (${routeAll} m), ${GUN_S[0]}–${GUN_S[1]} s a gunman, ${INSP_S[0]}–${INSP_S[1]} s an inspect, ${CUT_S[0]}–${CUT_S[1]} s a cutscene, first play, no deaths. Climbing and dropping are counted as walking, so the real time runs a little longer. Section 5's row counts both visits.</p>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Ladders, drops, stairs, planks</h2><span class="meta">every way between two heights</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>What</th><th>Note</th></tr>${travRows}</table></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Fights</h2><span class="meta">${totalFoes} gunmen · never more than 6 up at once · F13 a wave encounter · arms ${esc(ARMS)}</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Where</th><th>Gunmen</th><th>Starts on</th><th>Notes</th></tr>${fightRows}</table>
    <p class="note"><b>Rough guides (your call, 2026-11-12):</b> where the gunmen stand, how many and the pickups are starting points. The roofs, their heights and the ways between them are what gets built. <b>Arms are not set for this level:</b> he's at home, so what he keeps there is yours; after that the plan assumes Mission 1's.</p></div>
  </div>

${overheardSheet(OVERHEARD)}
  <div class="sheet">
    <div class="sheet-head"><h2>Cutscenes</h2><span class="meta">on a trigger (plan 53) · a few seconds each · <span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Fires at</th><th>Shows</th></tr>${cutRows}</table>
    <p class="note">C1 plays as the level fades in. C2 has a checkpoint just before it (CP13) and C3 too (CP17, <i>Checkpoint Before</i>); C3 ends the level from its After list.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Inspects · story beats</h2><span class="meta"><span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine, yours to replace</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Inspect</th><th>What's there</th><th>Does</th></tr>${inspRows}</table>
    <p class="note">Kept few: the papers (needed, so they leave with him), the residents, the wounded man's passage. The trail itself is blood all the way (the red dots), not inspects.</p></div>
  </div>

  <div class="lists">
    <section>
      <h2>The generator has to learn</h2>
      <ol>
        <li><b>Roofs at set heights</b> (${heights.map(hName).join(", ")} m), built wall to wall: concrete roofs with parapets and pipe rails, corrugated tin at a shallow pitch, each edge finished as it's seen from the roofs beside it.</li>
        <li><b>Rooftop rooms:</b> hollow block, plywood and tin, with doors, jalousies and lights; one entered (the family's room), the rest a facade. The stair heads.</li>
        <li><b>Roof dressing:</b> water tanks on steel stands (the packs' tank and stand), laundry frames, a pigeon coop, aerials and dishes, plastic chairs and tables, plants, drums, tyres, crates, patched tin.</li>
        <li><b>The ways between:</b> ladders, planks over the eskinitas, a steel fire escape, a footbridge with a gate, the drums at a step.</li>
        <li><b>The high roof's pieces:</b> a billboard frame, a cell site's cabinets and mast. The last roof's sign frame over the road (blank until you give it wording).</li>
        <li><b>What's below:</b> the eskinitas and the main road, seen from the edges: lit, with parked jeepneys and tricycles, the facades of the buildings either side.</li>
        <li><b>The town past the plan:</b> roofs round it at their heights, then the city's towers and lights as a backdrop, as in your sheet.</li>
        <li><b>His floor:</b> the corridor, his flat, a neighbour's, the west stair.</li>
        <li><b>The blood trail:</b> decals along the route. No blood decals in the packs yet (the asset report's gap).</li>
      </ol>
    </section>
    <section>
      <h2>New gameplay it needs</h2>
      <ul>
        <li><b>Ladders,</b> climbed up and down, by him and by the gunmen. Nothing climbs yet.</li>
        <li><b>Drops:</b> a one-way step down of 1.5–2 m (3.5 m at most), landing without harm, and a nav link for the AI.</li>
        <li><b>Edges that stop him</b> everywhere else: parapets plus a blocking volume. What happens if he does go over (death and a reload, or never possible) is your call.</li>
        <li><b>AI that fights up and down:</b> gunmen on roofs above and below, shooting across height, and nav links over planks, ladders and drops.</li>
        <li><b>Tin roofs:</b> the metal surface for footsteps and impacts, and a shallow pitch walked on.</li>
        <li>A level that opens on a cutscene into a fight (C1 → F1) and ends on one (C3).</li>
        <li>One wave encounter (F13): waves from the roof, over a parapet down a ladder, and across a footbridge whose gate opens when it's done.</li>
      </ul>
      <h3 style="margin-top:12px">Layout calls I made</h3>
      <ul>
        <li>He starts at home, as the scenario has it, and the leader goes up, so the chase is on the roofs from the second section.</li>
        <li>Roof heights in half-storey and storey steps, so height is the cover and the drops gate the route.</li>
        <li>A loop through the water-tank roof (your loop rule), the second visit from a new side.</li>
        <li>The end over the main road: a gap he can't cross, and Isa on the roof across it.</li>
        <li>No live residents (as Missions 2 and 3).</li>
        <li>Night and wet, as your sheet: lights on in the rooms and on the roofs (each with its fill light, your rule).</li>
      </ul>
    </section>
    <section class="owned">
      <h2>Open — yours to call</h2>
      <ul>
        <li><b>Settled:</b> the level is <code>Lvl_04_Rooftops</code> (your call, 2026-11-29: "for all the levels Name them Lvl_01_LevelName").</li>
        <li>Time of day and weather: I've taken night and rain from your sheet. Rain would be a new system.</li>
        <li>Going over an edge: a death and a reload, or edges he can never cross.</li>
        <li>Why the leader goes up (the van in the street is my suggestion).</li>
        <li>The residents: shown by what they left (my suggestion), seen in cutscenes, or live.</li>
        <li>C1: how the squad gets in, and where he is when they do.</li>
        <li>What he keeps at home to fight with.</li>
        <li>Isa: on the roof across the main road (my suggestion), and how much of her he sees.</li>
        <li>How the police response shows (sirens only is my suggestion).</li>
        <li>What I1–I3 show (my suggestions are marked).</li>
      </ul>
    </section>
  </div>
  <p class="note">Build data: <code>Design Document/Linear_Rooftops_Layout.json</code> (areas with heights, openings, the gate, stairs, ladders, drops, cover, fights, inspects, the trail, cutscenes, checkpoints, the route, measured sightlines). Drawing, JSON and measurements all come from <code>Tools/LevelGen/layout_linear_rooftops.mjs</code>.</p>
</div>
`;
fs.writeFileSync(OUT_HTML, html);
console.log("sightlines:\n  " + Object.entries(SIGHT).map(([s, v]) => `S${s} view ${v.view.len.toFixed(1)} | same ${v.same.len.toFixed(1)}m @${v.same.h} (${(v.same.a || []).map(r2)} -> ${(v.same.b || []).map(r2)}) | down ${v.down.len.toFixed(1)}m @${v.down.h} (${(v.down.a || []).map(r2)} -> ${(v.down.b || []).map(r2)})`).join("\n  "));
console.log("sections:", SECTIONS.map(S => `S${S.id} ${S.route_m}m ${S.mins[0]}-${S.mins[1]}min`).join(", "));
console.log("secs:", secsAll.map(Math.round), "foes:", totalFoes, " mins:", mins, " route m:", routeAll, " profile m:", Math.round(PROFILE.total), " trail:", TRAIL.length, " html bytes:", html.length);
