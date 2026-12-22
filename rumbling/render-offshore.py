"""Render a resumable 24 fps review pass of the three linked scene strips."""
import bpy,sys,time
from pathlib import Path
master=bpy.context.scene
out=Path(bpy.data.filepath).parent/'preview'
out.mkdir(exist_ok=True)
pr=bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type='OPTIX'
pr.get_devices()
for d in pr.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in pr.devices)
start=time.time()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
first=int(args[0]) if args else 1
last=int(args[1]) if len(args)>1 else 264
if len(args)>2:
    out=out.parent/args[2]
    out.mkdir(exist_ok=True)
tmp=out/('render-%04d.png'%first)
shots=sorted((x for x in master.sequence_editor.strips if x.type=='SCENE'),key=lambda x:x.frame_start)
for strip in shots:
    s=strip.scene
    bpy.context.window.scene=s
    s.render.resolution_percentage=40
    s.render.use_persistent_data=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.compression=12
    s.cycles.device='GPU'
    s.cycles.samples=6 if s==shots[1].scene else 5
    s.cycles.max_bounces=3
    s.cycles.volume_bounces=0
    s.cycles.volume_step_rate=2.5
    s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=False
    for f in range(1,s.frame_end+1):
        num=int(strip.frame_start)+f-1
        if num<first or num>last:continue
        png=out/('%04d.png'%num)
        if png.exists() and png.stat().st_size>20000:continue
        s.frame_set(f)
        s.render.filepath=str(tmp)
        bpy.ops.render.render(write_still=True,scene=s.name)
        if not png.exists():tmp.replace(png)
        print('FRAME',num,round(time.time()-start,2),flush=True)
    s.render.use_persistent_data=False
