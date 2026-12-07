# Mission asset coverage: Missions 4–15

> The piece-by-piece list (Have / Check / Need, per piece and per level) is [Asset_Pieces_List.md](Asset_Pieces_List.md) (2026-12-03).

2026-11-28. This checks Missions 4–15 and the epilogue in
*Project_Bopis_Complete_Mission_Breakdown.txt* (the working draft: 3 acts, 15 missions) against what
is in `Content/` today. It replaces an earlier pass made against the wrong file. It looks at the level
setups only: the narrative may change, but the level types won't.

**How the % works.** Each level is split into what the player walks through and sees, weighted by how
much of the level it is. A part is **covered** when we have the assets for it, or the generator can
build it from boxes with our own materials (walls, slabs, stairs, roofs, the alley kit). A part is a
**gap** when nothing in the packs is honestly that thing. Near misses are counted as gaps, not as
covered: wrong country, wrong era, Japanese or Cyrillic script, or a 16k-tri prop standing in for a
cheap one. You decide the workarounds. The numbers are judgement, accurate to about ±10%. They come
from `Tools/LevelGen/VISUAL_CATALOGUE.md` (all 1,098 pack meshes, rendered) and a sweep of the other
packs.

**What we have, in short.**
- **Buildings and streets:** strong. The AsiaSlum wall kit, the Favela kit, roofs, shutters, gates,
  grilles, jalousies, the alley generator and all its dressing, poles and wires, lamps as
  `BP_Light_*` (fluorescent tubes too), the user's plywood, hollow blocks, posters, signs and
  graffiti.
- **Homes (interiors):** fair. AsiaSlum beds, sofas, toilets, sinks, kitchen props, a CRT TV, fridges
  and curtains, plus Favela mattresses. Several are heavy (10–16k tris).
- **Market and fish:** strong. Philippines_Markets: the stall kit, fish styro boxes, chopping blocks,
  hooks, steel trays, rice sacks, crates (plastic, wood, bottle), monobloc chairs, street food, and
  steel kitchen counters, sinks and fryers.
- **Industrial basics:** roll-up doors and frames, drums, pallets, crates, the Favela pillar and
  slabs, corrugated roofs, chain-link and steel fences.
- **Vehicles:** a box truck, a pickup, a hatchback, a sedan, an SUV, a sports car, the jeepney and
  the tricycle. Kamaz is a Russian truck (wrong place).
- **Guns and ammo:** every weapon pack, plus AmmoSet. These can be display or stock props.
- **Estate pieces:** GatesPack (10 ornate gates and 4 gate columns), Favela podiums, concrete fencing.
- **What we don't have at all:**
  - anything upmarket indoors: corporate offices, hotel suites, function rooms, a casino, a mansion.
    That means no furniture, rugs, chandeliers, panelling, glass partitions, or marble or carpet
    materials;
  - ~~period office furniture~~: covered since 2026-12-04/05 by `QAPoliceStation` (walls, partitions, doors, glazing,
    a stair core, steel desks, chairs, filing, lockers, phones, boards; read from its demo map 2026-12-05, see
    `Tools/LevelGen/VISUAL_CATALOGUE.md`) and the ClaudeMade fax and typewriter; the period PC set is to be bought (2026-12-07);
  - anything for a port: shipping containers, a quay edge, bollards, fenders, cranes, forklifts,
    racking, moored boats;
  - anything for a ship;
  - workshop machinery: lathes, drill presses, benches, vises, tool walls;
  - trees and landscaping (only grass tufts and shrubs);
  - a police patrol car (`QAPoliceStation` has no vehicles: checked 2026-12-05).

## Summary

