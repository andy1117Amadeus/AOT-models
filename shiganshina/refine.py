"""Shiganshina | non-destructive pass over the supplied saved city. Blender 5.2."""
import bpy,sys,os,random,math,collections
from math import pi,tau,cos,sin,sqrt,atan2,radians
from mathutils import Vector as V,Matrix
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from views import cameras,render,home,sc
R=random.Random(845)
O=bpy.data.objects
M=bpy.data.materials
root=bpy.data.collections.new('Shiganshina  |  Second pass')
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
lime=paint('Wall | limestone','c6bda8');cream=paint('Ivory travertine','e0d6bc');ash=paint('Wall | grey sandstone','928773');slate=paint('Roof | smoke blue','3a4650',.52,.23)
oxide=paint('Roof | fired clay','91452b');bronze=paint('Ornament | fire gilded','cf9b4a',.35,.68);iron=paint('Ordnance | blackened steel','303034',.45,.64)
oak=paint('Dry oak','865535');walnut=paint('Tarred beams','4a3025');flax=paint('Sailcloth','eee2c9');red=paint('Madder','922f23')
shadow=paint('Shadow | openings','171b21');jade=paint('Verdigris','487768',.45,.25);glass=paint('Clerestory','273646',.18,.32);brick=paint('Wall | brickwork','895239')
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
  print(name,len(self.f),flush=True)
  return ob
def arch(k,x,y,z,r,h,m,depth=.12):
 # Embossed round-headed recess facing -Y.
 pts=[(x-r,z),(x+r,z)]+[(x+r*cos(pi*i/14),z+h+r*sin(pi*i/14)) for i in range(15)]
 k.loft([[(u,y-t,v) for u,v in pts] for t in (0,depth)],m)
def finial(k,x,y,z,r):
 k.pole(x,y,z,z+.25*r,.62*r,cream,8)
 k.pole(x,y,z+.25*r,z+1.05*r,.49*r,ash,8,.41*r)
 k.pole(x,y,z+1.04*r,z+1.23*r,.56*r,cream,8)
 k.pole(x,y,z+1.22*r,z+3.6*r,.62*r,slate,8,.035*r)
 k.pole(x,y,z+3.56*r,z+3.86*r,.085*r,bronze,8)

group('01  |  Wall Maria  •  tracks and emplacements')
wall=O['Giant wall'].data
# The reference shows flat transverse ribs, rather than the original spike tops.
for v in wall.vertices:
 if v.co.z>52:v.co.z=51.81+(v.co.z-52)*.14
wall.update()
def wframe(k,s,curve):
 if curve:
  a=s/330-pi/2;k.frame(330*cos(a),330*sin(a),a+pi/2)
 else:k.frame(s,0,pi)
def battery(s,curve,side,j):
 k=Kit();wframe(k,s,curve)
 # paired iron-wheel carriage, pivot, trunnions, bronze-collared gun
 k.box(0,0,50.15,2.8,3.4,.29,walnut)
 k.pole(0,0,50.24,50.67,1.27,iron,20)
 k.pole(0,0,50.65,50.84,1.1,ash,20)
 for x in (-.65,.65):
  k.box(x,0,51.42,.29,2.8,1.18,walnut)
  for y in (-.94,.94):
   k.rod((x-.25,y,51.12),(x+.25,y,51.12),.38,iron,12)
 k.rod((-1,0,51.98),(1,0,51.98),.18,iron)
 def p(d):return (0,side*d,52+d*.112)
 k.rod(p(-1.3),p(-.94),.24,iron,16,.56)
 k.rod(p(-.94),p(3.95),.56,iron,16,.36)
 for u,r in [(-.93,.60),(-.4,.59),(.85,.53),(3.68,.43)]:
  k.rod(p(u),p(u+.17),r,bronze if u<1 else iron,16)
 k.rod(p(3.94),p(3.97),.268,shadow,16)
 if j%3==0:
  for a in range(3):
   k.box(-2.27+a*.052,-.5+a*.61,50.39,.76,.59,.78,oak)
   for u in (-.24,.24):k.box(-2.27+a*.052+u,-.5+a*.61,50.4,.06,.61,.81,iron)
 return k
