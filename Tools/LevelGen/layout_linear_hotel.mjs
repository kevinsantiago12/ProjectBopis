// Paper layout for Mission 8, the luxury hotel / casino (the user's campaign breakdown, 2026-11-28: "the level setups, Im ok to go
// with, the level types will not change"; lore LEVEL SCENARIO — MISSION 8). Act II, chapter 3.
//   node Tools/LevelGen/layout_linear_hotel.mjs
// writes Design Document/Linear_Hotel_Layout.html and Design Document/Linear_Hotel_Layout.json.
// Forked from layout_linear_drugden.mjs (Mission 7): the same raster with its horizon test, the profile and the checks. Metres
// from the NW corner, x east, y south. Three sheets: 0 (the ground), 1 (the function floor, +5), 2 (the guest floor, +10).
// The scenario's shape: armed men already in the hotel when he arrives; a major shootout; he fights through the hotel wing
// (corridors, suites, function rooms, back of house) trying to find out where The Despot is; then the connected casino, where
// casino security can't contain it and the bigger floor is the level's escalation; he reaches The Despot and gets him out.
// The lead is "he" here: no name in the build (Claude-Rules §7).
// Gunmen and pickups are rough guides (user, 2026-11-12); the geometry is what gets built.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveOverheard, overheardSvg, overheardSheet, OH_CSS } from "./overheard.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const OUT_HTML = path.join(ROOT, "Design Document", "Linear_Hotel_Layout.html");
const OUT_JSON = path.join(ROOT, "Design Document", "Linear_Hotel_Layout.json");

const STOREY = 5, SHEETS = [0, 1, 2], FH = f => +(f * STOREY).toFixed(2);
const fName = f => (f === 0 ? "ground" : f === 1 ? `function floor, +${FH(f)}` : `guest floor, +${FH(f)}`);
const hName = h => (h === 0 ? "ground" : h < 0 ? `${h}` : `+${String(+h.toFixed(1)).replace(/\.0$/, "")}`);
const TINT = [100, 101];      // every sheet drawn alike
const PROF = { h0: -1, scale: 5, lines: [0, 5, 10], vy: 40 };
const BLD = [0, 0, 0, 0];

// ---------------------------------------------------------------------------------------------------------------
const SECTIONS = [
  { id: 1, name: "The drive, the lobby", ground: "ground", kind: "cutscene + fight",
    what: "Under the porte-cochère: cars, a limousine, the valets' podium. Guests and staff run out past him (C1). The lobby: double height, columns, the reception desk, a fountain, the grand stair to the mezzanine. Armed men already inside (F1).",
    label: { 0: [11, 75.4] } },
  { id: 2, name: "The mezzanine, the prefunction", ground: "function floor", kind: "fights",
    what: "Round the atrium's glass balustrade over the lobby he just fought through, then the prefunction foyer outside the ballroom: the registration desk, the campaign's banners, a bar.",
    label: { 1: [10, 66.2] } },
  { id: 3, name: "The ballroom", ground: "function floor", kind: "fights",
    what: "The fundraiser: round tables overturned, a stage with the campaign's banner, a half-drawn airwall, the bar. The Despot isn't there (I1).",
    label: { 1: [10, -1.4] } },
  { id: 4, name: "The kitchen", ground: "function floor", kind: "fight",
    what: "Back of house: the servery, the banquet kitchen (ranges, steel tables, racks), the service corridor, the service stair up.",
    label: { 1: [44.6, 2.6] } },
  { id: 5, name: "The guest floor", ground: "guest floor", kind: "fights",
    what: "The corridor, room doors either side; through two guest rooms by their connecting door; the lift lobby; the suite he was booked into, empty (I2). Down the fire stair at the west end, two floors.",
    label: { 2: [35, 38.6] } },
  { id: 6, name: "Back of house, below", ground: "ground", kind: "fights",
    what: "The laundry (rows of machines), the staff canteen, receiving (a delivery truck, cages, a forklift): the staff's way through to the casino's back office.",
    label: { 0: [5.5, 2.8] } },
  { id: 7, name: "The cage, the security room", ground: "ground", kind: "fight",
    what: "The casino's back office: the cashiers' cage, the count tables, the safes; the security room and its monitor wall (I3: where he is).",
    label: { 0: [66.6, 10.4] } },
  { id: 8, name: "The casino floor", ground: "ground", kind: "cutscene + wave encounter",
    what: "The level's big room: banks of slot machines, the table pits, the bar, pillars, the VIP stair. Casino security can't hold it (C2). Waves (F13).",
    label: { 0: [67, 63.4] } },
  { id: 9, name: "The VIP salon", ground: "function floor", kind: "fight + cutscene",
    what: "Up the VIP stair over the casino floor: the gallery, the salon's tables, its bar, the private room. The Despot (C3). The plan (I4).",
    label: { 1: [84.6, 2.6] } },
  { id: 10, name: "Out, with him", ground: "ground", kind: "fights + the end",
    what: "Back down onto the casino floor and across its south side, the arcade of shops, the lobby again from the east, out the front doors (C4).",
    label: { 0: [41, 70.4] } },
];

