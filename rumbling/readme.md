# The Rumbling • 地鸣

**[Watch the district cut](district-cut/the-rumbling.mp4)** · [Selected frames](district-cut/scenes.jpg) · [Film checks](district-cut/verification.json) · [Staging checks](district-cut/blocking.json)

This revision uses the refined Shiganshina assets, rebuilds the wall collapse and adds a street-level evacuation at 01:00.25 and 01:06. The Titans wade through the water at 00:57 and fill the beach in 12 continuous ranks in the closing aerial. See the [district cut notes](district-cut/notes.md) for the rebuild procedure.

[Previous cut](full-cut/the-rumbling.mp4) · [Previous frames](full-cut/scenes.jpg) · [Previous checks](full-cut/verification.json)

The 1080p master runs for 2,162 frames at 24 fps, or 90.083 seconds. The music is the full opening song from the supplied Tmyd04xkr6E file, ending before its separate end card. The MP4s at the top level are earlier drafts.

| Time | Sequence |
| --- | --- |
| 00:00 | Shiganshina, the first cracks and the falling outer wall |
| 00:08 | The inner stone breaks away from the Wall Titans |
| 00:16 | Eren's face, suspended rib cage, dorsal spines and marching formation |
| 00:36 | Harbor, broadside and submerged passage |
| 00:47 | Shell impacts, breach and loss of the fleet |
| 00:58 | The approach to the quays |
| 01:06 | Street approach and successive rows of buildings collapsing |
| 01:14 | A foot crushes a roof |
| 01:21 | Eren and the final aerial |

The [17 model previews](model-review/review.html), [Blender scene](model-review/rumbling-review.blend) and [review notes](model-review/review-notes.md) cover the revised assets. The 11-second [offshore sequence](motion/offshore.blend) is editable in Blender. Its 768 × 432 Cycles frames are scaled to 1080p in the master. The other shots use Blender mesh exports and custom OpenGL animation at 1920 × 1080. Smoke, fracture timing, foam and wave motion are procedural. The marching figures share a sculpt, and some distant buildings repeat. This is a 3D interpretation of the references.

### Previous cut rebuild

Use a separate working copy. Keep the sources, forms archive, GPU libraries and original preview frames. Blender 5.2, Python 3.12 with NumPy and Pillow, OpenGL 4.3 and FFmpeg are required. The master uses 22 reels. Reel 10 contains the three offshore shots. Run the following from this folder.

```powershell
blender -b model-review/rumbling-review.blend --python-exit-code 1 -P export-final.py
python final_film.py 1920 film
ffmpeg -v error -y -framerate 24 -start_number 1 -i 'motion/preview/%04d.png' -vf 'scale=1920:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,unsharp=5:5:0.43:3:3:0,noise=alls=2:allf=t+u' -colorspace bt709 -color_trc bt709 -color_primaries bt709 -an -c:v libx264 -threads 6 -preset veryfast -crf 15 full-cut/reels/10.mp4
python final_sound.py
./assemble-full.ps1
python check-full.py
```

The renderer skips completed reels. Add space-separated reel numbers after `film` to replace specific shots. Camera paths and movement live in [final_stage.py](final_stage.py). [final_film.py](final_film.py) handles geometry, shading and image output.

## Offshore motion study

The preview runs for 11 seconds at 24 fps. The Blender master contains three editable scene strips and a packed stereo mix. The scene picker opens each camera rig. Open the MP4 for real-time playback.

| Master frames | Shot | Motion |
| --- | --- | --- |
| 1–96 | The basin | An aerial approach over the inner quays, with sheltered waves inside the breakwater. |
| 97–192 | Salvo | Five ships roll and heave. Their guns fire in staggered groups. Funnel exhaust drifts above the expanding gun smoke. |
| 193–264 | Passage | Five Titans swim headfirst through the shell trails. Leg motion is keyed at the hip and knee. |

The waves use sampled geometry with a fixed foam pattern near the hulls. The smoke uses procedural volumes. The swimmers share one sculpt. The master incorporates this 768 × 432 preview at 00:36.

The excerpt starts at 36.03 seconds of the supplied opening. The first foreground flash is on frame 127. The underwater sound bed enters at the third shot.

To rebuild in a fresh working copy with Blender 5.2, FFmpeg and an OptiX GPU, use the commands below from this directory. The render script resumes existing frames. Use an empty preview directory when changing the animation.