for curve in (False,True):
 k=Kit();extent=516 if curve else 895;step=4.0 if curve else 6
 for j in range(-int(extent/step),int(extent/step)):
  wframe(k,(j+.5)*step,curve)
  for t in (-1.01,1.01):
   k.box(0,t,50.105,step*(1-t/330 if curve else 1)+.006,.115,.14,iron)
  for dx in (-.375,-.125,.125,.375):k.box(dx*step,0,50.04,.245,2.92,.082,walnut)
  if j%2==0:
   for y in (-3.48,3.48):
    k.box(0,y,50.18,1.12,.64,.38,ash)
    k.box(0,y,50.48,.87,.54,.23,lime)
 for j in range(46 if curve else 81):
  s=(j+.5)*22-(pi*165 if curve else 900)
  if abs(s)<24 or abs(s-(234 if curve else 215))<25:continue
  wframe(k,s,curve)
  for side in (-1,1):
   k.box(0,side*4.25,51.97,2.46,2.65,.32,lime)
   k.box(0,side*4.25,52.165,2.22,2.46,.16,cream)
 k.finish('South | circular rail bed' if curve else 'North | main rail bed')
 guns=Kit()
 for j,s in enumerate(range(-484 if curve else -440,491 if curve else 441,22)):
  if abs(s)<18 or abs(s-(234 if curve else 215))<21:continue
  b=battery(s,curve,-1 if curve else 1,j)
  offset=len(guns.v);guns.v.extend(b.v);guns.f.extend([tuple(i+offset for i in f) for f in b.f]);guns.m+=b.m
 guns.finish('South | garrison guns' if curve else 'North | garrison guns')
group('02  |  Lift gates  •  winch galleries')
for name,y,angle in [('Southern arch',-325.5,pi),('Maria',-4.5,0),('Southern approach',-334.5,0),('Interior plains',4.5,pi)]:
 k=Kit();k.frame(0,y,angle)
 # limestone panel with deeply shadowed iron tracks, on both faces
 k.box(0,-.25,36.71,19.5,.95,22.12,walnut)
 k.box(0,-.67,36.74,14.45,.57,21.92,lime)
 for i in range(6):
  k.box(0,-.95,27.63+i*3.38,13.75,.18,3.31,cream if i%3==1 else lime)
 for sg in (-1,1):
  k.box(10.2*sg,-.49,35.75,2.18,1.76,22.45,ash)
  k.box(10.2*sg,-1.38,35.75,1.53,.28,22.34,lime)
  for h in (25.7,39.5,45.65):k.box(10.2*sg,-.93,h,2.56,1.8,.46,cream)
  k.box(7.88*sg,-.93,36.28,.43,.38,21.35,iron)
  for zz in range(27,46,3):k.box(7.88*sg,-1.14,zz,.86,.28,.25,bronze)
  for x in (5.8,6.25):k.rod((sg*x,-1.15,19.3),(sg*x,-1.15,46.7),.087,iron,8)
  k.rod((sg*6,-.95,45.3),(sg*6,-1.47,45.3),.78,iron,20)
  k.rod((sg*6,-1.46,45.3),(sg*6,-1.58,45.3),.33,bronze,16)
 k.box(0,-.88,48.22,22.86,2.64,4.32,brick)
 for i in range(-6,7):
  x=i*1.67
  k.box(x,-1.29,45.36,.78,1.86,1.5,ash)
  k.box(x,-1.55,45.86,.95,1.93,.53,lime)
  if i:arch(k,x,-2.16,47.18,.37,1.47,shadow,.105)
 for z,d,h in [(46.36,2.9,.44),(46.76,3.16,.28),(49.69,2.94,.24),(50.17,3.18,.36)]:
  k.box(0,-1,z,23.46,d,h,cream)
 k.box(0,-2.24,48.25,1.91,.32,2.54,lime)
 for i in (-1,1):k.beam((-.64*i,-2.45,47.42),(.64*i,-2.45,49.05),.14,bronze)
 k.rod((0,-2.4,48.22),(0,-2.58,48.22),.44,iron,8)
 k.rod((0,-2.57,48.22),(0,-2.66,48.22),.31,bronze,8)
 k.finish(name+' | winding tower',.032)