| # | Level | Covered | Can start now? | Main gaps |
|---|---|---|---|---|
| 04 | Navarro's home, then the rooftop chase | **70%** | Yes | ladders, a skyline backdrop, a cell site, blood decals |
| 05 | Pier warehouses | **45%** | Shell | **shipping containers** (one is opened: a hero prop), quay, racking, forklift |
| 06 | The Despot's headquarters | **35%** | Shell | the affluent layer: lobby and reception, executive suites, polished materials, function hall, cubicles |
| 07 | Drug den / drug operation | **75%** | Yes | hanging plastic sheeting, processing tables, packing props |
| 08 | Luxury hotel / casino | **10%** | No | suites, function rooms, casino floor (tables, slots), hotel corridors |
| 09 | Commercial fish port, part I | **50%** | Shell + fish dressing | quay, moored fishing boats, ice plant, port trucks |
| 10 | Commercial fish port, part II | **50%** | After 09 | the same as 09, plus damage variants (reuses 09's build) |
| 11 | Palengke | **90%** | Yes | none major |
| 12 | Illegal gun workshops | **45%** | Shell | machining and metalworking machinery, benches, tool walls |
| 13 | Dockside / trafficking ship | **25%** | Dockside only | the ship's exterior (exterior only since 2026-12-05; from the planned Container Port pack) |
| 14 | The Criminal's estate, part I | **45%** | Partly | trees and landscaping, the mansion's exterior style |
| 15 | The Criminal's estate, part II | **25%** | Shell only | the mansion's interior: private rooms, offices, the boss arena |
| — | Epilogue: dawn on the hill | **30%** | Partly | a hillside (terrain work), a city skyline seen from it |

- **Ready now (70%+):** 04, 07 and 11.
- **Shell-ready:** for 05, 06, 09, 10, 12 and 14, the layout and buildings can be generated, but they won't
  read as what they are until the gaps are filled.
- **Not worth starting:** 08 and 15 (upmarket interiors), and the ship half of 13. 06 moved to shell-ready on 2026-12-05:
  its offices, meeting rooms, glass partitions, glass front and stair cores are the QAPoliceStation kit; what's left is the
  affluent layer.

Not one of the 12, but noted: **Mission 1 now needs a police patrol car** (found under a tarp), and
nothing in the packs is one. Mission 3 (construction site) is at about 55%: it's missing scaffolding,
a mixer, portalets, a crane mast, formwork and a container.

## Per level

### 04 — Navarro's home, then the rooftop chase (about 70%)
*Redone 2026-11-28: the user made Mission 4 "a rooftop only chase" (the layout is
`Design Document/Linear_Rooftops_Layout.html`). The apartment-complex version was 80%.*
- **Covered:**
  - his floor (corridor, his flat, a neighbour's): AsiaSlum wall kit and furniture, stairs, doors that swing both ways;
  - the houses and their roofs: the slum generator's blocks, AsiaSlum and Megapack roofs, corrugated tin, the concrete parapet;
  - rooftop rooms: hollow block, plywood (`T_Plywood`) and tin, as the generator already builds;
  - roof dressing: water tanks and their steel stand, dish aerials, laundry, plastic chairs and tables, drums, tyres, crates,
    patches, plants;
  - planks over the eskinitas (the plank walkway pieces);
  - the streets below, seen from the edges: the alley and street dressing, parked jeepneys and tricycles.
- **Gaps:**
  - ladders: none in the packs, and three of the level's five are climbed under fire;
  - a skyline backdrop (the city's towers and lights in the concept): MiddleEast's `*_Satir_*` stacks are far too heavy, and
    nothing else fits;
  - a cell site (cabinets and a mast) and a pigeon coop;
  - a steel fire escape and a footbridge that read as Manila: Favela's old stairs and Megapack's `SM_Bridge*` to be checked,
    not assumed;
  - a billboard frame: Megapack's `SM_Billboards_01/02` (Yakohama) to be checked;
  - blood decals for the trail;
  - rain, if the weather is confirmed (a system, not an asset).

### 05 — Pier warehouses (45%)
- **Covered:**
  - warehouse shells, roll-up doors, corrugated roofs, steel framing (generator);
  - pallets, crates, sacks, drums;
  - the box truck;
  - the boss's second warehouse and its survival arena (shell and cover from crates and drums).
- **Gaps:**
  - **shipping containers**: the story needs two, one opened with people inside, so it needs a door
    that opens and an interior. Nothing in the packs.
  - dockside: quay edge, bollards, fenders, water;
  - warehouse racking, forklift;
  - the metal cleaning can Isa rolls: the only can is the MiddleEast paint tin, which has Cyrillic.
  - added by the layout (2026-11-28, `Design Document/Linear_Pier_Layout.html`): containers walkable
    on top, one and two high, along two rows, so the container gap above covers dozens, not two; a
    ladder up a stack (none in the packs, as for 04); chain-link and customs fencing; a reach
    stacker; a mezzanine office on steel posts and wall catwalks (to check against the packs).

### 06 — The Despot's headquarters (35%; 15% before 2026-12-05)
- **Covered:** the building's structure (slabs, stairwells, service areas and back corridors, done the
  plain way), our lights, the SUVs and sedans outside.
- **Gaps:**
  - everything that makes it "affluent corporate and political": executive offices, meeting rooms, a
    lobby and reception, campaign rooms;
  - ~~glass partitions and doors~~, ~~office furniture, conference tables, leather chairs, filing, phones, computers, a
    period PC set~~: covered 2026-12-05 by `QAPoliceStation` (glazed partitions, glass and steel doors, the 3 × 3.3 m
    `SM_Window_A/B` glazing for the front, the `SM_Stairs` core, desks, meeting tables, leather chairs as Lite copies,
    filing, phones); the period PC set is to be bought (2026-12-07). Its look is a plain government office: the executive floor still needs the
    affluent pieces (executive desk, reception desk, panelling, carpet, marble);
  - polished materials (marble, carpet, wood panel): we have no textures for them.
  - added by the layout (2026-11-28, `Design Document/Linear_HQ_Layout.html`): a function hall
    (stage, round tables, a bar), a press room, a canteen kitchen, a security office with CCTV
    monitors, turnstiles, an atrium's glass balustrade, propped fire doors, and a car park with
    three rows of cars, motorbikes, storage cages and a ticket booth. The cars and the structure
    are covered; the rest is part of the gap above.
- **In the level (2026-12-06):** `Lvl_06_HQ` furnished from the QA kit by `Tools/LevelGen/office_hq_ue.py`, in the
  layout's cover spots. Still empty for want of pieces: the cars, the planters, the aquarium, the model, the display case,
  the printers, the partitions, the stage, the fridges, the cages, the turnstiles and the propped fire doors.

### 07 — Drug den / drug operation (75%; 70% before 2026-12-05)
- **Covered:**
  - unremarkable outer structures and back rooms: alley kit, plywood partitions;
  - stained walls: dirt decals;
  - fluorescent lights: `BP_Light_*` tubes;
  - drums; abandoned furniture (AsiaSlum sofas, mattresses, beds);
  - the larger storage space's shell (generator).
- **Gaps:**
  - hanging plastic sheeting: tarps exist, but as covers, not hanging sheets;
  - processing and storage set: work tables, bagged product, scales, packing (none in any pack);
  - ~~office of "the core of the operation"~~: covered 2026-12-05 by `QAPoliceStation` (desks, filing, lockers, radios).
- **Layout (2026-11-29, `Design Document/Linear_DrugDen_Layout.html`):** the eskinita and the street (a jeepney, tricycles, a
  truck, a cart), four knocked-together houses (sofas, mattresses, bunks, a fridge, plywood), a walled yard (a van, a pickup,
  a water tank on a stand, drums, pallets, a table under a tarp), the warehouse (work tables, drums, a generator, stacked
  sacks, racks, a forklift, boxes) and an office over a garage (desks, filing, a radio table, lockers, a safe). The vehicles,
  the houses and the drums are covered; racks, the forklift, office furniture and hanging sheeting are the gaps above.

### 08 — Luxury hotel / casino (10%)
- **Covered:** back-of-house kitchen (Markets steel counters, sinks, fryers), service corridors
  (plain), the car park vehicles.
- **Gaps:**
  - hotel corridors and suites: beds, furniture, carpets, art, lighting;
  - function rooms and the fundraiser: banquet tables, a stage, chairs;
  - the casino floor: gaming tables, slot machines, cashier cage, chandeliers;
  - all the polished materials.
- **Layout (2026-11-29, `Design Document/Linear_Hotel_Layout.html`):** the drive (cars, a limousine), the lobby (columns, a
  reception desk, a fountain, a grand stair), the mezzanine and prefunction (glass balustrades, banners, a bar), the ballroom
  (round tables, a stage, an airwall), the kitchen and the back of house (ranges, steel tables, washers, a canteen, a delivery
  truck, cages, a forklift), the guest floor (beds, wardrobes, a suite with a piano), the casino (slot banks, gaming tables, a
  centre bar, the cage, a monitor wall, safes) and the VIP salon. The kitchen, the back of house and the vehicles are covered;
  everything polished is still the gap above.

### 09 — Commercial fish port, part I (50%)
- **Covered:**
  - warehouses, loading areas and storage buildings: generator, roll-up doors;
  - fish auction spaces: an open hall (generator) dressed with Markets styro boxes, plastic crates,
    trays and hooks;
  - narrow passages: alley kit;
  - trucks: the box truck and pickup;
  - service offices (shells).
- **Gaps:**
  - docks and waterside: quay edge, bollards, fenders, ladders, water;
  - moored fishing boats (bancas and trawlers) to read as a fish port;
  - ice facilities: ice-plant machinery, ice blocks, chutes;
  - office furniture.

- **Layout (2026-11-29, `Design Document/Linear_FishPort_Layout.html`, `Lvl_09_FishPort`):** see the layout's *generator* list for the pieces it needs.

### 10 — Commercial fish port, part II (50%)
- Same as 09: it reverses the same port, with new routes.
- **Extra gaps:** damage variants (burnt or toppled props; rubble exists), the harbour water where
  Navarro falls.
- Once 09 is built, 10 is mostly re-dressing work, not new assets.

- **Layout (2026-11-29, `Design Document/Linear_FishPortEscape_Layout.html`, `Lvl_10_FishPortEscape`):** see the layout's *generator* list for the pieces it needs.

### 11 — Palengke / public market (90%)
- **Covered:**
  - stalls, wet concrete floors, metal shutters, storage rooms, service alleys, covered passages:
    Philippines_Markets is built for this;
  - the escape vehicle: our cars;
  - the safe-location wake-up room: AsiaSlum interior.
- **Gaps:** none major. Wet floors are a material or decal job.

- **Layout (2026-11-29, `Design Document/Linear_Palengke_Layout.html`, `Lvl_11_Palengke`):** see the layout's *generator* list for the pieces it needs.

### 12 — Illegal gun workshops (45%; 40% before 2026-12-05)
- **Covered:**
  - the compound's shell and storage rooms (generator, shutters);
  - finished and unfinished weapons: our gun meshes;
  - ammo: AmmoSet;
  - drums, crates, fluorescent tubes for the harsh light.
- **Gaps:**
  - machining and metalworking: lathes, drill presses, grinders, workbenches, vises, tool walls,
    metal stock, shavings;
  - weapon racks and gun crates (QAPoliceStation's weapon cabinets are a Check);
  - ~~office furniture~~: covered 2026-12-05 by `QAPoliceStation`.

- **Layout (2026-11-29, `Design Document/Linear_GunWorkshop_Layout.html`, `Lvl_12_GunWorkshop`):** see the layout's *generator* list for the pieces it needs.

### 13 — Dockside / trafficking ship (25%)
- **Dockside half (about 50% covered):**
  - dock houses, storage buildings (generator);
  - Isa's sniper overlook: a building;
  - same quay gaps as 05 and 09;
  - containers and cranes, which an industrial dock needs more than a fish port does.
- **Ship half (about 5% covered):**
  - hull, decks, steel corridors, crew quarters, ship stairs, machinery, cargo holds, watertight doors;
  - only crates, sacks and lights carry over.
- **Exterior only (2026-12-05, user):** "for 13, I think we keep the level exterior only, since one of the
  planned packs have a ship". No ship interior gets built. The ship is meant to come from the planned
  Fab pack *Container Port Environment* (Leartes, UE 5.0–5.8, not bought yet). Once it's in, check that its
  deck can be walked on (collision, rails, ways up) and that it can take cover dressing.

- **Layout (2026-11-29, `Design Document/Linear_Ship_Layout.html`, `Lvl_13_Ship`):** see the layout's *generator* list for the pieces it needs.

### 14 — The Criminal's estate, part I (45%)
- **Covered:**
  - the hideout opening scene: AsiaSlum interior;
  - the perimeter and gates (GatesPack is a strong fit);
  - service buildings and staff quarters (plain walls, AsiaSlum interiors);
  - garages with cars (SUV, sedan, sports car);
  - ancillary structures.
- **Gaps:**
  - the grounds: palms, mango and acacia trees, hedges, lawns, garden paths;
  - the wealthy architecture (balustrades, columns, tiled roofs, big windows): the Favela and
    AsiaSlum kits read as slum.

- **Layout (2026-11-29, `Design Document/Linear_Estate_Layout.html`, `Lvl_14_Estate`):** see the layout's *generator* list for the pieces it needs.

### 15 — The Criminal's estate, part II (25%)
- **Covered:**
  - courtyards and ground (generator);
  - room shells;
  - the gates and columns; the Isa sniper beat (outside sightlines).
- **Gaps:**
  - the main building's interior: the private rooms, the offices of "political power", furniture,
    rugs, lighting, a grand stair;
  - the boss arena dressing;
  - the mansion's exterior (same as 14).

- **Layout (2026-11-29, `Design Document/Linear_EstateFinale_Layout.html`, `Lvl_15_EstateFinale`):** see the layout's *generator* list for the pieces it needs.

### Epilogue — dawn on the hill (30%)
- **Covered:** Isa's vehicle (our cars), sky and lighting.
- **Gaps:**
  - the hill: terrain and vegetation;
  - the city at dawn: a skyline backdrop (Yakohama's background buildings are Japanese skyscrapers).

## Shared gaps, ranked by how many levels they unlock

1. **Port and dock kit:** containers (with one that opens), quay edge, bollards, fenders, cranes,
   forklift, racking, moored boats. Used in 05, 09, 10 and 13, plus Mission 3's container. Four
   levels.
2. **Upmarket interiors** (corporate, hotel and casino, mansion), with their materials. Used in 06, 08
   and 15. Those three are at 10–25% without it.
3. **Period office furniture:** desks, filing, typewriters, phones, computers. Used in 05, 06, 07, 09,
   12, 14 and 15, plus Mission 3's site office. **Mostly covered since 2026-12-04** (demo map read and generator kit
   `Tools/LevelGen/kit/qa_office.py` 2026-12-05) by `QAPoliceStation` (walls,
   partitions, doors, steel desks, chairs, filing, phones, boards) plus the ClaudeMade fax; the PC set is to be bought (2026-12-07).
   Still open: a drop-ceiling tile grid, a timber desk, a reception desk, a calendar and an answering
   machine (see `Asset_Pieces_List.md`). Cubicle partitions are done (ClaudeMade `Cubicle/`, 2026-12-06).
4. **Ship kit:** 13. Exterior only since 2026-12-05; the hull should come from the Container Port pack.
5. **Trees, landscaping and a mansion exterior:** 14, 15 and the epilogue.
6. **Workshop machinery:** 12.
7. **Fish-port specifics** (fishing boats, ice plant): 09 and 10.
8. **Small items:**
   - a police patrol car (01, and maybe the police response in 04 and 06); not in `QAPoliceStation`;
   - hanging plastic sheeting and processing props (07);
   - a cleaning can (05);
   - blood decals (04, then everywhere);
   - cheaper home furniture (04, 07).

Not counted here: characters (captives, residents, staff, guests, police, the suited representative)
and cutscene-only sets.
