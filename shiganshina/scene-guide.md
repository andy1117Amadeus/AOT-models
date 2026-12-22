# Shiganshina • The intact district

Open [shiganshina-refined.blend](shiganshina-refined.blend) in Blender 5.2.3. The southwest survey is the active camera. Cycles renders the textures, weathering and distance haze. The saved solid viewport uses material colors for faster navigation. All 20 source images are packed.

## Camera guide

| Camera | View |
| --- | --- |
| [A](renders/01-district.png) | Southwest aerial, showing the curved south wall and straight returns |
| [R](renders/02-panorama.png) | Southern rampart, clock tower and eastern canal |
| [G](renders/03-rooftops.png) | Half-timbered houses, dormers and the church |
| [C](renders/04-gate.png) | Southern gate and lift machinery |
| [S](renders/05-canal.png) | Barges, elevated crossings and the water gate |
| [H](renders/06-fountain.png) | Market fountain and belfry |
| [M](renders/07-east.png) | Eastern aerial and the northern wards |

The seven original cameras remain available. Select a camera in the Outliner and press Ctrl + Numpad 0 to make it active. Numpad 0 switches between camera view and free navigation.

## Editing

The southern streets and church reuse the original scene. The straight returns connect the existing 330 m radius arc to Wall Maria, 300 m farther north. The added houses share 48 mesh designs across 647 placements. Make a mesh single-user before editing one house independently. The added objects are grouped under **Shiganshina | Second pass**. The original wall, canal, ground surroundings, square and materials also have edits in this copy.

The three supplied anime images informed the overall footprint, density, wall ribs, canal and palette. The northern parcels, tower ornament, boats and individual façades are interpretations. This is an exterior model. The walk video in the parent folder belongs to the original version.

## Build and inspection

The optional Python files in **source** apply the refinements to the original saved Shiganshina.blend using Blender's bundled Python. For a fresh build, copy the source folder to a separate working folder. Run Blender in background mode with the original file and pass the copied build.py with the -P option. The build saves beside that script.

The saved scene was reopened in Blender. Geometry validation covered each distinct added mesh. Render checks on a barge, the south gate lift, a stair tower, a gantry, a clock and the fountain passed. Coincident vertices and hidden contact faces remain in some multipart assemblies. The checks do not cover every roof intersection, parcel boundary or UV. The stills use 32 samples and OptiX denoising at 2560 × 1440.