# Accented rings and barred galleries at the two water arches
group('03  |  Towpath  •  port and sluices')
for j in range(2):
 k=Kit()
 if j:k.frame(215,-4.5,0)
 else:k.frame(215,-sqrt(330**2-215**2),math.asin(215/330))
 for sign in (-1,1):
  if not j:k.frame(215,-sqrt(330**2-215**2),math.asin(215/330)+(pi if sign<0 else 0))
  else:k.frame(215,0,pi if sign<0 else 0)
  k.box(0,-4.94,13.75,24,1.12,2.08,ash)
  for i in range(-8,9):
   x=i*1.33
   k.box(x,-5.59,13.69,.56,.28,1.59,shadow)
   k.box(x,-5.77,12.62,.71,.75,.53,cream)
  k.box(0,-5.45,14.94,24.8,2.04,.54,lime)
  for x in (-9,9):
   k.box(x,-5.43,17.2,1.9,2.31,4.2,brick)
   k.box(x,-5.41,19.33,2.31,2.7,.35,cream)
   k.pole(x,-5.41,19.5,22.05,2.02,oxide,4,.1,pi/4)
 k.finish(['Southern lock','Northern lock'][j],.028)
# Covered gantry piers and elevated walks, retaining existing arch bridges
for y in (-182,-118,-35,-298,-380):
 k=Kit();k.frame(215,y)
 for x in (-8,8):
  for z,w,d,h,m in [(-2.15,1.64,2.67,5.5,ash),(.8,1.86,2.9,.41,lime),(5,1.17,1.94,8.1,lime),(9,1.54,2.41,.44,ash),(10.86,1.73,2.55,2.11,brick),(11.92,2.09,2.9,.21,cream)]:
   k.box(x,0,z,w,d,h,m)
  k.pole(x,0,12,14.22,2.2,oxide,4,.12,pi/4)
  k.pole(x,0,14.19,14.74,.065,bronze)
  for s in (-1,1):
   k.box(x,s*1.28,10.95,.85,.11,1.17,shadow)
   for dx in (-.5,.5):
    k.box(x+dx,s*.95,5,.16,.2,7.73,ash)
   k.beam((x,s*.61,7.09),(.68*x,s*.61,9.57),.26,walnut)
 for s in (-1,1):
  k.box(0,s*.62,9.55,16,.23,.36,walnut)
  for z in (10.34,10.77):k.box(0,s*.65,z,15,.09,.111,oak)
  for i in range(-7,8):k.box(i,s*.65,10.288,.107,.132,1.265,walnut)
 for i in range(-34,35):k.box(i*.22,0,9.86,.209,1.67,.16,oak)
 for x in (-3.5,3.5):
  k.rod((x,0,6.3),(x,0,9.8),.037,walnut,6)
  k.pole(x,0,6.01,6.58,.15,iron)
 k.finish('Canal gantry  |  '+str(-y))
# Low, double ended cargo barges, clinker strakes, deckhouses and bundles
for i,(x,y,a) in enumerate([(211,-194,-.05),(219,-137,.02),(211,-91,.01),(219,-74,-.04),(211,-49,0),(219,-207,.04)]):
 k=Kit();k.frame(x,y,a,-2.2)
 def ring(w,l,z):
  return [(w*sin(u)*(.91+.17*sin(u)**2),-l*cos(u),z+.45*cos(u)**6) for u in (tau*j/24 for j in range(24))]
 k.loft([ring(1.02,5.41,-.55),ring(1.56,6.12,.67)],walnut)
 for j in range(4):k.loft([ring(1.33+.087*j,5.82+.11*j,.03+.17*j),ring(1.402+.087*j,5.9+.11*j,.19+.17*j)],oak if j%2 else walnut,False)
 k.loft([ring(1.64,6.23,.67),ring(1.65,6.24,.79)],iron)
 for j in range(-6,7): k.box(j*.22,0,.814,.213,8.94-.062*j*j,.054,oak)
 k.box(0,2.02,1.39,2.28,2.7,1.22,walnut)
 for s in (-1,1):
  for t in (1.23,2,2.77):k.box(s*1.14,t,1.57,.075,.54,.45,glass)
  k.beam((s*1.3,.5,2.07),(s*1.3,3.61,2.07),.1,walnut)
  k.add([(s*1.35,.48,2.03),(s*1.35,3.66,2.03),(0,3.66,2.57),(0,.48,2.57)],[(0,1,2,3) if s>0 else (3,2,1,0)],flax if i%2 else jade)
 for j in range(4):
  for u in (-.62,.62):
   yy=-3.24+j*.95
   if R.random()<.45:
    k.pole(u,yy,.83,1.79,.39,oak,12)
    for z in (1,1.56):k.pole(u,yy,z,z+.073,.412,iron,12)
   else:
    k.box(u,yy,1.17,.96,.85,.69,oak)
    for r in (-.3,.3):k.box(u+r,yy,1.19,.064,.89,.72,walnut)
 for s in (-1,1):k.pole(0,s*5.2,.95,1.66,.11,walnut)
 k.finish('Lighter  %02d'%(i+1))

