import bpy,sys,os,random,math,time,bmesh
from math import pi,tau,cos,sin,sqrt,atan2,radians,exp
from mathutils import Vector as V,Matrix
import numpy as np
O=bpy.data.objects;M=bpy.data.materials;sc=bpy.context.scene
R=random.Random(847)
root=bpy.data.collections.new("Living district  |  Water and daily life")
sc.collection.children.link(root)
def group(n):
 global col
 col=bpy.data.collections.new(n);root.children.link(col)
def paint(name,h,rough=.75,metal=0,scale=2.8):
 rgb=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
 m=M.new(name);m.diffuse_color=rgb;m.use_nodes=True
 t=m.node_tree;bs=t.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 noise=t.nodes.new('ShaderNodeTexNoise');noise.location=(-650,270);noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=5;noise.inputs['Roughness'].default_value=.68
 tex=t.nodes.new('ShaderNodeTexCoord');tex.location=(-890,270);t.links.new(tex.outputs['Object'],noise.inputs[0])
 ramp=t.nodes.new('ShaderNodeValToRGB');ramp.location=(-370,300)
 for e,f,p in zip(ramp.color_ramp.elements,(.5,1.21),(.3,.73)):
  e.position=p;e.color=tuple(v*f for v in rgb[:3])+(1,)
 t.links.new(noise.outputs['Fac'],ramp.inputs[0]);t.links.new(ramp.outputs[0],bs.inputs['Base Color'])
 return m