const A = (id, sec, f, kind, x0, y0, x1, y1, label = "", o = {}) => ({ id, sec, f, kind, x0, y0, x1, y1, h: FH(f), label, ...o });
const OFF = (id, f, x0, y0, x1, y1, label = "rooms", h = FH(f) + 3.5) => A(id, 0, f, "off", x0, y0, x1, y1, label, { h });
const STAIR_G = [12, 41, 16, 51];         // the grand stair, up north from the lobby to the mezzanine
const STAIR_SVC = [58, 24, 62, 34];       // the service stair, up north from the stair hall to the guest floor
const STAIR_F1 = [5, 24, 7, 34];          // the fire stair, guest floor to function floor (down south)
const STAIR_F0 = [7, 24, 9, 34];          // the fire stair, function floor to ground (down north)
const STAIR_VIP = [100, 28, 103.6, 38];   // the VIP stair, up north from the casino floor to the gallery
const AREAS = [
  // 0 the drive, the lobby, the arcade, the shops
  A("DRIVE", 1, 0, "flat", 8, 62, 44, 72, "the drive"), A("LOBBY", 1, 0, "room", 10, 36, 40, 62, "lobby"),
  A("ARC", 10, 0, "room", 40, 50, 66, 60, "arcade"), OFF("SHOPS", 0, 40, 36, 66, 50, "shops"), OFF("STORES", 0, 10, 24, 66, 36, "stores, plant"),
  // 0 back of house
  A("LAU0", 6, 0, "room", 5, 4, 30, 24, "laundry"), A("CAN0", 6, 0, "room", 30, 4, 48, 20, "staff canteen"), A("DOCK0", 6, 0, "room", 48, 4, 66, 24, "receiving"),
  // 0 the casino
  A("CAGE0", 7, 0, "room", 66, 12, 82, 24, "the cage"), A("SEC0", 7, 0, "room", 82, 12, 96, 24, "security"),
  A("CAS0", 8, 0, "room", 66, 24, 104, 60, "casino floor"),
  // 1 the mezzanine round the atrium, the prefunction, the ballroom
  A("MEZn", 2, 1, "flat", 10, 36, 40, 41, "mezzanine"), A("MEZe", 2, 1, "flat", 34, 41, 40, 62), A("ATR", 2, 1, "void", 10, 41, 34, 62, "atrium, open to the lobby"),
  A("PRE1", 2, 1, "room", 10, 22, 40, 36, "prefunction"), A("BALL1", 3, 1, "room", 10, 0, 40, 22, "ballroom"),
  // 1 the kitchen, the service corridor, the stair hall
  A("KSV1", 4, 1, "room", 40, 4, 44, 20, "servery"), A("KIT1", 4, 1, "room", 44, 4, 62, 20, "banquet kitchen"),
  A("SVC1", 4, 1, "room", 40, 20, 62, 24, "service corridor"), A("SH1", 4, 1, "room", 54, 24, 62, 36, "stair hall"),
  // 1 the fire stair's landing
  A("LNDF1", 5, 1, "flat", 5, 34, 9, 36),
  // 1 the VIP salon over the casino
  A("VIPG1", 9, 1, "flat", 84, 24, 104, 28, "VIP gallery"), A("VIP1", 9, 1, "room", 84, 12, 104, 24, "VIP salon"),
  A("PRV1", 9, 1, "room", 92, 4, 104, 12, "private room"), A("BAR1", 9, 1, "room", 84, 4, 92, 12, "VIP bar"),
  A("hCAS", 8, 1, "void", 66, 28, 104, 60, "the casino floor below"),
  // 2 the guest floor
  A("CORa", 5, 2, "room", 34, 20, 64, 24, "corridor"), A("LIFT2", 5, 2, "room", 24, 16, 34, 28, "lift lobby"), A("CORb", 5, 2, "room", 5, 20, 24, 24, "corridor"),
  A("GR1", 5, 2, "room", 52, 10, 64, 20, "guest room"), A("GR2", 5, 2, "room", 44, 10, 52, 20, "guest room"), A("GR3", 5, 2, "room", 44, 24, 54, 34, "guest room"),
  A("STE2", 5, 2, "room", 5, 2, 24, 20, "the suite"), A("BED2", 5, 2, "room", 24, 2, 34, 16, "bedroom"),
  OFF("R2a", 2, 34, 10, 44, 20), OFF("R2b", 2, 34, 2, 64, 10), OFF("R2c", 2, 34, 24, 44, 34), OFF("R2d", 2, 54, 24, 64, 34), OFF("R2e", 2, 7, 24, 24, 34),
];
const O = (f, ax, ay, bx, by, k = "door1") => ({ f, a: [ax, ay], b: [bx, by], k });
const OPENINGS = [
  // 0
  O(0, 21, 62, 23.4, 62, "double"), O(0, 26.6, 62, 29, 62, "double"), O(0, 40, 53, 40, 57, "double"), O(0, 66, 52, 66, 58, "double"),
  O(0, 7, 24, 9, 24), O(0, 30, 11, 30, 12.2), O(0, 48, 15, 48, 16.2), O(0, 66, 16, 66, 17.2), O(0, 82, 18, 82, 19.2),
  O(0, 88, 24, 89.2, 24), O(0, 72, 24, 74.4, 24, "double"),
  // 1
  O(1, 22.4, 36, 24.8, 36, "double"), O(1, 30, 36, 32.4, 36, "double"), O(1, 16, 22, 18.4, 22, "double"), O(1, 31.6, 22, 34, 22, "double"),
  O(1, 40, 8, 40, 9.2), O(1, 44, 14, 44, 15.2), O(1, 59, 20, 60.2, 20), O(1, 55.6, 24, 56.8, 24),
  O(1, 90, 24, 92.4, 24, "double"), O(1, 97.4, 12, 98.6, 12), O(1, 92, 8, 92, 9.2), O(1, 87, 12, 88.2, 12),
  // 2
  O(2, 58.4, 24, 61.6, 24, "double"), O(2, 57, 20, 58.2, 20), O(2, 52, 14, 52, 15.2), O(2, 47, 20, 48.2, 20), O(2, 49, 24, 50.2, 24),
  O(2, 34, 20.4, 34, 23.6, "double"), O(2, 24, 20.4, 24, 23.6, "double"), O(2, 16, 20, 18.4, 20, "double"), O(2, 7, 20, 8.2, 20),
  O(2, 24, 9, 24, 10.2), O(2, 5.25, 24, 6.75, 24),
];
// glass: blocks movement, not sight (the atrium's balustrade, the VIP gallery's).
const BARRIERS = [
  { f: 1, a: [10, 41], b: [12, 41], k: "glass", label: "" }, { f: 1, a: [16, 41], b: [34, 41], k: "glass", label: "" },
  { f: 1, a: [34, 41], b: [34, 62], k: "glass", label: "" }, { f: 1, a: [84, 28], b: [100, 28], k: "glass", label: "" },
];
const STAIRS = [
  { f: 0, r: STAIR_G, up: "N", h: 0, rise: STOREY, sec: 1, label: "the grand stair, up to the mezzanine", dir: "up" },
  { f: 1, r: STAIR_SVC, up: "N", h: FH(1), rise: STOREY, sec: 4, label: "the service stair, up to the guest floor", dir: "up" },
  { f: 1, r: STAIR_F1, up: "N", h: FH(1), rise: STOREY, sec: 5, label: "the fire stair, down to the function floor's landing", dir: "down" },
  { f: 0, r: STAIR_F0, up: "S", h: 0, rise: STOREY, sec: 6, label: "the fire stair, on down to the back of house", dir: "down" },
  { f: 0, r: STAIR_VIP, up: "N", h: 0, rise: STOREY, sec: 8, label: "the VIP stair, up to the gallery (and back down with him)", dir: "up" },
];
const LADDERS = [], DROPS = [];

