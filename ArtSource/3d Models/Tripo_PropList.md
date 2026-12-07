# Filipino props for Tripo (2002 setting)

Claude can call Tripo directly with `Tools/AssetGen/Tripo.ps1` (API v3, no third-party server): `balance`, `text`, `image`,
`lowpoly` (retopology), `convert` (to FBX), `status`, `download`. The key lives in `Saved/Tripo/api_key.txt` (git-ignored;
write it with Notepad, since the app's Terminal tab doesn't write to the real disk), or `TRIPO_API_KEY` or
`%USERPROFILE%\.tripo\api_key`, never from the repo. Anything that spends credits only prints what it would send unless run
with `-Yes`, and Claude asks before each one. Outputs land in `<Name>/Tripo/<task id>/` and expire on Tripo's side after 7 days.

Prompts for every unticked item: `Tripo_Prompts.md`. Game-ready pass: `prop_stage1.py` + `prop_stage2.py` (copies in each
prop folder). Import: `Tools/AssetGen/props_import_tripo_ue.py`, then collision and LODs through the bridge.

Items the packs already cover are left out: buckets, plastic crates, monobloc chairs and stools, electric fans, CRT TV,
water tanks, bottles and bottle crates, flower pots, jeepney, tricycle.

**How well Tripo should handle it:**
- **Easy:** solid, chunky objects. Generate as normal.
- **Medium:** detailed or hard-edged objects. Expect some cleanup.
- **Hard:** thin, woven or see-through parts. Plan on a card version like the walis tingting, or a scripted build.

**Claude-made (not Tripo):** everything Claude scripted in Blender lives under `ArtSource/3d Models/ClaudeMade/` and
`/Game/ThirdPerson/Props/ClaudeMade/`, so it can be told apart from Tripo and pack assets. The small props share one
texture set and one master material (`Shared/`, `M_CM_Prop`: texture params, `Tint`, soot from the vertex colour with
`SootAmount`); each slot is an `MI_CM_<slot>` with its surface. Build: `ClaudeMade/Props/scripts/cm_textures.py` then
`cm_props.py` (`render` writes `preview_sheet.png`). Import: `Tools/AssetGen/claude_props_import_ue.py`.

Placing them in levels still follows `Claude-Rules.md` (§8): each kind of prop goes in only once the user asks for it.

## Kitchen and home
- [x] Walis tingting (stick broom). Done: cards, `SM_WalisTingTing`
- [x] Two-burner tabletop gas stove. Done: `SM_GasStove`, 6k triangles, fake brand painted out. Since 2026-12-04 it's
  Tripo's retopologized version (`GasStove/Retopo/`: its own quads and UVs, no reduce-and-bake; `stove_retopo.py` +
  `paint_out_branding_retopo.py`), swapped in over the first one under the same asset names
- [x] Tiled concrete kitchen counter (lababo). Not Tripo: a scripted Blender build (`ClaudeMade/KitchenCounter/scripts/`), with
  procedural textures. Modular: `SM_KitchenCounter_Sink`, `_Plain` (curtain), `_Open` (shelf), all 100 cm, plus
  `_Pier` (10 cm, between sections) and `_PierEndL` / `_PierEndR` (the ends of a run). Exposed corners rounded 6 mm.
  Tiles are 10 cm, tinted through
  `MI_KitchenCounter_Tile_White/_Mint/_Blue`. Import: `Tools/AssetGen/kitchen_counter_import_ue.py`
- [x] Flushless (pour-flush, de-buhos) toilet bowl: tankless, no seat. Not Tripo: a scripted Blender loft
  (`ClaudeMade/ToiletBowl/scripts/`), with the stains painted procedurally in its UV space. `SM_ToiletBowl`, 2.1k triangles,
  36 x 53 x 39 cm. Import: `Tools/AssetGen/ceramic_toilet_import_ue.py`
- [x] Wooden sala set with floral cushions. Not Tripo: a scripted Blender build (`ClaudeMade/SalaSet/scripts/`), with procedural
  textures. `SM_SalaSofa` (3-seater, 7.8k triangles), `SM_SalaChair` (4.2k), `SM_SalaTable` (1.3k). Cushion fabric
  `MI_SalaFabric_Rose/_Green/_Blue`. Import: `Tools/AssetGen/sala_set_import_ue.py`
- [x] Clay kalan (charcoal stove). ClaudeMade: `SM_ClayKalan`, arched mouth, three pot rests, sooted mouth and rim
- [x] Palayok (clay cooking pot with lid). ClaudeMade: `SM_Palayok` + `SM_Palayok_Lid` (same pivot), sooted bottom
- [x] Kaldero (aluminium pot with lid) and kawali (black wok). ClaudeMade: `SM_Kaldero` + `SM_Kaldero_Lid`, `SM_Kawali`.
  Dents are in the normal map only
