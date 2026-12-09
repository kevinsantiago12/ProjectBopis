# Asset generation

Measures, preps and makes the assets the levels use. Owned by the asset thread;
the level-generation thread (`Tools/LevelGen/`) reads its output and doesn't
edit it.

| File | What it does |
|---|---|
| `measure_ue.py` | Headless and read-only. Measures every mesh the generator places and writes `manifest/<pack>.json` plus `manifest/index.json`. Add a mesh to `MESHES` (and to `OPENINGS` / `PROFILE` if it has holes or a walk surface), then rerun. |
| `create_metal_sheet_ue.py` | Headless, new assets only. `M_BackAlleys_MetalSheet` (the AsiaSlum corrugated sheet look plus a worn paint layer: `PaintColor`, `Coverage`, `Wear`, `BaseTint`) and `MI_BackAlleys_MetalSheet_Galv` / `_RedOxide` / `_Rust`, with copies of `T_MetalPlate_A_001_D/M/N/R` in `BackAlleys/Textures`. For `SM_MetalPlate_A_00x` slot 0. |
| `preview_metal_sheet.ps1` | Offline, no editor: applies the sheet's colour formula to the pack PNG and writes `Saved/AssetGen/export/metal_sheet_preview.png`, one strip per instance. Tune colours here first; keep its `$Looks` and formula in step with the script. |
| `repair_chb_texture.ps1` | Offline. Repairs the GPT hollow-block texture (made from `T_Bricks_01_BC`). It finds the brick's running-bond joint grid (bed joints: rows mostly grey across the width; head joints: columns mostly grey over a course), puts the source mortar back wherever GPT painted concrete over a joint, fills faint joints and drops the clay grooves. It then rebuilds the DirectX normal map from the corrected grid and writes to `Saved/AssetGen/import/hollow_blocks_fixed/`. |
| `create_hollow_blocks_ue.py` | Headless, new assets only. Imports the repaired texture as `T_BackAlleys_HollowBlocks_BC/_N` and GPT's originals as `T_BackAlleys_HollowBlocksGPT_BC/_N` (2048). Makes `MI_BackAlleys_HollowBlocks`: `M_BackAlleys_HollowBlocks` parent (made by `Tools/LevelGen/create_hollow_master_ue.py`), UV0, roughness 0.9, Concrete; it maps on the Favela tiles' UV0 like their red brick. **The user chose GPT's originals:** the MI now points at the `GPT` textures (set through the bridge), and the repaired ones are unused. |
| `make_paint_mask.ps1` | Offline. Cuts the inside of Favela's `T_decal_02` into a seamless tiling mask, `T_BackAlleys_PaintChips`, so the wall material's paint chips like the decals without their rough edge repeating as a grid. |
| `create_painted_walls_ue.py` | Headless, new assets only; run with `-Render` so the shaders compile and it reports their cost. The Favela paint look as `M_BackAlleys_PaintedWall` + `MI_BackAlleys_PaintedWall_<Colour>` (whole tile faces, one pass) and `M_BackAlleys_PaintDecal` + `MI_BackAlleys_PaintDecal_<Colour>` (colour that crosses tile faces). 12 colours, same flat colour in both, so a decal can continue a painted wall. Colours are the `COLOURS` table at the top. |
| `preview_painted_walls_ue.py` | Headless with `-Render`, saves nothing. Builds a throwaway map with real wall tiles, decals and two lights, and writes shots to `Saved/AssetGen/preview/`. No bridge, and no level or open editor touched. Takes about a minute. |
| `motorcab_export_ue.py` | Headless, read-only. Exports the Fab motorcab to FBX and reports its slots and materials. The source glb Fab downloaded is better (Fab's temp copy is saved to `Saved/AssetGen/import/motorcab_src/`). See *Motorcab*. |
| `motorcab_inspect_bl.py` | Blender, read-only. Per-object size, triangles, normals against faces, winding, open edges, texture alpha; `render` for workbench views. |
| `motorcab_clean_bl.py` | Blender. The glb to `SM_Motorcab.fbx`: ground and tarp dropped, bike + cab joined, the spoke discs in their own slots, levelled, front to +X, scale 0.5, on z = 0. |
| `motorcab_textures_bl.py` | Blender (numpy). The texture sets, the NoNumber set and the paint masks (B = the base colour's alpha), as PNG in `Saved/AssetGen/import/motorcab/`. `preview` writes before/after crops. |
| `motorcab_text_bl.py` | Blender. The nose-text atlas `T_Motorcab_Text` (stencil digits, the town names) and `motorcab_text.json`, its layout. |
| `motorcab_towns.txt` | The town lines for the nose text, in order. Placeholder until the user gives the list. |
| `motorcab_collision_ue.py` | Headless. `SM_Motorcab`'s 10 collision boxes, simple as complex, and its lightmap settings (UV1, index 1, 64). `apply()` is what `motorcab_import_ue.py` calls after every mesh import; `MOTORCAB_DRY=1` tries it in memory only. |
| `motorcab_import_ue.py` | Headless, new assets only (switches to delete and rebuild: see its docstring). Mesh, textures, `M_Motorcab`, the variant instances. |
| `motorcab_preview_ue.py` | Headless with `-Render`. Every variant in a throwaway map, then the nose text close up, to `Saved/AssetGen/preview/motorcab/ue_*.png`. `MOTORCAB_SHOTS=text` renders only those. |
| `vehiclepaint_export_ue.py` | Headless, read-only. The VehicleVarietyPack body textures (diffuse, ORM, emissive) as PNG in `Saved/AssetGen/export/vehiclepack/`. See *Vehicle paint*. |
| `vehiclepaint_masks_bl.py` | Blender (numpy). The paint masks and each paint's reference brightness, in `Saved/AssetGen/import/vehiclepaint/`. `preview` writes mask overlays and a navy repaint. |
| `vehiclepaint_import_ue.py` | Headless, new assets only. `M_VehiclePaint`, the masks and the colour instances, in `/Game/ThirdPerson/Vehicles/VehiclePaint`. |
| `vehiclepaint_preview_ue.py` | Headless with `-Render`. Each vehicle (Volume 1 and 2) in all its colours, to `Saved/AssetGen/preview/vehiclepaint/ue_*.png`. `VEHPAINT_ONLY=Sedan,SUV2` picks vehicles by folder. `VEHPAINT_TRY=1` checks new masks and colours in memory first. |
| `vehiclepaint_palette.py` | The paint colours, shared by the import and the preview. |
| `vehiclepack_audit_ue.py` | Headless, read-only. The VehicleVarietyPack's cost: each mesh's LODs (triangles, vertices), and every texture with its size, compression, LOD bias and what uses it, to `Saved/AssetGen/vehiclepack_audit.txt`. |
| `vehicles_in_level_ue.py` | Headless, read-only, fine with the editor open. The vehicles placed in a level (default `Lvl_01_Slum`): mesh, LODs, slots and blend modes, mobility, shadows, collision, lightmap, navmesh under and beside each, the lights. To `Saved/AssetGen/vehicles_in_level.txt`. Run without `-Render`: the whole map with `-Render` crashes the commandlet. |
| `vehicle_lod_preview_ue.py` | Headless with `-Render`, throwaway map. Each car (Volume 1's placed three and Volume 2's two; `VEHLOD_ONLY` picks) at LOD0-LOD3 from 5 m and 12 m (`VEHLOD_DISTS`), to `Saved/AssetGen/preview/vehiclelod/`. `vehicle_lod_sheet.ps1` then puts each car's four in one sheet. |
| `vehiclepack_reduce_ue.py` | Headless, **writes the pack** (editor closed). Shrinks its textures in place to 2048 (painted body) and 1024 (the rest). Done once on 2026-11-14; see *Vehicle paint* → *Pack size*. `VEHPACK_DRY=1` lists what it would change. `VEHPACK=vol2` does Volume 2, in its staging project. |
| `vehiclepack2_audit_ue.py` | Headless, read-only, run with `-Project` against the Volume 2 side project. Its master materials (parameters, what feeds each output), every instance's values, the meshes, texture sizes and each mesh's dependencies, to `<that project>/Saved/vehiclepack2_audit.txt`. |
| `vehiclepack2_stage.ps1` | Brings Volume 2 vehicles into Bopis. `-Stage` copies the chosen meshes' dependencies into a staging project, cuts the textures there and exports the paint textures; `-Install` copies the result into `Content/VehicleVarietyVol2` (new files only). See *Vehicle paint, Volume 2*. |
| `vehiclepaint2_export_ue.py` | Headless, read-only. Volume 2's painted materials' diffuse and colour mask as PNG, for the calibration. |
| `vehiclepaint2_calib_bl.py` | Blender (numpy). The diffuse's median brightness under each Volume 2 colour mask, to `Saved/AssetGen/import/vehiclepaint2/vehiclepaint2.json`, and mask overlays in `preview/vehiclepaint2/`. |
| `vehiclepaint2_import_ue.py` | Headless, new assets only. Volume 2's colour instances, beside Volume 1's in `/Game/ThirdPerson/Vehicles/VehiclePaint/Materials`. |
| `jeepney_inspect_bl.py` | Blender, read-only. The Fab jeepney's source FBX: per part its triangles, materials, size, loose parts, open edges, duplicates; every material's colour. To `Saved/AssetGen/import/jeepney/inspect.json`; `render` writes views. See *Jeepney*. |
| `jeepney_audit_ue.py` | Headless, read-only. The Fab jeepney as imported (and `SM_Jeepney` once it exists): LODs, sections, Nanite, collision, lightmap, materials. |
| `jeepney_clean_bl.py` | Blender. The source FBX to `SM_Jeepney.fbx` (LOD0-3 in an FBX LOD group), `T_Jeepney_Palette.png` and `jeepney.json`: scaled to real size, hidden faces culled, cut part by part, five slots, lightmap UVs, collision boxes. `render` writes before / culled / LOD / collision views to `Saved/AssetGen/preview/jeepney/`. `highpoly` writes only `Saved/AssetGen/export/jeepney/SM_Jeepney_HighPoly.fbx` (the culled full-detail parts, the bake source) and stops. |
| `jeepney_charts.py` | Blender module (imported). The chart unwrap worked out in `jeepney_export_bl.py` (box charts, grown discs, angle-based, folds split off), as a function on one object, texture space weighted per face. |
| `jeepney_uv_bl.py` | Blender. LOD0's texture UVs in three sets (Body 2048, Trim 2048, Interior 1024): the right half mirrors the left, the other wheels copy the front left one, space weighted. To `jeepney_uv.blend` (+ `uv_<Set>.png`, `uv.json`) in `Saved/AssetGen/import/jeepney_tex/`. See *Jeepney → Textures*. |
| `jeepney_textures_bl.py` | Blender. The jeepney's textures in the vehicle packs' style, one set per UV set (diffuse, ORM, normal from the high-poly; the Body's paint mask) and `SM_Jeepney_Textured.fbx` (LOD1-3 given UV0 from LOD0), to `Saved/AssetGen/import/jeepney_tex/`. `cached` reuses the last bakes; `render` writes `tex_*.png`. |
| `jeepney_wheels_export_ue.py` | Headless, read-only. `SM_Pickup` LOD0 to `Saved/AssetGen/import/jeepney_tex/SM_Pickup.fbx`, for its wheel. |
| `jeepney_wheels_bl.py` | Blender. The jeepney's wheels swapped for the pickup's (scaled to the jeepney's tyres, at the four wheels and the spare, every LOD, slot `Wheels`), to `SM_Jeepney_Wheels.fbx`. `render` writes `wheels_*.png`. |
| `jeepney_bp_ue.py` | Headless. `BP_Jeepney`: `SM_Jeepney` with the route text on either side (`RouteLeft`, `RouteRight` TextRender on the cream band, blank by default, both filled from the Blueprint's `Route` field). `JEEPNEY_BP_UPDATE=1` re-places them in place; `JEEPNEY_BP_RENDER=1` with `-Render` renders a stand-in text (not saved) to `ue_route_*.png`. |
| `jeepney_textures_ue.py` | Headless. The ten textures, and the instances on `M_VehiclePaint`: `MI_Jeepney_Paint_Stock` (Body), `MI_Jeepney_Trim` (Metal, Dark), `MI_Jeepney_Cabin` (Interior). New assets only; `JEEPNEY_TEX_REPLACE=1` reimports the textures. `JEEPNEY_TEX_APPLY=1` also repoints the instances, reimports `SM_Jeepney` from `SM_Jeepney_Textured.fbx` and sets its slots (editor closed). |
| `jeepney_textures_preview_ue.py` | Headless with `-Render`, read-only. The textured jeepney (an in-memory import until it's applied) from `jeepney_preview_ue.py`'s cameras, beside pack cars, recoloured, every LOD: `ue_tex_*.png`. |
| `jeepney_export_bl.py` | Blender. LOD0 for making texture maps outside, to `Saved/AssetGen/export/jeepney/`: `SM_Jeepney_LOD0.fbx` (triangulated, a texture unwrap in UV0, the palette in UV1, tangents, colour reference embedded), colour / slot-ID / UV-layout PNGs, `README_maps.txt`, `export.json`. `render` writes `maps_*.png` views. See *Jeepney → Export for maps*. |
| `jeepney_import_ue.py` | Headless, new assets only. `SM_Jeepney` with its LODs, palette, `M_Jeepney`, `M_Jeepney_Glass`, the five instances, the collision boxes. |
| `jeepney_preview_ue.py` | Headless with `-Render`. The Fab jeepney against ours from the same cameras, every LOD at 7, 14 and 28 m, the stored collision boxes, line traces, shader costs. To `Saved/AssetGen/preview/jeepney/ue_*.png`. |
| `hair_export_ue.py` | Headless with `-Render`, read-only. CC's short men's cuts (Short_01, Side_Part_01/02) and the male head as FBX, their textures as PNG and an audit (slots, material parameters, LODs, `DT_Hair_Hairstyles`) to `Saved/AssetGen/hair/`. The Filipino cut's build reads these. |
| `hair_fcut_import_ue.py` | Headless with `-Render`, new assets only (`FCUT_REPLACE=1` replaces them). `SK_FilipinoCut` (LOD0-3, `MI_Hair_Long`) and `T_FilipinoCut_AO` into `/Game/Characters/CC/Hair/FilipinoCut/`, from `ArtSource/3d Models/ClaudeMade/Hair/FilipinoCut/`. Doesn't touch CC's hairstyle table. |
| `hair_fcut_preview_ue.py` | Headless with `-Render`, throwaway map. The cut on the CC head, six views, to `Saved/AssetGen/preview/hair/ue_*.png`. `FCUT_TINT=r,g,b` (a light one shows the shape against the black), `FCUT_COMPARE=1` adds Side_Part_01, `FCUT_LODS`. |
| `manifest/index.json` | All packs in one file: `{"units", "source", "meshes": {object path: entry}}`. This is the file `gen_level.py` should read. |
| `manifest/<pack>.json` | The same entries split by pack: `AsiaSlum`, `Megapack_Favela`, `Megapack_MiddleEast`, `Philippines_Markets`, `LevelPrototyping`, `Engine`. |

**Run:** `.\Tools\AnimAuthoring\RunUnreal.ps1 .\Tools\AssetGen\measure_ue.py`
(about 3 minutes, editor can stay open, no bridge). Exit code 1 is the usual
"HttpListener unable to bind" from the open editor holding port 8000.

## Paint materials: how to use them

- **Decal, by hand:** drag `MI_BackAlleys_PaintDecal_<Colour>` onto a wall. **Decal Size** is half-sizes: X is the depth (keep it small, about 6), Y and Z half the width and height. The mask's paint fills about 86% of the box, so size the box about 1.15 × the area you want painted.
- **Wall material:** assign `MI_BackAlleys_PaintedWall_<Colour>` to every slot of the tile (`SM_Wall_Tile_03` has 2). It's world-aligned, so axis-aligned walls only, and insets stay shallow (≤ 2 cm) like `M_BackAlleys_CHB`.
- **Settings on the wall material:** `Wear` (0 = the decal's coverage, higher thins the paint), `PatchWear` (0 = off; try 0.05–0.1 for big bare patches, it gets heavy fast), `MaskTile` (270 cm), `PatchTile` (430 cm), `PaintRough`, `ConcreteTint`.
- **New colour:** duplicate an instance and set `PaintColor` to the same value on both, in linear. `T_Concrete_01` is dark, so keep paint under about 0.55 linear or the chips turn stark.

**Cost** (`get_statistics`, SM6): the wall material is 386 pixel instructions and 7 samplers, against `M_BackAlleys_CHB`'s 408 and 9, so it's no dearer than the walls now. The decal is 360 instructions on top of the wall under it, for every pixel it covers. Neither is measured on the Deck.

**Headless rendering, what it needs** (found building the preview):
- `Editor.AsyncTextureCompilation 0`, before loading textures: nothing ticks a commandlet, so textures otherwise stay placeholders.
- `never_stream` on each texture, in memory, or they stay at low mips.
- `MaterialEditingLibrary.get_statistics(material)` finishes compiling it. Without this the shot shows the default checker.
- Avoid materials with no cached shader map for this mode: `MI_BackAlleys_Concrete` took over 8 minutes of full CPU before I stopped it.

## Motorcab (2026-11-13)

**Place it at scale 1.4** (user, 2026-11-14: "put all tricycles to 1.4, that is the correct scale"): 3.2 × 2.2 × 2.4 m against the
player's 192 cm capsule. The mesh itself is 2.3 × 1.6 × 1.7 m at 1.0.

User: "I added aphilippine motor cab in the fab folder, its normals are messed up i think and the ground is part of the
asset, can we clean it up, remove the ground asset, fix the normals and remove the tarp cover", then "make it so we can
make multiple color variants. make a texture set without the number".

`/Game/ThirdPerson/Vehicles/Motorcab/SM_Motorcab`, a cleaned copy. The Fab import in `/Game/Fab/Philippines_Motorcab/`
is left as it was.

- **What was wrong with the source:**
  - Every glTF material was `alphaMode: BLEND`, so Fab's import made them translucent (`MI_Default_Blend_DS`). With no
    depth sorting inside the mesh, back faces drew over front ones, which looked like broken normals. The mesh's own
    normals were fine: 0.1% of loops oppose their face. Some faces are wound inward (9% on the bike and the canopy),
    which a two-sided material covers.
  - It was twice real size (bike tyres 1.3 m across) and sat tilted on its curved ground (3 degrees nose down, 4.5 rolled).
- **Now:** 226 x 158 x 169 cm, tyres 65 cm (bike) and 51 cm (sidecar), all three on z = 0. Front +X, sidecar on the right
  (+Y). Pivot at the footprint's centre. 12.5k triangles, slots Bike, Cab, BikeSpokes and CabSpokes, simple collision (below), Metal
  surface.
  **No LODs yet:** `set_lods` returns -1 headless. Set them in the Static Mesh editor (LOD settings).
- **Spoke wheels (2026-11-14):** user: "the wheels look off, white areas supposed to be transparent". The wheels are
  flat discs whose base colour alpha cuts out the gaps between the spokes, and dropping the alpha left them white.
  Now the discs (120 faces, two per wheel) are slots `BikeSpokes` and `CabSpokes` with `MI_Motorcab_Bike_Spokes` and
  `MI_Motorcab_Cab_Spokes`. Those override the blend mode to Masked, with the opacity mask from `PaintMask` B (the
  alpha), so only the discs pay for masking. They're the same on every colour variant. Collision: each wheel is a
  solid box (*Collision* below). A face counts as disc when over 1% of the texels its UVs cover are holes. A first pass that sampled a few
  points per face missed 4 ("still a chunk left").
  - **Cost:** two more mesh sections (4 instead of 2), so two more draws a cab in each pass (depth, base, each shadow
    cascade). The masked pixels run their pixel shader in the depth and shadow passes too, but only on the wheels'
    small screen area. No extra texture or sample, since the alpha rides in the mask the material already samples. Far
    cheaper than the Fab's translucency. Once LODs exist, the spoke sections on LOD1+ can map to an opaque instance.
- **Collision and lightmap UVs (2026-11-15):** user: "Yes, do the collision and lightmap uv".
  - **Collision:** 10 boxes, simple as complex: bike body (with the rear rack), the two bike wheels, the sidecar's floor,
    back, nose, inner side and roof, the sidecar wheel (with its fender) and the canopy.
    - The sidecar's doorway stays open, so a shot through it carries on. The wheels are solid boxes. Before, complex as
      simple made every trace in the game test the 12.5k triangles, the see-through spoke discs too.
    - `motorcab_collision_ue.py` (`BOXES`); the views it was checked against are in `Saved/AssetGen/preview/motorcab_coll/`.
  - **Lightmap UVs:** generated from UV0 into UV1 at import, `light_map_coordinate_index` 1, resolution 64 (128 if it
    bakes blotchy).
  - **Learned:**
    - A reimport over an existing asset follows the import options stored on the asset (`asset_import_data`), not the
      task's. `import_mesh` sets them first.
    - Setting the lightmap index or build settings headless after the import snaps the index back to 0 on save: a
      commandlet has no render data, so it reads 0 UV channels and clamps.
- **No flowers, no logo (2026-11-15):** user: "remove the flower from whatever we have already", "and remove the
  substance logo".
  - Painted out of every set, the same way as the numbers: the three flowers (side, and two on the rear panel) from both
    cab sets, the roof one from the Numbered set too, and the Substance Painter logo (an S in square brackets) from both
    of the bike's side covers.
  - A flower's mask is its embossed outline in the normal map, filled. Its patch comes from its own UV island, matching
    what surrounds it (white only where it lies on white), never from an embossed spot or from bare metal.
  - `motorcab_textures_bl.py` → `FLOWERS`, `LOGOS`. Before/after crops: run it with `-- preview`.
- **Less peeled paint, a leather seat (2026-11-16):** user: "can you reduce the peeled off paint and the motorcycle
  seat, it looks shiny instead of leather", "remove the stain from the seat altogether and reduce the bumpiness".
  - `repaint()` (`PEEL_*`): on painted panels, the bare metal, primer and rust showing through take the panel's own
    paint (colour, roughness; metallic off). The body paint keeps a `PEEL_EDGE` band at the panel edges and `PEEL_KEEP`
    of the patches in clumps; the frame tubes are repainted whole (clumps striped them).
    - A painted panel: on the cab, a UV island at least `PEEL_ISLAND` paint. On the bike, whose islands touch, mostly
      paint within `PEEL_REACH` px, so chrome next to the tank can't turn red.
  - `leather_seat()` (`BIKE_SEAT`, found by coverage): stains painted over from the clean leather, the strap one flat
    black, roughness `SEAT_ROUGH`, normal bumps x`SEAT_BUMP`.
  - Body paint A's reference brightness is now 0.1878; the instances keep 0.1912 (recolours about 2% darker).
- **Texture quality (2026-11-15, checked, nothing changed):**
  - The Fab textures are genuine 4K and lossless. What looks low quality is the art: flat fills, and no normal detail
    on the painted panels.
  - **The normal maps are DirectX-style**, but `import_texture` sets `flip_green_channel` as if they were glTF/OpenGL,
    so rivets and embossed outlines are lit upside down vertically. Reported; left as is until the user says.
- **Variants:** pick a material per slot on the placed actor (slots Bike and Cab; leave the Spokes slots as they are).
  - Cab: `MI_Motorcab_Cab_Numbered` (the original texture, "0953 Maasin City"), `_Blue` (the same colours, no number, the
    default), `_Green`, `_Maroon`, `_Yellow` (with a black frame) and `_White`.
  - Bike: `MI_Motorcab_Bike_Red` (the original, the default), `_Black`, `_Blue`.
- **New colour:** duplicate a variant. `PaintA` is the body colour (the bike's tank), `PaintB` the cab's frame tubes, both
  linear. `AmountA`/`AmountB` set to 1 turns each on. Keep `RefA`/`RefB` as they are: they're the original paint's
  brightness, and the texture's own brightness divided by them carries the grime into the new colour. Rust, primer, the
  flowers, stickers and the red seat aren't in the masks, so they stay. The bike's lamps: `EmissiveStrength`
  (`UseEmissive` is already on in the bike instances; 0 = off).
- **No number:** the stencils (two numbers on the roof, the number and town on the nose, and the roof's big flower) were
  covered in BC, N and ORM together, with paint from elsewhere on the same panel, keeping clear of other white marks and
  their embossed outlines. The flower borrows from the numbers' patches. The other flowers stay.
- **Nose text (2026-11-13):** user: "can we put parametarized text on the front cab as replacement for the ones
  before?", chose *Painted, per placed cab*. In the Cab instances on the NoNumber set (not `_Numbered`, not the bike):
  - On a placed cab: Details → *Custom Primitive Data Defaults* → **BodyNumber** (index 0: 1-9999, always 4 digits,
    so 953 shows "0953") and **Town** (index 1: 1 = the first line of `motorcab_towns.txt`). 0 picks one from where the
    cab stands (so a cab moved in the editor gets a new one); -1 leaves that line off. Set both on a cab that has to
    keep its number.
  - Drawn where the Fab stencil was, at its size and its 6-degree lean in UV (that lean is what squares it up on the
    curved nose). Digits: Arial Black with a stencil cut down the middle (not the 1). Town: Arial Bold, centred under
    the number, squeezed if it's long.
  - The text keeps the grime of the paint under it, and breaks where the body paint does (rust, scratches). Glossier
    than the paint (`TextRoughness` 0.08, as the Fab stencil). `TextColor`: off-white, black on `_White` and `_Yellow`.
  - **Town list:** `motorcab_towns.txt`, one name a line, up to 26. **Only a placeholder ("Maasin City", from the
    Fab texture) until the user gives the names.** New names go at the end, or placed cabs change town. After editing
    it: `motorcab_text_bl.py`, then `motorcab_import_ue.py` with `MOTORCAB_REPLACE_TEXTURES=T_Motorcab_Text` (that also
    updates the instances' town count, `TextTowns`.A). No rebuild of the materials needed.
  - Layout values (`TextFrame`, `TextNumber`, `TextTown`, `TextDigits`, `TextTowns`, `TextInfo`) are set from
    `motorcab_text.json` and `NOSE` in `motorcab_import_ue.py`; don't hand-edit them.
- **Learned on the way:**
  - In a headless render, run `Editor.AsyncTextureCompilation 0` **before anything loads a texture**, the mesh included
    (it pulls in its materials). A texture that starts compiling asynchronously stays an empty placeholder ("contains no
    miplevels") for the whole run.
  - A `TC_Masks` texture needs a `Masks` sampler. Linear Color fails the whole material ("Failed to compile Material").
  - Compile every instance with a static switch override (`get_statistics`) before capturing, or it shows the default
    material.
  - Text from an atlas in a material: sample with `Texture2DSampleGrad`, gradients taken from the continuous
    coordinates outside any branch. A plain sample drops to the smallest mip along every cell edge, where the UV jumps.
  - World position in a Custom node: pass `frac(ObjectPositionWS / 100000)`, a plain float, not the LWC position.
  - A headless render of a mesh the commandlet hasn't built yet comes out black (RGB max 0.004): it's still compiling
    asynchronously and never finishes. Run `Editor.AsyncStaticMeshCompilation 0` with the texture one, before loading.
  - Shrinking a texture's stored source: `unreal.TextureAssetActionsBlueprintFns.resize_texture_source(t, size)`, then
    save. It keeps the asset and its settings. (`max_texture_size` would only cap the built texture and leave the big
    source in the project.)
  - In a commandlet, `get_editor_subsystem(StaticMeshEditorSubsystem)` is `None`, so LOD screen sizes, LOD setup and
    UV channel counts are editor-only. `NavigationSystemV1.project_point_to_navigation` (not `k2_...`) works headless.
  - In a commandlet, `EditorStaticMeshLibrary`'s LOD calls return -1 or 0. Use the mesh's own `get_num_lods()`,
    `get_num_triangles(lod)` and `get_num_vertices(lod)`. A base material's `get_material_used_textures` comes back
    empty there too. The asset registry's `get_referencers` on the texture says what uses it.

## Vehicle paint (2026-11-14)

User: "Check if this pack vehicles support color variations or if we need to create new ones", then "all5, but make
it so its an MI for color variants".

The VehicleVarietyPack didn't support it: each body material samples its diffuse straight into Base Color, with the
paint baked in. Its only parameter is the lamps' emissive intensity. The pack's materials are left as they are
(only its textures were shrunk later: see *Pack size*). The variants live in
`/Game/ThirdPerson/Vehicles/VehiclePaint/`.

- **Use:** on a placed vehicle (static `SM_*`, or the drivable `BP_*`'s skeletal mesh), set the body slot to
  `Materials/<Vehicle>/MI_<Body>_Paint_<Colour>`. The body slot is the one with the pack's `M_<Vehicle>_Body`. The box
  truck has two: the cab (`MI_BoxTruck_Cab_*` on `M_Truck_Body`) and the box (`MI_BoxTruck_Box_*` on `M_Truck_Box`),
  so they can differ. `_Stock` is the pack's own colour.
- **Colours:** Stock, White, Silver (metallic), Black, Red, Maroon, Navy, Beige. A body skips the one it already
  is: no Red on the sports car, no White on the truck. 45 instances.
- **New colour:** duplicate an instance and change `PaintColor` (linear). Leave `PaintRef`: it's the pack paint's
  brightness, and the texture's own brightness divided by it carries the dirt and shading into the new colour. For a
  metallic paint, set `PaintMetallic` with `PaintMetallicAmount` 1. `EmissiveIntensity` lights the lamps (0 = off,
  as the pack's own).
- **Masks** (`T_<Body>_PaintMask`, R, 2048):
  - The hatchback (light blue), pickup (orange), SUV (green) and sports car (red) are masked by their paint's hue.
    The hatchback's body uses the pack's `_0` texture set, not `TX_Hatchback_Diffuse`.
  - The box truck's cab and box are white, so they're masked by bright, unsaturated and not metallic. The rails and
    chrome are metallic in the ORM, and the bumpers and frame are darker, so they stay.
  - The lamps never repaint. The mask leaves out whatever the emissive texture lights, plus the sports car's
    tail-light strip, whose red lenses sit on red paint.
  - Each mask grows 4 px (at 4K) before it's halved. Without it, the 2048 mask fades across the UV seams and a
    panel's last texels keep half the pack's colour: thin orange or red lines along every edge on a dark repaint.
    `PaintRef` is measured before the growth. A headless render needs `never_stream` on the masks too, or they sit
    at a low mip and the fringe seems to come back.
- **Palette:** `vehiclepaint_palette.py`, shared by the import and the preview. After changing it, run the import
  with `VEHPAINT_UPDATE_COLOURS=1` (editor closed). After new masks, `VEHPAINT_REPLACE_MASKS=1`.
- **Checking a change first:** `vehiclepaint_preview_ue.py` with `VEHPAINT_TRY=1` puts the new masks and palette on
  the instances in memory only and renders to `preview/vehiclepaint/try/`. Nothing is saved, so the editor can stay
  open until the change is right.
- **Cost:** the pack's material plus one mask sample and two small Custom nodes. The masks add 2.7 MB each (6).
- **Pack size** (2026-11-14, user: "reduce the pack down to something resonable"). The pack came with 4K textures,
  about four sets a vehicle, even on the glass: 1.13 GB of textures, and about 950 MB of texture memory with all
  five cars up close (one car about 190 MB, against a streaming pool of 1-2 GB). `vehiclepack_reduce_ue.py` resized
  the stored source in place (Unreal's `TextureAssetActions`, so every material, instance and mesh still points at
  the same assets):
  - The painted body, its lamps and the truck's box: 2048, the paint masks' size. 23 textures.
  - Interior, underside and glass: 1024. 46 textures.
  - The demo maps' own (asphalt, LUT, studio light): left as they were.
  - Result: textures 1,129 MB → 123 MB on disk, about 125 MB of texture memory for all five up close. The pack is
    447 MB (was 1.4 GB). The paint renders before and after look the same.
  - **The 4K originals are in git:** the pack was committed and pushed at 4K in `f1e0895d8`, just before the
    reduction. `git checkout f1e0895d8 -- Content/VehicleVarietyPack/Textures` (editor closed) brings them back, and
    that commit keeps them in LFS storage for good. The 4K body textures also survive as PNG in
    `Saved/AssetGen/export/vehiclepack/`, which the masks were made from: keep them. `vehiclepaint_masks_bl.py`'s pixel values (the sports car's tail-light strip, the 4 px growth)
    assume those 4096 images, so re-running `vehiclepaint_export_ue.py` now would give 2048 images it doesn't expect.

## Vehicle paint, Volume 2 (2026-11-15)

User: "I have created a project beside Bopis called VehicleVarietyPackVolume2. It has additional vehicles, add them to
Bopis, except the camper and delivery van. Do the same thing to make the models have color variants."

- **Brought in:** the sedan (`SM_Sedan_01a`) and the SUV (`SM_SUV_01a`), with their materials and textures only, in
  `/Game/VehicleVarietyVol2` (pack paths kept). The "delivery van" was taken to be the box truck; it and the campervan
  stay in the side project. Also left there: the drivable Blueprints, skeletal meshes and the demo map.
- **How they came in** (`vehiclepack2_stage.ps1`): the two meshes' 45 dependencies were copied into a staging project
  in the scratchpad, and their textures were cut there (`VEHPACK=vol2`): the paint sets (sedan body, SUV body and trim,
  with their masks) to 2048, interior, chassis and glass to 1024. 365 MB → 54 MB of textures; 62 MB installed. So the
  4K versions never reached Bopis or its git history. The side project wasn't changed. They're still there if needed.
- **Recolour:** Volume 2 already supports it. Its `M_Master` paints `diffuse × lerp(Flat Colour, Masked Colour,
  Colour Mask)`, and the body instances have their own colour masks (lamps, glass, tyres and black trim left out). So
  there's no new material and no Blender masks. Each colour is a child of the pack's own body instance with only
  `03c - Masked Colour` changed, so no new shaders either.
  - **Matching Volume 1's colours:** under each mask the diffuse is a neutral grey (median linear: sedan 0.54, SUV body
    0.44, SUV trim 0.31; `vehiclepaint2_calib_bl.py`). So Masked Colour = the palette colour ÷ that grey.
  - **Silver** can't be metallic (the pack's metalness is the whole material's, lamps included), and at the palette's
    0.42 it read as a second white. It's a non-metallic 0.22 grey instead (`NONMETAL` in the import), about how
    Volume 1's metallic silver reads. Set on the existing instances through the bridge (2026-11-15).
  - **SUV trim:** the pack gives body and trim the same Masked Colour, so its stock trim is a little darker. Ours
    divide by each slot's own grey, so trim and body match.
- **Use:** `Materials/Sedan/MI_Sedan_Paint_<Colour>` on the sedan's `Body` slot. On the SUV, both
  `Materials/SUV2/MI_SUV2_Body_Paint_<Colour>` (`M_Exterior_01a`) and `MI_SUV2_Trim_Paint_<Colour>`
  (`M_Details_01a`), the same colour. Colours as Volume 1, plus `_Stock`; none skipped (the SUV's stock brick red sits
  between Red and Maroon, the sedan's is a steel blue). 24 instances.
- **LODs:** the pack ships one LOD each, the sedan at 130k triangles and the SUV at 66k. LODs were generated in the
  editor through the bridge (`StaticMeshTools.generate_lods`; auto screen sizes):
  - sedan 27/15/8 % = 35k / 20k / 10k;
  - SUV 50/27/15 % = 33k / 18k / 10k.
  - From 5 m (`preview/vehiclelod/Sedan_01a_5m_crop.png`, `SUV_01a_5m_crop.png`), LOD1 matches LOD0 on both. The
    sedan's LOD2 dents where the hood meets the headlight, and LOD3 has faceted tyres.
  - **Minimum LOD 1** on both, set by hand by the user (2026-11-15, read back from the `.uasset` tags). The sedan
    now draws at most 35k triangles and the SUV 33k.
- **Collision:** one convex hull each, default trace flag (simple for the game's simple traces). Cheap, as Volume 1.

## Manifest entry

Everything is **local, unscaled, in cm**. Key = object path without the
`.Name` suffix (e.g. `/Game/Megapack/Meshes/Favela/SM_Slate_01`).

| Field | Meaning |
|---|---|
| `bounds_min`, `bounds_max`, `size` | Render bounds. |
| `pivot` | Where the pivot sits per axis: `x:min` (at the low end), `x:max`, `x:centre`, `x:offset` (somewhere else: use the bounds). |
| `extends` | Which way the mesh runs from its pivot: `+X` (pivot at min), `-X` (at max), `±X` (around it). |
| `long_axis`, `thin_axis` | Largest and smallest extent. |
| `slots` | `index`, `name`, default `material`, `blend` (`BLEND_OPAQUE`, `_MASKED`, `_TRANSLUCENT`, `_ADDITIVE`), `two_sided`, `area_share` (share of the surface area; assumes polygon group n = slot n). **Check `len(slots)` before overriding materials.** |
| `lods` | `[{tris, verts}]` per LOD from the render data. |
| `tris_lod0`, `area_m2`, `nanite`, `lightmap` | |
| `collision` | `type`: `complex` (complex-as-simple: the triangles collide, holes included), `simple` (`shapes` primitives: `boxes` listed with min/max/rot, convex hulls counted only), `none` (traces only; pawns, physics and nav ignore it). `trace_flag` is the raw setting. |
| `sockets` | `name`, `loc`, `rot`. |
| `sides` | Per local side `+X` … `-Z`: `tris_on_bound` (outward triangles lying on that bounds face), `cover` (share of the bounds face they cover), `facing_area_m2` (all triangles facing that way, anywhere). |
| `open_faces` | Sides with `cover` < 0.05: open backs and tops, or shapes that don't fill their box (wedges, frames, round things). |
| `normal_spread` | Area-weighted mean \|normal\| per axis. Corrugation and planks: the ridges run along the axis with the low value. |
| `corners` | Every distinct vertex, for meshes with ≤ 40 (wedges, cubes, planes, flat cards). |
| `openings` | Wall/frame pieces: holes through the face plane on a 4 cm grid (so ±4 cm). `regions[]` with `min`/`max` (spanning the full thickness), `area_m2`, `fill` (1.0 = clean rectangle; low = a seam outline, ignore), `touches` (bounds edges it reaches; a door touches `-Z`). |
| `uv0` | UV channel 0: `u_along` / `v_along` = area-weighted \|direction\| per local axis that U and V increase along (0.98 on one axis = clean; mixed = rotated or atlas islands), `cm_per_u` / `cm_per_v` = median cm per UV unit. Grain and corrugation in the texture usually follow U. |
| `slots[].params` | The slot material's `vector` / `scalar` / `texture` parameter names, an instance's `vector_values` and its `parent`: shows whether it can be tinted without a new parent. |
| `top_profile` | Stairs, floors, roofs: top of the up-facing surface in 12 bins along the long horizontal axis, `[from, to, z]`. |

Normals follow Unreal's winding (clockwise front faces).

## Readings the generator needs (first pass, 2026-11-03)

| Mesh | Reading |
|---|---|
| `SM_windows_06` | 172.3 × 12.3 × 80.2, pivot at x max / y max / bottom: runs **−X**, depth **−Y**. Collision is its own triangles (complex), so it blocks nav at full height (the top rail at 76–80 cm closes every pane). The four panes are holes about 40 × 72 cm (z 4–76): bullets and sight pass through. At z scale 1.24 it stands 99.5 cm. |
| `SM_Stair_A_001` | x 0–451, y −303–+3, **z −215–0**: the pivot is the **top** front edge. It descends along **+X** to z −215 at x 451, in about 17 cm steps. Complex collision, so it walks on the steps. |
| `SM_Floor_A_001` | x 0–300, **y −300–0**, z 0–20 (walk top at 20). Pivot at x min / y max / bottom. Complex collision. 2 slots. |
| `SM_Wooden_part_05` | 190.5 × 4.4 × 15.7, runs **−X**, thickness **−Y**, width **+Z**. At pitch −90 it rises from the pivot (local −X → world +Z). Mirrored on Y, a back-to-back pair is 8.8 cm, centred on the pivot plane. One box collider. |
| `SM_Wooden_part_03` | 374.4 × 10.4 × 76.6 (x −373–+1.3), runs **−X**, depth **−Y**. One box collider over the whole rail, so it blocks like a 76 cm wall. |
| `SM_Pillar_01` | 42 × 42 × 797, **centred** in X/Y (−21–+21.5), bottom pivot. 3 LODs, complex collision, material `MI_StreetLampA_03`. |
| `SM_Slate_01` | x −193–190, y −112–42, z 71.2–79.0. Ridges run along **X**, the 3.83 m length (`normal_spread` x 0.01). |
| `SM_Ramp` | Corners: 1 m tall along y = 0, 0 at y = 100: matches `door_bounds_ue.py`. |
| `SM_HouseDoor_B_003` | x −112.6–2.3, y −8.9–3.6, z 0–228: matches the hand values. |
| Favela tiles, `SM_Wall_14`, `SM_MainBorder_04` | Match `check_overlaps.py` `LOCAL` within 0.5 cm. Door opening x 56–168, z 0–220; window opening x 56–168, z 92–220 (±4 cm grid). |

## Open items: prep and budget

From the manifest plus the placement counts in `Saved/BackAlleys/plan3_*` (2026-11-03 build: 3,195 actors, **3.14M LOD0 triangles**):

1. **`SM_MainBorder_04` is 73% of the level's triangles.** It's placed 918 times at 2,510 triangles each (2.3M), with complex collision. Fix: our own low-poly trim (a 150 cm extrusion of the same profile, about 30 triangles, box collision), made headless with Geometry Script. Alternatively, a simple box collider plus forced LODs on the pack mesh.
2. **`SM_Slate_01`**: 233 × 2,872 = 670k triangles. A coarser corrugated sheet of our own (about 100–200 triangles) keeps the silhouette.
3. **Default `WorldGridMaterial` slots.** These need an override or a real material whenever they're placed:
   - `SM_MetalPlate_C_001` (its only slot), `SM_Sign_A_001` slot 0, `SM_Cable_A_005`, `SM_AirConditioner_A_001` (both slots), `SM_HouseDoor_A_002` slot 1 (0.2% of its area);
   - `/Engine/BasicShapes/Plane` and `Cube`.
4. **Non-opaque slots** (the generator already overrides the first two): `SM_windows_02` slot 1 and `SM_Door_01*` slot 1 are additive; `SM_Garbage_bag_green_03` is masked.
5. **Complex collision on dense props** (when dressing returns): `SM_Concrete_Block_01` (3.5k), `SM_Garbage_bag_*` (4.6k), `SM_clothes_B_02` (5.8k). Give them simple shapes.
6. **Merging:** per-house merged meshes or Packed Level Actors before the Deck measurement (LESSONS: "Merge per block before any Deck measurement").
7. **VehicleVarietyPack** (2026-11-14):
   - **Textures: done.** Cut to 2048 for the body and 1024 for the rest; see *Vehicle paint* → *Pack size*.
   - **Meshes: Minimum LOD set (2026-11-15, by the user, in the editor):** `SM_Hatchback` 1, `SM_Pickup` 1, `SM_SUV` 2. `SM_SportsCar` and `SM_Truck_Box` aren't placed yet and are unchanged. By the same rule (about 35k triangles at most) they'd take 2 each, after a look at their LOD2 up close. The check that led to it: 50k-106k triangles a vehicle at LOD0, with 5 LODs each down to 7k-14k (no Nanite). The LOD renders from 5 m (`preview/vehiclelod/*_5m_crop.png`) show LOD1 matching LOD0 on every car, and the SUV's LOD2 too. LOD3 shows: the pickup's hood seam opens and the tyres go faceted. Proposed: **Minimum LOD** 1 on `SM_Hatchback` and `SM_Pickup`, 2 on `SM_SUV`. The three placed cars then go from 215k to 102k triangles at most (543k to 270k vertices), drawn three or four times a frame: depth, base, and the moon's shadow cascades within its 30 m dynamic shadow distance.
     - **Minimum LOD is set by hand** in the Static Mesh editor (*LOD Settings → Minimum LOD*). Python can't reach it: `MinLOD` is protected, `set_minimum_lod_for_platform` sets only per-platform overrides (invisible in PIE), and the quality-level min LOD needs a project-wide switch. The bridge can't either: `ObjectTools.get_properties` refuses `MinLOD` under any name. LOD screen sizes can't be read or set headless; the pack's are hand-set (not auto). The bridge's `StaticMeshTools.get_lod_thresholds` / `set_lod_thresholds` reads and sets them live.
     - **Reading it back:** `MinLOD` is searchable in the asset registry, so a non-default value is written into the `.uasset` as a text tag: `grep -aoE "MinLOD.{0,12}" SM_SUV.uasset` shows `MinLOD.....2`. (The `...MinLOD.....0` line is the quality-level one.) With the default (0) the name isn't in the file at all.
     - LOD0 stays in the cooked build unless `r.StaticMesh.StripMinLodDataDuringCooking=1` (not set).
   - **Extras: the user's call.** The demo maps (`Maps/`, 55 MB) and a drivable version of every car (`Skeletons/` and `Blueprints/`, 176 MB). Nothing outside the pack uses them, and the demo maps aren't on the cook list. The drivable cars go only if the game will never have driving.

## Jeepney (2026-11-15)

User: "I need it optimized, there are too many materials and I need to make it a reasonable amount of polygons. Please
export to blender, analyse and optimize." The Fab import (`/Game/Fab/Pinoy_Jeep_DYIP_`, untracked) is left as it was. Ours is
`/Game/ThirdPerson/Vehicles/Jeepney/SM_Jeepney`.

- **Source:** the FBX Fab downloaded is still in the launcher's cache
  (`C:\ProgramData\Epic\EpicGamesLauncher\VaultCache\FabLibrary\Pinoy_Jeep___DYIP__-f6cb56c8\fbx\dyip.fbx`), copied to
  `Saved/AssetGen/import/jeepney_src/`. The Blender work starts from it, not from an export of the import.
- **What was wrong with the Fab import** (`jeepney_inspect_bl.py`, `jeepney_audit_ue.py`):
  - **Size:** 24 separate meshes and 298.6k triangles, with no LODs.
  - **Materials:** 72 sections (so 72 draws a pass), 58 materials (8 unused), every one a flat colour on
    `FBXLegacyPhongSurfaceMaterial`. There are no textures at all.
  - **Collision and lighting:** a convex hull on each mesh, and lightmap resolution 4.
  - **Scale:** about 1/2.5 real (modelled in inches), so 240 x 84 x 98 cm with tyres 32 cm across.
  - **Colours:** they look like 3ds Max placeholders: a green body, purple trim, and Max's default grey (0.588) on
    about half of it. The Fab thumbnail's look (stainless body, painted "PILIPINAS" art, stars, flowers) isn't in the
    files. **Not changed: the user's call.**
  - **Glass:** the windscreen came in opaque grey, though the FBX gives it 85% alpha.
  - **Where the triangles were:** body 43k, rear fenders 39k (19k each), seats 34k, the wheels 26-28k a pair (tread),
    the underside 27k, a flat ceiling sheet 21.5k, the steering wheel 8.7k. 1,258 loose pieces in all, 8 duplicate faces.
- **`SM_Jeepney`:**
  - **Size and pivot:** 601 x 209 x 246 cm at scale 1 (×2.5; tyres 80 cm, roof 207 cm, the antenna to 246). Front +X,
    pivot on the ground under the middle of the length and the wheel track. Left-hand drive; the spare tyre is on the
    left (UE -Y).
  - **Triangles:** LOD0 37.5k, LOD1 18.9k, LOD2 9.5k, LOD3 4.5k (vertices 51k / 31k / 17k / 8k). Screen sizes 1.0 /
    0.45 / 0.22 / 0.1, about 7, 14 and 28 m for the switches. Nanite off.
  - **Slots** (one draw each): `Body` (the painted colours), `Metal` (stainless, the bare grey panels, rims), `Interior`
    (seats, floor, ceiling, steering wheel), `Dark` (tyres, rubber, underside), `Glass`.
  - **Materials:** the four opaque slots share `M_Jeepney`, whose base colour comes from `T_Jeepney_Palette` (64 px,
    uncompressed, 16 KB, nearest, no mips). UV0 points each face at its colour's 4 x 4 px cell. Per instance:
    Roughness, Metallic, Specular. `M_Jeepney_Glass` is translucent and two-sided (Surface TranslucencyVolume), opacity
    0.3.
  - **Look:** the colours are the source's. The instances are non-metallic, as the Fab import is. **`MI_Jeepney_Metal`'s
    `Metallic` is the knob** for the thumbnail's stainless.
  - **Collision:** 11 boxes (`BOXES` in `jeepney_clean_bl.py`), `CTF_USE_SIMPLE_AS_COMPLEX`, Metal surface:
    - solid: the body up to the window sill (122 cm), rear fenders, hood, bumper, both axles, windscreen, roof, the two
      rear corner posts, the spare tyre;
    - open: the window band. A shot through the open sides carries on, as through the motorcab's doorway.
    - The rear entrance is closed up to the sill, so nobody walks in.
  - **Lightmap:** UV1, made in Blender (smart project), named `LightMapUV`, so the FBX import picks it as the lightmap.
    Index 1, resolution 128.
- **How it was cut** (`jeepney_clean_bl.py`):
  1. **Hidden faces:** each face is rendered as an ID colour, one-sided as UE draws it, from 542 places a player could
     see it from. Those are rings 1, 3 and 8 m out at heights 0.35-11 m, plus straight down from 12 m. A face no view
     sees, with no seen face touching it, goes. That's 28.8k triangles, mostly the underside (7.9k) and the inside of
     the rear wheels (6.3k). The glass isn't drawn in this pass, so what's behind it counts as seen. From the lowest view,
     before and after are pixel for pixel the same.
  2. **Cutting:** each part to its budget (`BUDGET`): planar dissolve, then collapse, with normals recomputed (smooth
     to 45 deg). The rear fenders and wheels get more triangles, the flat ceiling sheet 400. The wheels are cut
     material by material (`SPLIT_SHARE`: rim 45%, tyre 40%, hubs and nuts the rest). Cut whole, the collapse kept the
     tread (70% of a wheel) and left the rims octagonal at 3-4 m.
  3. **LODs:** each LOD is cut from the full-detail parts, part by part (`LODS`). Far LODs drop small loose pieces
     (2 / 6 / 20 cm) and, at LOD3, the rails, antenna, mirrors, plates and interior details. A first try that
     collapsed the joined LOD0 instead spent LOD3's triangles on rails and bolts and spiked the panels.
- **Before and after** (`jeepney_preview_ue.py`; renders in `Saved/AssetGen/preview/jeepney/ue_*.png`, side by side in
  `sheet_compare_a.png` / `_b.png` and `sheet_lods.png`; Blender views `before_*`, `culled_*`, `lod<n>_*`, `coll_*`, the
  collision boxes over LOD0. The UE floor and background render black: the engine's BasicShapes meshes don't show in
  these captures.):

  | | Fab import | `SM_Jeepney` |
  |---|---|---|
  | Meshes | 24 | 1 |
  | Triangles (LOD0) | 298,619 | 37,543 (LOD1 18,871, LOD2 9,523, LOD3 4,545) |
  | LODs | none | 4 |
  | Draws a pass (sections) | 72 | 5 |
  | Materials | 58 (50 used) instances of one parent | 5 instances of 2 parents |
  | Texture memory | 0 | 16 KB (one 64 px palette) |
  | Collision | 24 convex hulls, default trace | 11 boxes, simple as complex |
  | Lightmap | UV1, resolution 4 | UV1, resolution 128 |
  | Pixel shader (SM6) | 418 instructions, 10 samplers | 339, 4 (the glass: 1,219 on its small area) |
  | Size | 240 x 84 x 98 cm | 601 x 209 x 246 cm |

  **Traces** (`jeepney_preview_ue.py`, at a placed jeepney):
  - Through the window band side to side, and under the chassis at 15 cm: pass.
  - The body side, the roof (at 207 cm), the hood and the windscreen: hit.

  **Looks:** from the same cameras the colours and shapes match the Fab parts. The seat tufting and the tyre tread are
  gone. Each LOD at its switch distance matches the one before (`sheet_lods.png`).

- **Paint variants (later, not made):** copy `MI_Jeepney_Body` and give it its own `Palette`: a copy of
  `T_Jeepney_Palette.png` with the Body cells recoloured. `jeepney.json` lists the cells (`palette.cells`, `body_cells`)
  and where each colour came from. The other slots keep the original palette.
- **Rerun:** `jeepney_clean_bl.py render`, then `jeepney_import_ue.py` with `JEEPNEY_REIMPORT_MESH=1` (and
  `JEEPNEY_REPLACE_PALETTE=1` if the colours moved), editor closed. Then `jeepney_preview_ue.py -Render`. While no level
  places it, `JEEPNEY_REBUILD_MESH=1` instead deletes and imports it fresh, so every import option (the LOD screen
  sizes too) applies again.
- **Export for maps (2026-11-15):** user: "export the model as an FBX, I will let gpt generate the maps". Neither the Fab
  files nor `SM_Jeepney` have any texture maps. `jeepney_clean_bl.py highpoly`, then `jeepney_export_bl.py render`, write
  to `Saved/AssetGen/export/jeepney/` (UE and `Saved/AssetGen/import/` unchanged):
  - **`SM_Jeepney_LOD0.fbx`:** LOD0 from `SM_Jeepney.fbx`.
    - **Triangulated:** 37,458 faces in, 37,542 triangles out (beauty, custom normals kept; 47 of the corners' normals
      differ by more than 0.001). UE had triangulated it on import; now the maps and UE use the same triangles.
    - **UV0 `UVMap`:** the texture unwrap (below). **UV1 `PaletteUV`:** the palette cells it had in UV0.
    - MikkTSpace tangents on UV0, `T_Jeepney_BaseColor_Ref` embedded.
  - **`SM_Jeepney_HighPoly.fbx`:** the parts after culling, at full detail, with the source's own normals and
    materials: 277,734 triangles, 24 parts. Same bounds as LOD0 to the millimetre.
  - **The PNGs:** `T_Jeepney_BaseColor_Ref.png` (the palette baked onto UV0; every triangle with an inradius over 2 px
    checked against its palette cell: 0 off), `T_Jeepney_SlotID.png` (Body red, Metal blue, Interior green, Dark
    magenta, Glass cyan), `T_Jeepney_UVLayout.png`, all 2048.
  - **`README_maps.txt`:** the notes for whoever makes the maps (what's in the files, and what to send back).
  - **The unwrap:** Blender's smart project cut this mesh into ~6,700 islands at any angle limit, because decimation
    left the normals noisy (1.5% of the square used with an 8 px margin, 25% with 2 px). Seams on sharp edges plus an
    angle-based unwrap folded (2-4k flipped faces). So, in `jeepney_export_bl.py`:
    1. **Box charts:** each face goes to one of six axes by its smoothed normal (`SMOOTH_ITER`), never one it faces
       less than `MIN_DOT`, so a projection can't flip it. Edge-connected faces on one axis form a chart; charts under
       `MIN_CHART` join a neighbour where they can. 4,996 charts.
    2. **Grown:** neighbouring charts merge, longest shared border first, while the result stays a disc (the shared
       border is one path: shared vertices minus shared edges = 1) and nearly flat in total (|integrated Gaussian
       curvature| ≤ `MAX_K`). A tube unrolls into one strip, a dome doesn't. 2,472 regions.
    3. **Unwrapped:** angle-based, seams on the region borders. A region that flips or stretches (over 5% of its area
       off its own texel density by 2x) goes back to its box charts, projected flat: 45 regions.
    4. **Folds:** an angle-based unwrap of a long strip can fold over itself; that is where every overlap came from,
       not the packer. They're found exactly, island by island, with a separating-axis test on candidate triangle
       pairs. A folding region goes back to box charts, a box chart's folding faces go on their own (285 faces), and
       this repeats until none are left (3 rounds).
    5. **Packed:** every island to the same texel density (`average_islands_scale`), then the concave packer, margin
       `MARGIN` = 0.002 of the width (4 px at 2048). The packer is deterministic: the same input gives the same layout.
    6. **Checked:** every triangle rasterised at 2048 gives 0 pixels covered twice, and 0 faces flip.
  - **Result:** 3,312 islands, 27.8% of the square used, 0.94 px/cm at 2048. 95% of the surface is within 0.8-1.25 of
    the average texel density, 99.4% within 0.5-2. The ceiling is the thin rails and bars: 53% of the triangles, and
    their margins cost more than they hold.
  - **Keep the exported file:** the maps fit its UV0 only. Rerunning the cleaner (or the export, after any change)
    can change UV0.
  - **Return path (not built):**
    - LOD0 from this FBX replaces `SM_Jeepney`'s LOD0 (UV0 maps, UV1 palette).
    - `M_Jeepney` reads the palette from TexCoord 1 and the maps from 0, and the lightmap moves to its own channel.
    - LOD1-3 need UV0 too (transferred from LOD0 by nearest surface) or a material without the maps.
    - UE treats imported normal maps as DirectX: if the maps come back OpenGL, flip the green on import.
    - *Textures* below builds this path (LOD UVs, slots) for our own maps; GPT's would slot into the same place.
- **Three texture sets (2026-11-15, second pass):** the user, from the editor: "Textures look bad, are the textures
  too low res", "the wheels have no detailed threads too", "Its ok if we need to use multiple textures at his point".
  - **Measured** (UV area per surface area, LOD0, `jeepney_textures_bl.py`'s first pass against two pack cars):

    | | map | px/cm |
    |---|---|---|
    | Pickup body / Sedan body | 2048 | 5.0 / 4.5 |
    | Pickup underside, interior; Sedan chassis, interior | 1024 | 2.6, 2.9; 2.0, 2.4 |
    | Jeepney, everything on one map | 2048 | 0.94 |

    The pack mirrors its halves (UV area 1.3 on the Pickup's body), and the jeepney has 2-3x a car's surface (48 m² of
    body alone, 131 m² all in).
  - **Now** (`jeepney_uv_bl.py`, then `jeepney_textures_bl.py`): Body 2048 at **2.8 px/cm**, Trim (Metal, Dark) 2048
    at **2.1**, Interior 1024 at **1.8**, the tyres **2.85**.
    - The right half mirrors the left where it matches within 2 cm: Body 82%, Trim 72%, Interior 66% of the area.
    - The other four wheels copy the front left one where they match within 2.5 cm.
    - Space weighted: undersides 0.3, the cabin's inner walls 0.5, the roof top 0.7, the ceiling 0.5, the wheel 2.
  - **Bakes:** only the originals are baked (a copy shares its original's texels). AO is cast against the whole
    LOD0. LOD1-3 take UV0 only from LOD0 faces of their own set.
  - **The tread** is in the high-poly (lug blocks round the shoulder) and in the normal map. It didn't read on near-black
    rough rubber, so the rubber is lighter (sRGB 46), and the high-poly's curvature now darkens crevices and lightens
    worn edges in every diffuse, much more on rubber.
  - **Streaks** softened (7/m across, not 22; 0.25 darkening): up close they read as ribbed panels.
  - **Memory: 24.7 MB** (Body set with mask 11.3, Trim 10.7, Interior 2.7), against 11.3 for the one-map version.
  - `MI_Jeepney_Interior` was taken (the palette version's instance), so the interior's is `MI_Jeepney_Cabin`.
  - **Stainless pipes** (user: "theres alot of artifacts on the stainless pipes", "isolate those parts, we will use
    material mettalic on them") have their own slot, `Stainless`, with a plain `M_Jeepney_Stainless` /
    `MI_Jeepney_Stainless` (Color, Metallic 1, Roughness 0.3) and no texture.
    - **What counts:** all of the source's "stain" (cell 11: the cage, the rear frame, seat frames), and every other
      stainless or chrome piece that's a tube or bar.
    - **The tube test:** rays in from 60% of its area meet its own far wall within 8 cm, and the tube length its area
      and thickness imply is under 5x its bounding size. A 1 cm fender implies ~26x and stays textured.
    - **Result:** 235 pieces, 9.8 m². LOD1-3 faces within 3 cm of a LOD0 pipe join the slot.
    - **UVs:** world scale (1 unit = 1 m, islands moved by whole units to near 0-1), for a tiling brushed-metal texture
      later. In the preview rig's black void a plain metal looks dark (it reflects its surroundings).
    - **Freed texture space:** Trim 2.1 → 2.5 px/cm.
  - **Copies that can't map** (`jeepney_uv_bl.py`):
    - **Corners off the island:** a copy whose corners don't all land within 1 cm on its original's island smears
      another part's texture across itself (a dark oval on the roof). It becomes an original, and the unwrap runs
      again: 2,191 at first, then 8, then 1 a round. After 6 rounds any left stay copies, one flat colour from their
      middle.
    - **Crossing the middle:** a face that crosses the middle (the roof's big triangles) is never a copy, since its
      mirror image falls on two islands.
    - **Stacked panels:** a copy's (and an LOD face's) original is the nearest face facing the same way, so the
      source's stacked panels don't hand an outer face the sheet under it.
  - **LOD1-3:** a face with a corner more than 2 cm off its LOD0 island takes one flat colour from its middle (~1,000-1,300
    faces per LOD). At 7 m and further it doesn't show, where the smear did. The previews' 11.5 m shots draw LOD1.
  - **The pickup's wheels** (user: "the wheels are looking bad still, an you actually take the wheel from the pickup,
    scale it the same size as the jeepney tires and spare, and use that instead?"):
    - **Export:** `jeepney_wheels_export_ue.py` exports `SM_Pickup` (LOD0).
    - **Swap:** `jeepney_wheels_bl.py` takes its front left wheel: the tyre, 864 triangles, 61 cm across and 19 wide,
      and everything inside its box (rim, hub, nuts), 3,237 triangles in all, with its own UVs on `M_Pickup_Under`.
      - **Scale and place:** scaled to 79 cm across (the median of the jeepney's five tyres, measured at the far end of
        their Dark faces from the axle) and 26 cm wide, then put at the four road wheels and the spare. The right side's
        are turned 180°, not mirrored.
      - **Cut:** the jeepney's own wheel faces (Metal and Dark, inside each wheel's cylinder; the spare's 22 cm either
        side, as its tyre was wider) come out of every LOD.
      - **Slot:** the new wheels are in a slot of their own, `Wheels`, which takes the pack's `M_Pickup_Under`.
      - **LODs:** LOD1-3 take the wheel cut to 50 / 25 / 12% of its triangles, and every LOD's lightmap UV is made
        again.
    - **Result:** `SM_Jeepney_Wheels.fbx`, LODs 46.4k / 23.3k / 11.7k / 5.7k triangles (the pickup's wheel is 3.2k a
      wheel against the old 1.5k). `jeepney_textures_ue.py` imports it by default (`JEEPNEY_MESH_FBX` for another).
    - **Left over:** the wheels' old islands in the Trim set are unused space now. A re-unwrap without them
      (`jeepney_uv_bl.py`, then the bake) would give the Trim set more density.
  - **Route text (2026-11-16):** the user: "next I need text on either side for the route. Do it on the BP", "I need to be able to just set it in blueprint, not in the material", placement "Cream window band".
    - `BP_Jeepney` (`jeepney_bp_ue.py`): DefaultSceneRoot > Body (`SM_Jeepney`) > `RouteLeft`, `RouteRight` (TextRender), 9 cm near-black letters, centred on the band's long stripe (x -160 to 0 cm, z 118, sloping ~4° to the front), 2 cm off the panel (it reaches 86.5 cm out; at 85.9 the text was hidden inside it). Facing: yaw -90 on the left (-Y), +90 on the right.
    - Blank by default (route names are the user's). On a placed jeepney, set **Route** (category Jeepney, instance editable Text): the construction script puts it on both sides. The variable and construction script were added through the editor bridge ("Yes, use the bridge"), not by the script, so a fresh build from `jeepney_bp_ue.py` would lack them. Checked: compiled clean (warnings as errors), and a render with Route set in memory shows it on both sides.
    - Learned: setting a component's rotation on a spawned Blueprint actor reruns its construction and replaces the components; deleting and re-creating a Blueprint in one commandlet gives an empty one (edit the templates in place instead).
  - **On `SM_Jeepney`** (`jeepney_textures_ue.py`, `JEEPNEY_TEX_APPLY=1`, editor closed):
    - **Slots:** Body `MI_Jeepney_Paint_Stock`, Metal and Dark `MI_Jeepney_Trim`, Interior `MI_Jeepney_Cabin`, Glass
      `MI_Jeepney_Glass`, Stainless `MI_Jeepney_Stainless`.
    - **Audit:** 6 sections, LODs, lightmap and boxes as before.
    - **Unused now:** the one-map `T_Jeepney_D/ORM/N/PaintMask`.
- **Textures (2026-11-15):**
  - **The ask:** "can you generate textures and create new matrials for the jeepney so it looks close to the vehicle pack
    assets?", "also see if you can generate normal maps for it", "just do your best to make them asset aligned".
  - **How:** `jeepney_textures_bl.py` (Blender; `cached` reuses the bakes), then `jeepney_textures_ue.py` (new assets),
    then `jeepney_textures_preview_ue.py -Render`. They work on the export's UV0, so maps from GPT would fit the same
    mesh.
  - **The look, as the packs do it:** a diffuse with the grime in it, ORM (R AO, G roughness, B metallic), a normal
    map, and the body on our `M_VehiclePaint`, so it recolours like the cars.
    - **Roles:** each palette cell's part got a role (`CELL_ROLE`; from renders of each cell on the model). Paint: body
      sides, hood, roof, cowl, visor, front mudguards. Cream: the window band, kept when the paint changes. Stainless:
      rear fenders, side trim, rails, the rear frame. Chrome: grille, hood strips, mirrors, hub caps, badge. Also steel
      rims, chassis, black trim, rubber, maroon vinyl seats, floor, ceiling, dashboard, lamps (red at the back, amber
      at the front) and glass. The stock paint is a sun-faded red, sRGB (150, 46, 42).
    - **Wear:** sun fade on the paint's tops, edge scuffs and chips to primer (from the high-poly's pointiness),
      grime in the crevices (AO), road dirt from the ground up and round the wheels, dust on top, streaks down the
      sides. All from baked position and normal and 3D noise, so nothing breaks at a seam.
  - **Normal map:** baked from `SM_Jeepney_HighPoly.fbx` onto LOD0, rays from 1.2 cm out to 4 cm in, then flipped to
    DirectX. A texel tilted more than ~60° off LOD0's own normal is a ray that hit the wrong surface; those (4.7%) fade
    to flat.
  - **AO is ray-cast, not a Cycles bake.** The source's panels are stacked (trim a few cm in front of the paint,
    double shells): an AO bake counts their backs as cover, and whole body sides came out black. Here every other
    texel casts 16 rays to 60 cm against LOD0, passing through faces met from behind and through the glass.
  - **The paint mask** covers the paint whether it's dirty or not, so grime on a repaint is darker paint, as on the
    cars. Left out where dirty, the stock red's grime showed through as red stains. Chips are all or nothing: half-chipped
    texels kept red specks. `PaintRef` comes from the clean paint.
  - **LODs:** LOD1-3 get UV0 from LOD0. Each face takes the one LOD0 island under its middle, and its corners land on
    that island's nearest point, so no face spans two islands. Corners more than 2 cm off their island: 1,294 / 1,842 /
    2,049 (they stretch an island's edge a little; seen only at 14 m and further). The FBX lists a LOD group's children
    in the order they were linked to the scene, and UE numbers the LODs by it.
  - **Assets** (`/Game/ThirdPerson/Vehicles/Jeepney/`): `Textures/T_Jeepney_D` (2048, BC1), `T_Jeepney_ORM` (2048,
    masks), `T_Jeepney_N` (2048, normal map), `T_Jeepney_PaintMask` (1024, masks): **11.3 MB** with mips (2.67 + 2.67 +
    5.33 + 0.67). A pack car's 2048 body set alone is about 10.7 MB.
    - `Materials/MI_Jeepney_Paint_Stock` (Body) and `MI_Jeepney_Trim` (Metal, Interior, Dark): `M_VehiclePaint`, no
      emissive (daylight; the lamps are lit only in their colours). Glass keeps `MI_Jeepney_Glass`.
    - A colour is a copy of `MI_Jeepney_Paint_Stock` with `PaintAmount` 1 and its own `PaintColor`, named
      `MI_Jeepney_Paint_<Colour>` (`vehiclepaint_palette.py` has the cars' colours). None made yet.
  - **Switched over (2026-11-15):** `jeepney_textures_ue.py` with `JEEPNEY_TEX_APPLY=1`, editor closed (`Lvl_01_Slum`
    places it).
    - It reimports `SM_Jeepney` in place from `SM_Jeepney_Textured.fbx` (UV0 texture, UV1 lightmap, the palette UV
      gone), puts the instances on its slots, and sets collision and lightmap again.
    - The audit afterwards matches the palette version's LODs, collision and lightmap.
    - `M_Jeepney`, `MI_Jeepney_Body/Metal/Interior/Dark` and `T_Jeepney_Palette` are now unused, but kept.
    - `jeepney_import_ue.py` with `JEEPNEY_REIMPORT_MESH=1` would bring the palette version back: its UV0, and its
      slots on the palette materials.
- **Learned:**
  - The FBX LOD group comes from an Empty with the custom property `fbx_type = "LodGroup"` (Blender 4.0's exporter
    writes it as the node's type), its LOD meshes as children, and `import_mesh_lods` on in UE.
  - A legacy FBX import that doesn't generate lightmap UVs sets lightmap index 1 itself, and a UV set named
    `LightMapUV` is picked as the lightmap wherever it is.
  - `FbxImportUI.auto_compute_lod_distances` off plus `lod_distance0-3` sets the screen sizes after the build.
    `minimum_lod_number` sets Minimum LOD the same way: the only scripted route to it, since `MinLOD` is protected.
  - In Blender 4.0, a held `me.uv_layers[...]` goes stale once edit mode or `bm.to_mesh` rewrites the mesh:
    `foreach_get` on it read old data once and crashed Blender (access violation) the next time. Fetch the layer by name
    each time.
  - Face-ID renders in Blender: a FLOAT_COLOR corner attribute with each face's ID in 8-bit steps, Workbench FLAT and
    VERTEX colour, AA off, view transform **Raw** and dither 0. The PNG then gives the IDs back byte for byte (0 bad
    pixels in 542 views).

## Door without a window (2026-11-15)

User: "SM_Door_01 has a window, can you use blender to remove it and just make it flat, then fix the texture so that it fits the
door", "make it a copy of the door". Favela's `SM_Door_01` (the swing doors' default leaf) is untouched; the copy is
`/Game/ThirdPerson/Doors/SM_Door_01_Solid` with `MI_Door_01_Solid` (on the original's `M_Bricks_01`, Wood surface) and
`T_Door_01_Solid_BC` / `_N` / `_ORM`.

- `door01_export_ue.py` (headless, read-only): the door's FBX and its textures to `Saved/AssetGen/door01/`.
- `door01_solid_bl.py` (Blender): deletes the glass and everything in the opening (the reveal through the slab, and the bead that
  sits 1.2 cm proud of both faces), fills the opening flat on both faces, and maps the new faces with each face's own planar UVs
  (fitted on the slab faces in that face's area of the texture, exact to 0.0001). On copies of the three textures, each window area
  (and its painted frame) gets the paint round it carried across (a Coons patch from the four edges) plus only the fine grain of the
  door below (patch minus its blur), matched to the surrounding tone; the front, whose door below is clean, borrows the back's grain.
  Writes `SM_Door_01_Solid.fbx`, the textures and `preview_bc.png`.
- `door01_import_ue.py` (headless, new assets; `DOOR01_REPLACE=1` reimports our copies in place): box collision, lightmap UVs
  generated, no Nanite. Same size and pivot as the original (106.6 × 19.4 × 217.7 cm), 1,136 triangles, one slot.
- The front's old window area reads as a slightly grimier patch up close.
- **Collision (fixed 2026-11-15; user: "the enemies and bullets pass through it"):** the import's `add_simple_collisions(BOX)` left
  the mesh with no collision at all (headless, after the in-place reimport; it reported nothing), so shots went through the swing
  doors. Now one convex hull (bridge `generate_convex_collisions`, hull count 1), the same envelope as the original's box
  (106.6 × 19.4 × 217.7, handles included); saved. `door01_collision_ue.py` reads both meshes' collision. Pawns walking through a
  swing door's leaf is by design (the push zone swings it; spec *Swinging doors*).

## Missing assets

- **Jeepney and tricycle stand-ins:** no pack has them. They're out under the blockouts-only rule (`Claude-Rules.md` §8) until the user asks. *(Since then: the motorcab and `SM_Jeepney`, from Fab; see *Motorcab* and *Jeepney*.)*
- **Court lines decal and hoop:** not needed. The court left the layout on 2026-11-02.
- **Hollow-block (CHB) texture:** covered by the procedural `M_BackAlleys_CHB`. Since 2026-11-03 there's also a
  texture-based one, `MI_BackAlleys_HollowBlocks` (GPT's original), used on walls with no doors or windows (`Claude-Rules.md` §8).