const C = (f, x0, y0, x1, y1, tall, label = "") => ({ f, r: [x0, y0, x1, y1], tall, label });
const COVER = [
  // the drive
  C(0, 12, 64, 16.6, 66, true, "car"), C(0, 33, 67, 37.6, 69, true, "car"), C(0, 15, 68.6, 22, 70.4, true, "limousine"),
  C(0, 8.25, 62.25, 10, 64, false, "planter"), C(0, 40, 62.25, 43.75, 64, false, "planter"), C(0, 29, 63, 30, 64, false, "valets"),
  // the lobby
  C(0, 22, 37.6, 32, 39, false, "reception desk"), C(0, 18.4, 44, 19.6, 45.2, true, "column"), C(0, 30.4, 44, 31.6, 45.2, true, "column"),
  C(0, 18.4, 55, 19.6, 56.2, true, "column"), C(0, 30.4, 55, 31.6, 56.2, true, "column"), C(0, 23, 46, 27, 50, false, "fountain"),
  C(0, 34, 46, 36, 50, false, "sofas"), C(0, 36.8, 44, 38.4, 46.4, false, "armchairs"), C(0, 35, 59, 36.4, 60.4, false, "luggage cart"),
  C(0, 10.25, 56, 12.4, 60, false, "bench"), C(0, 37.6, 36.25, 39.75, 38, true, "planter"), C(0, 35, 39.6, 38, 40.8, false, "concierge"), C(0, 23.8, 58.6, 26.2, 59.4, true, "screen"),
  // the mezzanine, the prefunction
  C(1, 28, 36.25, 29.2, 37.4, true, "planter"), C(1, 18, 36.25, 21, 37.4, false, "sofa"), C(1, 38.6, 48, 39.75, 50, true, "planter"), C(1, 38.4, 56, 39.75, 58, false, "seats"),
  C(1, 12, 34, 16, 35.4, false, "bar"), C(1, 34, 33.6, 38, 35, false, "registration"), C(1, 19, 28.4, 20.2, 29.6, true, "column"), C(1, 29, 28.4, 30.2, 29.6, true, "column"),
  C(1, 24, 24, 26, 25, true, "banners"), C(1, 16.6, 30.4, 22.6, 31.6, true, "standees"), C(1, 30.4, 28.6, 32, 29.8, true, "standee"), C(1, 11, 24, 13, 27, false, "sofa"),
  // the ballroom
  C(1, 14, 0.25, 26, 3.6, false, "stage"), C(1, 27, 0.25, 27.4, 9, true, "airwall, half drawn"), C(1, 36.6, 0.25, 39.75, 2.6, true, "AV riser"),
  C(1, 36, 19, 39.75, 20.6, false, "bar"), C(1, 21.4, 13, 22.6, 14.2, true, "column"), C(1, 31.6, 13, 32.8, 14.2, true, "column"),
  C(1, 17, 14, 19, 16, false, "table"), C(1, 23.6, 16, 25.6, 18, false, "table"), C(1, 28, 14.4, 30, 16.4, false, "table"), C(1, 34, 15, 36, 17, false, "table"),
  C(1, 34, 4.5, 36, 6.5, false, "table"), C(1, 16.6, 9, 18.6, 11, false, "table"), C(1, 22, 10.6, 24, 12.6, false, "table"), C(1, 30, 5.2, 32, 7.2, false, "table"),
  // the kitchen, the service corridor
  C(1, 42.6, 5, 43.75, 8, false, "hot boxes"), C(1, 46, 4.25, 58, 5.6, true, "ranges"), C(1, 48, 8, 54, 9.4, false, "steel tables"), C(1, 48, 17, 54, 18.4, false, "steel tables"),
  C(1, 60.4, 6, 61.75, 12, true, "racks"), C(1, 44.25, 17, 46, 19.75, false, "dish station"),
  C(1, 44, 20.25, 46, 21.4, false, "carts"), C(1, 50, 22.6, 51.2, 23.75, true, "linen cage"),
  // the guest floor
  C(2, 40, 20.25, 42, 21.2, false, "housekeeping cart"), C(2, 53, 22.6, 54.4, 23.75, false, "room service"), C(2, 63, 20.25, 63.75, 21.6, true, "ice machine"),
  C(2, 59, 12, 63, 15.6, false, "bed"), C(2, 52.25, 17, 53.4, 19.75, true, "wardrobe"), C(2, 60, 10.25, 63.75, 11.4, false, "desk"),
  C(2, 44.25, 10.6, 47.4, 13.6, false, "bed"), C(2, 50.6, 17.4, 51.75, 19.75, true, "wardrobe"),
  C(2, 30, 16.25, 33.75, 17.4, false, "sofa"), C(2, 27.6, 19.4, 30.4, 24.6, true, "lift core"), C(2, 24.25, 26.4, 25.4, 27.75, true, "planter"), C(2, 30.6, 26.6, 33.75, 27.75, false, "console"),
  C(2, 10, 22.6, 12, 23.75, false, "cart"),
  C(2, 12, 12, 16, 13.4, false, "sofas"), C(2, 10, 8, 11.4, 12, false, "sofa"), C(2, 12.6, 9, 15, 11, false, "coffee table"), C(2, 18, 4, 22, 7, false, "dining table"),
  C(2, 5.25, 3, 6.4, 8, true, "bar"), C(2, 19, 14, 22, 16.6, true, "piano"), C(2, 27, 4, 31, 8, false, "bed"), C(2, 32.6, 12, 33.75, 15.75, true, "wardrobe"),
  // back of house, below
  C(0, 11, 7.6, 22, 9, true, "washers"), C(0, 11, 12.6, 22, 14, true, "washers"), C(0, 26, 4.25, 29.75, 6, true, "dryers"),
  C(0, 14, 19.6, 20, 21, false, "folding table"), C(0, 24, 20, 25.4, 21.4, false, "cart"), C(0, 6, 5, 7.4, 6.4, false, "cart"),
  C(0, 33, 6, 35, 8, false, "table"), C(0, 38, 6, 40, 8, false, "table"), C(0, 33, 14, 35, 16, false, "table"), C(0, 38, 14, 40, 16, false, "table"),
  C(0, 46.6, 4.25, 47.75, 7, true, "vending"), C(0, 42, 17, 47.75, 18.4, false, "servery"),
  C(0, 52, 4.25, 60, 8, true, "delivery truck"), C(0, 50, 18, 53, 20, false, "pallets"), C(0, 62, 8, 65.75, 10, true, "cages"),
  C(0, 56, 20, 58, 22.4, true, "forklift"), C(0, 62.6, 20, 65.75, 23.75, false, "boxes"),
  // the cage, the security room
  C(0, 70, 21.6, 80, 22.6, false, "cage counter"), C(0, 78, 12.25, 81.75, 14, true, "safes"), C(0, 70, 13, 74, 14.4, false, "count tables"), C(0, 75, 15.6, 76.4, 17, false, "trolley"),
  C(0, 84, 12.25, 94, 13.2, true, "monitor wall"), C(0, 85, 15.2, 93, 16.4, false, "desks"), C(0, 94.6, 18, 95.75, 23.75, true, "lockers"),
  // the casino floor
  C(0, 70, 30, 80, 31.2, true, "slots"), C(0, 70, 35, 80, 36.2, true, "slots"), C(0, 88, 32, 99.4, 33.2, true, "slots"),
  C(0, 76, 42, 77.2, 50, true, "slots"), C(0, 92, 51, 93.2, 59.75, true, "slots"),
  C(0, 70, 40, 73, 42, false, "blackjack"), C(0, 70, 46, 73, 48, false, "blackjack"), C(0, 79, 46, 82, 48, false, "blackjack"), C(0, 80, 41, 90, 45, true, "centre bar"), C(0, 84, 46.6, 85.2, 52.6, true, "slots"), C(0, 85.4, 34.6, 89, 35.8, true, "slots"),
  C(0, 94, 49, 97, 51, false, "roulette"), C(0, 96, 54, 100, 56, false, "craps"), C(0, 84, 55, 87, 57, false, "baccarat"),
  C(0, 80.4, 26.6, 81.6, 27.8, true, "pillar"), C(0, 86, 38, 87.2, 39.2, true, "pillar"), C(0, 72, 52, 73.2, 53.2, true, "pillar"), C(0, 100, 46, 101.2, 47.2, true, "pillar"),
  C(0, 66.25, 44, 68, 52, false, "bar"), C(0, 98, 56, 103.75, 57.4, false, "lounge"),
  // the arcade
  C(0, 56, 51, 58, 52.6, true, "kiosk"), C(0, 46, 57.6, 49, 58.6, false, "bench"), C(0, 60.6, 57.6, 62, 59.75, true, "planter"), C(0, 52, 57.4, 54, 58.6, false, "kiosk"),
  // the VIP salon
  C(1, 84.25, 24.25, 85.4, 25.6, true, "planter"), C(1, 94, 24.25, 96, 25.2, false, "seats"),
  C(1, 87, 15, 90, 17.4, false, "baccarat"), C(1, 96, 16, 99, 18.4, false, "baccarat"), C(1, 100.6, 20, 103.75, 23, false, "sofas"),
  C(1, 84.25, 18, 85.6, 23, true, "bar"), C(1, 93, 12.25, 94.2, 14, true, "screen"),
  C(1, 96, 6, 101, 8, false, "dining table"), C(1, 92.25, 4.25, 94, 7, false, "sofa"), C(1, 85, 6, 90, 7.4, false, "bar counter"),
];
const ROOFS = [];

