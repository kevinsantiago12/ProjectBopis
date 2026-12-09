# Asset pieces list: Missions 2–15

2026-12-03. User: "can you make a detailed pieces we need for assets?"

This is the shopping and modelling list behind the shells (`Lvl_02_Restaurant` to `Lvl_15_EstateFinale`).
It turns the paper layouts' *generator has to learn* lists, the shells' room labels and
`Mission_Asset_Coverage.md` (which says how much of each level is covered) into single pieces.
Each piece is marked as one of these:

- **Have**: a pack piece we already use or have checked (named).
- **Check**: a pack piece that might do. Look at it before buying or modelling.
- **Need**: nothing in the packs is honestly this piece. Buy it or model it.
- **Done**: we've made it ourselves (ClaudeMade, Tripo), named.
- **Out**: no longer needed (a scope cut, dated).

**Used in** gives mission numbers. A piece used by more missions comes first in each table. The sizes are
real-world sizes to model to. The triangle counts are a suggested guide for the Xbox 360 / Max Payne 3 look on a
GTX 1650, not a decided budget. Rough guide:
- small prop: under 1k triangles;
- furniture: 1–3k;
- vehicle or hero piece: 5–15k.

Period: everything is **2002 Philippines**. That means CRT monitors, beige PCs, landline phones,
fax machines, window-type air conditioners and fluorescent tubes. No flat screens, LEDs or smartphones.

Characters, weapons and cutscene-only sets are not in this list.

---

## Part A — The kit that replaces the shell boxes (all levels)

The shells are scaled boxes. These are the pieces that turn them into buildings, sorted by what is built
from them. All of them should use the shells' grid (whole and half metres) so they can be swapped in piece by piece.

