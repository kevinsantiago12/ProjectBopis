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
| `motorcab_import_ue.py` | Headless, new assets only (switches to delete and rebuild: see its docstring). Mesh, textures, `M_Motorcab`, the variant instances. |
| `motorcab_preview_ue.py` | Headless with `-Render`. Every variant in a throwaway map, then the nose text close up, to `Saved/AssetGen/preview/motorcab/ue_*.png`. `MOTORCAB_SHOTS=text` renders only those. |
| `vehiclepaint_export_ue.py` | Headless, read-only. The VehicleVarietyPack body textures (diffuse, ORM, emissive) as PNG in `Saved/AssetGen/export/vehiclepack/`. See *Vehicle paint*. |
| `vehiclepaint_masks_bl.py` | Blender (numpy). The paint masks and each paint's reference brightness, in `Saved/AssetGen/import/vehiclepaint/`. `preview` writes mask overlays and a navy repaint. |
| `vehiclepaint_import_ue.py` | Headless, new assets only. `M_VehiclePaint`, the masks and the colour instances, in `/Game/ThirdPerson/Vehicles/VehiclePaint`. |
| `vehiclepaint_preview_ue.py` | Headless with `-Render`. Each vehicle in all its colours, to `Saved/AssetGen/preview/vehiclepaint/ue_*.png`. `VEHPAINT_TRY=1` checks new masks and colours in memory first. |
| `vehiclepaint_palette.py` | The paint colours, shared by the import and the preview. |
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
  (+Y). Pivot at the footprint's centre. 12.5k triangles, slots Bike, Cab, BikeSpokes and CabSpokes, complex-as-simple collision, Metal
  surface.
  **No LODs yet:** `set_lods` returns -1 headless. Set them in the Static Mesh editor (LOD settings).
- **Spoke wheels (2026-11-14):** user: "the wheels look off, white areas supposed to be transparent". The wheels are
  flat discs whose base colour alpha cuts out the gaps between the spokes, and dropping the alpha left them white.
  Now the discs (120 faces, two per wheel) are slots `BikeSpokes` and `CabSpokes` with `MI_Motorcab_Bike_Spokes` and
  `MI_Motorcab_Cab_Spokes`. Those override the blend mode to Masked, with the opacity mask from `PaintMask` B (the
  alpha), so only the discs pay for masking. They're the same on every colour variant. The collision is still the solid
  disc. A face counts as disc when over 1% of the texels its UVs cover are holes. A first pass that sampled a few
  points per face missed 4 ("still a chunk left").
  - **Cost:** two more mesh sections (4 instead of 2), so two more draws a cab in each pass (depth, base, each shadow
    cascade). The masked pixels run their pixel shader in the depth and shadow passes too, but only on the wheels'
    small screen area. No extra texture or sample, since the alpha rides in the mask the material already samples. Far
    cheaper than the Fab's translucency. Once LODs exist, the spoke sections on LOD1+ can map to an opaque instance.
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

## Vehicle paint (2026-11-14)

User: "Check if this pack vehicles support color variations or if we need to create new ones", then "all5, but make
it so its an MI for color variants".

The VehicleVarietyPack didn't support it: each body material samples its diffuse straight into Base Color, with the
paint baked in. Its only parameter is the lamps' emissive intensity. The pack is left as it is. The variants live in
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
  The pack's own textures are 4K and the meshes 50k-106k triangles, which is the bigger cost: see *Open items*.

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
7. **VehicleVarietyPack** (2026-11-14): 50k-106k triangles a vehicle at LOD0 (5 LODs each, no Nanite), and 4K textures, about four sets a vehicle. Parked cars would want lower max texture sizes (2K) and checked LOD distances before many go into a street.

## Missing assets

- **Jeepney and tricycle stand-ins:** no pack has them. They're out under the blockouts-only rule (`Claude-Rules.md` §8) until the user asks.
- **Court lines decal and hoop:** not needed. The court left the layout on 2026-11-02.
- **Hollow-block (CHB) texture:** covered by the procedural `M_BackAlleys_CHB`. Since 2026-11-03 there's also a
  texture-based one, `MI_BackAlleys_HollowBlocks` (GPT's original), used on walls with no doors or windows (`Claude-Rules.md` §8).