const FIGHTS = [
  { id: "F1", sec: 1, room: "The lobby", start: 6, wave: 1, max: 6, trigger: "C1 ends", f: 0,
    foes: [[18, 46], [32, 42, "c"], [28, 50], [36, 52], [22, 40], [34, 58, "c"]], waveDoors: [[39.4, 55]], lab: [5, 67],
    note: "Armed men already inside: columns, the fountain and the reception desk. One in from the arcade. The grand stair is his way up." },
  { id: "F2", sec: 2, room: "The mezzanine", start: 6, wave: 1, max: 6, trigger: "top of the grand stair", f: 1,
    foes: [[30, 38.6], [38, 46], [37, 54, "c"], [26, 38.4, "c"], [38, 60], [35.4, 42]], waveDoors: [[31.2, 35.4]], lab: [47, 50],
    note: "Round the glass balustrade, the lobby below: men on the east gallery across the atrium. One out of the prefunction." },
  { id: "F3", sec: 2, room: "The prefunction", start: 5, wave: 2, max: 5, trigger: "into the prefunction", f: 1,
    foes: [[14, 26], [20, 30, "c"], [30, 26], [36, 32], [34, 24, "c"]], waveDoors: [[17.2, 22.6]], lab: [47, 31],
    note: "Banners, the registration desk, two columns. Two come out of the ballroom." },
  { id: "F4", sec: 3, room: "The ballroom, the south half", start: 6, wave: 2, max: 6, trigger: "through the ballroom doors", f: 1,
    foes: [[16, 16], [23, 15.2, "c"], [28, 18], [34, 14, "c"], [37.4, 17.6], [20, 8]], waveDoors: [[39.4, 8.6]], lab: [6.2, 16],
    note: "Overturned round tables, the bar, two columns: everything low except the columns. Two in from the servery." },
  { id: "F5", sec: 3, room: "The ballroom, the stage end", start: 4, wave: 2, max: 4, trigger: "along the west wall", f: 1,
    foes: [[12, 3, "c"], [22, 4.6], [33, 4], [37, 3.4, "c"]], waveDoors: [[41, 5.4]], lab: [6.2, 6],
    note: "The stage and the half-drawn airwall split it: a man behind the airwall is out of sight until its end." },
  { id: "F6", sec: 4, room: "The kitchen", start: 6, wave: 2, max: 5, trigger: "the servery door", f: 1,
    foes: [[42, 16, "c"], [47, 7], [52, 13.6], [56, 6.4], [60, 10], [56, 19]], waveDoors: [[56.2, 23.4]], lab: [67, 14],
    note: "Steel tables, the ranges, racks: close. Two come down the service corridor." },
  { id: "F7", sec: 5, room: "The corridor, the guest rooms", start: 5, wave: 2, max: 5, trigger: "top of the service stair", f: 2,
    foes: [[50, 22], [44, 22.4, "c"], [62, 17.4], [55, 12, "c"], [46, 16]], waveDoors: [[49.6, 24.6]], lab: [49, 36.6],
    note: "Room doors either side; he goes through two rooms by their connecting door to get past the men in the corridor. Two out of a room behind him." },
  { id: "F8", sec: 5, room: "The lift lobby", start: 4, wave: 2, max: 4, trigger: "the end of the corridor", f: 2,
    foes: [[26, 18, "c"], [32, 26], [20, 22], [12, 22.2, "c"]], waveDoors: [[25, 16.8]], lab: [29, 31],
    note: "Two more out of the lifts." },
  { id: "F9", sec: 5, room: "The suite", start: 5, wave: 2, max: 5, trigger: "the suite's door", f: 2,
    foes: [[10, 6], [14, 6, "c"], [20, 10], [8, 11], [21, 17.6, "c"]], waveDoors: [[24.6, 9.6]], lab: [14.5, 0],
    note: "They came for him here too: sofas, the piano, the bar. Two out of the bedroom. He's not here (I2)." },
  { id: "F10", sec: 6, room: "The laundry", start: 5, wave: 2, max: 5, trigger: "foot of the fire stair", f: 0,
    foes: [[14, 11], [20, 6], [26, 14, "c"], [12, 22.6], [27, 8]], waveDoors: [[29.4, 11.6]], lab: [18, 27],
    note: "Rows of machines in lanes: full height, a man in the next lane out of sight until the end." },
  { id: "F11", sec: 6, room: "The canteen, receiving", start: 6, wave: 2, max: 5, trigger: "the canteen door", f: 0,
    foes: [[36.4, 9.6], [41, 13], [44, 7], [52, 12], [59.4, 21, "c"], [62, 12]], waveDoors: [[65.4, 16.6]], lab: [48, 27],
    note: "Tables, then the truck and the cages. Two in from the casino's side." },
  { id: "F12", sec: 7, room: "The cage, the security room", start: 5, wave: 2, max: 5, trigger: "the cage door", f: 0,
    foes: [[70, 16.4], [76, 20, "c"], [80, 16], [86, 14.4], [92, 20, "c"]], waveDoors: [[88.6, 24.6]], lab: [89, 10.4],
    note: "Counters, safes, the monitor wall. Two in off the floor." },
  { id: "F13", sec: 8, room: "The casino floor", kind: "waves", start: 6, wave: 12, max: 6, killTo: 18, trigger: "C2", f: 0,
    waves: [{ n: 6, from: "on the floor, among the slots and the tables" }, { n: 6, from: "in from the arcade, past the bar" }, { n: 6, from: "down the VIP stair: the men holding the salon" }],
    opens: "the VIP stair",
    foes: [[80, 34], [74, 40, "c"], [88, 38], [96, 36], [86.4, 50, "c"], [90, 46]], waveDoors: [[66.8, 55], [101.8, 39.4]], lab: [96, 63.4],
    note: "The escalation: the biggest room in the level after corridors and rooms. Banks of slots are full height; the tables are low. Kill 18, at most 6 up." },
  { id: "F14", sec: 9, room: "The VIP salon", start: 6, wave: 2, max: 5, trigger: "top of the VIP stair", f: 1,
    foes: [[88, 20], [95, 15], [100, 22], [88.6, 13.4], [102, 14.6, "c"], [94, 26.4]], waveDoors: [[87.6, 11.4]], lab: [90, 31],
    note: "The gallery over the floor, then the salon. Two out of the bar. The private room behind is where he is." },
  { id: "F15", sec: 10, room: "The casino floor, going out", start: 5, wave: 2, max: 5, trigger: "foot of the VIP stair, with him", f: 0,
    foes: [[90.6, 56], [86, 46, "c"], [80, 52], [74.2, 48], [70, 56, "c"]], waveDoors: [[66.8, 55]], lab: [85, 66.2],
    note: "The floor's south side, from the east this time, with him behind. Two in from the arcade." },
  { id: "F16", sec: 10, room: "The arcade, the lobby", start: 7, wave: 3, max: 6, trigger: "into the arcade", f: 0,
    foes: [[60, 52.6], [55, 58.6], [48, 52], [36, 52, "c"], [30, 46], [20, 56], [17.6, 42]], waveDoors: [[27.8, 61.4]], lab: [53, 63.4],
    note: "The shops, then the lobby from the east, the other side from F1. Three in through the front doors: the last of them." },
];
const INSPECTS = [
  { id: "I1", f: 1, x: 24.6, y: 9.4, sec: 3, name: "His table", req: false,
    src: "scenario", what: "Trying to establish The Despot's whereabouts.", sug: "His table, overturned, his place card; his security's radio: they're taking him up to his suite.", does: "" },
  { id: "I2", f: 2, x: 9.6, y: 15, sec: 5, name: "The suite", req: false,
    src: "suggestion", what: "", sug: "Empty: the bed not slept in, his bodyguard dead in the doorway. The phone off the hook: casino security, saying they'd take him to the VIP salon.", does: "" },
  { id: "I3", f: 0, x: 89, y: 14.4, sec: 7, name: "The monitors", req: true,
    src: "scenario", what: "Where The Despot is.", sug: "The monitor wall: casino security walking him up the VIP stair, and the attackers after them.", does: "the floor door opens; C2 on the floor" },
  { id: "I4", f: 1, x: 99.6, y: 9.6, sec: 9, name: "The plan", req: true,
    src: "scenario", what: "The headquarters and the hotel's properties can be recognised among the buildings in the construction site's blueprints.", sug: "A floor plan of the hotel on one of the dead: the same drawing as a sheet of the construction site's blueprints.", does: "the way out; C4 at the front doors" },
];
const CUTS = [
  { id: "C1", f: 0, x: 27.4, y: 68.4, sec: 1, at: "the level's start", src: "scenario",
    shows: "He arrives for the fundraiser to warn them: armed men are already inside. Guests and staff run out under the porte-cochère past him; the shooting starts in the lobby. F1 starts as it ends.",
    path: [[27, 71.5], [27.6, 64.6]] },
  { id: "C2", f: 0, x: 88.6, y: 25.8, sec: 8, at: "onto the casino floor", src: "scenario",
    shows: "Casino security try to hold the floor and can't: the attackers cut through them. The gamblers are got out past the cage. F13 starts as it ends.",
    path: [[74, 26], [84, 32]] },
  { id: "C3", f: 1, x: 98, y: 10.6, sec: 9, at: "into the private room", src: "scenario",
    shows: "He reaches The Despot, alive, with what's left of his security, and gets him out of immediate danger: the second time he's saved him, with no reason to trust him.",
    path: [] },
  { id: "C4", f: 0, x: 27.8, y: 64.4, sec: 10, at: "out of the front doors", src: "scenario",
    shows: "Provisional: The Despot's people want him away from the hotel; a departure by boat through a commercial fish port; he goes along with the transfer. The blueprints are starting to mean something else. The level ends.",
    path: [[24, 67], [10, 70]] },
];
const CUT_S = [5, 12];
const CHECKPOINTS = [
  { id: "CP1", f: 0, x: 31, y: 70.4, sec: 1, at: "level start (after C1)" },
  { id: "CP2", f: 1, x: 16.6, y: 38.6, sec: 2, at: "top of the grand stair, F1 done" },
  { id: "CP3", f: 1, x: 23.5, y: 34.4, sec: 2, at: "the prefunction, F2 done" },
  { id: "CP4", f: 1, x: 32.8, y: 20.4, sec: 3, at: "the ballroom doors, F3 done" },
  { id: "CP5", f: 1, x: 13.6, y: 12, sec: 3, at: "the ballroom's west side, F4 done" },
  { id: "CP6", f: 1, x: 42, y: 11, sec: 4, at: "the servery, F5 done" },
  { id: "CP7", f: 2, x: 60, y: 22.4, sec: 5, at: "top of the service stair, F6 done" },
  { id: "CP8", f: 2, x: 36, y: 22.4, sec: 5, at: "the lift lobby, F7 done" },
  { id: "CP9", f: 2, x: 19.6, y: 22.4, sec: 5, at: "the suite's door, F8 done" },
  { id: "CP10", f: 0, x: 8, y: 21.4, sec: 6, at: "foot of the fire stair, F9 done" },
  { id: "CP11", f: 0, x: 31.4, y: 11.6, sec: 6, at: "the canteen, F10 done" },
  { id: "CP12", f: 0, x: 67.4, y: 17, sec: 7, at: "the cage, F11 done" },
  { id: "CP13", f: 0, x: 86.6, y: 21.6, sec: 7, at: "the security room, F12 done, before C2 (Checkpoint Before)" },
  { id: "CP14", f: 1, x: 100.4, y: 26.4, sec: 9, at: "the VIP gallery, F13 done" },
  { id: "CP15", f: 0, x: 100.6, y: 40.4, sec: 10, at: "foot of the VIP stair, with him (F14 done)" },
  { id: "CP16", f: 0, x: 63.6, y: 55, sec: 10, at: "the arcade, F15 done" },
];
const PICKUPS = [
  { f: 0, x: 11, y: 71, label: "first aid" }, { f: 0, x: 38.6, y: 60.6, label: "first aid" }, { f: 1, x: 11, y: 38.6, label: "first aid" },
  { f: 1, x: 38.6, y: 23, label: "first aid" }, { f: 1, x: 11.6, y: 1.6, label: "first aid" }, { f: 1, x: 61, y: 21.6, label: "first aid" },
  { f: 2, x: 63, y: 18.6, label: "first aid" }, { f: 2, x: 32.6, y: 19, label: "first aid" }, { f: 2, x: 22, y: 3, label: "first aid" },
  { f: 0, x: 6.6, y: 22.6, label: "first aid" }, { f: 0, x: 47, y: 9.6, label: "first aid" }, { f: 0, x: 64.6, y: 5, label: "first aid" },
  { f: 0, x: 93, y: 22.6, label: "first aid" }, { f: 0, x: 67.6, y: 25.6, label: "first aid" }, { f: 1, x: 103, y: 25, label: "first aid" },
  { f: 0, x: 64.6, y: 51, label: "first aid" },
];
const ARMS = "not set yet: the same network as the headquarters and the drug den (the professional men, rifles likely); casino security only in cutscenes";
const CIVILIANS = [];
const CONNECTORS = [
  { from: 1, to: 2, f: 0, a: [12, 41], b: [16, 41], note: "the grand stair up" },
  { from: 2, to: 3, f: 1, a: [31.6, 22], b: [34, 22], note: "the ballroom doors" },
  { from: 3, to: 4, f: 1, a: [40, 8], b: [40, 9.2], note: "the servery door" },
  { from: 4, to: 5, f: 1, a: [58, 24], b: [62, 24], note: "the service stair up" },
  { from: 5, to: 6, f: 1, a: [5, 34], b: [9, 34], note: "the fire stair down, two floors" },
  { from: 6, to: 7, f: 0, a: [66, 16], b: [66, 17.2], note: "the door to the cage" },
  { from: 7, to: 8, f: 0, a: [88, 24], b: [89.2, 24], note: "out onto the casino floor" },
  { from: 8, to: 9, f: 0, a: [100, 28], b: [103.6, 28], note: "the VIP stair up" },
  { from: 9, to: 10, f: 1, a: [100, 28], b: [103.6, 28], note: "back down the VIP stair, with him" },
];
const STREAM_NOTE = "Two halves joined by the back of house: the hotel wing (1 to 5) and the casino (7 to 10), with 6 between them. The lobby is loaded for 1 and 2 (seen from the mezzanine) and again for 10; the casino floor from 8 to 10 (seen from the VIP gallery). "
  + "The guest floor's rooms that aren't entered are shut doors.";
