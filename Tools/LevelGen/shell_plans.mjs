// Shell plans for the story levels (2026-11-29). User: "Can you start shells for each level? only rooms, no obstacles, or
// stairs, just the rooms, although pick appropriate texture if you can?"
//   node Tools/LevelGen/shell_plans.mjs [key ...]        -> Saved/Shells/<key>/plan.json (+ preview.html)
//   .\Tools\AnimAuthoring\RunUnreal.ps1 .\Tools\LevelGen\build_shells_ue.py   (makes the maps from the plans)
// Reads each paper layout's JSON (Design Document/Linear_*_Layout.json) and builds only what holds the rooms up:
//   - every area's floor, at its height: the lowest one at a spot is solid down to the level's bottom (so roofs read as
//     buildings, quays as quays), the ones above it 30 cm slabs;
//   - "off" areas (drawn, not played) as plain masses of their height;
//   - "void" areas on the ground sheet as drops, with the water, the road or the pool tiles at the bottom;
//   - every room's walls, 20 cm, split down the middle so each side carries its own room's material, cut where the layout
//     has an opening (a lintel above a door); a roof or ceiling over any room that has no floor above it;
//   - barriers of kind "wall" (they are walls).
// Not built: stairs, cover, gates, fences, shutters, glass balustrades, pickups, gunmen. The player start goes in.
// Everything is cut from one 5 cm raster per sheet and merged into boxes (SM_Cube, min-corner pivot), each tagged with its
// section (S1..Sn) as Lvl_01_Slum is (one map, sections as tags).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const CUBE = "/Game/LevelPrototyping/Meshes/SM_Cube";
const S = n => `/Game/ThirdPerson/Shells/Materials/MI_Shell_${n}`;            // world-mapped on every face
const B = n => `/Game/ThirdPerson/BackAlleys/Materials/MI_BackAlleys_${n}`;    // world-mapped along walls only: walls only
const C = 0.05, T = 0.3, HW = 0.1;      // raster cell, slab thickness, half a wall