### A1. Walls and openings

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Plastered house wall, plain, door hole, window hole, wide window | 2, 3, 4, 7, 11, 14 | **Have** | AsiaSlum `SM_HouseWall*` / `SM_HouseWindow_A/B`, `SM_HouseWallDoorFrmae_A_001/002`; Favela `SM_Wall_*`, `SM_WallDoor_01/02` |
| Hollow-block wall, plywood wall, tin wall | 2, 3, 4, 7, 9, 12 | **Have** | our `MI_BackAlleys_HollowBlocks(_World)`, `T_Plywood`, corrugated sheets |
| Shop front: 3 m and 6 m openings with roll-up frame | 2, 5, 7, 9, 11, 12 | **Have** | AsiaSlum `SM_RollupDoorFrame_A_001/002` |
| Concrete frame: square column 0.4 × 0.4 m, beam, slab edge | 3, 5, 6, 8, 9, 12 | **Have** | settled 2026-12-05: offices use QAPoliceStation `SM_ColumnA/B/C`; the site's bare frame is boxes from the generator in exposed concrete (that texture is the A6 Need). Favela `SM_Wall_Column_*` are thin posts, not frame columns |
| Corrugated steel cladding panel (vertical) + girts | 5, 9, 10, 12, 13 | **Need** | warehouse walls, 1 × 6 m panels; the roof sheets are horizontal |
| Steel portal frame: column (I-section), rafter, knee brace | 5, 9, 10, 12, 13 | **Need** | 6 m bays, 6–9 m eaves, so warehouses read as steel sheds |
| Office wall: plastered, skirting, with door hole and with glazed top | 3, 6, 8 | **Have** | QAPoliceStation `SM_Wall_3m/_6m`, `_door`, `_MainDoor`, `SM_WallWindowInnerA/B_3m/_6m` (glazed top), `SM_Plinth_*`, `SM_Skirting_*`, corners, `SM_ColumnA-C`. 3 and 6 m modules, not 1 m. Was: 3 m storey, 1 m modules |
| Glass partition: framed (aluminium), 1 m modules, door module | 6, 8 | **Have** | settled 2026-12-05: QAPoliceStation `SM_WindowInnerA/B_3m/_6m` + `_Glass`, `SM_WindowColumn`, black frames. Breaking is a glass effect (a shatter swap and decals), not a new mesh |
| Curtain wall / storefront glazing, 1.5 m modules, 3–4.5 m tall | 6, 8 | **Have** | settled 2026-12-05: QAPoliceStation `SM_Window_A/_B` + `SM_Window_Glass`, `SM_WindowColumn` between, 3 × 3.3 m floor-to-floor modules stacked a storey at a time |
| Wood panel wall (dado + panel), cornice | 6, 8, 15 | **Need** | boardroom, executive office, VIP salon, study, library |
| Mansion wall: smooth render, plinth, cornice, pilaster | 14, 15 | **Need** | the estate's exterior. The AsiaSlum and Favela kits read as slum. |
| Ship's steel bulkhead: plain, with door, with porthole; frame ribs | 13 | **Need** | painted steel plate with weld seams, 2.2 m to the deckhead |
| Compound / perimeter wall, 2.4–3 m, with coping | 7, 12, 14, 15 | **Have** | hollow block + cap (Mission 1's), Megapack concrete fencing |
| Airwall (ballroom divider), folding panels | 8 | **Need** | 1.2 m panels, 4 m tall |

### A2. Doors

| Piece | Used in | Status | Notes |
|---|---|---|---|
| House door, 0.9 × 2.1 m: plain, glazed, louvred | 2, 3, 4, 7, 11, 14 | **Have** | AsiaSlum `SM_HouseDoor_A_*`, `B_001..003`; Favela `SM_Door_01/_Blue/_Green` |
| Wooden house door: panel, flush with louvre vent, plank on Z brace | 1, 2, 3, 4, 7, 11, 14 | **Done** | ClaudeMade `SM_Door_Wood_Panel`, `_FlushVent`, `_Plank` (103.8 × 213.7 cm, the S4 jamb), swinging as `BP_SwingDoor_CM_Wood_*` |
| Steel back door with barred top | 2, 5, 7, 9, 11, 12 | **Have** | Favela `SM_Metal_Door_01` |
| Roll-up shutter, 1.9 m and 5.5 m | 2, 5, 7, 9, 11, 12 | **Have** | AsiaSlum `SM_RollupDoor_A_001/002` |
| Steel gate (yard / street), sliding or swing | 5, 7, 12, 14 | **Have** | GatesPack (10 ornate, estate), Mission 1's steel gate |
| Steel fire door with push bar, 1 × 2.1 m, single and double | 6, 8 | **Have** | settled 2026-12-05: QAPoliceStation `SM_DoorSteel_*` (`BP_DoorSteel`). A push bar is a small add-on to model if wanted |
| Office door: flush timber with vision panel, frame and closer | 3, 6, 8 | **Have** | QAPoliceStation `SM_Door_*` (`BP_Door`), dark flush door |
| Glass door, frameless or aluminium, single and double | 6, 8 | **Have** | QAPoliceStation `SM_MainDoor_*` (`BP_MainDoor`, `_DoorA`), black-framed glass. Was: lobbies, meeting rooms |
| Hotel room door with number plate and peephole | 8 | **Need** | connecting door variant |
| Grand double door, carved timber, 1.8 × 2.7 m | 8, 15 | **Need** | ballroom, great hall, master suite |
| Kitchen swing door (porthole, kick plate), double | 2, 8 | **Need** | banquet kitchen, restaurant kitchen |
| Cold-room door (insulated, strap hinges, lever latch) | 9, 10 | **Need** | cold room, cold storage, ice store |
| Watertight door (oval, dogs, wheel) and hatch | 13 | **Need** | |
| Cashier cage door (bars and counter hatch) | 8 | **Need** | |
| Container doors (pair, locking bars) | 3, 5, 13 | **Need** | one opens with people inside (Mission 5, C2) |
| Plywood door, crude, on strap hinges | 3, 7 | **Need** | settled 2026-12-05: nothing crude enough in the packs. Mission 3's office door is broken through by the enemy, so it needs a broken state |

### A3. Windows

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Casement windows, jalousies, window grilles | 2, 4, 7, 11, 14 | **Have** | AsiaSlum `SM_Window_A/B_*`, jalousies (both faces), `SM_SecurityWinodw_A_001` |
| Office window: aluminium sliding, 1.2–2.4 m, tinted | 3, 6, 9, 12 | **Have** | settled 2026-12-05: QAPoliceStation `SM_WindowInnerB_3m/_6m` has a centre divider and reads as a two-pane slider; give it an aluminium material instance (our own copy). The fixed `SM_Window_A/B` stay for glass fronts |
| Glass office front onto a floor (gallery, auction office) | 9, 12 | **Have** | settled 2026-12-05: QAPoliceStation `SM_WallWindowInnerB_3m/_6m` (glazed from a 1.0 m sill) with `SM_WindowInnerB_*` + `_Glass`. Auctioneers' office over the hall, foreman's office over the machine shop |
| Mansion window: tall, timber, with capiz shell panes, sliding | 14, 15 | **Need** | capiz windows read as wealthy Filipino at once |
| Porthole, deckhouse window | 13 | **Need** | |
| Steel louvre vent, industrial | 5, 9, 12 | **Have** | settled 2026-12-05: AsiaSlum `SM_DecoStreet_A_009`, a louvred steel panel in a frame (rendered), scaled to the opening |

### A4. Stairs, ladders, rails

The shells have no stairs. Every level needs these to reach its upper floors.

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Concrete flight, 1.2–1.8 m wide, with half landing | 2, 3, 4, 6, 7, 8, 11, 14, 15 | **Have** | AsiaSlum `SM_Stair_A_001/002`, Favela `SM_Old_Stair_01/02`; `TRAP_Stair3` steep-flight setup (Mission 1). Offices: QAPoliceStation `SM_Stairs` (a 6 × 2.8 m dog-leg core rising 3.3 m, 219 tris) + `_walls`, chrome `_rails_A-D` (2.5–2.8k tris each), `_balustrade` |
| Pipe handrail and balcony rail | all | **Have** | AsiaSlum `SM_StairRail_A/B/C_*`, `SM_Rail_A_001`; Favela `SM_MetalRail_01/02` |
| House banister: steel bars, wooden handrail, newels | 1 (S4), any house stair | **Done** | ClaudeMade `SM_Banister_Slope_6/_3/_2`, `_Level_1m/_0_5m`, `_Post`, sized to S4's stairs, 0.90 m on stair and landing, joined by mitre. On all three S4 stairs. Repaint by material |
| Steel pipe rail (warehouse): 42 mm handrail, mid rail, toe board, posts | 1 (S5 bodega), warehouses | **Done** | ClaudeMade `SM_PipeRail_KitFlight`, `_KitFlightHead` (fitted to the bodega's kit flights), `_Level_2m/_1m/_0_5m`, `_Post`, grey steel, 0.90 m. On the bodega stair and mezzanine edge |
| Steel ladder, wall-fixed, 0.45 m wide, any height, with cage option | 3, 4, 5, 9, 10, 13 | **Done** | ClaudeMade `SteelKit/`: `SM_SteelLadder_1m`, `_0_5m`, `_Top`, `_Cage`. Was in no pack. Climbed under fire in 4, up a stack in 5, on the scaffold in 3. Needs the climbing system too. |
| Steel stair: stringers, open grating treads, rails | 2, 5, 7, 9, 12 | **Done** | ClaudeMade `SM_SteelStair_1m`, `_2m`, `_3m` (rise). Ramp collision. | outside stairs, mezzanines, catwalk access |
| Steel catwalk: grating deck, toe board, 1 m rail | 5, 9, 12 | **Done** | ClaudeMade `SM_SteelCatwalk_3m`, `_3m_OneRail`, `_1m`, `_1m_OneRail`, `_1m_End`, `_Corner`, `_Post`. | 1 m wide, 3 m modules |
| Steel fire escape (zig-zag), Manila style | 2, 4 | **Need** | settled 2026-12-05: AsiaSlum `Prefab_Merge_*_Satir_*` is the right zig-zag shape but 0.2–0.3M tris. Model one from the SteelKit stair, landing and rail pieces |
| Timber stair, steep, open risers | 3, 7 | **Have** | Favela `SM_Stair_01` (6.3k tris: heavy) |
| Grand stair: marble, curved or split, carved balustrade | 8, 15 | **Need** | the hotel lobby, the great hall. Hero piece |
| Ship's ladder-stair (steep, 60°), with handrails | 13 | **Done** | ClaudeMade `SM_SteelStair_Ship`, 2.5 m. Step collision, too steep for a ramp. | |
| Glass balustrade (stainless posts + glass panel), 1.1 m | 6, 8 | **Need** | atrium, mezzanine, VIP gallery. Breakable |
| Turned baluster balustrade (concrete, mansion) | 14, 15 | **Need** | terraces, gallery, pool terrace. Very common on PH big houses |
| Ramp, concrete, with kerb | 3, 6 | **Have** | box + kerb stone (`SM_MainBorder_04` / AsiaSlum trim) |

### A5. Floors, ceilings, roofs

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Concrete slab, roof parapet, pipe rail | all | **Have** | the shells' slabs, parapets from the generator |
| Corrugated tin roof (sheets, ridge), plank frame | 2, 4, 5, 7, 9, 11, 12 | **Have** | AsiaSlum / Favela corrugated sheets, awnings |
| Drop ceiling, 0.6 m tiles with grid, plus troffer cut-outs | 3, 6, 8, 9, 12 | **Need** | QAPoliceStation `SM_Ceiling_3m/_6m` are plain plaster panels, not a tile grid. Was: office and back-of-house ceilings |
| Coffered or plaster cornice ceiling, ceiling rose | 8, 15 | **Need** | ballroom, great hall, suite |
| Clay tile roof (Spanish tile), ridge and hip | 14, 15 | **Need** | the mansion's roof |
| Ship deck plate, hatch covers, coaming | 13 | **Need** | |
| Steel grating floor panel | 5, 12, 13 | **Done** | ClaudeMade `SM_GratingPanel_1x1`. | catwalks, engine room |
| Tarp roof over a lean-to | 2, 7 | **Have** | tarps (street dressing) |

### A6. Materials (textures)

The shells already have concrete, asphalt, checker vinyl, planks, parquet, three tiles, old tile, three plasters,
damask, grate, steel, tin, grass and water (`/Game/ThirdPerson/Shells/Materials/`). These are still missing:

| Material | Used in | Status | Notes |
|---|---|---|---|
| **Terrazzo** (grey and cream, brass strips) | 3, 6, 8, 11, 14 | **Need** | the floor of 2002 PH offices, schools, markets and stairs. High value |
| Marble (cream, black, white) | 6, 8, 15 | **Need** | lobby, casino, great hall |
| Carpet (office grey; hotel patterned; casino patterned) | 6, 8 | **Need** | casino carpet has to be loud |
| Wood panel / veneer | 6, 8, 15 | **Need** | |
| Real corrugated steel (normal map, rust variant) | 5, 9, 10, 12, 13 | **Need** | the current tin is a tinted texture |
| Painted steel plate with weld seams, rust streaks | 13 | **Need** | the current steel deck is a tinted texture |
| Exposed concrete with form-tie holes and stains | 3 | **Need** | the construction site's bare frame |
| Wet concrete (puddle mask) | 9, 10, 11 | **Need** | can be a material layer on the concrete we have |
| Hedge (leaf cards), garden soil, gravel path | 14, 15 | **Need** | |
| Pool tile (blue mosaic) | 14 | **Have** | in the shells (tile tinted). A real mosaic texture would be better. |

### A7. Light fittings

The fittings all go in as `BP_Light_*` Blueprints, per the standing rule. Each new fitting below becomes one.

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Bulb, fluorescent tube, cobra street lamp | all | **Have** | `BP_Light_*` |
| Recessed troffer, 0.6 × 1.2 m, 2–4 tubes | 3, 6, 8, 9, 12 | **Have** | settled 2026-12-05: QAPoliceStation `SM_CeilingLampA/_B` (`BP_CeilingLamp`), surface strip fittings, right for flat ceilings. A true recessed troffer comes with the drop ceiling (A5, Need). Needs our fill point light |
| High-bay industrial lamp (sodium/mercury) | 5, 9, 10, 12, 13 | **Need** | warehouses, the machine shop |
| Floodlight on a pole / mast | 5, 9, 10, 13, 14 | **Need** | port yards and the estate at night |
| Chandelier (crystal), wall sconce | 8, 15 | **Need** | ballroom, casino, great hall |
| Bulkhead light (caged, ship) | 13 | **Need** | |
| Garden lamp post, bollard light | 14, 15 | **Need** | |

---

## Part B — Props by kind of place

### B1. Port and dock (Missions 5, 9, 10, 13; Mission 3's container)

This family unlocks the most levels.

| Piece | Used in | Status | Notes |
|---|---|---|---|
| **Shipping container 20 ft and 40 ft**, closed, stackable, walkable top | 3, 5, 13 | **Need** | dozens in 5. 4–6 colours, rust and dent variants, corner castings. Cheap: ~1–2k tris |
| Container, openable, with interior | 5 | **Need** | hero piece for C2 (people inside) |
| Container on a chassis (trailer) | 5, 13 | **Need** | |
| Quay edge: concrete cope, rubber fender, steel edge angle | 5, 9, 10, 13 | **Need** | in 5–10 m modules, quay 1 m over the water |
| Bollard (single, double) | 5, 9, 10, 13 | **Need** | |
| Quay ladder (into the water) | 5, 9, 10 | **Done** | the ClaudeMade steel ladder sections | same as the steel ladder (A4) |
| Mooring rope (coiled, and run to a bollard) | 5, 9, 10, 13 | **Need** | |
| Net piles, floats, buoys | 9, 10 | **Need** | |
| **Moored fishing boats**: banca (outrigger), commercial trawler / basnig | 9, 10 | **Need** | full-height cover in the water. Burning variant in 10 |
| Forklift | 5, 7, 8, 9, 10 | **Need** | toppled variant in 10 |
| Reach stacker | 5 | **Need** | big hero vehicle |
| Prime mover (truck tractor) | 5 | **Need** | |
| Reefer truck (refrigerated box) | 9, 10 | **Need** | settled 2026-12-05: no vehicle pack has one. Our `SM_Truck_Box` with a modelled reefer unit on the box front would do |
| Fuel tanker truck, fuel tanks, pumps | 10 | **Need** | the fuel depot |
| Pallet racking (uprights, beams), with stock on it | 5, 7, 9 | **Need** | rows that block sight. 2.7 m bays |
| Crane leg (ship-to-shore or gantry), crane mast | 3, 13 | **Need** | a leg is enough, the rest off-screen |
| Site cabins (portacabin, steel) | 5, 13 | **Need** | |
| Chain-link fence, gate, customs fence | 5, 13 | **Have** | settled 2026-12-05: Favela `SM_Metal_Fence_01/02`, 2.1 m chain-link panels on posts; gates from GatesPack or Mission 1's steel gate. The customs fence is the same panels, taller. No barbed wire (military) |
| Pallets, crates, sacks, drums | all port | **Have** | Markets, Favela, AsiaSlum |

### B2. Fish and ice (Missions 9, 10, 11)

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Polystyrene fish boxes, plastic crates, tubs, trays, hooks | 9, 10, 11 | **Have** | Philippines_Markets. Stacks need to break |
| Large plastic fish tubs (bañera), blue | 9, 10 | **Have** | settled 2026-12-05: Philippines_Markets `SM_PlasticBox_01` is a rectangular plastic tub (rendered): scale it up about 1.6× and tint it blue (the pack's materials take a tint) |
| Ice blocks (whole, broken), crushed ice | 9, 10, 11 | **Need** | |
| Ice crusher, chute, ice store bins | 9, 10 | **Need** | the ice plant |
| Weigh station: platform scale, hanging scale | 9 | **Need** | |
| Brine tanks | 9 | **Need** | |
| Packing tables, strapping machine | 9 | **Need** | |
| Fish on the floor, scattered | 9, 10 | **Need** | settled 2026-12-05: the Markets pack has no fish, only fishballs on skewers |
| Damage states: burnt truck, fallen box stacks, crates knocked down | 10 | **Need** | mostly variants of B1 and B2 pieces |

### B3. Office, 2002 (Missions 3, 5, 6, 7, 9, 12, 14, 15)

Shared by nearly every level. Needed early.

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Steel desk and timber desk, office chair (swivel), visitor chair | 3, 5, 6, 7, 9, 12, 15 | **Have** | QAPoliceStation steel desks `SM_Desk`/`_B`, `SM_SteelTankerDesk`/`_C`/`_D` (`BP_SteelTankerDesk_A-C`, drawers open), swivel `SM_ChairOffice` / `_Green` (green vinyl, very government), visitor `SM_Chair`/`_A`. Timber desk still Need. Was: one basketball-court desk exists |
| Filing cabinet (4-drawer steel), steel cupboard, lockers | 3, 5, 6, 7, 9, 12 | **Have** | QAPoliceStation `SM_FileCabinetA-E` (+ `_A_Yellow`; `BP_FileCabinet*` with drawers), `SM_Cabinet`, `SM_LockerRoom*` + `SM_LockerRoomBench`, `SM_Rack` (steel shelving), `SM_StorageBox` |
| CRT monitor, beige PC tower, keyboard, ball mouse | 3, 6, 7, 8, 9, 12 | **Need** | to buy (2026-12-07, "remove the pc set from the project, I will buy an actual asset for that"): our Tripo and ClaudeMade versions were deleted, and `Lvl_06_HQ`'s desks were cleared of them. QAPoliceStation has only flat LCDs (`SM_PC`, `SM_PC1`), a modern laptop and a slim keyboard: wrong era. `SM_ComputerMouse`, `SM_Mousepad` usable. The CRT TV exists (AsiaSlum); a monitor is different |
| Landline phone, fax machine, answering machine | 3, 6, 7 | **Have** | phones: QAPoliceStation `SM_Phone`, `_A-C`; use the `SM_Phone*_Lite` copies (2.6k tris, not 8.1k) in `/Game/ThirdPerson/Props/ClaudeMade/Reduced/QAPoliceStation/`. Fax: ClaudeMade `SM_FaxMachine` (2026-12-05, `ClaudeMade/OfficeTech/`, thermal-paper fax with handset, 2k tris). Answering machine still Need. Was: Mission 3's answering machine is a voicemail inspect (hero) |
| Typewriter | 6, 12 | **Done** | ClaudeMade `SM_Typewriter` (2026-12-05, `ClaudeMade/OfficeTech/`): manual, olive painted steel (`MI_CM_Painted_Olive`, Metal surface), chrome key stems and carriage, A4 sheet in the platen, 2.8k tris |
| Paper: stacks, binders, folders, blueprints on the wall, plan table | 3, 6, 9 | **Have** | QAPoliceStation `SM_StackPapers`/`_A`, `SM_Papers`, `SM_RingBinder*`, `SM_Folder*`, `SM_Document`, trays, pens (not `SM_CaseFile`: printed "U.S. Marshal"). Blueprints and plan table still Need |
| Safe (floor safe, wall safe) | 2, 5, 7, 8 | **Need** | |
| Handheld radios in a charger bank | 7 | **Have** | settled 2026-12-05: QAPoliceStation `SM_RadioSets` (`_Lite`, 2k tris), `SM_WalkieTalkie` |
| Radio table: base-station radio, CB set | 7 | **Need** | settled 2026-12-05: no base station in the packs |
| Wall clock, calendar, whiteboard, cork board | 3, 6, 7, 9, 12 | **Have** | QAPoliceStation `SM_Clock`/`B` (`BP_Clock`, moving hands), `SM_InformationBoard_01-08` (cork, white, on stands; `_01_Lite` 2.5k and `_05_Lite` 2.2k tris). Calendar still Need |
| Water dispenser (5-gallon bottle) | 3, 6, 9, 12 | **Have** | QAPoliceStation `SM_WaterCooler` (`BP_WaterCooler`) + `SM_Water`, `SM_Bottle*` 5-gallon bottles. Not `SM_WaterCoolerModern`. Was: very PH |
| Window air conditioner | 3, 6, 7, 9, 12 | **Have** | settled 2026-12-05: MiddleEast `SM_Windows_04`, a window-type AC in a timber frame (rendered), already in the alley dressing |
| Electric fan (stand, desk, wall) | most | **Have** | stand fan: QAPoliceStation `BP_Fan` (`SM_FanStand/Head/Blades`, chrome cage; `SM_FanHead_Lite` 2.8k tris). Desk and wall fans still Check. Was: AsiaSlum `SM_Fan_A_001/002` is a ceiling fan only |

### Pack check: QAPoliceStation (2026-12-04)

User: "I added QA Police Office asset, check that and see what you can use for the office environment".
`/Game/QAPoliceStation/`: 5 maps (`OA_PoliceStation_Demo`, `QA_Holding_Cells_A/B`, `QA_PoliceStation_Moduls/_Props`),
about 470 meshes, 60 Blueprints (doors, drawers, lamps, clock, fan), a modular wall/window/door kit in 3 and 6 m.
Checked from the assets' own thumbnails, not in the editor. The rows above now name the pieces it covers.

- **Use:** the modular office walls, glazed inner partitions, doors, blinds (horizontal and vertical, open, closed and
  broken), steel and tanker desks, green vinyl swivel chairs, filing cabinets, lockers, steel shelving, the water cooler
  with 5-gallon bottles, desk phones, stand fan, wall clocks, cork and white boards, coat racks, desk lamps, binders, folders,
  paper stacks, trash bins, fire safety pieces, ceiling vents and speakers, wall switches and sockets (US type, same as the
  Philippines). Holding cells, cell doors, prison bed, steel toilet and the weapon locker shelving suit a precinct or a jail.
- **Don't use (wrong country):** `SM_Flag_USA`, `SM_Banner_Flag`, `SM_Flag`, `SM_BannerA-E` ("To protect and to serve"),
  `SM_BoxBigA-C` / `SM_BoxBigOpenA` (City of Los Angeles print), `SM_CapSheriff*`, `SM_PoliceBadge*` (US badges),
  `SM_Map` and `SM_InformationBoard_04` (US maps), `SM_Nameplate*` with "Sheriff"-style titles. `SM_CapPolice` says POLICE:
  fine only if it reads as PNP.
- **Don't use (wrong era):** `SM_Laptop`/`Close`, `SM_PC`/`SM_PC1` (flat LCD), `SM_TV`, `SM_TV_for_wal` (flat screens),
  `SM_WaterCoolerModern`, slim `SM_Keyboard`, takeaway cups (`SM_BigCupCoffee`, `SM_CoffeeToGo`), `SM_SportsWaterBottle`.
- **Ask first:** `SM_CriminalPhoto_01-11`, `SM_Poster`, `SM_Children_sDrawing`: photos of people and printed art.
- **Weight:** the leather armchairs (17k triangles), sofa (12k), each desk phone (8k, most of it the coiled cord), the first cork
  board (10k), the radio bank, vertical blinds and fan head (4-7k) are heavy for the GTX 1650 budget. **Lite copies**
  (2026-12-05, "The heavy pieces, import them into blender and attempt reduction") are in `/Game/ThirdPerson/Props/ClaudeMade/Reduced/QAPoliceStation/`,
  `SM_<name>_Lite`: armchairs 4.5k, sofa 4k, phones 2.6k (only the cord reduced), boards 2.5k / 2.2k, blinds 3.5k / 2.8k,
  radios 2k, fan head 2.8k. Each uses the pack's own materials and UCX collision, with two generated LODs (50 / 25 %).
  Use them instead of the pack meshes; the pack's own assets are untouched. `SM_StorageShelvingWeapon` (4.2k) was left as is.
  Triangle counts per mesh: `ArtSource/3d Models/ClaudeMade/Reduced/QAPoliceStation/counts.csv`.
- **Showcase map read (2026-12-05,** "since I added the QA Police asset pack, can you start analyzing it, maybe read the showcase map
  and update the generator with that data?"**):** all 467 meshes measured (`Tools/AssetGen/manifest/QAPoliceStation.json`) and rendered
  (`Saved/LevelGen/visual/sheets/QAPoliceStation_*.png`), the five maps dumped. The kit is a 3 m grid, 3.0 m ceilings, 3.3 m floor to
  floor; its walls are one-sided skins (a partition needs both faces); its lamps are rect lights (they need our fill light). Two new
  Checks from it: the 3 × 3.3 m `SM_Window_A/B` glazing modules (curtain wall, glass office fronts) and the `SM_Stairs` office core.
  `SM_CaseFile` is printed "U.S. Marshal" (don't use). There is **no vehicle** in the pack: the police patrol car is still Need.
  Write-up: `Tools/LevelGen/VISUAL_CATALOGUE.md` (QAPoliceStation); generator data: `Tools/LevelGen/kit/qa_office.py`.
- The pack shipped 148 source `.tga` files (2.1 GB) inside `Content/QAPoliceStation/Textures/`. Sent to the Recycle Bin
  on 2026-12-05 ("Yes, delete them"); every one had its imported texture beside it.

### B4. Corporate and political HQ (Mission 6)

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Reception desk (curved, stone or veneer) | 6, 8 | **Need** | |
| Executive leather chair | 6, 15 | **Have** | settled 2026-12-05: QAPoliceStation `SM_Armchair_Lite` / `SM_ArmchairB_Lite` (4.5k, not 17k) |
| Executive desk (timber), credenza | 6, 15 | **Need** | settled 2026-12-05: the pack's desks are steel tanker desks; no timber executive desk |
| Conference table (8–12 seat), conference chairs | 6 | **Have** | settled 2026-12-05: QAPoliceStation `SM_MeetingTable`, `SM_TableRound_module` / `_corner`, `SM_TableIsland`, with `SM_Chair` / `SM_ChairOffice` |
| Leather sofa | 6, 8, 15 | **Have** | settled 2026-12-05: QAPoliceStation `SM_Sofa_Lite` (4k, not 12k), black leather |
| Coffee table | 6, 8, 15 | **Need** | settled 2026-12-05: none in the packs |
| Cubicle partitions (fabric, 1.5 m) | 6 | **Done** | the campaign floor. ClaudeMade `Cubicle/` (2026-12-06): `SM_CubiclePanel_150` / `_120` / `_90` / `_60`, `_Post`, `_Worksurface_150` / `_Corner`, `_Pedestal`, and a whole L station `SM_CubicleWorkstation`. Fabric tints Blue, Grey, Teal. UCX collision. Not yet placed. |
| Campaign material: poster boards, banners, stacks of leaflets, standees | 6 | **Need** | settled 2026-12-05: the posters exist (Project_Bopis_Posters); the boards, banners, standees and leaflet stacks don't |
| Function hall: stage, lectern, round tables, banquet chairs, bar | 6, 8 | **Need** | shared with the hotel ballroom |
| Press room: lectern with mics, rows of chairs | 6 | **Have** | settled 2026-12-05: QAPoliceStation `SM_Pulpit`, `SM_Microphone` (gooseneck), `SM_Chair` in rows |
| Press room backdrop | 6 | **Need** | settled 2026-12-05: a printed step-and-repeat or banner wall; wording is the user's |
| Security office: CCTV cameras, desk | 6, 8 | **Have** | settled 2026-12-05: QAPoliceStation `SM_CCTV` (dome camera), steel desks and chairs |
| CCTV monitor wall, key cabinet | 6, 8 | **Need** | settled 2026-12-05: no CRT monitor bank or key cabinet; the bought CRT could be stacked into a wall |
| Turnstiles, security desk, metal-detector arch | 6 | **Need** | |
| Lift doors (steel, with call buttons) | 6, 8 | **Need** | |
| Planters (large, potted indoor palms) | 6, 8, 14, 15 | **Need** | |
| Car park: storage cages, ticket booth, barrier arm, wheel stops, column guards | 6, 8 | **Need** | the cars themselves are covered |
| Pantry, canteen: counters, tables, chairs, fridges | 6, 8 | **Have** | settled 2026-12-05: Markets steel kitchen counters, sinks and fryers, AsiaSlum fridges, QAPoliceStation tables, chairs and water cooler |
| Print room: photocopier, guillotine | 2, 6 | **Need** | |

### B5. Hotel and casino (Mission 8)

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Hotel bed (double, twin), headboard, bedside table, lamps | 8, 15 | **Need** | |
| Wardrobe, desk, minibar, luggage rack, TV cabinet | 8, 15 | **Need** | CRT TV exists |
| Bathroom set (hotel): vanity, tub, shower screen | 8, 15 | **Need** | AsiaSlum toilets are cheap-house pieces |
| Suite: grand piano, lounge set | 8 | **Need** | |
| Lobby fountain | 8, 14, 15 | **Need** | shared with the estate's fountains |
| Banners, stanchions with rope, easels | 6, 8 | **Need** | |
| **Slot machine** bank (upright, 2002 style: reels, not video) | 8 | **Need** | full-height banks block sight; breakable |
| Gaming tables: baccarat, blackjack, roulette, with chairs | 8 | **Need** | breakable |
| Chips, cards, dealer shoe | 8 | **Need** | small dressing |
| Cashier cage (bars, counters, safes) | 8 | **Need** | |
| Centre bar: counter, stools, back bar shelves, bottles | 6, 8, 14 | **Need** | |
| Hotel kitchen: ranges, steel tables, washers | 2, 8 | **Have** | Markets steel counters, sinks, fryers |
| Laundry: washing machines, linen carts, folding tables | 8 | **Need** | |
| Service trolleys: room service, housekeeping | 8 | **Need** | |
| Shop units (arcade): display cases, mannequins | 8 | **Need** | |

### B6. Mansion and grounds (Missions 14, 15)

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Gates, gate columns | 14, 15 | **Have** | GatesPack |
| Portico columns (round, classical), capitals | 14, 15 | **Need** | the front terrace |
| **Trees**: coconut palm, royal palm, mango, acacia | 14, 15, epilogue | **Need** | only grass tufts and shrubs in the packs. Need cheap LODs |
| Hedges (box, 1–2.5 m, straight and corner) | 14, 15 | **Need** | lanes that block sight |
| Garden: paths, edging, lawn lamps, benches, urns | 14, 15 | **Need** | |
| Fountain (tiered, in a basin) | 14, 15 | **Need** | shared with the hotel |
| Gazebo | 14 | **Need** | |
| Pool: coping, ladder, diving board, loungers, cabanas, umbrellas | 14 | **Need** | |
| Pool bar | 14 | **Need** | shares the bar pieces (B5) |
| **Cockpit arena** (sabungan): tiered timber seats, pit with low wall | 14 | **Need** | very PH. Hero set |
| Fighting-cock cages (teepee coops) | 14 | **Need** | |
| Guards' barracks: bunks, lockers, table | 14 | **Have** | settled 2026-12-05: AsiaSlum `SM_Bed_A_003` and `SM_Bed_B_001` are steel double bunks (rendered), mattresses `SM_Bed_A_002/004/005`; QAPoliceStation lockers (`BP_SM_LockerRoom*`, `SM_LockerRoomBench`) and tables |
| Motor pool: tyres, oil drums | 14 | **Have** | settled 2026-12-05: MiddleEast `SM_wheel_01`, the drums (Markets, Favela) |
| Motor pool: jacks, tool chests | 14 | **Need** | settled 2026-12-05: none in the packs |
| Great hall: rugs, chandelier, carved furniture, portraits | 15 | **Need** | |
| Trophy room: mounted heads, display cases, gun cabinet | 15 | **Need** | guns we have |
| Library and study: bookcases, desk, globe, leather chairs | 15 | **Need** | |
| Dining room: long table, high-back chairs, sideboard | 15 | **Need** | |
| Sala: sofa set, narra furniture, religious images, altar | 15 | **Need** | Filipino big-house look: narra wood, Santo Niño altar |
| Master suite: four-poster bed, dresser, walk-in | 15 | **Need** | |
| Potted plants | 15 | **Have** | settled 2026-12-05: AsiaSlum `SM_Palnt_A_001..003`, Favela `SM_Plant_*` |
| Garden shed, garden tools | 15 | **Need** | settled 2026-12-05: none in the packs |

### B7. Ship (Mission 13)

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Hull exterior (coaster, ~80 × 18 m) | 13 | **Need** | hero piece or kit: bow, mid sections, stern |
| Hatch covers, coamings | 13 | **Need** | |
| Deckhouse / bridge exterior | 13 | **Need** | |
| Winches, bollards, fairleads, mast houses, derrick | 13 | **Need** | |
| Deck containers (lashed) | 13 | **Need** | containers from B1 + lashing bars |
| Corridors: bulkheads, pipes on the deckhead, cable trays | 13 | **Out** | exterior only (2026-12-05) |
| Cabins: bunk, locker, small desk, sink | 13 | **Out** | exterior only (2026-12-05) |
| Mess: fixed tables and benches, galley | 13 | **Out** | exterior only (2026-12-05) |
| Engine room: main engine, generators, pipes, valves, gauges, catwalks | 13 | **Out** | exterior only (2026-12-05) |
| Cargo hold: ribs, ladder, sacks and boxes | 13 | **Out** | exterior only (2026-12-05) |

**Exterior only (2026-12-05, user):** "for 13, I think we keep the level exterior only, since one of the planned packs have
a ship". The hull, deckhouse and deck pieces above are expected from the planned Fab pack *Container Port Environment*
(Leartes), not built; recheck these rows once it's in. Ship bulkhead walls, watertight doors, portholes and bulkhead lights
(A1–A7) are out with the interior unless the deckhouse's outside needs them.

### B8. Gun workshop (Mission 12)

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Lathe, milling machine, drill press, bench grinder | 12 | **Need** | rows of them; cover |
| Workbench (steel), vise, tool wall (pegboard) | 3, 12 | **Need** | |
| Metal stock: bar, tube, sheet racks; shavings decal | 12 | **Need** | |
| Forge, anvil, quench tank, welding screens, welder | 12 | **Need** | the metal shop |
| Gun racks (wall and free-standing), gun crates | 12, 15 | **Have** | settled 2026-12-05: QAPoliceStation `SM_StorageShelvingWeapon` / `_open` (police weapon cabinets, 4k tris), wooden crates (Markets, Favela) as gun crates; the guns are ours |
| Paper targets | 12 | **Have** | settled 2026-12-05: QAPoliceStation `SM_Target` (rendered) |
| Test range: baffles, target stands, shooting bench | 12 | **Need** | settled 2026-12-05: none in the packs |
| Assembly tables with parts trays | 12 | **Need** | |
| Scrap: scrap piles, engine blocks | 12 | **Need** | settled 2026-12-05: none in the packs. No car bodies (user, 2026-12-05: "drop the cars from the list, scrap is scrap") |

### B9. Construction site (Mission 3)

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Coco-lumber shoring props (forest) | 3 | **Need** | many and cheap |
| Scaffold (bamboo or steel tube) with plank lift, bracing, ladder | 3 | **Need** | bamboo scaffold is very PH 2002 |
| Rebar: starter bars, bundles, stacks | 3 | **Have** | settled 2026-12-05: generated, not a mesh: `passes/street.py` already makes starter bars (12-tri thin boxes, `DR_REBAR`); bundles and stacks are the same bars |
| Formwork: column boxes, plywood | 3 | **Need** | |
| Hoarding (plywood, painted), site gate | 3 | **Have** | settled 2026-12-05: boxes in the user's plywood (`MI_BackAlleys_Plywood_World`), painted or bare; the site gate from GatesPack or Mission 1's steel gate |
| Hollow-block stacks | 3 | **Have** | settled 2026-12-05: generated boxes in `MI_BackAlleys_HollowBlocks_World` |
| Cement bags | 3 | **Have** | settled 2026-12-05: the Markets rice sacks (`SM_Rice_Bag_*`) retextured as cement (user: "the cement bags, just retexture to rice", "cement rather"): a cement-sack material on our own texture copy; the pack's images stay unedited |
| Sand and gravel heaps | 3 | **Done** | Tripo 2026-12-05: `/Game/ThirdPerson/Props/SandHeap/SM_SandHeap` (2.2k tris, Sand surface) and `GravelHeap/SM_GravelHeap` (2.6k tris, Rock), each 2.5 m across and 1 m high, one hull, LODs 50 / 25 % |
| Concrete mixer (drum), wheelbarrow | 3 | **Need** | |
| Dump truck | 3 | **Need** | |
| Portalets | 3 | **Need** | |
| Tower crane mast | 3 | **Need** | |
| Safety netting, toe boards | 3 | **Need** | |
| Guard hut, bunkhouse | 3 | **Have** | plywood and tin (generator) |

### B10. Drug den (Mission 7)

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Hanging plastic sheeting with slits | 7 | **Need** | moves when a man passes, lets shots through |
| Processing tables, scales, bags of product, packing boxes | 7 | **Need** | |
| Generator (portable) | 7, 3 | **Need** | |
| Bunks (steel, double), mattresses | 7, 2, 14 | **Have** | settled 2026-12-05: AsiaSlum `SM_Bed_A_003` (rusty) and `SM_Bed_B_001` (white) are steel double bunks (rendered); mattresses AsiaSlum `SM_Bed_A_002/004/005`, Favela, QAPoliceStation `SM_Mattress` |
| Counting room: money stacks, counting machine | 7 | **Need** | |
| Water tank on a stand | 7 | **Have** | MiddleEast tank and stand |
| Van | 7 | **Need** | settled 2026-12-05: the vehicle packs have a box truck, pickup, hatchback, sedan, SUVs and a sports car, no van |

### B11. Restaurant, print shop, document lab (Mission 2)

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Restaurant tables, monobloc chairs, counters, steel prep tables, stoves | 2 | **Have** | Philippines_Markets |
| Videoke machine, speakers, TV | 2 | **Need** | |
| Function hall stage | 2, 6, 8 | **Need** | shared |
| Printing press (offset, small), guillotine, laminator | 2 | **Need** | |
| Light table, paper stacks, ID photo setup (camera, backdrop) | 2 | **Need** | |
| Sari-sari stall | 2 | **Have** | the generator's stall |
| Half-court: basketball hoop and backboard | 2 | **Have** | BasketballCourt pack |

### B12. Rooftops (Mission 4)

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Roof dressing: tanks, laundry, aerials, chairs, drums, tyres, crates | 4 | **Have** | as listed in the coverage report |
| Pigeon coop | 4 | **Need** | |
| Cell site: cabinets and lattice mast | 4 | **Need** | |
| Billboard frame | 4 | **Need** | settled 2026-12-05: Yakohama `SM_Billboards_01/02` are flat boards with no frame (rendered); the rooftop steel frame needs modelling |
| Footbridge with a gate | 4 | **Have** | settled 2026-12-05: MiddleEast `SM_bridge_01`, a 10 m plank bridge on a steel frame with rails (rendered, 2.4k tris), right for a rooftop crossing; the gate from Mission 1's steel gate. Yakohama `SM_Bridge_01` is a road deck, no |
| City skyline backdrop (towers, lights) | 4, epilogue | **Need** | cards or low-poly blocks |

### B13. Small shared items

| Piece | Used in | Status | Notes |
|---|---|---|---|
| Blood decals: pools, smears, drips, trail | all, first 4 | **Need** | |
| Police patrol car (2002 PNP) | 1, 4, 6 | **Need** | not in QAPoliceStation (no vehicles; checked 2026-12-05) |
| Cleaning can (metal, rolled) | 5 | **Need** | the MiddleEast tin has Cyrillic |
| Plastic sheeting / tarps | 2, 7 | **Have** | as covers only |
| Filipino wooden shelves: estante, wall shelf | 1, 2, 3, 4, 7, 11, 14 | **Done** | ClaudeMade `SM_Shelf_Estante` (open, 1.82 m), `_WallShelf` (plain, square, two shelves), raw wood |
| Covered plastic dish drainer (plate comb, cutlery caddy, cup grid, frosted hood) | 1, 2, 3, 4, 7, 11, 14 | **Done** | ClaudeMade `SM_DishRack` (rounded moulded tray) + `_Hood` (frosted, translucent, hinged, opens) + `_Dishes` (tumblers, cutlery), blue, generic (no brand). Replaces the paminggalan |
| Fire extinguisher, fire hose cabinet, exit sign | 6, 8, 9, 12, 13 | **Have** | QAPoliceStation `SM_Extinguisher_*`, `SM_Case_*` / `BP_CaseFireSafety` (glazed cabinet), `SM_SignExit` / `_Green` / `SM_SignEmergencyExit`, `SM_FireAlarm_*`, `SM_FireSensor`, `SM_FireSprinkler_*`. Was: cheap, everywhere indoors |

---

## Part C — Per-level checklist

What each level needs beyond the shared kit (A), in order of how much of the level it is.

- **02 Restaurant:** A2 kitchen swing door, A4 steel stair, B11 videoke, print shop and document lab, B3 safe.
  Everything else is Mission 1's kit.
- **03 Construction:** A1 concrete frame, A4 ladder and steel stair, A6 exposed concrete, the whole of B9, B3 site office,
  B1 container.
- **04 Rooftops:** A4 ladder and fire escape, B12, B13 blood decals.
- **05 Pier:** A1 steel shed kit, A4 ladder, catwalk, steel stair, B1 nearly all (containers, quay, racking, forklift,
  reach stacker), B3 office.
- **06 HQ:** A1 office walls, glass partitions and curtain wall, A2 fire, glass and office doors, A4 glass balustrade, A5 drop
  ceiling, A6 terrazzo, marble and carpet, A7 troffers, B3 and B4 in full.
- **07 Drug den:** B10, B1 racking and forklift, B3 office.
- **08 Hotel:** everything upmarket: A1–A7's glass, panel, marble and carpet pieces, B4's shared function pieces, B5 in full.
- **09 Fish port:** A1 steel shed, A2 cold-room doors, A3 office glazing, B1 quay and boats, B2 in full, B3 office.
- **10 Fish port escape:** 09's pieces, plus the fuel depot (B1) and B2's damage states.
- **11 Palengke:** almost all Have. A6 terrazzo and wet concrete, B2 ice blocks.
- **12 Gun workshop:** A1 steel shed, A4 catwalk, B8 in full, B3 office.
- **13 Ship:** B7 in full, B1 quay, containers and crane leg, A2 watertight doors, A4 ladder-stairs, A6 painted steel.
- **14 Estate:** A1 mansion walls, A3 capiz windows, A4 baluster balustrade, A5 clay tile roof, B6's grounds, pool and cockpit.
- **15 Estate finale:** 14's exterior, plus B6's interior rooms (great hall, sala, dining, trophy room, library, study,
  master suite), A4 grand stair.

## Part D — Where to start

Ranked by how many levels a piece unlocks:

1. **Steel ladder and steel stair / catwalk** (A4): 3, 4, 5, 7, 9, 10, 12, 13. Simple to model, and gameplay needs it.
2. **2002 office set** (B3): eight levels.
3. **Port kit**: containers, quay edge, bollards, forklift, racking (B1). Four levels plus Mission 3.
4. **Steel shed kit**: portal frame, cladding, high-bay lamps (A1, A7). Five levels.
5. **Terrazzo, marble, carpet, wood panel** (A6): cheap, and they lift 6, 8 and 15 a long way.
6. **Glass partitions, curtain wall, glass balustrade, fire doors** (A1, A2, A4): 6 and 8.
7. **Trees and hedges** (B6): 14, 15 and the epilogue.
8. Then the single-level sets: casino (8), ship (13), gun workshop (12), construction (3), mansion interior (15),
   cockpit (14).

Before buying, check the marketplaces for kits that cover a whole family: an industrial or port pack would cover B1 and A1's
steel shed; an office pack would cover B3 and B4. Anything bought has to pass the same tests as the packs we have: right
country and era (no Japanese, Chinese or Cyrillic text, no modern screens), and cheap enough for the GTX 1650.