const START = { f: 0, x: 27, y: 71.5 };
const TRAIL_ON = false, PROF_START = "the drive";

const ROUTE = [
  { sec: 1, f: 0, pts: [[27, 71.5], [27.8, 64], [27.8, 60], [24, 56], [20, 52], [14, 52], [14, 41.2]] },
  { sec: 2, f: 1, pts: [[14, 40.6], [14, 38.5], [23.5, 38.5], [23.5, 31], [27, 32.6], [33, 32.2], [36, 27], [32.8, 23], [32.8, 22]] },
  { sec: 3, f: 1, pts: [[32.8, 22], [30.6, 19.8], [17, 19.8], [13.6, 16], [13.6, 6.6], [18, 5], [26.6, 10.4], [30, 10.4], [38, 8.6], [40, 8.6]] },
  { sec: 4, f: 1, pts: [[40, 8.6], [42, 8.6], [42, 14.6], [44, 14.6], [57.6, 14.6], [59.6, 18], [59.6, 22], [56.2, 22], [56.2, 35], [60, 35], [60, 24.6]] },
  { sec: 5, f: 2, pts: [[60, 23.6], [57.6, 21.6], [57.6, 14.6], [52, 14.6], [48.6, 15.6], [47.6, 19], [47.6, 22], [34, 22], [31, 25.8], [27, 25.8], [24, 22], [17.2, 22], [17.2, 16.6], [9.6, 16.6], [7.6, 18.4], [7.6, 22], [6, 22.6], [6, 23.6]] },
  { sec: 5, f: 1, pts: [[6, 24.6], [6, 34.8], [8, 34.8]] },
  { sec: 6, f: 0, pts: [[8, 33.6], [8, 24], [8, 20], [12, 17], [24, 17], [28, 11.6], [30, 11.6], [40, 11.6], [46, 15.6], [48, 15.6], [54, 14], [60, 16.6], [66, 16.6]] },
  { sec: 7, f: 0, pts: [[66, 16.6], [70, 18], [78, 18.6], [82, 18.6], [86, 18.6], [88.6, 21], [88.6, 24]] },
  { sec: 8, f: 0, pts: [[88.6, 24], [86, 29], [84.6, 36], [90, 39.4], [98, 39.4], [101.8, 38.6], [101.8, 28.6]] },
  { sec: 9, f: 1, pts: [[101.8, 27.6], [97, 26.6], [91.2, 25.4], [91.2, 20], [98, 13.4], [98, 10.6], [93, 8.6], [88, 8.6], [87.6, 12.6], [86.2, 14.6], [86.2, 21], [90.6, 23], [90.8, 25], [97, 26.4], [101.8, 27.6]] },
  { sec: 10, f: 0, pts: [[101.8, 28.6], [101.8, 38.8], [97, 46], [88, 50], [84, 54.2], [80, 56], [68, 55], [66, 55], [52, 55], [40, 55], [34, 56], [27.8, 60], [27.8, 64], [27, 66.6]] },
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
const OVERHEARD = resolveOverheard(["F3","F6","F10","F14"].map(fight => ({ fight })), FIGHTS,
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
const waveFights = FIGHTS.filter(F => F.kind === "waves");

const ORDER = [
  [1, "C1: armed men already inside", ["F1"]], [2, "round the atrium over the lobby, the prefunction", ["F2", "F3"]],
  [3, "the fundraiser's tables, the stage end, I1", ["F4", "F5"]], [4, "the servery, the kitchen, the service stair up", ["F6"]],
  [5, "the corridor, two guest rooms, the lift lobby, the suite (I2), the fire stair down", ["F7", "F8", "F9"]],
  [6, "the laundry, the canteen, receiving", ["F10", "F11"]], [7, "the cage, the security room (I3)", ["F12"]],
  [8, "C2, the floor (waves), the VIP stair", ["F13"]], [9, "the gallery, the salon, C3, I4", ["F14"]],
  [10, "the floor from the east, the arcade, the lobby from the east, C4", ["F15", "F16"]],
];
const orderList = `<ol class="order">${ORDER.map(([id, how, fl]) => {
  const S = SECTIONS.find(S => S.id === id), foes = FIGHTS.filter(F => fl.includes(F.id)).reduce((n, F) => n + F.start + F.wave, 0);
  return `<li><b>${id}</b> ${esc(S.name)} <span class="small">(${esc(S.ground)}) · ${esc(how)} · ${fl.join(" ")} (${foes})</span></li>`;
}).join("")}</ol>`;
const VB = { 0: [2, 1, 104, 76], 1: [2, -3, 104, 71], 2: [2, -1.5, 64, 41.5] };
const floorPlan = f => plan(f, VB[f], { id: "f" + f, t: f === 2 ? 0.62 : 0.8, cls: "plan-s", connectors: true, sections: true, sight: SECTIONS.map(S => S.id), route: true,
  extra: "", aria: `${fName(f)}: plan` });
const FLOORS_SHOWN = [
  [2, "Guest floor · +10", "S5 the corridor, two guest rooms, the lift lobby, the suite (F7, F8, F9, I2)"],
  [1, "Function floor · +5", "S2 the mezzanine and the prefunction (F2, F3) · S3 the ballroom (F4, F5, I1) · S4 the kitchen (F6) · S9 the VIP salon over the casino (F14, C3, I4)"],
  [0, "Ground", "S1 the drive and the lobby (C1, F1) · S6 back of house (F10, F11) · S7 the cage and security (F12, I3) · S8 the casino floor (C2, F13) · S10 out (F15, F16, C4)"],
];

const sectionRows = SECTIONS.map(S => {
  const ids = list => list.filter(x => x.sec === S.id).map(x => x.id).join(", ") || "—";
  const outs = CONNECTORS.filter(c => c.from === S.id);
  return `<tr><td>${S.id}</td><td><b>${esc(S.name)}</b><br><span class="small">${esc(S.what)}</span></td><td>${esc(S.ground)}</td><td class="nw">${S.mins[0]}–${S.mins[1]}</td><td class="nw">${S.route_m}</td><td>${ids(FIGHTS)}</td><td>${ids(CHECKPOINTS)}</td><td>${outs.length ? outs.map(o => esc(o.note)).join("<br>") : "the end (C4)"}</td><td class="nw">${sRow(S.id, "same")}</td></tr>`;
}).join("");
const fightRows = FIGHTS.map(F => `<tr><td>${F.id}</td><td>${F.sec} · ${esc(F.room)} <span class="small">(${fName(F.f)})</span>${F.kind === "waves" ? ` <span class="tag">waves</span>` : ""}</td><td>${F.kind === "waves" ? `kill ${F.killTo}: ${F.waves.map(w => w.n).join(" + ")} (${F.max} at once)<br><span class="small">${F.waves.map((w, k) => `${k + 1}: ${esc(w.from)}`).join("<br>")}<br>then ${esc(F.opens)}</span>` : `${F.start}${F.wave ? ` + ${F.wave} (${F.max} at once)` : ""}`}${F.foes.some(e => e[2] === "c") ? `<br><span class="small">${F.foes.filter(e => e[2] === "c").length} crouched</span>` : ""}</td><td>${esc(F.trigger)}</td><td class="small">${esc(F.note)}</td></tr>`).join("");
const cutRows = CUTS.map(c => `<tr><td>${c.id}</td><td>${c.sec}</td><td>${esc(c.at)}</td><td class="small">${esc(c.shows)} <span class="src${c.src === "scenario" ? "" : " sug"}">${c.src}</span></td></tr>`).join("");
const inspRows = INSPECTS.map(i => `<tr><td>${i.id}</td><td>${i.sec}</td><td><b>${esc(i.name)}</b>${i.req ? ' <span class="tag">needed</span>' : ""}</td><td class="small">${i.what ? esc(i.what) + (i.src === "scenario" ? ' <span class="src">scenario</span>' : "") : ""}${i.sug ? `${i.what ? "<br>" : ""}<i>${esc(i.sug)}</i> <span class="src sug">suggestion</span>` : ""}</td><td class="small">${esc(i.does) || "—"}</td></tr>`).join("");
const travRows = STAIRS.map(s => `<tr><td>stair, ${s.dir}</td><td>${s.sec}</td><td>${s.dir === "up" ? `${fName(s.f)} → ${fName(s.f + 1)}` : `${fName(s.f + 1)} → ${fName(s.f)}`}</td><td class="small">${esc(s.label)}</td></tr>`).join("");

const json = {
  name: "Mission 8: The luxury hotel / casino", drafted: "2026-11-29",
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
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="lane"/></svg>Open floor (the drive, the galleries)</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="room-f"/><path d="M0 .1H2" class="wallx"/></svg>Room, wall</span>
  <span><svg viewBox="0 0 2 1.4"><rect width="2" height="1.4" class="blk"/></svg>Not entered (guest rooms, shops, stores)</span>
  <span><svg viewBox="0 0 2 1.4"><path d="M0 .7H2" class="glass"/></svg>Glass balustrade (seen through)</span>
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

const html = `<title>Hotel Casino Linear Layout</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Text:wght@500;700;800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600&display=swap">
<!-- Generated by Tools/LevelGen/layout_linear_hotel.mjs. Edit the script, not this file. -->
<style>
${STYLE}
.grid1 { display: grid; gap: 16px; }
.wall { stroke: var(--wall); stroke-width: .45; }
${OH_CSS}
</style>

<div class="wrap">
  <header>
    <div class="eyebrow">ProjectBopis · level layout · linear story level · mission 8 · the luxury hotel / casino · act II, chapter 3 · draft 2026-11-29</div>
    <h1>Hotel Casino Linear Layout</h1>
    <p class="lede">Mission 8 from your campaign breakdown: he comes to <b>the hotel's fundraiser</b> to stop an attack, and <b>armed men are already inside</b>. He fights through <b>the hotel wing</b> trying to find The Despot: the lobby, <b>the mezzanine round its atrium</b>, the prefunction and <b>the ballroom</b> where the fundraiser was (C1, F1 to F5), <b>the kitchen</b> and the service stair, <b>the guest floor</b> and the suite he was booked into (F6 to F9), then down through <b>the back of house</b> to <b>the casino's</b> cage and security room (F10 to F12). <b>The casino floor</b> is the escalation, the biggest room in the level, where casino security can't hold it (C2, F13, waves). He finds The Despot in <b>the VIP salon</b> over the floor (F14, C3) and takes him out across the floor, the arcade and <b>the lobby again from the other side</b> (F15, F16, C4). <b>Longest sightline in a section: ${fightSame.toFixed(1)} m</b> (1.2 m-wide line). <b>Gunmen and pickups are rough guides; the layout is what gets built.</b></p>
    <div class="stats">
      <div><b>${mins[0]}–${mins[1]} min</b><span>estimated, first play</span></div>
      <div><b>${routeAll} m</b><span>walked</span></div>
      <div><b>${SECTIONS.length}</b><span>sections</span></div>
      <div><b>3</b><span>floors: ground, function, guest</span></div>
      <div><b>${FIGHTS.length}</b><span>fights, ${waveFights.length} wave encounter</span></div>
      <div><b>${totalFoes}</b><span>gunmen</span></div>
      <div><b>${INSPECTS.length}</b><span>inspects, ${needed} needed</span></div>
      <div><b>${CHECKPOINTS.length}</b><span>checkpoints</span></div>
    </div>
  </header>

  <div class="sheet">
    <div class="sheet-head"><h2>The hotel and the casino</h2><span class="meta">metres from the NW corner (x east, y south) · grid 1.5 m · north up · 5 m a floor · about 100 × 70 m with the drive</span></div>
    ${legend}
    <div class="pad grid1">
      ${FLOORS_SHOWN.map(([f, h, cap]) => `<figure><figcaption>${h} · ${cap}</figcaption>${floorPlan(f)}</figure>`).join("\n      ")}
    </div>
    <div class="pad"><p class="note">The hotel wing is three floors at 5 m (the function floor is tall; the guest floor here is the first of the tower's, the rest are above it and never entered). The lobby is open to the function floor's ceiling, with the mezzanine round its atrium behind glass; the casino floor is double height, with the VIP salon over its north side and a gallery looking down on it. Hatched: open to the floor below.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Through the hotel</h2><span class="meta">the height he's at, along the route walked · sections at the top · fights in red, cutscenes in purple</span></div>
    <div class="pad">
      <figure><figcaption>The height walked</figcaption>${profileSvg}</figure>
      <div class="grid2">
        <div><h3>The order played</h3>${orderList}<p class="note" style="margin-top:8px">${mins[0]}–${mins[1]} min · ${routeAll} m walked · ${FIGHTS.length} fights · ${totalFoes} gunmen</p></div>
        <div class="pad" style="padding:0;align-content:start">
          <p class="note"><b>Enclosed, then open, as the scenario has it.</b> Five sections of corridors, rooms and back of house, none of them over 30 m across, then the casino floor at about 38 × 36 m. The floor is the level's one wave encounter.</p>
          <p class="note"><b>The lobby three times.</b> It's the level's loop (your rule): F1 is fought in it from the front doors; F2 looks down on it from the mezzanine, across the atrium; F16 comes back into it from the arcade on the east side, the other side from F1, with The Despot behind him.</p>
          <p class="note"><b>The casino floor twice.</b> F13 crosses its north half from the security room to the VIP stair; F15 crosses its south half from the stair to the arcade. Each meets the floor from a new side, so it isn't a reverse run.</p>
          <p class="note"><b>Where is he?</b> Three beats tell him: his empty table in the ballroom (I1), the empty suite (I2), and the security room's monitors (I3, needed). Each sends him on.</p>
          <p class="note"><b>Nobody who isn't fighting.</b> The scenario has staff and guests fleeing or sheltering, and casino security trying to hold. As in Missions 2 to 7, they're in the cutscenes only (C1 at the doors, C2 on the floor), and nobody is placed. The overturned tables and the dropped chips say who was there.</p>
        </div>
      </div>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Sections + streaming</h2><span class="meta">one persistent map, sections as tags until streaming is built (as Lvl_01_Slum)</span></div>
    <div class="pad">
      <p class="note"><b>Streaming:</b> ${esc(STREAM_NOTE)} A death reloads from the last checkpoint.</p>
      <div class="tw"><table><tr><th>#</th><th>Section</th><th>Level</th><th>Min</th><th>Route m</th><th>Fights</th><th>Checkpoints</th><th>Ways out</th><th>Longest sightline</th></tr>${sectionRows}</table></div>
      <p class="note"><b>The minutes are Mission 1's rough model:</b> the route walked at ${WALK_MS} m/s (${routeAll} m), ${GUN_S[0]}–${GUN_S[1]} s a gunman, ${INSP_S[0]}–${INSP_S[1]} s an inspect, ${CUT_S[0]}–${CUT_S[1]} s a cutscene, first play, no deaths. S10's minutes include F15 and F16, fought on the casino floor and in the lobby (S8's and S1's areas).</p>
    </div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Stairs</h2><span class="meta">every change of floor, in the order taken</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>From → to</th><th>Stair</th></tr>${travRows}</table></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Fights</h2><span class="meta">${totalFoes} gunmen · never more than 6 up at once · arms ${esc(ARMS)}</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Where</th><th>Gunmen</th><th>Starts on</th><th>Notes</th></tr>${fightRows}</table>
    <p class="note"><b>Rough guides (your call, 2026-11-12):</b> where the gunmen stand, how many and the pickups are starting points. The floors, the rooms and the casino are what gets built.</p></div>
  </div>

${overheardSheet(OVERHEARD)}
  <div class="sheet">
    <div class="sheet-head"><h2>Cutscenes</h2><span class="meta">on a trigger (plan 53) · <span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Fires at</th><th>Shows</th></tr>${cutRows}</table>
    <p class="note">C2 has a checkpoint just before it (CP13). C4 ends the level. C4's arrow is the cars leaving with him; its text is the scenario's provisional bridge to the fish port.</p></div>
  </div>

  <div class="sheet">
    <div class="sheet-head"><h2>Inspects · story beats</h2><span class="meta"><span class="src">scenario</span> = your text · <span class="src sug">suggestion</span> = mine, yours to replace</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Inspect</th><th>What's there</th><th>Does</th></tr>${inspRows}</table></div>
  </div>

  <div class="lists">
    <section>
      <h2>The generator has to learn</h2>
      <ol>
        <li><b>A hotel wing:</b> a double-height lobby with an atrium and a mezzanine behind glass, a function floor (prefunction, ballroom with an airwall), a guest floor (corridor, rooms with connecting doors, a lift lobby, a suite).</li>
        <li><b>Back of house:</b> a banquet kitchen and servery, service corridors and stairs, a laundry, a staff canteen, a receiving dock.</li>
        <li><b>A casino:</b> a double-height floor with slot banks and table pits, the cashiers' cage, a security room, a VIP salon over the floor with a gallery.</li>
        <li><b>An arcade of shops</b> joining the lobby and the casino.</li>
      </ol>
    </section>
    <section>
      <h2>New gameplay it needs</h2>
      <ul>
        <li><b>Shooting down from a gallery</b> through glass (the mezzanine, the VIP gallery): glass that breaks.</li>
        <li><b>Slot machines and tables</b> that break up under fire, and full-height banks that block sight.</li>
        <li><b>Him with The Despot behind him</b> for F15 and F16: following, not a separate escort mission. How much he can be hurt is yours.</li>
      </ul>
      <h3 style="margin-top:12px">Layout calls I made</h3>
      <ul>
        <li>The ballroom first, then the suite, then the casino: three wrong places before the right one.</li>
        <li>The lobby as the loop: from the front, from above, from the east.</li>
        <li>The back of house as the staff's way from the hotel to the casino.</li>
        <li>The blueprint beat (I4) as a plan of the hotel found on a dead attacker, in the VIP salon.</li>
        <li>No live civilians, guests or casino security (as Missions 2 to 7).</li>
      </ul>
    </section>
    <section class="owned">
      <h2>Open — yours to call</h2>
      <ul>
        <li><b>Settled:</b> the level is <code>Lvl_08_Hotel</code> (your call, 2026-11-29: "for all the levels Name them Lvl_01_LevelName").</li>
        <li>Time of day (a fundraiser points to evening), and how he gets in (the front doors here).</li>
        <li>How staff, guests and casino security are shown, and whether security fight beside him, against him or neither.</li>
        <li>Where The Despot is found and how he's got out (the VIP salon and a walk out with him here).</li>
        <li>How the blueprints are recognised: on site (I4) or only afterwards.</li>
        <li>Who arranges the boat, and why he goes along (C4).</li>
        <li>Whether the chief and Salcedo appear in this level.</li>
      </ul>
    </section>
  </div>
  <p class="note">Build data: <code>Design Document/Linear_Hotel_Layout.json</code> (areas by floor, openings, glass, stairs, cover, fights, inspects, cutscenes, checkpoints, the route, measured sightlines). Drawing, JSON and measurements all come from <code>Tools/LevelGen/layout_linear_hotel.mjs</code>.</p>
</div>
`;
fs.writeFileSync(OUT_HTML, html);
console.log("sections:", SECTIONS.map(S => `S${S.id} ${S.route_m}m ${S.mins[0]}-${S.mins[1]}min ${S.id in SIGHT ? SIGHT[S.id].same.len.toFixed(1) : "-"}m`).join(", "));
console.log("secs:", secsAll.map(Math.round), "foes:", totalFoes, " mins:", mins, " route m:", routeAll, " html bytes:", html.length);
