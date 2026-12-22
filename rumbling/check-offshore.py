import bpy,sys
from pathlib import Path
D=bpy.data
master=bpy.context.scene
folder=Path(bpy.data.filepath).parent
assert master.name.startswith('00') and master.frame_end==264
strips=sorted((x for x in master.sequence_editor.strips if x.type=='SCENE'),key=lambda x:x.frame_start)
for sound in (x for x in master.sequence_editor.strips if x.type=='SOUND'):
    assert sound.sound.packed_file and sound.frame_duration==264
    print('PACKED',sound.name,sound.frame_duration,flush=True)
assert [(s.frame_start,s.frame_duration) for s in strips]==[(1,96),(97,96),(193,72)]
paths=bpy.utils.blend_paths(absolute=True,packed=False)
print('PATHS',paths,flush=True)
assert all(Path(p).resolve()==folder/'offshore.wav' for p in paths)
bay,navy,sub=[s.scene for s in strips]
for scene in (bay,navy,sub):
    bpy.context.window.scene=scene
    assert scene.camera and scene.render.fps==24
    scene.frame_set(1)
    a=scene.camera.location.copy()
    scene.frame_set(scene.frame_end)
    print('CAM',scene.name,a[:],scene.camera.location[:],flush=True)
    assert (scene.camera.location-a).length>10
for scene,mode in [(bay,'Basin'),(navy,'Fleet')]:
    bpy.context.window.scene=scene
    keys=scene.objects[mode].data.shape_keys
    scene.frame_set(1)
    assert keys.eval_time<1
    scene.frame_set(49)
    assert abs(keys.eval_time-120)<.1
    assert len(keys.key_blocks)==25
lights=[o for o in navy.objects if o.name.startswith('Muzzle flash')]
assert len(lights)==20
for f in [1,31,80]:
    navy.frame_set(f)
    assert (max(o.data.energy for o in lights)>0)==(f==31)
bpy.context.window.scene=sub
swimmers=[o for o in sub.objects if o.type=='EMPTY']
assert len(swimmers)==5
sub.frame_set(1)
start=[o.location.x for o in swimmers]
sub.frame_set(72)
for o,a in zip(swimmers,start):
    assert a-o.location.x>60 and o.location.z<0
    assert next(c for c in o.children if 'cranium' in c.name).matrix_world.translation.x<o.location.x-45
print('VERIFIED',len(strips),'cuts',len(swimmers),'swimmers',len(lights),'bursts',flush=True)
bpy.context.window.scene=master
pr=bpy.context.preferences.addons['cycles'].preferences
try:
    pr.compute_device_type='OPTIX'
    pr.get_devices()
    for d in pr.devices:d.use=d.type=='OPTIX'
except Exception:pass
for scene in D.scenes:
    if any(d.use and d.type=='OPTIX' for d in pr.devices):scene.cycles.device='GPU'
    scene.cycles.samples=6
    scene.render.resolution_percentage=40
for f in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []):
    master.frame_set(f)
    master.render.filepath=str(folder/('frame-%03d.png'%f))
    bpy.ops.render.render(write_still=True,scene=master.name)
    print('CHECK',f,flush=True)