- [ ] Airpot thermos (floral print, pump top). Easy
- [ ] Rice cooker (white, early-2000s, glass lid). Medium. The glass lid may come out opaque
- [ ] Tabo (plastic dipper with long handle). Easy. A Blender-scripted version already exists as a test
- [x] Batya (plastic washtub). ClaudeMade: `SM_Batya` (blue). Basins (palanggana) are already in the packs
- [x] Banga (clay water jar). ClaudeMade: `SM_Banga`, with water inside
- [ ] Plastic dish rack (wall-hung, with plates). Medium
- [ ] Walis tambo (soft grass broom). Hard: cards
- [x] Pandakot (tin dustpan, stick handle). ClaudeMade: `SM_Pandakot`
- [x] Banig (woven mat, rolled up). ClaudeMade: `SM_BanigRolled`, 1 m, twill and bands in the texture, tied
- [x] Gasera (kerosene tin lamp). ClaudeMade: `SM_Gasera`, tin can, wick tube, wire bail
- [x] Bilao (round woven tray). ClaudeMade: `SM_Bilao`, weave in the texture, lashed rim
- [x] Stacked plastic drawer cabinet (the moulded 6-drawer kind; no brand). ClaudeMade, rebuilt on the shape of Tripo's model of
  the user's photo (2026-12-06: "the tripo3d is closer to the shape but the claude is cleaner"), every edge soft, openable:
  `PlasticDrawer/SM_PlasticDrawer` (closed, one piece, 8k triangles) and `_Body` + `_DrawerBig` (x4) + `_DrawerSmall` (x2),
  57 x 43 x 106 cm, putty frame, teal weave fronts (new `Basket` texture family), UCX boxes. A drawer's pivot is its front's
  bottom centre; it slides out along +Y. No LODs yet (headless can't make them), no opening code yet. Tripo's versions
  (`PlasticDrawer/`, `PlasticDrawerPhoto/`, stickers painted out by `paint_out_stickers.py`) stay in ArtSource, not imported

## Faith and family
- [x] Santo Niño statue (red robe, crown). Done 2026-12-04, the first prop made through `Tripo.ps1`: text (20 credits) then
  quad retopology to 3,000 quads (40 credits), game-ready pass `retopo_pass.py`. `SM_SantoNino`, 45 cm, 6.1k triangles, faces +X,
  Plaster. Accepted as is: a small wooden stand is fused to its side and the orb's cross hangs under it
- [ ] Home altar shelf with candles and small statues. Medium
- [ ] Framed Last Supper relief or picture. Easy. A blank frame might be safer, since the image could be swapped later
- [ ] Rosary hanging from a nail. Hard: cards
- [ ] Plastic wall clock (big numbers). Easy

## Sari-sari store
- [ ] Garapon candy jars with lids. Hard: glass
- [ ] Hanging sachet strips (shampoo, coffee). Hard: cards. Labels stay blank or generic, no real brands
- [ ] Styrofoam ice box. Easy
- [ ] Wooden store counter with grille window. Medium. **Ask first:** this may count as building, not a prop
- [ ] Cigarette and candy display box (glass top). Medium. No brands

## Street and vendors
- [x] Fish ball cart body. Done: `SM_FishballCart`, 12k triangles, with an empty counter and a 40 cm wok opening
- [ ] Fish ball cart set. These go into a `BP_FishballCart`
  - [x] ClaudeMade: `SM_FishballWok` (with oil), `SM_SqueezeBottle`, `SM_SauceTub` (vinegar, ladle), `SM_SkewerCup`
  - [ ] Strainer. Fish balls and trays are already in the packs
- [ ] Sorbetes cart (painted wooden ice-cream cart). Medium. The painted art would be generic
- [ ] Taho vendor set (two aluminium buckets and shoulder pole). Medium
  - [x] Buckets. Done: `SM_TahoBucketBig` (35 cm) and `SM_TahoBucketSmall` (26 cm, inner divider), each with a separate
    `_Lid` on the same pivot. Sockets `Lid` (closed) and `LidHang` (hung on the wall hook by the lid's wire eye). Tops
    straightened. Scripts in `TahoBuckets/scripts/`
  - [ ] Shoulder pole with wires
- [ ] Balut vendor basket with cloth cover. Medium
- [x] Ihaw-ihaw grill (half oil drum on legs, wire grate). ClaudeMade: `SM_IhawGrill`, ash and coals in the drum
- [ ] Pedicab (bicycle with sidecar). Hard: spokes and thin frame
- [ ] Rooster cage (bamboo dome, kulungan). Hard: slats
- [ ] Coin payphone (generic, no telco branding). Medium
- [ ] Videoke machine (cabinet, screen, buttons). Medium

## Period items (2002)
- [ ] Nokia-style candybar phone (3310 / 5110 era). Medium
- [ ] Cassette / VCD player and stack of VCDs. Medium
- [ ] Transistor radio. Easy
- [x] Beige 2002 computer: CRT monitor, mid-tower PC, keyboard. Done 2026-12-05: text (20 credits each) then quad retopology
  (1,500 / 1,000 / 1,500 quads, 40 each), `retopo_pass.py` with yaw -90 (fronts were on +X), `PCTower/office_tripo_fix.py`
  (metal off, tower recoloured to the monitor's beige). `SM_CRTMonitor` 2.8k, `SM_PCTower` 1.9k, `SM_Keyboard` 3.1k triangles.
  Deformities fixed in Blender by `PCTower/pcset_geo_fix.py` (monitor glass and bezel, monitor knobs replaced by flat
  bevelled rectangular buttons, keyboard cable removed and its keys rebuilt as a uniform blank 104-key set, tower front
  panel plate with fan grille), then replaced in UE by `Tools/AssetGen/pcset_reimport_ue.py`
- [ ] Electric fan with a broken cage. Medium. Only if the pack fans don't fit

## Crime and story (decide with the design side first)
- [ ] Balisong (butterfly knife). Medium. As a weapon it needs the weapons pipeline, not the prop pipeline
- [ ] Paltik (homemade gun). Medium. Same as above
- [ ] Jueteng tally sheets and a tin box (illegal numbers game). Easy. Writing stays blank until the user gives wording

## Out until asked
- LPG tanks (§8 Physical props)
- Potted plants beyond the existing pot rules
