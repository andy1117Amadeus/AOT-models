# Shiganshina district walkthrough

[Watch with music](../../shiganshina-walkthrough.mp4) · [Silent master](../../shiganshina-walkthrough-silent.mp4) · [Blender scene](../../shiganshina-refined.blend)

Both movies share the same H.264 picture. Cycles rendered the eight shots at 1920 × 1080 and 24 fps. Seven 12-frame dissolves bring 2,784 frames to a 2,700-frame edit lasting 112.5 seconds.

| Start of shot, including dissolve | View |
| --- | --- |
| 00:00 | Southwest aerial |
| 00:10 | Approach from the farmland |
| 00:24 | South gate and passage |
| 00:36 | Torstrasse |
| 00:54 | Market fountain and clock tower |
| 01:10 | Fischergasse |
| 01:26 | Canal towpath and rising view above the roofs |
| 01:40 | Eastern aerial |

The score uses the supplied WebM of YOUSEEBIGGIRL/T-T – Vogel im Käfig 2.0 (Anime Version). The opening pad leads into the original build and vocal section. The final drum fill comes from the end of that same recording. No other soundtrack is mixed in.

## Reproduction

The scripts read the saved scene in a background Blender session. They do not save edits to the model. To render from scratch, work in a copy of this folder with Blender 5.2.3, an OptiX GPU, FFmpeg, FFprobe and Python with NumPy. Run the commands with this folder as the working directory. Provide the path to the same original WebM in place of the placeholder.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b -t 12 --factory-startup --disable-autoexec '..\..\shiganshina-refined.blend' --python-exit-code 1 -P walk.py -- frames 1920 20 01234567
.\assemble.ps1
python score.py '<path-to-supplied.webm>'
.\soundtrack.ps1
```

The local assembly stage produces a silent shiganshina-walkthrough.mp4 and a scored shiganshina-with-music.mp4. The delivered copies in the project root use the names in the links above. Existing frames are reused by filename, so use a fresh directory after changing a camera path.