// Per level: the map, defaults and rules. A rule is [regex on "id label", {floor, wall, ext, mass, roof, ceil}]; the first
// that matches gives its fields, the level's defaults the rest. floor: the walked surface; wall: a room's inner face; ext:
// its outer face; mass: under raised ground and in "off" blocks; roof: over a room with nothing above; ceil: a room's height
// to its roof when the layout puts nothing over it (default: the level's storey).
const PAINT = ["PaintedWall_Cream", "PaintedWall_Mint", "PaintedWall_SkyBlue", "PaintedWall_Peach", "PaintedWall_White", "PaintedWall_Yellow"].map(B);
const LEVELS = {
  restaurant: { n: 2, map: "Lvl_02_Restaurant", json: "Linear_Restaurant_Layout", storey: 3.5,
    d: { floor: S("Checker"), wall: B("PaintedWall_Cream"), ext: B("PaintedWall_Cream"), mass: S("PlasterGrey"), roof: S("Concrete"), ground: S("Concrete") },
    rules: [
      [/^ST\b|street|lane|EX/i, { floor: S("ConcreteDark") }],
      [/dining|videoke|function hall/i, { floor: S("TileBeige"), wall: B("PaintedWall_Peach") }],
      [/kitchen/i, { floor: S("TileGrey"), wall: S("TileWhite") }],
      [/storage|loading|stash|dry store|paper store|workshop|print shop|shop front|safe room/i, { floor: S("Concrete"), wall: B("CHB_Concrete") }],
      [/office|document|photos|upper hall/i, { floor: S("TileOld"), wall: B("PaintedWall_White") }],
      [/bunk|staff|family|front room|back room/i, { floor: S("Checker"), wall: B("PaintedWall_Mint") }],
      [/plank/i, { floor: S("WoodPlank") }],
    ] },
  construction: { n: 3, map: "Lvl_03_Construction", json: "Linear_Construction_Layout", storey: 3.5,
    d: { floor: S("Concrete"), wall: B("HollowBlocks_World"), ext: B("HollowBlocks_World"), mass: S("Concrete"), roof: S("Concrete"), ground: S("Concrete") },
    rules: [
      [/^ST\b/i, { floor: S("ConcreteDark") }],
      [/meeting|records|foreman|pantry|^CO\b|guard/i, { wall: B("Plywood_World") }],
      [/planks|scaffold/i, { floor: S("WoodPlank") }],
    ] },
  rooftops: { n: 4, map: "Lvl_04_Rooftops", json: "Linear_Rooftops_Layout", storey: 3.0,
    d: { floor: S("Concrete"), wall: B("PaintedWall_Cream"), ext: B("PaintedWall_Peach"), mass: S("PlasterGrey"), roof: S("Concrete"), ground: S("Concrete") },
    rules: [
      [/main road/i, { floor: S("Asphalt") }],
      [/kitchen/i, { floor: S("TileGrey"), wall: S("TileWhite") }],
      [/front room|bedroom|neighbour|family/i, { floor: S("Checker"), wall: B("PaintedWall_Mint") }],
      [/corridor|stair/i, { floor: S("Concrete"), wall: S("PlasterGrey"), ext: S("PlasterGrey") }],
      [/^(XN2|XN5|XIsa)\b/i, { mass: S("PlasterWhite") }],
      [/^(XN|XB|XS|XE|XW|XT|XR)/i, { mass: S("PlasterBeige") }],
    ], kinds: { tin: S("Tin"), plank: S("WoodPlank") } },
  pier: { n: 5, map: "Lvl_05_Pier", json: "Linear_Pier_Layout", storey: 4.5,
    d: { floor: S("ConcreteDark"), wall: S("Tin"), ext: S("Tin"), mass: S("PlasterGrey"), roof: S("Tin"), ground: S("ConcreteDark") },
    rules: [
      [/port road|^G\b/i, { floor: S("Asphalt") }],
      [/^(B\d+|SP|SR|SRe)\b/i, { mass: S("SteelDeck"), floor: S("SteelDeck") }],     // the container stacks
      [/office/i, { floor: S("TileOld"), wall: B("PaintedWall_Cream"), ceil: 3.2 }],
      [/warehouse/i, { floor: S("Concrete"), ceil: 9 }],
      [/shed/i, { floor: S("Concrete"), ceil: 4.5 }],
      [/^(MZ)\b/i, { floor: S("Concrete") }],
      [/^(LD|CWN|CWS)\b/i, { floor: S("Grate") }],
    ], kinds: { plank: S("Grate") } },
  hq: { n: 6, map: "Lvl_06_HQ", json: "Linear_HQ_Layout", storey: 3.8,
    d: { floor: S("TileGrey"), wall: S("PlasterWhite"), ext: S("PlasterGrey"), mass: S("PlasterGrey"), roof: S("Concrete"), ground: S("Concrete") },
    rules: [
      [/street/i, { floor: S("Asphalt") }],
      [/car park|ramp|lift lobby/i, { floor: S("ConcreteDark"), wall: S("PlasterGrey") }],
      [/stair/i, { floor: S("Concrete"), wall: S("PlasterGrey") }],
      [/his office|boardroom|lounge/i, { floor: S("Parquet"), wall: S("PlasterBeige") }],
      [/lobby|reception|foyer|gallery|^COR|^G[NWE]1/i, { floor: S("TileBeige") }],
      [/kitchen|canteen|pantry/i, { floor: S("TileGrey"), wall: S("TileWhite") }],
      [/mail|security|print/i, { floor: S("TileOld") }],
    ] },
  drugden: { n: 7, map: "Lvl_07_DrugDen", json: "Linear_DrugDen_Layout", storey: 3.5,
    d: { floor: S("Checker"), wall: B("PaintedWall_Cream"), ext: B("PaintedWall_SkyBlue"), mass: S("PlasterBeige"), roof: S("Concrete"), ground: S("Concrete") },
    rules: [
      [/the street|^STRe/i, { floor: S("ConcreteDark") }],
      [/kitchen/i, { floor: S("TileGrey"), wall: S("TileWhite") }],
      [/processing|storage|garage/i, { floor: S("Concrete"), wall: B("CHB_Concrete") }],
      [/office|radio|counting|manager/i, { floor: S("TileOld"), wall: B("PaintedWall_White") }],
      [/bunk|bedroom|back rooms|lookout/i, { wall: B("PaintedWall_Mint") }],
      [/balcony|landing|yard|eskinita/i, { floor: S("Concrete") }],
    ] },
  hotel: { n: 8, map: "Lvl_08_Hotel", json: "Linear_Hotel_Layout", storey: 5,
    d: { floor: S("Parquet"), wall: S("PlasterBeige"), ext: S("PlasterWhite"), mass: S("PlasterWhite"), roof: S("Concrete"), ground: S("Concrete") },
    rules: [
      [/drive/i, { floor: S("Asphalt") }],
      [/shops|stores/i, { mass: S("PlasterBeige") }],
      [/lobby|arcade|mezzanine|^MEZ|prefunction|lift lobby|^LNDF/i, { floor: S("TileBeige"), wall: S("PlasterWhite") }],
      [/kitchen|servery|canteen|laundry/i, { floor: S("TileGrey"), wall: S("TileWhite") }],
      [/receiving|cage|security|service|stair hall/i, { floor: S("Concrete"), wall: S("PlasterGrey") }],
      [/casino|VIP|private|bar/i, { floor: S("Parquet"), wall: S("Damask") }],
      [/ballroom/i, { floor: S("Parquet"), wall: S("Damask") }],
      [/guest room|suite|bedroom|corridor/i, { floor: S("Parquet"), wall: S("PlasterBeige") }],
      [/^R2/i, { mass: S("PlasterWhite") }],
    ] },
  fishport: { n: 9, map: "Lvl_09_FishPort", json: "Linear_FishPort_Layout", storey: 5,
    d: { floor: S("ConcreteDark"), wall: S("PlasterGrey"), ext: S("PlasterGrey"), mass: S("PlasterGrey"), roof: S("Tin"), ground: S("ConcreteDark") },
    rules: [
      [/auction hall/i, { floor: S("Concrete"), ceil: 9 }],
      [/cold|brine|ice|packing/i, { floor: S("TileGrey"), wall: S("TileWhite") }],
      [/net shed/i, { floor: S("Concrete"), wall: S("Tin"), ext: S("Tin") }],
      [/office/i, { floor: S("TileOld"), wall: B("PaintedWall_Cream"), ceil: 3.2 }],
      [/sheds|net makers/i, { mass: S("Tin") }],
      [/gallery|^LND1/i, { floor: S("Concrete") }],
      [/dock|gate/i, { floor: S("Concrete") }],
    ] },
  palengke: { n: 11, map: "Lvl_11_Palengke", json: "Linear_Palengke_Layout", storey: 4.5,
    d: { floor: S("Concrete"), wall: S("PlasterGrey"), ext: S("PlasterGrey"), mass: S("PlasterBeige"), roof: S("Tin"), ground: S("ConcreteDark") },
    rules: [
      [/the street|^STREET/i, { floor: S("ConcreteDark") }],
      [/wet section/i, { floor: S("TileGrey"), wall: S("TileWhite"), ceil: 9 }],
      [/storage|^STO/i, { floor: S("Concrete"), wall: B("CHB_Concrete") }],
      [/carinderia/i, { floor: S("TileOld"), wall: B("PaintedWall_Mint") }],
      [/vegetables|dry goods/i, { floor: S("Concrete") }],
      [/houses/i, { mass: S("PlasterWhite") }],
    ] },
  gunworkshop: { n: 12, map: "Lvl_12_GunWorkshop", json: "Linear_GunWorkshop_Layout", storey: 4.5,
    d: { floor: S("Concrete"), wall: B("CHB_Concrete"), ext: B("HollowBlocks_World"), mass: S("PlasterGrey"), roof: S("Tin"), ground: S("ConcreteDark") },
    rules: [
      [/office/i, { floor: S("TileOld"), wall: B("PaintedWall_Cream"), roof: S("Concrete") }],
      [/bunk/i, { floor: S("Checker"), wall: B("PaintedWall_Mint"), roof: S("Concrete") }],
      [/armoury/i, { wall: S("PlasterGrey"), roof: S("Concrete") }],
      [/machine shop/i, { ceil: 9 }],
      [/shed/i, { mass: S("Tin") }],
      [/catwalk/i, { floor: S("Grate") }],
    ] },
  ship: { n: 13, map: "Lvl_13_Ship", json: "Linear_Ship_Layout", storey: 3,
    d: { floor: S("ConcreteDark"), wall: S("PlasterGrey"), ext: S("PlasterGrey"), mass: S("PlasterGrey"), roof: S("Concrete"), ground: S("ConcreteDark") },
    rules: [
      [/road/i, { floor: S("Asphalt") }],
      [/^(DECK|SUP|BOW|STERN|QTR|ENG|STO1|HOLD\d)\b/i, { floor: S("SteelDeck"), wall: S("SteelHull"), ext: S("SteelHull"), mass: S("SteelHull"), roof: S("SteelDeck") }],
      [/warehouse/i, { floor: S("Concrete"), wall: S("Tin"), ext: S("Tin"), roof: S("Tin"), ceil: 7 }],
      [/dock house/i, { floor: S("TileOld"), wall: B("PaintedWall_Cream") }],
      [/sheds|town/i, { mass: S("PlasterBeige") }],
    ] },
  estate: { n: 14, map: "Lvl_14_Estate", json: "Linear_Estate_Layout", storey: 4.5,
    d: { floor: S("Parquet"), wall: S("PlasterBeige"), ext: S("PlasterBeige"), mass: S("PlasterBeige"), roof: S("Concrete"), ground: S("Concrete") },
    rules: [
      [/^ROAD\b|the road$/i, { floor: S("Asphalt") }],
      [/trees|lawn|garden|west walk|^WW\b/i, { floor: S("Grass"), mass: S("Grass") }],
      [/service yard|drive/i, { floor: S("Concrete") }],
      [/terrace|^TERw|court/i, { floor: S("TileBeige") }],
      [/motor pool|cockpit/i, { floor: S("Concrete"), wall: S("PlasterGrey"), ext: S("PlasterGrey") }],
      [/staff|barracks/i, { floor: S("TileOld"), wall: B("PaintedWall_Cream"), ext: S("PlasterGrey") }],
      [/pool house/i, { floor: S("TileBeige"), wall: S("PlasterWhite") }],
      [/kitchen|servants/i, { floor: S("TileGrey"), wall: S("TileWhite") }],
      [/great hall|trophy|dining/i, { floor: S("Parquet"), wall: S("Damask"), ceil: 4.5 }],
      [/gallery|^GALe/i, { floor: S("Parquet") }],
    ], drops: [[/pool/i, { floor: S("TileWhite"), z: -1.6 }]] },
};
LEVELS.fishportescape = { ...LEVELS.fishport, n: 10, map: "Lvl_10_FishPortEscape", json: "Linear_FishPortEscape_Layout" };
LEVELS.estatefinale = { ...LEVELS.estate, n: 15, map: "Lvl_15_EstateFinale", json: "Linear_EstateFinale_Layout" };
const DROPS = [[/harbour|basin|water/i, { floor: S("Water") }], [/road/i, { floor: S("Asphalt") }]];
const OPEN_H = { door1: 2.25, door: 2.25, double: 2.25, "side door": 2.25, "front doors": 2.4, "watertight door": 2.0,
  front: 3.0, roller: 3.0, roll: 3.0, shutter: 3.0, garage: 3.0, wide: 2.6, open: 2.8, arch: 2.8, knock: 2.4, knocked: 2.4, stair: 99 };

