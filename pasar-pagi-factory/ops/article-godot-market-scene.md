# How to Build a Cozy Southeast Asian Market Scene in Godot (and Unity)

*Draft artikel orisinal untuk situs sendiri. Placeholder [PROP_COUNT] diganti angka final sebelum publish. Estimasi baca 5 menit.*

Most low-poly asset packs give you a medieval village. If your game is set in Southeast Asia — a shop-keeper sim, a cozy life sim, an RPG town with a morning market — you need different props: striped market stalls, a small warung, street-food carts, crates of produce and spices, woven baskets, hanging scales, plastic stools. This guide shows how to turn a set of low-poly market props into a scene that actually reads as *pasar pagi*, the Indonesian morning market, in Godot 4. The same steps work in Unity with GLB/FBX import.

## 1. Start with scale and a ground plan
Use real-world scale (1 unit = 1 metre) and block out the market before placing detail: a main lane 3–4 m wide, stalls facing the lane, a warung or food cart anchoring one corner, and a second narrower lane behind the stalls for depth. Keep a 1.7 m character capsule in the scene while you work — stall counters around 0.9 m high and awnings starting near 2 m will immediately look right or wrong against it.

## 2. Import cleanly
In Godot, drop the `.glb` files into your project; they import as scenes you can instance. In Unity, import GLB via a glTF importer or use the OBJ/FBX versions. Two checks save hours later: origins should sit at ground level so props snap to the floor, and materials should be few — a pack that shares one palette texture and one material lets a whole market render in very few draw calls, which matters on web and mobile.

## 3. Compose in layers, not rows
A believable market is dense at eye level and messy in a controlled way:
- **Anchor layer:** stalls, warung, food carts — the big silhouettes.
- **Goods layer:** produce crates, spice sacks, baskets, jars on and under counters. Repeat a crate three times with different rotations rather than lining up unique props.
- **Life layer:** stools, a parked cart, umbrellas, hanging signs with blank boards you can texture yourself, puddle-dark ground decals or rugs under stalls.
- **Edge layer:** fences, banana or palm trees, a lantern post, distant rooftops. The scene should end with a suggestion of the town, not a void.

Leave one lane slightly crooked. Perfect grids read as a supermarket car park; a stall rotated 4 degrees reads as a market.

## 4. Morning light does half the work
Pasar pagi is a lighting condition as much as a place. Use a warm directional light at a low angle (early sun), soft shadows, and a slightly warm ambient/hemisphere colour. In Godot, a `DirectionalLight3D` with warm colour plus `WorldEnvironment` ambient from a pale sky gives the look; in Unity, the same with a warm directional light and fog in a warm grey. Flat-shaded low-poly props with a limited palette respond especially well — the palette stays coherent while light creates the mood. Test a second preset for dusk/night-market: cooler ambient, warm point lights under awnings.

## 5. Performance budget
A full market corner built from [PROP_COUNT] props at a few hundred triangles each is trivial for desktop and fine for web/mobile if materials are shared. Instance repeated crates and stools instead of duplicating meshes, keep shadow-casting to the anchor layer, and bake or fake contact shadows under stalls if you target low-end devices.

## 6. Make it playable
Add simple box colliders to stalls and carts, keep the main lane at least 2 m clear for character movement, and place interactable counters facing the lane. If you are prototyping a shop-keeper loop, the scene doubles as your test level: customers path down the lane, stop at counters, and queue — exactly the layout a morning market already gives you.

## Try it with a free sampler
We built **Morning Market**, a cozy Southeast Asian street-market pack ([PROP_COUNT] low-poly props, GLB/OBJ), and a free browser mini-game, *Morning Market Rush*, using the same props in a real scene. Download the free sampler from the product page, drop the stalls into your project, and check scale and style before buying anything. [LINK_PRODUK]

*Disclosure: the Morning Market models are generated procedurally with Python/Blender scripts written with AI coding assistance, then curated and checked by hand.*
