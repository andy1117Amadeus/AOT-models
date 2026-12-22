import sys,os,bpy,mathutils
from pathlib import Path
root=Path(__file__).parent.resolve();sys.path.insert(0,str(root))
from stage import *
bpy.ops.wm.read_factory_settings(use_empty=True)
lib.update(dict(np.load('forms.npz')))
v=V([[-1/3,0,-1/3],[2/3,0,-1/3],[-1/3,0,2/3]])
a=v+[0,-.5,0];b=v+[0,.5,0];m=Shape('fracture')
m.tri([a,b],'b49c82');m.ring([a,b],'7b6251',False);m.finish()
cache={};mats={}
def mat(c):
 key=tuple(c)
 if key not in mats:
  m=bpy.data.materials.new('Pigment • '+''.join('%02X'%int(255*min(1,x)) for x in key))
  m.diffuse_color=(*[float(x)**2.2 for x in key],1.0)
  if max(key)>1.1:
   m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
   p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=1.
  mats[key]=m
 return mats[key]
def mesh(k):
 if k in cache:return cache[k]
 data=lib[k];me=bpy.data.meshes.new(k)
 co=data[:,:3].copy();v,ix=np.unique(co,axis=0,return_inverse=True)
 me.from_pydata(v.tolist(),[],ix.reshape(-1,3).tolist())
 colors,idx=np.unique(data[::3,6:9],axis=0,return_inverse=True)
 for c in colors:me.materials.append(mat(c))
 me.polygons.foreach_set('material_index',idx.astype('i').ravel())
 me.update()
 if k.startswith(('face','chest','fore','arm','calf','thigh','eren','founder')):
  me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
  me.normals_split_custom_set(data[:,3:6].tolist())
 if me.validate(verbose=False):print('Cleaned',k,flush=True)
 cache[k]=me
 return me
M=mathutils.Matrix;Vec=mathutils.Vector
def make(s,n,data,category):
 if category not in cats:
  c=bpy.data.collections.new(category);s.collection.children.link(c);cats[category]=c
 o=bpy.data.objects.new(n,data);cats[category].objects.link(o);return o
def matrix(p,A):
 m=M(A.tolist()).to_4x4();m.translation=Vec(p);return m
def camera(s,loc,target,focal):
 cd=bpy.data.cameras.new('Lens');cd.lens=float(focal);cd.clip_end=4000
 o=make(s,'Camera | '+s.name,cd,'00 • Photography');o.location=loc;o.rotation_euler=Vec(target-loc).to_track_quat('-Z','Y').to_euler()
 s.camera=o
scene_base=scene(4.5)[4]['fracture']
inverses=np.linalg.inv(V([a[1] for a in scene_base]))
for no,(name,tm) in enumerate([('01 • Fracture',7.24),('02 • Founding Titan',22.14),('03 • Fleet',41.67),('04 • Breach',51.3),('05 • Landfall',64.8),('06 • The last avenue',70.4)]):
 s=bpy.context.scene if no==0 else bpy.data.scenes.new(name);s.name=name;cats={}
 s.render.engine='CYCLES';s.cycles.samples=8;s.render.fps=24;s.render.resolution_x=1920;s.render.resolution_y=1080;s.frame_end=384 if no==0 else 1
 s.world=bpy.data.worlds.new(name);s.world.color=(.38,.25,.28)
 s.display.shading.color_type='MATERIAL'
 sun=bpy.data.lights.new('Late sun','SUN');sun.energy=4;sun.color=(1,.63,.33);sun.angle=.085
 light=make(s,'Sun',sun,'00 • Photography');light.rotation_euler=(.91,.39,1.32)
 _,loc,target,focal,g,_,_,water,_=scene(tm)
 camera(s,loc,target,focal)
 if water:g['water']=[((0,0,-.66),np.diag([3100.,3100.,1.]),1)]
 if 'water' not in lib:lib['water']=lib['floor'].copy();lib['water'][:,6:]=[.14,.3,.34]
 ob={}
 for k,items in g.items():
  if k in ('spark','coal') and len(items)>100:continue
  if no==0 and k.startswith('shard'):continue
  group='01 • Founding' if k in ('eren','founder') else '02 • Wall Titans' if k.startswith(('chest','face','fore','thigh','calf','arm')) else '03 • Masonry' if k in ('fracture','block') else '04 • Navy' if k=='dreadnought' else '05 • Architecture' if k.startswith(('town','port','spire')) else '06 • Environment'
  for j,(p,A,col) in enumerate(items):
   me=mesh(k)
   if k=='fracture':
    me=me.copy();me.name='Cleaved stone'
    v0=scene_base[j][1]
    me.transform(matrix([0,0,0],v0))
    A=A@np.linalg.inv(v0)
   o=make(s,k,me,group);o.matrix_world=matrix(p,A);ob[k,j]=o
 if no==0:
  # Native Blender transform keys for the principal fracture event
  for frame in list(range(1,319,5))+[319]:
   time=(frame-1)/24
   g2=scene(max(time,4.5))[4]
   for k in ('fracture','block'):
    for j,(p,A,_) in enumerate(g2[k]):
     if (k,j) not in ob:continue
     o=ob[k,j]
     if k=='fracture':A=A@inverses[j]
     posed=matrix(p,A);o.rotation_mode='QUATERNION'
     pos,rot,scale=posed.decompose()
     if rot.dot(o.rotation_quaternion)<0:rot.negate()
     if frame==1 or (o.location-pos).length>.003 or (scale-o.scale).length>.0005 or abs(o.rotation_quaternion.dot(rot))<.99995:
      if frame>1 and not o.get('moving'):
       for channel in ['location','rotation_quaternion','scale']:o.keyframe_insert(channel,frame=frame-5)
       o['moving']=True
      o.location=pos;o.rotation_quaternion=rot;o.scale=scale
      for channel in ['location','rotation_quaternion','scale']:o.keyframe_insert(channel,frame=frame)
  s.frame_end=319;s.frame_set(175)
 print(name,len(ob),flush=True)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.region_3d.view_perspective='CAMERA'
  a.spaces.active.shading.color_type='MATERIAL';a.spaces.active.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'rumbling-stages.blend'),compress=True)