function build(key) {
  const L = LEVELS[key], J = JSON.parse(fs.readFileSync(path.join(ROOT, "Design Document", L.json + ".json"), "utf8"));
  const storeyOf = J.storey_m || L.storey;
  // Stairs aren't built (user), but where a stair stands outside every area its footprint would be a hole: it gets flat floor
  // at the stair's foot, first in the list so any area drawn over it wins, and counts as indoor (a roof closes the well above).
  const stairs = (J.stairs || []).map((s, k) => ({ id: `STAIR${k + 1}`, sec: s.sec, f: s.f, kind: "flat", x0: s.r[0], y0: s.r[1], x1: s.r[2], y1: s.r[3],
    h: s.h ?? s.f * storeyOf, label: "stair (not built)", stair: true }));
  const areas = stairs.concat(J.areas).map((a, i) => ({ ...a, i: i + 1, h: a.h ?? a.f * storeyOf }));
  const rule = a => {
    const txt = `${a.id} ${a.label || ""}`;
    const out = { ...L.d, floor: L.kinds?.[a.kind] || (a.kind === "room" ? L.d.floor : L.d.ground) };
    const hit = L.rules.find(([re]) => re.test(txt));
    return hit ? { ...out, ...hit[1] } : out;
  };
  for (const a of areas) a.r = rule(a);
  const sheets = [...new Set(areas.map(a => a.f))].sort((p, q) => p - q);
  // the raster
  const X0 = Math.floor(Math.min(...areas.map(a => a.x0))) - 1, Y0 = Math.floor(Math.min(...areas.map(a => a.y0))) - 1;
  const X1 = Math.ceil(Math.max(...areas.map(a => a.x1))) + 1, Y1 = Math.ceil(Math.max(...areas.map(a => a.y1))) + 1;
  const NX = Math.round((X1 - X0) / C), NY = Math.round((Y1 - Y0) / C), N = NX * NY;
  const ix = x => Math.round((x - X0) / C), iy = y => Math.round((y - Y0) / C);
  const R = {};                         // sheet -> Int16Array of area index (0 none)
  for (const f of sheets) {
    const A = new Int16Array(N);
    for (const a of areas.filter(a => a.f === f)) {
      const i0 = ix(a.x0), i1 = ix(a.x1), j0 = iy(a.y0), j1 = iy(a.y1);
      for (let j = j0; j < j1; j++) A.fill(a.i, j * NX + i0, j * NX + i1);
    }
    R[f] = A;
  }
  const area = k => areas[k - 1];
  const isSurf = a => a && a.kind !== "void";
  const voidZ = a => { const d = (L.drops || []).concat(DROPS).find(([re]) => re.test(`${a.id} ${a.label || ""}`)); return d?.[1].z ?? (a.h < 0 ? a.h : a.h - 1.5); };
  const dropMat = a => { const d = (L.drops || []).concat(DROPS).find(([re]) => re.test(`${a.id} ${a.label || ""}`)); return d?.[1].floor || L.d.ground; };
  const sheetBase = {};
  for (const f of sheets) {
    const cnt = {};
    for (const a of areas.filter(a => a.f === f && a.kind !== "off" && a.kind !== "void")) cnt[a.h] = (cnt[a.h] || 0) + (a.x1 - a.x0) * (a.y1 - a.y0);
    const best = Object.entries(cnt).sort((p, q) => q[1] - p[1])[0];
    sheetBase[f] = best ? +best[0] : f * storeyOf;
  }
  const topOf = a => a.kind === "off" ? (a.f === 0 || a.f === sheets[0] ? a.h : sheetBase[a.f]) : a.h;   // what a room below meets
  // Indoors: rooms; open floor inside a building (a lobby, a gallery, an upper floor's open plan); and "wells", the voids
  // over indoor floor (an atrium, a double-height hall), which carry the space up to the next floor or a roof. The open
  // indoor kinds get a roof and an outer wall where they meet blank ground or an off block, never where they meet open air.
  const base = sheets.includes(0) ? 0 : sheets[0];
  const txtOf = a => `${a.id} ${a.label || ""}`;
  const INDOOR0 = /lobby|^COR|car park|ramp|reception|foyer|covered/i, OUTDOOR = /balcon|terrace|roof|deck|scaffold|walk|yard|court|plank|street|road|quay/i;
  const overlapFrac = (a, b) => Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0)) * Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0)) / ((a.x1 - a.x0) * (a.y1 - a.y0));
  for (const f of sheets) for (const a of areas.filter(a => a.f === f)) {
    if (a.stair) a.in = "open";
    else if (a.kind === "room") a.in = "room";
    else if (a.kind === "off") a.in = "";
    else if (a.kind === "void") a.in = f !== base && areas.some(b => b.f < f && b.in && b.h < a.h - 1 && overlapFrac(a, b) > 0.5) ? "well" : "";
    else if (a.kind === "open" || a.kind === "slab" || a.kind === "tin") a.in = "";
    else if (a.kind === "cov") a.in = "open";
    else a.in = (f === base ? INDOOR0.test(txtOf(a)) : !OUTDOOR.test(txtOf(a))) ? "open" : "";
  }
  // an indoor space's height: the lowest thing over it (a floor, or an off block's base) at least 2.2 m up, else its rule's / the storey
  for (const a of areas.filter(a => a.in)) {
    let c = Infinity;
    for (const b of areas) {
      if (b === a || b.kind === "void" || Math.max(a.x0, b.x0) >= Math.min(a.x1, b.x1) - 0.3 || Math.max(a.y0, b.y0) >= Math.min(a.y1, b.y1) - 0.3) continue;
      const z = b.kind === "off" && b.f !== sheets[0] && b.f !== 0 ? sheetBase[b.f] : b.kind === "off" ? Infinity : b.h;
      if (z >= a.h + 2.2 && z < c) c = z;
    }
    a.ceil = c < Infinity ? c : a.h + (a.r.ceil || storeyOf);
    if (a.r.ceil && a.h + a.r.ceil < a.ceil) a.ceil = a.h + a.r.ceil;
  }
  const lowest = Math.min(...areas.filter(isSurf).map(a => a.h), ...areas.filter(a => a.kind === "void" && a.f === 0).map(voidZ));
  const BOT = Math.round((lowest - T) * 100) / 100;

  const pieces = [];
  const ukey = new Map(), keys = [];
  const kid = k => { if (!ukey.has(k)) { ukey.set(k, keys.length + 1); keys.push(k); } return ukey.get(k); };
  const greedy = (K, emit) => {
    const seen = new Uint8Array(N);
    for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
      const p = j * NX + i, k = K[p];
      if (!k || seen[p]) continue;
      let i1 = i + 1;
      while (i1 < NX && K[j * NX + i1] === k && !seen[j * NX + i1]) i1++;
      let j1 = j + 1;
      grow: while (j1 < NY) { for (let q = i; q < i1; q++) if (K[j1 * NX + q] !== k || seen[j1 * NX + q]) break grow; j1++; }
      for (let jj = j; jj < j1; jj++) seen.fill(1, jj * NX + i, jj * NX + i1);
      emit(k, X0 + i * C, Y0 + j * C, X0 + i1 * C, Y0 + j1 * C);
    }
  };
  const box = (kind, mat, sec, x0, y0, x1, y1, z0, z1) => {
    if (z1 - z0 < 0.01 || x1 - x0 < 0.01 || y1 - y0 < 0.01) return;
    pieces.push({ kind, label: "", asset: CUBE, loc: [+(x0 * 100).toFixed(1), +(y0 * 100).toFixed(1), +(z0 * 100).toFixed(1)], rot: [0, 0, 0],
      scale: [+(x1 - x0).toFixed(4), +(y1 - y0).toFixed(4), +(z1 - z0).toFixed(4)], folder: `Shell/${kind}`, mats: [mat], sec: sec || 0 });
  };

  // 1. Columns: what stands at each spot, across the sheets
  const combo = new Int32Array(N), cmap = new Map(), clist = [];
  const per = sheets.map(f => R[f]);
  for (let p = 0; p < N; p++) {
    let s = "";
    for (let q = 0; q < per.length; q++) if (per[q][p]) s += per[q][p] + ",";
    if (!s) continue;
    let id = cmap.get(s);
    if (!id) { id = clist.length + 1; cmap.set(s, id); clist.push(s.slice(0, -1).split(",").map(Number)); }
    combo[p] = id;
  }
  const spans = clist.map(ids => {
    const as = ids.map(area), out = [];
    const surf = as.filter(a => a.kind !== "void").sort((p, q) => topOf(p) - topOf(q));
    const drop = as.filter(a => a.kind === "void" && a.f === sheets[Math.max(0, sheets.indexOf(0))]).map(a => ({ a, z: voidZ(a) })).sort((p, q) => p.z - q.z)[0];
    let floorTop = BOT;
    if (drop && (!surf.length || drop.z < topOf(surf[0]) - 0.5)) {
      out.push(["Ground", dropMat(drop.a), drop.a.sec, BOT, drop.z]); floorTop = drop.z;
    }
    surf.forEach((a, k) => {
      const solid = k === 0 && floorTop === BOT;
      if (a.kind === "off") {
        const z0 = solid ? BOT : (a.f === sheets[0] || a.f === 0 ? floorTop : sheetBase[a.f] - T);
        if (a.h - z0 <= T + 0.05 && solid) { out.push(["Ground", a.r.floor || L.d.ground, a.sec, z0, Math.max(a.h, z0 + 0.05)]); floorTop = a.h; return; }
        out.push(["Mass", a.r.mass, a.sec, Math.max(z0, floorTop), a.h]); floorTop = a.h; return;
      }
      const top = a.h, z0 = solid ? BOT : Math.max(floorTop, top - T);
      if (solid && top - BOT > T + 0.6) { out.push(["Mass", a.r.mass, a.sec, BOT, top - T]); out.push(["Floors", a.r.floor, a.sec, top - T, top]); }
      else out.push([solid ? "Ground" : "Floors", a.r.floor, a.sec, z0, top]);
      floorTop = top;
    });
    return out;
  });
  let holes = 0;
  for (let p = 0; p < N; p++) if (combo[p] && !spans[combo[p] - 1].length) holes++;
  if (holes) console.log(`  ${key}: ${(holes * C * C).toFixed(1)} m² with no floor under a void`);
  greedy(combo, (k, x0, y0, x1, y1) => { for (const [kind, mat, sec, z0, z1] of spans[k - 1]) box(kind, mat, sec, x0, y0, x1, y1, z0, z1); });

  // 1b. Backdrop: the layout treats blank ground as solid, so blank cells within 8 m of anything become masses a storey
  // taller than the tallest thing near them (rounded to 1 m), so an alley has buildings beside it and nobody walks off.
  {
    const top = new Float32Array(N).fill(-1e9);
    for (let p = 0; p < N; p++) {
      if (!combo[p]) continue;
      let t = -1e9;
      for (const k of clist[combo[p] - 1]) { const a = area(k); t = Math.max(t, a.kind === "room" ? a.ceil : a.kind === "void" ? a.h : topOf(a)); }
      top[p] = t;
    }
    const r = Math.round(8 / C), tmp = new Float32Array(N);
    const maxLine = (src, dst, len, stride, off) => {      // sliding max over a window of 2r+1 (van Herk / Gil-Werman)
      const w = 2 * r + 1, g = new Float32Array(len + w), h = new Float32Array(len + w);
      const at = q => (q - r >= 0 && q - r < len ? src[off + (q - r) * stride] : -1e9);
      for (let q = 0; q < len + w; q++) g[q] = q % w === 0 ? at(q) : Math.max(g[q - 1], at(q));
      for (let q = len + w - 1; q >= 0; q--) h[q] = (q + 1) % w === 0 || q === len + w - 1 ? at(q) : Math.max(h[q + 1], at(q));
      for (let q = 0; q < len; q++) dst[off + q * stride] = Math.max(h[q], g[q + w - 1]);
    };
    for (let j = 0; j < NY; j++) maxLine(top, tmp, NX, 1, j * NX);
    const dil = new Float32Array(N);
    for (let i = 0; i < NX; i++) maxLine(tmp, dil, NY, NX, i);
    const K = new Int32Array(N);
    for (let p = 0; p < N; p++) if (!combo[p] && dil[p] > -1e8) K[p] = kid(`Backdrop|${L.d.mass}|0|${BOT}|${Math.ceil(dil[p] + storeyOf)}`);
    greedy(K, (k, x0, y0, x1, y1) => { const [kind, mat, sec, z0, z1] = keys[k - 1].split("|"); box(kind, mat, +sec, x0, y0, x1, y1, +z0, +z1); });
  }

  // 2. Roofs over rooms with no floor or block at their ceiling
  {
    const K = new Int32Array(N);
    for (const a of areas.filter(a => a.in)) {
      const i0 = ix(a.x0), i1 = ix(a.x1), j0 = iy(a.y0), j1 = iy(a.y1), A = R[a.f];
      for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) {
        const p = j * NX + i;
        if (A[p] !== a.i) continue;
        let covered = false;
        for (const f of sheets) {
          const b = area(R[f][p]);
          if (b && b !== a && (b.kind !== "void" ? Math.abs(topOf(b) - a.ceil) < 0.35 : b.in === "well" && Math.abs(b.h - a.ceil) < 0.35)) { covered = true; break; }
        }
        if (!covered) K[p] = kid(`Roofs|${a.r.roof}|${a.sec}|${a.ceil - T}|${a.ceil}`);
      }
    }
    greedy(K, (k, x0, y0, x1, y1) => { const [kind, mat, sec, z0, z1] = keys[k - 1].split("|"); box(kind, mat, +sec, x0, y0, x1, y1, +z0, +z1); });
  }

  // 3. Walls, per sheet: each side of a room's edge, 10 cm, in its own material; openings cut; "wall" barriers. Then the
  // sheets are merged spot by spot: a room's inner face wins over an outer face from another storey in the same place
  // (the ground floor's outside running up past an upper room's inside would z-fight), first come first served otherwise.
  const CELLS = new Map();
  for (const f of sheets) {
    const A = R[f], M = new Array(N);
    const W = 2;          // cells each side (10 cm)
    for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
      const p = j * NX + i, a = area(A[p]);
      let best = null;
      for (let dj = -W; dj <= W; dj++) for (let di = -W; di <= W; di++) {
        if (!di && !dj) continue;
        const ii = i + di, jj = j + dj;
        if (ii < 0 || jj < 0 || ii >= NX || jj >= NY) continue;
        const bk = A[jj * NX + ii];
        if (bk === A[p]) continue;
        const b = area(bk), lo = Math.min(a ? a.h : 1e9, b ? b.h : 1e9);
        const shut = x => !x || (x.kind === "off" && topOf(x) > lo + 1);   // blank ground or an off block: a building's outside
        if (a && a.kind === "room") { best = { mat: a.glass ? S("Glass") : a.r.wall, z0: a.h, z1: a.ceil - T, sec: a.sec, inner: true }; break; }
        if (a && a.in && shut(b)) { best = { mat: L.d.wall, z0: a.h, z1: a.ceil - T, sec: a.sec, inner: true }; break; }
        if ((b && b.kind === "room") || (b && b.in && shut(a))) {
          // no outer face inside a mass that already stands there: blank ground (the backdrop) or an off block as tall
          if (!combo[p] || (a && a.kind === "off" && topOf(a) >= b.ceil - 0.01 && (a.f === base ? BOT : sheetBase[a.f] - T) <= b.h + 0.01)) continue;
          const c = { mat: b.glass ? S("Glass") : b.r.ext, z0: b.h, z1: b.ceil, sec: b.sec, inner: false };
          if (!best || c.z1 > best.z1) best = c;
        }
      }
      if (best) M[p] = best;
    }
    for (const b of J.barriers.filter(b => b.f === f && b.k === "wall")) {
      const x0 = Math.min(b.a[0], b.b[0]) - HW, x1 = Math.max(b.a[0], b.b[0]) + HW, y0 = Math.min(b.a[1], b.b[1]) - HW, y1 = Math.max(b.a[1], b.b[1]) + HW;
      for (let j = iy(y0); j < iy(y1); j++) for (let i = ix(x0); i < ix(x1); i++) {
        const p = j * NX + i, a = area(A[p]);
        if (M[p] || !a) continue;
        M[p] = { mat: a.kind === "room" ? a.r.wall : L.d.ext, z0: a.h, z1: a.kind === "room" ? a.ceil - T : a.h + Math.min(storeyOf, 3.0), sec: a.sec, inner: true };
      }
    }
    for (const o of J.openings.filter(o => (o.f ?? 0) === f)) {
      const oh = OPEN_H[o.k] ?? 2.25, hor = o.a[1] === o.b[1], ver = o.a[0] === o.b[0];
      if (!hor && !ver) continue;
      const x0 = Math.min(o.a[0], o.b[0]) - (ver ? HW + C : 0), x1 = Math.max(o.a[0], o.b[0]) + (ver ? HW + C : 0);
      const y0 = Math.min(o.a[1], o.b[1]) - (hor ? HW + C : 0), y1 = Math.max(o.a[1], o.b[1]) + (hor ? HW + C : 0);
      for (let j = iy(y0); j < iy(y1); j++) for (let i = ix(x0); i < ix(x1); i++) {
        const p = j * NX + i;
        if (!M[p]) continue;
        const z = M[p].z0 + oh;
        M[p] = z >= M[p].z1 - 0.05 ? null : { ...M[p], z0: Math.max(M[p].z0, z) };
      }
    }
    for (let p = 0; p < N; p++) if (M[p]) (CELLS.get(p) || CELLS.set(p, []).get(p)).push(M[p]);
  }
  const sub = (iv, cut) => {        // [z0, z1] less the union of cut, as pieces
    let out = [iv];
    for (const [c0, c1] of cut) out = out.flatMap(([u0, u1]) => (c1 <= u0 + 0.01 || c0 >= u1 - 0.01) ? [[u0, u1]] : [[u0, c0], [c1, u1]].filter(([v0, v1]) => v1 - v0 > 0.05));
    return out;
  };
  const LAY = [];
  for (const [p, es] of CELLS) {
    const got = [];
    for (const e of es.filter(e => e.inner).concat(es.filter(e => !e.inner)))
      for (const [z0, z1] of sub([e.z0, e.z1], got.map(g => [g.z0, g.z1]))) got.push({ ...e, z0, z1 });
    got.sort((u, v) => u.z0 - v.z0).forEach((g, n) => {
      if (!LAY[n]) LAY[n] = new Int32Array(N);
      LAY[n][p] = kid(`Walls|${g.mat}|${g.sec}|${g.z0.toFixed(2)}|${g.z1.toFixed(2)}`);
    });
  }
  for (const K of LAY) greedy(K, (k, x0, y0, x1, y1) => { const [kind, mat, sec, z0, z1] = keys[k - 1].split("|"); box(kind, mat, +sec, x0, y0, x1, y1, +z0, +z1); });
  const cnt = {};
  pieces.forEach((p, n) => { cnt[p.kind] = (cnt[p.kind] || 0) + 1; p.label = `Shell_${p.kind}_${String(cnt[p.kind]).padStart(4, "0")}`; });
  // the player start
  const st = Array.isArray(J.start) ? { f: 0, x: J.start[0], y: J.start[1] } : J.start;
  const sa = area(R[st.f][iy(st.y) * NX + ix(st.x)]);
  const start = { loc: [st.x * 100, st.y * 100, ((sa ? sa.h : 0) + 1.0) * 100], sec: sa?.sec || 1 };
  const outDir = path.join(ROOT, "Saved", "Shells", key);
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, "plan.json"), JSON.stringify({ map: `/Game/ThirdPerson/${L.map}`, level: L.map, name: J.name, start,
    sections: [...new Set(areas.map(a => a.sec).filter(Boolean))].sort((p, q) => p - q), pieces }, null, 0));
  preview(key, L, J, areas, pieces, X0, Y0, X1, Y1, outDir);
  console.log(`${key.padEnd(15)} ${L.map.padEnd(22)} ${pieces.length} pieces ${JSON.stringify(cnt)} grid ${NX}x${NY} bottom ${BOT}`);
}