group('04  |  Minster  •  clock and lanterns')
# Four independently framed dials
for j in range(4):
 k=Kit();k.frame(13.5,-162,j*pi/2)
 def dial(r,y,d,m,n=64):k.rod((0,-6.5-y,32.25),(0,-6.5-y-d,32.25),r,m,n)
 for r,y,d,m in [(4.32,-.12,.29,ash),(4.12,.16,.19,cream),(3.86,.34,.15,bronze),(3.72,.48,.12,slate),(2.68,.59,.09,bronze),(2.56,.67,.08,jade),(1.6,.74,.07,slate)]:
  dial(r,y,d,m)
 def face(r,a,d):return (r*sin(a),-6.5-d,32.25+r*cos(a))
 for i in range(60):
  a=i*tau/60;big=i%5==0
  k.beam(face(2.84 if big else 3.33,a,.637),face(3.55,a,.637),.138 if big else .048,cream if big else bronze)
  if big:k.rod(face(2.21,a,.738),face(2.21,a,.848),.122,bronze,6)
 for a,r,w,d in [(-.94,1.98,.225,.96),(.96,3.1,.14,1.1)]:
  k.beam(face(-.61,a,d),face(r,a,d),w,bronze)
  k.rod(face(r-.42,a,d),face(r+.19,a,d),.225,bronze,6,.018)
 dial(.33,.788,.49,bronze,16)
 for x in (-5.78,5.78):
  k.box(x,-6.64,30.65,.65,.42,33.29,lime)
  for z in (14.3,26.5,37.6,46.7):k.box(x,-6.72,z,.91,.57,.44,cream)
 for z in (15.05,25.7,38.45,46.65):
  k.box(0,-6.66,z,13.63,.55,.33,cream)
 for x in (-1.7,1.7):
  for dx in (-1.25,1.25):k.box(x+dx,-6.67,42.5,.23,.32,7.78,cream)
 k.finish('Clock dial  |  '+str(j+1))
k=Kit()
for a in np.arange(0,tau,pi/4):
 def at(z,r):return (13.5+cos(a)*r,-162+sin(a)*r,z)
 for p,q in zip([(60.4,5.19),(62.2,4.77),(63.6,3.98),(64.8,2.88),(65.6,1.88)],[(62.2,4.77),(63.6,3.98),(64.8,2.88),(65.6,1.88),(66.1,1.26)]):k.rod(at(*p),at(*q),.094,bronze,8)
 k.rod(at(48.29,4.51),at(60,4.51),.32,cream,8)
for z,r,h,m in [(55.7,4.86,.38,cream),(56.2,4.78,.22,ash),(59.3,4.98,.43,cream),(60.36,5.27,.24,bronze)]:k.pole(13.5,-162,z,z+h,r,m,8,phase=pi/8)
for x in (7.47,19.53):
 for y in (-168.03,-155.97):finial(k,x,y,48.18,1.77)
