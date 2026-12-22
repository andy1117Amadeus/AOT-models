# The Rumbling • 地鸣 | District cut

[Film](the-rumbling.mp4) · [Nine frames](scenes.jpg) · [Master verification](verification.json) · [3D staging tests](blocking.json)

| Time | Revision |
| --- | --- |
| 00:00–00:16 | Reused the stonework, gate, wall machinery, clock tower, roofs and streets from Shiganshina Refined. Cracks travel from the gate, the facing breaks outward, the inner sections give way and dust rolls across the district. |
| 00:47–00:58 | The formation rises underwater. Depth varies across ranks. Moving wakes and spray meet the bodies around the thighs at [00:57](shot-57.jpg). |
| 01:00.25–01:02.50 and 01:06–01:09.50 | [Helmeted soldiers and civilians](shot-61.jpg) run from the quay down the ramp and along the street. The camera retreats inland. |
| 01:24.75–end | [Twelve ranks](shot-87.jpg) extend beyond the camera edges. Low steam, scattered fires and shorter smoke trails keep the crowd visible. |

## Rebuild

Run in a working copy of the project from the parent directory, after the [previous cut](../readme.md#previous-cut-rebuild) exists. Keep the local Blender source, Python libraries and archives with it. The new geometry is exported once. Then the GPU renderer makes 15 replacement reels. Assembly copies reels 05–10 and 20, plus the existing AAC soundtrack from the earlier master.

```powershell
blender -b sources/shiganshina-refined.blend --python-exit-code 1 -P export-ward.py
python ward_film.py 1920 film 0 1 2 3 4 11 12 13 14 15 16 17 18 19 21
./assemble-district.ps1
python check-district.py
python check-blocking.py
```

[Staging](../ward_stage.py) controls the cameras, wall, giant placement and destruction. [Crowd](../port_crowd.py) builds the running figures and animates their limbs. [Renderer](../ward_film.py) controls the surface, lighting, atmospheric effects and fracture motion. Smoke, water and masonry use procedural animation. The crowd shares eight costume and face variants. The offshore segment from 00:36 to 00:47 retains its 768 × 432 Cycles source scaled to 1080p.

The master test checks frame timestamps, dimensions, reel lengths, luma, frame changes and stereo audio. Staging tests sample the lowest vertex of each animated leg, runner sole heights against the ramp and street, and the projected span and center spacing of every row in the closing aerial. Instance counts include objects submitted for drawing that may be cropped or obscured.
