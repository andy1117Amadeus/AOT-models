import bpy,os,sys,math,mathutils,random
from pathlib import Path
from math import *
from mathutils import Vector as V,Matrix as M
wd=Path(__file__).resolve().parent;os.chdir(wd)
bpy.ops.wm.open_mainfile(filepath=str(wd/'geometry.blend'))
S=bpy.context.scene
D=bpy.data;found,wall=list(S.collection.children)
args=sys.argv[sys.argv.index('--')+1:]
width=int(args.pop(0))
S.render.engine='CYCLES';S.cycles.samples=12 if width<1200 else 18
S.cycles.use_denoising=True;S.cycles.max_bounces=4
pr=bpy.context.preferences.addons['cycles'].preferences
try:
 pr.compute_device_type='OPTIX';pr.get_devices()
 for d in pr.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in pr.devices):S.cycles.device='GPU'
except Exception as e:print('device',e)
print('Device',S.cycles.device,flush=True)
S.render.image_settings.file_format='PNG';S.render.resolution_percentage=100
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
def obj(name,data,col=None):
 o=D.objects.new(name,data);(col or S.collection).objects.link(o);return o
def group(name):
 c=D.collections.new(name);S.collection.children.link(c);return c
def vec(p,z):return V(p).to_track_quat(z,'Y').to_euler()
def aim(o,p):o.rotation_euler=vec(V(p)-o.location,'-Z')
def sun(name,d,col,power,angle):
 l=D.lights.new(name,'SUN');l.color=col;l.energy=power;l.angle=angle
 o=obj(name,l);o.location=d;aim(o,(0,0,0));return o
key=sun('Key • bone',(-6,-6,6),(1,.838,.71),3.58,.23)
fill=sun('Fill • cool',(4,-6,1),(.5,.64,1),1.23,.49)
rim=sun('Rim',(3,4,2),(1,.43,.22),5.71,.13)
world=D.worlds.new('Indigo');S.world=world;world.color=(.078,.087,.132)
cam=obj('Lens',D.cameras.new('Lens'));S.camera=cam;cam.data.clip_end=70000
def view(name,c,p,f,aspect=1.5):
 cam.location=c;aim(cam,p);cam.data.lens=f
 S.render.resolution_x=width;S.render.resolution_y=round(width/aspect)
 S.render.filepath=str(wd/(name+'.png'))
 if 'save' in args and name in ['mask','crimson','anatomy','scale','profile','founder','rear','arrival','passage','broadside','street','basin','breakers','suspension','wall']:
  scene=D.scenes.new('Review | '+name)
  scene.world=S.world.copy()
  scene.render.engine='CYCLES';scene.cycles.samples=18;scene.cycles.use_denoising=True
  scene.render.resolution_x=width;scene.render.resolution_y=round(width/aspect);scene.render.resolution_percentage=100
  scene.view_settings.view_transform=S.view_settings.view_transform;scene.view_settings.look=S.view_settings.look
  for ob in [key,fill,rim,cam]:
   clone=ob.copy();clone.data=ob.data.copy();scene.collection.objects.link(clone)
   if ob==cam:scene.camera=clone
  for c in S.collection.children:
   if not c.hide_render:
    lay=D.collections.new(c.name+' • '+name);scene.collection.children.link(lay)
    for ob in c.objects:lay.objects.link(ob)
 if name in args:
  bpy.ops.render.render(write_still=True);print('FRAME',name,flush=True)
def show(*groups):
 for c in S.collection.children:c.hide_render=c not in groups
show(found)
view('paths',(.32,-156,104),(0,-133,104),59,1.21)
view('founder',(467,-635,235),(0,115,141),41,1.67)
view('profile',(176,-355,136),(0,-119,126),59,1.658)
view('rear',(485,1088,464),(0,242,108),42,1.56)
view('suspension',(-6,-502,97),(0,-85,132),49,1.225)
show(wall)
view('wall',(9,-21,47),(0,-1.62,47.12),64,1.19)
view('anatomy',(22,-96,31),(0,0,25),53,.76)
view('front',(1,-53,39),(0,0,37),49,1.11)

if not set(args).intersection({'scale','breakers','basin','port','street','arrival','broadside','passage','save','crimson','mask'}):sys.exit()
exec((wd/'harbor.py').read_text(encoding='utf-8-sig'))
exec((wd/'atmos.py').read_text(encoding='utf-8-sig'))
exec((wd/'basin.py').read_text(encoding='utf-8-sig'))
def lightset(o,d,col,power):
 o.location=d;aim(o,(0,0,0));o.data.energy=power;o.data.color=col
horizon()
lightset(key,(-7,1,2.8),(1,.416,.198),6.3);lightset(fill,(2,-4,1),(.591,.61,.99),1.61);lightset(rim,(-3,5,1.6),(1,.629,.354),5.71)
S.cycles.volume_bounces=1;S.cycles.max_bounces=4
show(basin,sea)
key.data.specular_factor=.06;rim.data.specular_factor=.05
lightset(key,(-4,12,7.9),(1,.539,.28),1.17);lightset(fill,(2,-4,1),(.54,.56,1.),2.16);lightset(rim,(-9,-2,1.32),(.873,.47,.596),.46)
view('basin',(0,cy,altitude),(0,cy+fl,altitude-140),36*fl/840,840/472)
lightset(key,(-7,1,2.8),(1,.416,.198),4.11);lightset(fill,(2,-4,1),(.591,.61,.99),1.437);lightset(rim,(-3,5,1.6),(1,.629,.354),4.58)
show(town,sea)
view('port',(120,-257,151),(0,52,0),40,1.7777)
view('street',(-2,27,8.83),(-9,-52,5.21),40,1.7777)
show(line,sealine)
if 'scale' in args or 'save' in args:
 show(line,sealine,grand)
 view('scale',(-19,-728,24),(-21,155,87),99,1.267)
show(line,sealine)
view('arrival',(0,-17,6.6),(1,107,20.4),38,1.923)
show(fleet,seafleet)
view('broadside',(-73,-89,12),(31,0,14),38,1.91)
view('breakers',(-86,-55,4),(-18,-6,4.2),43,2.12)
show(wall)
view('crimson',(-11,-51,28),(0,0,36),53,1.12)
show(found)
lightset(fill,(2,-6,1),(.79,.74,1),3.41)
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=26.64;cam.data.dof.aperture_fstop=.21
view('mask',(0,-162,104.5),(0,-133,104.19),92,1.38)
cam.data.dof.use_dof=False
if 'passage' in args or 'save' in args:
 horizon(True);show(swim)
 lightset(key,(-3,0,5),(.947,.404,.294),3.16);lightset(fill,(1,-5,2),(.305,.34,.88),.769)
 view('passage',(8,-76,-35),(3,1,-27),35,1.778)
 horizon()
if 'save' in args:
 lightset(key,(-7,1,2.8),(1,.416,.198),4.11);lightset(fill,(2,-4,1),(.591,.61,.99),1.437)
 show(line,sealine)
 show(line,sealine,grand)
 view('landfall',(-19,-728,24),(-21,155,87),99,1.267)
 for c in S.collection.children:c.hide_viewport=c not in [line,sealine,grand]
 for a in bpy.context.screen.areas:
  if a.type=='VIEW_3D':
   a.spaces.active.region_3d.view_perspective='CAMERA'
   a.spaces.active.shading.color_type='MATERIAL';a.spaces.active.overlay.show_overlays=False
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(wd/'rumbling-review.blend'),compress=True)


