# Shiganshina • Living district

[Walkthrough with the supplied score](shiganshina-living.mp4) · [Silent master](shiganshina-living-silent.mp4) · [Animated scene](shiganshina-motion.blend)

The Blender 5.2 scene opens at the fountain. Select the active camera view and scrub the timeline to inspect the movement. The movie dissolves between shots over 12 frames. Blender shows each full take back to back, so its timecode differs from the movie.

| Movie | Blender frames | View |
| --- | --- | --- |
| 00:00 | 1–252 | Southwest aerial |
| 00:10 | 253–600 | Empty farm road outside the wall |
| 00:24 | 601–900 | South gate and first glimpse of the townspeople inside |
| 00:36 | 901–1344 | Torstrasse, oncoming carriage |
| 00:54 | 1345–1740 | Fountain and belfry |
| 01:10 | 1741–2136 | Fischergasse |
| 01:26 | 2137–2484 | Passing river craft and a climb over the rooftops |
| 01:40 | 2485–2784 | Eastern aerial |

## Animation

The Living district collection holds the added water, people and vehicles. The fountain combines streams under gravity, falling sheets, spray, foam and rings spreading from eight impact points. The canal uses travelling mesh waves, moving fine surface detail and wakes attached to the hulls. These effects use shape keys and drivers. They require no external fluid cache.

The camera, vehicle paths and foot traffic are staged by shot. All foot and carriage traffic stays inside the walls. Each linked walking mesh shares its stride cycle. Sole height is matched to the paving on every animation frame, including the bridge profile. Horse gait, wheel rotation and forward speed are coordinated. Boats move on separate lanes, with southern traffic timed for the canal take. The opening and closing aerials include the northern wards. Clothing and harness parts use layered geometry and can intersect slightly in close inspection. The master uses the previous cut of the supplied WebM, including the closing drum fill.

## Reproduction

Use a fresh writable copy of the source folder. Keep the animated scene one folder above it. The render script applies shot-specific exposure and gamma, the full sampled camera path, OptiX denoising and final quality settings. It reuses existing frame files, so start in a clean copy after any scene change.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b -t 12 --factory-startup --disable-autoexec '..\shiganshina-motion.blend' --python-exit-code 1 -P render_life.py -- frames 1920 20 46312507
.\assemble.ps1
.\soundtrack.ps1
```

The scripts produce shiganshina-walkthrough.mp4 and shiganshina-with-music.mp4 in the working copy. The files in the delivery folder have the names linked above. The soundtrack script reads the supplied music edit included in source.

To rebuild the animated scene from the previous refinement, open a fresh copy of source and substitute the actual path to shiganshina-refined.blend. The build writes shiganshina-motion.blend inside the current script folder.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b -t 12 --factory-startup --disable-autoexec '<path-to-shiganshina-refined.blend>' --python-exit-code 1 -P create.py -- save
```