lime=M['Wall | limestone'];bronze=M['Ornament | fire gilded'];ash=M['Wall | grey sandstone'];cream=M['Ivory travertine']
iron=M['Ordnance | blackened steel'];oak=M['Dry oak'];walnut=M['Tarred beams'];flax=M['Sailcloth'];red=paint('Madder','852c21')
shadow=M['Shadow | openings'];jade=M['Verdigris'];slate=M['Roof | smoke blue']
up=V((0,0,1))
class Kit:
 def __init__(self):
  self.v=[];self.f=[];self.m=[];self.frame()
 def frame(self,x=0,y=0,a=0,z=0):
  self.C=V((x,y,z));self.Q=Matrix.Rotation(a,3,'Z')
 def add(self,vs,fs,m):
  k=len(self.v);self.v.extend(tuple(self.C+self.Q@V(p)) for p in vs)
  self.f.extend(tuple(j+k for j in face) for face in fs);self.m.extend([m]*len(fs))
 def loft(self,rows,m,cap=True):
  n=len(rows[0]);k=len(rows);fs=[]
  for j in range(k-1):
   for i in range(n):
    a=i+j*n;b=(i+1)%n+j*n;fs.append((a,b,b+n,a+n))
  if cap:fs+=[tuple(reversed(range(n))),tuple(range((k-1)*n,k*n))]
  self.add([v for r in rows for v in r],fs,m)
 def box(self,x,y,z,w,d,h,m):
  self.loft([[(x+i*w/2,y+j*d/2,z+k*h/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for k in (-1,1)],m)
 def rod(self,a,b,r,m,n=10,r2=None,phase=0):
  a,b=V(a),V(b);axis=(b-a).normalized();u=axis.orthogonal().normalized();v=axis.cross(u)
  if abs(axis.z)>.9999:u=V((1,0,0));v=axis.cross(u)
  vec=[u*cos(phase+i*tau/n)+v*sin(phase+i*tau/n) for i in range(n)]
  self.loft([[c+w*rad for w in vec] for c,rad in [(a,r),(b,r2 if r2!=None else r)]],m)
 def pole(self,x,y,z,Z,r,m,n=10,r2=None,phase=0):self.rod((x,y,z),(x,y,Z),r,m,n,r2,phase)
 def beam(self,a,b,w,m):self.rod(a,b,w*.70710678,m,4,phase=pi/4)
 def finish(self,name,bevel=0):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
  idx={m:i for i,m in enumerate(dict.fromkeys(self.m))}
  for m in idx:me.materials.append(m)
  me.polygons.foreach_set('material_index',np.array([idx[m] for m in self.m],dtype=np.int32))
  assert not me.validate(verbose=False),name
  ob=O.new(name,me);col.objects.link(ob)
  if bevel:
   mod=ob.modifiers.new('Worn arrises','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.65
  
  return ob

def flat(name,hexcolor,r=.75,metal=0):
 m=M.new(name)
 c=tuple((int(hexcolor[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
 m.diffuse_color=c;m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=metal
 return m
def surf(o):
 o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),np.bool_));return o
def arr(obj):
 a=np.empty(3*len(obj.data.vertices),np.float32)
 obj.data.vertices.foreach_get('co',a)
 return a.reshape(-1,3)
def setarr(o,a):
 o.data.vertices.foreach_set('co',np.ascontiguousarray(a,dtype=np.float32).ravel());o.data.update()
def prune(o,cond):
 b=bmesh.new();b.from_mesh(o.data)
 fs=[f for f in b.faces if cond(f)]
 bmesh.ops.delete(b,geom=fs,context='FACES')
 b.to_mesh(o.data);b.free();o.data.update()
 print('retired',o.name,len(fs))
def fcurves(id):
 ad=id.animation_data
 return ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
def curves(id,cycle=False):
 for fc in fcurves(id):
  for p in fc.keyframe_points:p.interpolation='LINEAR'
  if cycle:fc.modifiers.new('CYCLES')
def absolute(o,vs,period):
 basis=o.shape_key_add(name='Basis',from_mix=False)
 keys=o.data.shape_keys;keys.use_relative=False
 for i,a in enumerate(vs):
  k=o.shape_key_add(name='Phase %02d'%(i+1),from_mix=False)
  k.interpolation='KEY_LINEAR'
  if len(a)!=len(o.data.vertices):raise RuntimeError(o.name+' mismatch')
  k.data.foreach_set('co',np.ascontiguousarray(a,dtype=np.float32).ravel())
 keys.eval_time=0;keys.keyframe_insert('eval_time',frame=1)
 keys.eval_time=10*(i+1);keys.keyframe_insert('eval_time',frame=period+1)
 curves(keys,True)
def field(name,vs,fs,ma):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.materials.append(ma);me.update()
 o=O.new(name,me);col.objects.link(o);return surf(o)
def clone(o,name):
 x=O.new(name,o.data);col.objects.link(x);return x
def xyz(o,x,y,z=0,angle=0):
 o.location=(x,y,z);o.rotation_euler.z=angle;return o
def drive(o,path,idx,expr):
 d=o.driver_add(path,idx).driver;d.type='SCRIPTED';d.expression=expr
def move(o,frames):
 for f,p in frames:
  o.location=p;o.keyframe_insert('location',frame=f)
 curves(o)
def empty(name):
 x=O.new(name,None);col.objects.link(x);x.empty_display_type='PLAIN_AXES';x.empty_display_size=.22;return x
def circle(k,x,y,z,r,width,mat,n=64):
 k.loft([[(x+rr*cos(tau*i/n),y+rr*sin(tau*i/n),zz) for i in range(n)] for rr,zz in [(r-width*.5,z-width*.46),(r+width*.5,z-width*.46),(r+width*.5,z+width*.46),(r-width*.5,z+width*.46),(r-width*.5,z-width*.46)]],mat,False)
def egg(k,p,rad,m,n=12,h=8,rot=None):
 x,y,z=p;a,b,c=rad
 mat=rot if rot is not None else Matrix.Identity(3)
 k.loft([[V(p)+mat@V((a*cos(u)*cos(t),b*sin(u)*cos(t),c*sin(t))) for u in [tau*i/n for i in range(n)]] for t in np.linspace(-1.493,1.493,h)],m)
def lathe(k,rows,m,n=64):
 k.loft([[(r*cos(i*tau/n),r*sin(i*tau/n),z) for i in range(n)] for z,r in rows],m,False)
def mark(o,a,b):
 for f,hidden in [(1,True),(max(1,a-1),True),(a,False),(b,False),(b+1,True)]:
  o.hide_render=hidden;o.keyframe_insert('hide_render',frame=f)
  o.hide_viewport=hidden;o.keyframe_insert('hide_viewport',frame=f)
sc.render.fps=24;sc.frame_start=1;sc.frame_end=2784
starts=[1,253,601,901,1345,1741,2137,2485]
lengths=[252,348,300,444,396,396,348,300]