k.finish('Belfry  |  gilt copper ribs and corner needles')
# Corner stair towers at the nave and apse
for x in (21.5,89.2):
 for y in (-175.24,-148.76):
  k=Kit();h=32.6 if x<30 else 30.7
  k.pole(x,y,-.12,h,2.61,lime,8,phase=pi/8)
  for z,r,t,m in [(1,2.92,.77,ash),(8.2,2.74,.4,cream),(16,2.74,.4,cream),(22,2.73,.5,cream),(h-6.4,2.87,.48,ash),(h-5.88,2.98,.35,cream),(h-.76,2.87,.55,cream),(h-.23,3.09,.3,ash)]:
   k.pole(x,y,z,z+t,r,m,8,phase=pi/8)
  for j in range(8):
   k.frame(x,y,j*pi/4)
   arch(k,0,-2.38,h-5.03,.565,2.75,shadow,.126)
   k.box(0,-2.55,h-3.73,.09,.11,2.75,bronze)
   k.box(0,-2.49,h-5.07,1.41,.32,.2,cream)
   for z in (11.55,18.84):arch(k,0,-2.39,z,.28,1.96,glass)
  k.frame()
  k.pole(x,y,h,h+1.1,3.16,slate,8,2.34,pi/8)
  k.pole(x,y,h+1.09,h+9.9,2.36,slate,8,.18,pi/8)
  k.pole(x,y,h+9.88,h+11.48,.106,bronze)
  k.pole(x,y,h+10.12,h+10.63,.32,bronze)
  k.finish('Stair lantern  |  %d %d'%(x,abs(y)))
k=Kit()
# Roof lanterns rise from the two long slopes
for s in (-1,1):
 for i in range(8):
  x=27.7+i*7.97
  k.frame(x,-162+s*10.5,0 if s<0 else pi)
  k.box(0,1.4,25.87,3.14,2.98,6.65,lime)
  for dx in (-.62,.62):
   arch(k,dx,-.085,25.56,.42,2.27,glass)
   k.box(dx,-.23,26.57,.07,.06,2.32,bronze)
  k.box(0,-.14,25.37,3.23,.39,.25,cream)
  k.box(0,1.36,29.27,3.5,3.47,.24,ash)
  k.loft([[(-w,-d,z),(w,-d,z),(w,3.7,z),(-w,3.7,z)] for w,d,z in [(1.83,.48,29.35),(.064,.031,31.71)]],slate)
  k.beam((0,-.15,31.75),(0,4.64,31.75),.16,bronze)
k.frame()
k.beam((32,-162,40.15),(86,-162,40.15),.33,bronze)
for x in (39,56,73):finial(k,x,-162,39.64,1.27)
k.finish('Nave  |  paired lancets and roof crest')

group('05  |  Market  •  spring and linden walk')
# Preserve the market stalls. Re-seat the existing octagonal fountain on a wider stepped basin.
fx,fy=-25,-160
for v in O['Market square'].data.vertices:
 x,y,z=v.co
 if (x+30)**2+(y+168)**2<15:
  v.co=(fx+1.46*(x+30),fy+1.46*(y+168),.64+z*1.46)
k=Kit();k.frame(fx,fy)
water=M['Canal water']
k.pole(0,0,-.08,.17,17.8,ash,64)
k.pole(0,0,.16,.33,17.25,lime,64)
k.pole(0,0,.32,.65,16.69,ash,64)
k.pole(0,0,.64,.738,16.04,water,96)
for i in range(64):
 a=tau*i/64
 k.frame(fx+16.46*cos(a),fy+16.46*sin(a),a+pi/2)
 k.box(0,0,.62,1.59,.76,.61,lime)
 k.box(0,0,.96,1.601,.91,.19,R.choice((cream,lime,lime)))
 if i%4==0:
  k.box(0,0,1.11,1.17,1.15,.39,ash)
  k.box(0,0,1.34,1.29,1.22,.16,cream)
  k.pole(0,0,1.42,1.86,.24,bronze,8,.16)
k.frame(fx,fy)
for i in range(8):
 a=i*pi/4
 def stream(t):
  r=1.97+6.39*t
  return (r*cos(a),r*sin(a),3.79+2.8*t-5.91*t*t)
 for j in range(18):k.rod(stream(j/18),stream((j+1)/18),.067,water,6)
k.finish('Spring  |  limestone terraces and eight jets')
# Trees share the original botanical library and node group
plants=[]
for a in [.39,.78,1.17,1.96,2.35,2.74,pi,3.54,4.32,5.1,5.5,5.89]:
 plants.append((fx+23*cos(a),fy+23*sin(a),R.uniform(.69,.9)))
