# The Rumbling • model review

Open [the still gallery](review.html) to compare the 17 camera and model studies. Use the arrows to change views or open an image at its original size. [The Blender file](rumbling-review.blend) includes the meshes and scene cameras. Use the scene picker at the top to switch views. Use Cycles for the materials, displacement and lights. Volumes can obscure the scene in Solid view, so hide the relevant smoke objects or switch to rendered view.

## Scale and shape

The reference for size is the manga view facing the formation. The outer crown rises about three visible front-row heights above the steam, excluding the long upward spines. Perspective and the hidden feet make this a screen-space estimate. I used roughly 50 m for the standing Wall Titan in the scene. I used the side and rear images to shape the forward bend, fan of spines, thin suspension lines, shoulder blades, hands and narrowing pelvis. The camera cuts off the highest spines in the frontal view as it does in the panel. Use the full model views to inspect them.

The harbor camera uses the supplied 840 × 472 frame. The two inner breakwater tips project near (410, 183) and (449, 185). The right quay includes a recessed berth, the left wall has an angled return and the central fingers have individual lengths. Areas behind the visible buildings are inferred. Architecture repeats across parcels and some background details are simplified.

## Performance and look

| Study | Source cue and treatment |
| --- | --- |
| Wall Titan | 03:03–03:05 of Rumbling.mp4. Fine highlights run along muscle fibres. Tendon borders separate the abdominal sections. The formation uses linked copies of one principal sculpt. |
| Founding Titan | 03:35–03:39. Dark upper facial planes, slanted eyes, lateral teeth, asymmetric locks and a long curtain of hair. |
| Naval sequence | The broadside precedes the underwater insert. At 02:20–02:22 the body travels headfirst, parallel to the surface. Arms lie alongside the torso as shell trails cut across the frame. This is a pose and composition study. |
| Steam and smoke | Distinct Blender volume materials for condensation at the sea surface, funnel exhaust, gun smoke and distant haze. |
| Sea | Directional wave displacement combines long swell, wind ripples and local disturbances. The harbor uses a lower wave amplitude. A mesh attribute drives white water near hulls and the Titan front. The water in this file is sampled at one instant. |
| Lighting | Warm glancing key, cool fill, dark facial planes and selective rim light. The colors are a stylized interpretation of the supplied frames. |

The stills are a review stage. The models have no final animation rigs. The street, smoke, water and formation are separate layouts. The procedural wake is not a baked liquid simulation. No revised video has been rendered. The confirmed soundtrack source is the stereo opening in the local file ending in Tmyd04xkr6E.webm. Its separate end card starts after the song.

## Reference and technical checks

I used the supplied video and panels as primary art direction. I also compared public preview images for [the front silhouette](https://sketchfab.com/3d-models/aot-4-eren-founding-titan-fv-3d-model-af2213be24e04460ba155ca0c65c4ad1), [the suspension geometry](https://sketchfab.com/3d-models/erens-founding-titan-aot-5471944afde847f6aeb211bd72f592a6), [muscle direction](https://sketchfab.com/3d-models/colossal-titan-e031a57fd4bf411f8e893361676b4544) and [body proportions](https://sketchfab.com/3d-models/colossal-titan-8f0251b165344c149d7a939bdfce49bb). No external mesh was imported.

[CGWORLD's compositing coverage](https://cgworld.jp/feature/202104-shingekifs-cmp.html) informed the separation of material color, scene light and atmosphere. The [Blender Bump node guide](https://docs.blender.org/manual/en/3.0/render/shader_nodes/vector/bump.html) describes relief from a height input. The [Shader to RGB guide](https://docs.blender.org/manual/en/5.2/render/shader_nodes/color/shader_to_rgb.html) covers an EEVEE-specific option. These previews use Cycles with custom face colors, longitudinal UVs, sculpted accents and low bump strength.
