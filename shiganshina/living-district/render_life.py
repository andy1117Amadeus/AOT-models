import bpy,sys,os,time,math
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,base)
from route import *
scene=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
mode,width,samples=args[0],int(args[1]),int(args[2])
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in p.devices)
cam=bpy.data.objects.new('Walk | moving lens',bpy.data.cameras.new('Cinema'))
scene.collection.objects.link(cam);scene.camera=cam
cam.data.sensor_width=36;cam.data.clip_end=30000;cam.data.clip_start=.08
r=scene.render;c=scene.cycles
r.resolution_x=width;r.resolution_y=width*9//16;r.resolution_percentage=100
r.use_persistent_data=True;r.fps=FPS
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=12
c.samples=samples;c.use_denoising=True;c.denoiser='OPTIX';c.device='GPU';c.use_adaptive_sampling=False
c.use_animated_seed=False
def camera(s,f):
 e,g,l,exp=pose(s,f)
 cam.location=e;cam.rotation_euler=(Vector(g)-Vector(e)).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=l;scene.view_settings.exposure=exp
scene.view_settings.gamma=1.075
root=os.path.join(base,mode);os.makedirs(root,exist_ok=True)
for ss in args[3]:
 s=int(ss);n=shots[s][0]
 seq=[0,n//4,n//2,n*3//4,n-1] if mode.startswith('scout') else range(n)
 if mode=='frames':
  c.samples=24 if s in (0,6,7) else samples
  if len(args)>4:seq=range(0,n,int(args[4]))
 if mode.startswith('wet'):seq=([0,26,64,105,140,199,300,395] if s==4 else [0,41,69,85,116,158,193,301])
 for f in seq:
  dest=os.path.join(root,f'{s}-{f:04d}.png')
  if os.path.exists(dest):continue
  scene.frame_set(1+sum(i[0] for i in shots[:s])+f)
  camera(s,f)
  if (s in [0,7]) and mode=='frames':scene.view_settings.gamma=1.012
  elif s in (1,4):scene.view_settings.gamma=1.04
  elif s==6:scene.view_settings.gamma=1.09-.077*smooth((f/n)*1.4)
  else:scene.view_settings.gamma=1.085
  r.filepath=os.path.join(root,'temp.png')
  t=time.time();bpy.ops.render.render(write_still=True)
  os.replace(r.filepath,dest)
  print('shot',s,'frame',f,'render',round(time.time()-t,2),flush=True)