// A top-down sketch of the plan, per sheet, for checking before it goes into UE
function preview(key, L, J, areas, pieces, X0, Y0, X1, Y1, outDir) {
  const col = m => { const n = m.split("_").pop(); let h = 0; for (const c of n) h = (h * 31 + c.charCodeAt(0)) % 360; return `hsl(${h} 35% 55%)`; };
  const vb = `${X0} ${Y0} ${X1 - X0} ${Y1 - Y0}`;
  const sheetOf = z => z;   // walls drawn with their bottom height to tell the storeys apart
  const zs = [...new Set(pieces.filter(p => p.kind === "Walls").map(p => Math.round(p.loc[2] / 10) / 10))].sort((p, q) => p - q);
  let html = `<html><body style="background:#1b1b1b;color:#ddd;font:12px sans-serif"><h3>${J.name} — ${L.map}: ${pieces.length} pieces</h3>`;
  const levels = [...new Set(areas.map(a => a.f))].sort((p, q) => p - q);
  for (const f of levels) {
    const fa = areas.filter(a => a.f === f), lo = Math.min(...fa.map(a => a.h)) - 0.5, hi = Math.max(...fa.filter(a => a.kind === "room").map(a => a.ceil), lo + 3);
    html += `<h4>sheet ${f}</h4><svg viewBox="${vb}" style="width:100%;max-width:1400px;background:#111">`;
    for (const p of pieces.filter(p => p.kind !== "Walls")) {
      const top = (p.loc[2] / 100) + p.scale[2];
      if (top < lo - 0.01 || top > hi + 0.01 || p.kind === "Roofs") continue;
      html += `<rect x="${p.loc[0] / 100}" y="${p.loc[1] / 100}" width="${p.scale[0]}" height="${p.scale[1]}" fill="${col(p.mats[0])}" opacity="0.55"/>`;
    }
    for (const p of pieces.filter(p => p.kind === "Walls")) {
      const z0 = p.loc[2] / 100;
      if (!fa.some(a => a.kind === "room" && Math.abs(a.h - z0) < 0.05) && !(z0 > lo && z0 < lo + 3.2)) continue;
      if (!fa.some(a => Math.abs(a.h - z0) < 3.0)) continue;
      html += `<rect x="${p.loc[0] / 100}" y="${p.loc[1] / 100}" width="${p.scale[0]}" height="${p.scale[1]}" fill="${z0 - Math.min(...fa.map(a => a.h)) > 1.5 ? "#888" : "#fff"}"/>`;
    }
    for (const a of fa.filter(a => a.label)) html += `<text x="${(a.x0 + a.x1) / 2}" y="${(a.y0 + a.y1) / 2}" font-size="1.1" fill="#ff8" text-anchor="middle">${a.label}</text>`;
    html += `</svg>`;
  }
  fs.writeFileSync(path.join(outDir, "preview.html"), html + "</body></html>");
}

const want = process.argv.slice(2);
for (const k of want.length ? want : Object.keys(LEVELS).sort((p, q) => LEVELS[p].n - LEVELS[q].n)) build(k);