```powershell
New-Item -ItemType Directory -Path motion -Force | Out-Null
./mix-offshore.ps1 -AudioOnly
blender -b --factory-startup --python-exit-code 1 -P sea-motion.py
blender -b motion/offshore.blend --python-exit-code 1 -P check-offshore.py
blender -b motion/offshore.blend --python-exit-code 1 -P render-offshore.py
./mix-offshore.ps1
```

## Local sources

[sources](sources/) holds the [reference sequence](sources/rumbling.mp4), [stereo opening](sources/opening-7-Tmyd04xkr6E.webm), [townhouse source](sources/shiganshina-refined.blend), six reference images and [SHA-256 checksums](sources/sha256.txt). Keep the directory structure when copying the project. Blender, Python and FFmpeg are separate software requirements.

Run `./assemble.ps1 -CheckOnly` in PowerShell to check draft inputs without writing a movie. The script resolves the soundtrack relative to its own folder. Running it without that switch replaces the draft exports using the current reels. Some reels were reworked after the first export. The incomplete `18.mp4.part.mp4` is ignored.

To rebuild the stills in a working copy, run Blender 5.2 with `-b --factory-startup -P anatomy.py` and then `-b --factory-startup -P studio.py -- 1344 paths profile rear founder suspension wall front anatomy basin street scale arrival broadside breakers crimson mask passage save`. Outputs go beside the scripts. The review subfolder is a separate snapshot.

## Earlier film

**the-rumbling.mp4** is the first 1080p draft. **rumbling-effects.mp4** carries the same picture with only the stereo effects. Both play at 24 fps. The 2,162 frames run for 90.083 seconds.

The soundtrack comes from the local creditless Opening 7 WebM with ID Tmyd04xkr6E. Its opening song ends just before 89 seconds, followed by black and a separate end card with piano. The mix retains the complete song and its natural silence through 90.083 seconds at the original speed. The remaining end card is excluded.

## Cut guide

| Start | Sequence |
| --- | --- |
| 00:00 | Shiganshina and the first cracks |
| 00:04.5 | The wall breaks apart |
| 00:08 | The Wall Titans emerge |
| 00:16 | Eren and the marching columns |
| 00:33 | Underwater passage |
| 00:37 | The defensive fleet |
| 00:41 | Broadside and shell impacts |
| 00:49 | Breach and capsizing ships |
| 00:58 | The shoreline |
| 01:08 | Streets and falling houses |
| 01:21 | Eren and the closing aerial |

## Working with the scene

Open **rumbling-stages.blend** in Blender 5.2. The first scene contains an animated wall with 1,360 individually keyed pieces. Scrub frames 1–319 to inspect it. The other five scenes are editable still arrangements for the Founding Titan, fleet, breach, landfall and avenue. Choose a scene from the top bar and use Numpad 0 for its camera. Materials and lighting in the Blender file provide a layout preview.

The early 21-shot animation runs in **film.py** using OpenGL. The early Blender stage and the draft film share the mesh library. Crowd motion, airborne debris, waves, smoke, fire and camera animation are calculated by the Python and shader files. The effects use procedural motion and particles. The buildings tip and break into debris at scripted times. Visible repetitions, foot sliding and intersections can occur among the crowd and rubble. The work is a stylized 3D interpretation.

## Rebuild

Use a separate working copy of the source folder. Python 3.12 with NumPy, Pillow, ModernGL 5.13 and glcontext 3, an OpenGL 4.3 context, and FFmpeg on PATH were used. The small district archive contains selected townhouse geometry extracted from the owner's Shiganshina project. No original Blender file is needed to render from this archive.

1. Run `python forms.py` to regenerate the mesh library from the modelling code and district archive.
2. Run `python film.py 768 6 22 42 65 87` to inspect five stills, or `python film.py 1920 film` to render all reels. A list of zero-based shot numbers following `film` renders only those shots. Existing reels are skipped when no numbers are given.
3. Run `python sound.py` for the separate effects. Run `assemble.ps1` from this folder in PowerShell with the local opening file available to mix and join the reels.
4. To regenerate the Blender stage file use Blender in background mode with factory startup and `-P edit.py`. The generated blend is written next to the script.

## Design references

The principal references were the owner's Rumbling.mp4 and creditless opening footage. The opening uses houses extracted from shiganshina-refined.blend. Supplemental visual references covered the [Founding Titan silhouette](https://wall.alphacoders.com/big.php?i=1212703), [fleet and shore batteries](https://www.ranker.com/list/attack-on-titan-anime-timeline/mviladegutt?page=2), and [coastal settlement](https://edonopoh.hatenablog.com/entry/2021/02/17/190632). The coastal district and ships are original models based on these references.
