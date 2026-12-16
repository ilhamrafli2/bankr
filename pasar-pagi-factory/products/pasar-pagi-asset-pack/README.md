# Morning Market — Cozy Southeast Asian Street Market Pack

A cozy, stylized low-poly 3D asset pack of an Indonesian morning street
market (*pasar pagi*): striped-awning stalls, push carts (*gerobak*),
plastic chairs, chili and tomato piles, banana bunches, a glass food
display case (*etalase*), paper lanterns, a city bicycle, and more.
Built for cozy games, dioramas, farming/market sims, and stylized
mobile or web titles.

**47 unique props** · flat solid-color materials (no textures
to manage) · real-world meter scale · origin at the base center of every
prop, so props drop straight onto your ground plane.

## What's inside

| Category | Props |
|---|---|
| Stalls & carts | Stall_Vegetable, Stall_Fruit, Stall_WarungFood, Cart_GerobakBakso (meatball-soup cart with glass case), Cart_GerobakSayur (vegetable push cart) |
| Furniture | Table_Wood, Bench_Wood, Chair_Plastic (classic red monobloc), DisplayCase_Glass (etalase), Sign_MenuBoard (A-frame chalkboard) |
| Market goods | Crate_Wood, Basket_Bamboo, Sack_Rice, Scale_Analog, Umbrella_Market, Egg_Tray, Bread_Loaves, Cake_KueTray (lapis legit, klepon, onde-onde), Fish_Tray |
| Produce | Veg_ChiliPile, Veg_TomatoPile, Veg_CabbagePile, Veg_CarrotBunch, Fruit_BananaBunch, Fruit_OrangePile, Fruit_Watermelon (whole + cut half), Fruit_Pineapple |
| Kitchen & tableware | Stove_Portable, Pot_Large, Wok_Frying, Kettle_Teko, Glass_Tea, Plate_RiceMeal, Bottle_SoySauce, Bottle_ChiliSauce |
| Lighting | Lantern_Paper, Lamp_HangingBulb |
| Environment | Tree_Shade, Plant_Pot, Fence_Bamboo, Tile_Sidewalk, Wall_WarungModular, Roof_CorrugatedTile, UtilityPole (with sagging wires), TrashBin, Bucket_Ember, Bicycle_City |

Plus a ready-made composed market scene (stalls, carts, seating,
lantern string, backdrop buildings) as a single combined file.

## Formats

- `exports/glb/` — one **GLB** per prop (47 files)
- `exports/obj/` — one **OBJ + MTL** per prop (47 pairs)
- `exports/PasarPagi_FullScene.glb` — composed hero scene, GLB
- `exports/PasarPagi_FullScene.fbx` — composed hero scene, FBX (binary)
- `exports/blend/PasarPagi_Source.blend` — Blender source with two
  scenes: `Catalog` (all props in a grid) and `HeroScene` (composed market)
- `preview/` — hero render, labeled contact sheet of every prop, and
  individual transparent-background thumbnails per prop

## Technical details

- **Scale:** 1 unit = 1 meter. A stall is ~2.3 m wide, a table top sits
  at 0.78 m, a chair seat at ~0.45 m. (The utility pole is ~5.2 m tall.)
- **Origin/pivot:** base center of each prop (z = 0 at the bottom), so
  snapping to ground/floor is trivial.
- **Geometry:** single joined mesh per prop, 84,488 triangles
  across all 47 unique props (average ~1,797 per prop) —
  friendly for mobile and web.
- **Materials:** flat solid colors (Principled BSDF, no image textures,
  no UV dependency). Recolor by editing the material color. Glass and
  tea use simple alpha transparency.
- **Orientation:** props face -Y in Blender (front toward viewer in
  default view); GLB/FBX exporters convert axes per format standard.

## Importing

**Godot 4** — Drag any `.glb` into your project filesystem; Godot imports
it as a scene automatically. Instance it and place at y = 0. Materials
import as StandardMaterial3D with the flat colors intact.

**Unity** — Install the free *glTFast* package (Package Manager) for GLB,
or import `PasarPagi_FullScene.fbx` / individual OBJ files directly via
Assets → Import New Asset. Set model scale factor to 1 (meters).

**Unreal Engine** — File → Import Into Level accepts GLB (via the
glTF importer plugin, enabled by default in UE5) and FBX. Units are
centimeters in Unreal; the importer converts meters automatically.

**Blender** — Open `PasarPagi_Source.blend`, or File → Import → glTF 2.0
for any GLB. Append individual props from the `Catalog` scene.

## License

Use in commercial and non-commercial games and projects is allowed,
including modification. Redistribution or resale of the raw asset files
(including as part of another asset pack) is not allowed. See
`LICENSE.txt` for the full text.

## Disclosure

This pack was authored procedurally in code (a Blender Python build
script generating every prop from primitives) with AI assistance, then
rendered, inspected, and quality-checked through a human-directed
pipeline. No third-party models, textures, or stock assets are included.