for x in (204.5,225.5):
 for y in (-26,-43,-78,-94,-132,-145,-173,-202):
  if x==226 and y<-206:continue
  plants.append((x,y,R.uniform(.55,.85)))
for x in range(-295,296,15):
 if abs(x)>20 and abs(x-215)>20:plants.append((x,-8.3,R.uniform(.56,.92)))
for i in range(57):
 a=pi+(i+.4)*pi/57
 x,y=320.7*cos(a),320.7*sin(a)
 if abs(x)>26 and abs(x-215)>26 and y<-18:plants.append((x,y,R.uniform(.58,.91)))
def grove(name,points):
 ob=O['Trees'].copy();me=bpy.data.meshes.new(name)
 me.from_pydata([(x,y,-.09) for x,y,_ in points],[],[]);me.update()
 for n,typ in [('variant','INT'),('scl','FLOAT_VECTOR'),('rot','FLOAT_VECTOR')]:me.attributes.new(n,typ,'POINT')
 for i,(x,y,s) in enumerate(points):
  me.attributes['variant'].data[i].value=R.randrange(3)
  me.attributes['scl'].data[i].vector=(s*.83,s*.83,s)
  me.attributes['rot'].data[i].vector=(0,0,R.random()*tau)
 ob.data=me;ob.name=name;col.objects.link(ob)
grove('Lindens  |  arc, courts and quays',plants)

group('06  |  High roofs  •  gabled dormers')
from mathutils.kdtree import KDTree
for name in ('Houses street','Houses far'):
 me=O[name].data
 mi=me.materials.find('Clay tile  /  Roof shader')
 roofs=[f for f in me.polygons if f.material_index==mi and f.normal.z>.16]
 features=[f.center.copy() for f in roofs if f.area<5]
 kd=KDTree(len(features))
 for i,p in enumerate(features):kd.insert(p,i)
 kd.balance()
 k=Kit();count=0
 for f in roofs:
  if f.area<18 or f.normal.z>.79:continue
  pts=sorted([me.vertices[j].co.copy() for j in f.vertices],key=lambda p:p.z)
  l,r=pts[:2];w=(l-r).length
  if abs(l.z-r.z)>.04 or w<5.15 or pts[-1].z-l.z<4.4:continue
  norm=f.normal.copy();slope=norm.xy.length/norm.z
  if slope>1.87 or slope<.83:continue
  norm.z=0;norm.normalize()
  if abs((r-l).normalized().dot(norm))>.03:continue
  if R.random()<.24:continue
  n=max(1,int(w/3.18));mat=R.choice([oxide,oxide,walnut,slate]);trim=R.choice([walnut,ash,lime])
  for j in range(n):
   if R.random()<.18:continue
   p=l.lerp(r,(j+.5)/n)-norm*1.08;p.z+=slope*1.08
   if features and kd.find(p+up*.89)[2]<2.39:continue
   k.frame(p.x,p.y,atan2(norm.x,-norm.y),p.z);count+=1
   # Gabled cheek and flashing terminate inside the original sloped roof.
   d=2.15/slope
   k.box(0,d*.5,.43,1.41,d,1.45,trim)
   k.loft([[(-.71,t,1.14),(.71,t,1.14),(0,t,1.95)] for t in (d,0)],trim)
   k.box(0,-.047,.61,.94,.12,.95,glass)
   k.box(0,-.124,.61,.074,.094,.98,lime)
   k.box(0,-.126,.64,.98,.09,.065,lime)
   k.box(0,-.082,.113,1.19,.35,.13,cream)
   for side in (-1,1):
    k.beam((side*.86,-.26,1.068),(0,-.26,1.991),.093,walnut)
    pt=[(.88*side,-.22,1.02),(.88*side,d,1.02),(0,d,1.96),(0,-.22,1.96)]
    if side<0:pt.reverse()
    k.loft([pt,[(x,y,z+.104) for x,y,z in pt]],mat)
   k.rod((0,-.29,2.05),(0,d+.05,2.05),.085,mat,6)
 print('dormers',name,count)
 k.finish(name+' | '+str(count)+' attic bays')
