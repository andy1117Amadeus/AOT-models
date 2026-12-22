import bpy, numpy as np, sys, mathutils, os, math, random
from math import *
from pathlib import Path
wd=Path(__file__).resolve().parent
os.chdir(wd)
bpy.ops.wm.read_factory_settings(use_empty=True)
V=np.array;I=np.eye(3);M=mathutils.Matrix;Vec=mathutils.Vector
rng=random.Random(932);R=rng.uniform
S=bpy.context.scene
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
def rx(a):
 c,s=cos(a),sin(a);return V([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a):
 c,s=cos(a),sin(a);return V([[c,-s,0],[s,c,0],[0,0,1]])
def ry(a):return rz(pi/2)@rx(a)@rz(-pi/2)
def rgb(h):return [x/255 for x in bytes.fromhex(h)]
def pigment(name,col,rough=.5,emit=0,grain=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 m.diffuse_color=(*[x**2.2 for x in rgb(col)],1.)
 nt=m.node_tree;n=nt.nodes;L=nt.links.new;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough
 if emit:
  p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=emit
 p.inputs['Specular IOR Level'].default_value=.19 if grain else .105
 p.inputs['Roughness'].default_value=max(.63,rough)
 if grain and grain>=46:
  at=n.new('ShaderNodeTexCoord');at.location=(-1140,0)
  v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.location=(-940,0);v.inputs[1].default_value=(grain*.39,grain*.027,1)
  L(at.outputs['UV'],v.inputs[0])
  noise=n.new('ShaderNodeTexNoise');noise.location=(-720,0);noise.inputs['Scale'].default_value=3.51;noise.inputs['Detail'].default_value=4.;noise.inputs['Roughness'].default_value=.69;noise.inputs['Distortion'].default_value=.15
  L(v.outputs[0],noise.inputs['Vector'])
  c=n.new('ShaderNodeValToRGB');c.location=(-451,70)
  c.color_ramp.elements[0].position=.33;c.color_ramp.elements[1].position=.727
  for e,f in zip(c.color_ramp.elements,[.42,1.36]):e.color=(*[x*f for x in m.diffuse_color[:3]],1)
  L(noise.outputs['Fac'],c.inputs[0]);L(c.outputs[0],p.inputs['Base Color'])
  b=n.new('ShaderNodeBump');b.location=(-312,-176);b.inputs['Strength'].default_value=.032;b.inputs['Distance'].default_value=.047
  L(noise.outputs['Fac'],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
 return m
meat=pigment('Longitudinal fascicles','a52e24',.495,grain=62)
red=pigment('Deep crimson','822323',.506,grain=47)
deep=pigment('Interstitial tissue','48131a',.48,grain=49)
light=pigment('Superficial fascia','cb5545',.41,grain=48)
bone=pigment('Old ivory','d8ba93',.53,grain=37)
chalk=pigment('Periosteum','edd7b1',.47,grain=44)
ochre=pigment('Deep bone','b28c69',.45,grain=35)
white=pigment('Enamel','efdcbc',.32)
black=pigment('Cavities','150c13',.72)
sclera=pigment('Sclera','eee1bb',.36,.39)
jade=pigment('Paths','22ff97',.22,5.5)
iris=pigment('Eldian iris','b2ffd7',.24,4)
shadow=pigment('Orbital shadow','3c3030',.62)
hair=[pigment('Raven • '+str(i),c,.35,grain=23) for i,c in enumerate(('100f15','19171b','221d20','302426','100e13'))]
def smooth(points,steps):
 pts=np.array(points,float);v=np.pad(pts,((1,1),(0,0)),mode='edge')
 a,b,c,d=[v[j:j+len(pts)-1,None,:] for j in range(4)]
 u=np.arange(steps)[None,:,None]/steps
 return np.vstack([(.5*(2*b+u*((c-a)+u*(2*a-5*b+4*c-d+u*(3*b-3*c+d-a))))).reshape(-1,pts.shape[-1]),pts[-1]])
def powr(x,f):return np.sign(x)*abs(x)**f
def group(name):
 global G
 G=bpy.data.collections.new(name);S.collection.children.link(G);return G
def start(name):
 global parts,label
 label=name;parts=[]
def grid(v,mat):
 parts.append((v,mat))
def end():
 verts=[];faces=[];inds=[];uvs=[];mats=[];off=0
 for v,m in parts:
  a,b,d=v.shape
  if m not in mats:mats.append(m)
  verts.append(v.reshape(-1,3))
  i=np.arange(a*b).reshape(a,b);j=np.roll(i,-1,axis=1)
  f=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
  faces.append(f+off);off+=a*b;inds.append(np.full(len(f),mats.index(m),'i'))
  u=np.arange(b)[None,:]/b;w=np.arange(a-1)[:,None]/(a-1)
  uvs.append(np.stack(np.broadcast_arrays(u,w,u+1/b,w,u+1/b,w+1/(a-1),u,w+1/(a-1)),-1).reshape(-1,2))
 v=np.concatenate(verts).astype('f');f=np.concatenate(faces).astype('i');assert np.isfinite(v).all()
 me=bpy.data.meshes.new(label)
 me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
 me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'))
 for m in mats:me.materials.append(m)
 me.polygons.foreach_set('material_index',np.concatenate(inds));me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 me.update(calc_edges=True);lay=me.uv_layers.new(name='Fibre');lay.data.foreach_set('uv',np.concatenate(uvs).astype('f').ravel())
 o=bpy.data.objects.new(label,me);G.objects.link(o)
 print(label,len(f),flush=True)
 return o
def loft(rows,mat,k=56,f=.84,steps=5):
 # z, half width, depth, y offset, x offset
 a=smooth([list(q)+[0]*(5-len(q)) for q in rows],steps)
 t=np.arange(k)[None,:]*tau/k
 z,w,d,y,x=[i[:,None] for i in a.T]
 grid(np.stack(np.broadcast_arrays(x+powr(np.cos(t),f)*np.maximum(.001,w),y+powr(np.sin(t),f)*np.maximum(.001,d),z),-1),mat)
def cord(path,r,mat,k=14,f=1,steps=4,axis=(0,-1,0)):
 if np.isscalar(r):r=[r]*len(path)
 a=smooth([list(p)+([w,w] if np.isscalar(w) else list(w)) for p,w in zip(path,r)],steps);cent=a[:,:3];W=np.maximum(a[:,3:],.0006)
 axes=norm(np.gradient(cent,axis=0));h=V(axis);xx=[]
 for z in axes:
  if abs(h@z)>.996:h=V([1.,0,0]) if abs(z[0])<.96 else V([0.,0,1])
  h=norm(h-z*(h@z));xx.append(h)
 xx=V(xx);yy=np.cross(axes,xx)
 t=np.arange(k)[:,None]*tau/k
 v=cent[:,None,:]+(xx*W[:,0:1])[:,None,:]*powr(np.cos(t),f)+(yy*W[:,1:2])[:,None,:]*powr(np.sin(t),f)
 grid(np.concatenate([(cent[0]+(v[0]-cent[0])*.001)[None],v,(cent[-1]+(v[-1]-cent[-1])*.001)[None]]),mat)
def ball(p,d,mat,A=I,f=.94,k=24):
 t=np.arange(k)*tau/k;z=np.linspace(-1.569,1.569,k//2+1)[:,None]
 v=np.stack([np.cos(z)*np.cos(t),np.cos(z)*np.sin(t),np.sin(z)+t*0],-1)
 grid(powr(v,f)*d@A.T+p,mat)
def side(s):
 def t(path,r,mat,*a,**kw):cord([(x*s,y,z) for x,y,z in path],r,mat,*a,**kw)
 return t
def face(found):
 start('Eren | skull and teeth' if found else 'Wall | cranium and mandible')
 base=ochre if found else red
 loft([(-3.32,.15,.19,-1.29),(-3.22,.83,.62,-1.29),(-2.93,1.2,.82,-1.12),(-2.44,1.51,1.12,-.76),(-1.94,1.76,1.23,-.47),(-1.3,1.86,1.43,-.25),(-.4,2.07,1.66,-.02),(.15,2.19,1.84,.21),(1.06,2.23,2.01,.18),(2.21,2.05,1.94,.21),(2.97,1.53,1.49,.23),(3.39,.68,.81,.24),(3.48,.03,.03,.23)],base,72,.858)
 loft([(.53,1.78,1.84,.05),(.96,2.18,2.13,.15),(1.95,2.19,2.06,.21),(2.71,1.81,1.85,.26),(3.35,.99,1.08,.25),(3.57,.02,.03,.25)],shadow if found else red,72,.898)
 # central muzzle, tapered nose and nasal aperture
 loft([(-1.78,.91,.21,-1.89),(-1.18,1.17,.44,-1.88),(-.83,.84,.407,-1.83),(-.34,.43,.48,-1.86),(.53,.34,.44,-1.93),(.96,.11,.24,-1.93)],bone,44,.83)
 loft([(-.98,.05,.05,-2.38),(-.81,.23,.25,-2.39),(-.69,.389,.325,-2.37),(-.46,.288,.327,-2.39),(.08,.232,.214,-2.32),(.52,.293,.156,-2.26),(.66,.03,.06,-2.19)],chalk if found else bone,36,.75)
 if not found:
  loft([(-.87,.29,.058,-2.639),(-.724,.26,.074,-2.69),(-.451,.119,.038,-2.705),(-.28,.02,.03,-2.599)],black,24,.58)
  for ss in (-1,1):
   side(ss)([(.061,-2.686,-.874),(.344,-2.64,-.781),(.241,-2.657,-.522),(.059,-2.601,-.23)],[.049,.067,.045,.016],ochre)
 if found:
  for s in [-1,1]:
   t=side(s)
   t([(.026,-2.65,-.82),(.29,-2.55,-1.02),(.64,-2.38,-1.19),(1.01,-2.05,-1.25)],[.027,.054,.062,.017],shadow)
   t([(.02,-2.44,-1.66),(.42,-2.36,-1.43),(.88,-2.17,-1.28),(1.22,-1.94,-1.11)],[.01,.043,.064,.011],shadow)
 # dental arcade
 def jaw(a):
  if found:return V([2.017*sin(a),-2.362+1.459*(1-cos(a)),-2.74+1.54*(1-cos(a))**.78])
  return V([1.81*sin(a),-2.33+1.95*(1-cos(a)),-1.678-.236*sin(a*1.77)**2+.106*(1-cos(a))])
 aa=np.linspace(-1.36,1.36,23)
 for j,a in enumerate(aa):
  x,y,z=jaw(a);A=rz(a);d=1-abs(a)*.17
  ball((x,y+.04,z),(.136,.144,.364*d),black,A,.43,14)
  for row in [-1,1]:
   h=(.151+.021*cos(j*.83))*d;w=(.114 if found else .107)
   ball((x,y-.045,z+row*(h+.011)),(w,.156,h),white if j%5 else chalk,A@ry(.052*sin(j*4)),.48,16)
 for s in [-1,1]:
  t=side(s)
  for direction in [-1,1]:
   path=[]
   for a in np.linspace(0,1.38,11):
    x,y,z=jaw(a)
    path.append((x,y+.033,z+direction*(.384-.089*a)))
   t(path,[.113,.118,.117,.11,.12,.12,.12,.11,.092,.076,.03],bone if found or direction==-1 else chalk,k=12)
  # cheek planes
  if found:
   t([(.28,-2.01,.13),(.91,-1.919,-.29),(1.78,-1.51,-.05),(1.94,-1.22,-.33),(1.38,-1.86,-1.36),(.62,-2.03,-1.88),(.11,-2.06,-2.05)],[.094,(.296,.53),(.324,.39),(.27,.39),(.29,.31),(.28,.23),.048],bone,24,.74)
   t([(.4,-2.14,.33),(1.02,-2.11,-.14),(1.71,-1.89,.019),(2.23,-1.23,.17)],[.12,.191,.154,.029],shadow)
  else:
   for j in range(12):
    x=.37+.117*j;q=j/11
    t([(x,-2.01+.46*q,.14),(x+.08,-2.156+.37*q,-.41),(.59+.79*q,-2.096+.435*q,-1.12+.44*q)],[.046,.106,.043],[meat,light,red][j%3],9)
  t([(.22,-2.25,-1.03),(.79,-2.16,-1.18),(1.24,-1.93,-.92),(1.73,-1.62,-.38),(2.16,-1.12,.04),(2.15,-.4,.14)],[.039,.173,.15,.147,.215,.05],bone if not found else ochre,17)
  t([(.62,-2.09,-1.19),(1.09,-2.08,-1.57),(1.23,-1.81,-2.33),(1.1,-1.72,-2.74),(.7,-1.83,-3.16)],[.124,.145,.132,.16,.1],bone,16) if not found else None
  for j in range(8):
   a=j/7
   t([(1.21+.95*a,-1.83+.9*a,-.88+.89*a),(1.43+.54*a,-1.55+.96*a,-1.4+.39*a),(1.17+.45*a,-1.48+.88*a,-2.48+.4*a)],[.067,.14,.083],red if j%2 else meat,8)
  t([(.13,-1.92,-3.257),(.95,-1.87,-3.04),(1.65,-.95,-2.51),(1.88,-.41,-1.83),(1.98,-.49,-.17)],[.13,.17,.22,.223,.08],chalk,16)
  # thin orbital ridges and deep inset eyes
  ball((s*1.06,-1.951,.506),(.937,.235,.56 if not found else .69),black,ry(-s*.16),.8,32)
  t([(.05,-2.16,.81),(.54,-2.254,.822),(1.42,-2.083,1.042),(1.938,-1.61,.941),(2.088,-1.07,.35)],[.119,(.218,.207),(.23,.214),(.212,.246),.06],shadow if found else bone,20,.68)
  t([(.32,-2.195,.456),(.911,-2.115,.025),(1.662,-1.931,.136),(2.034,-1.44,.529)],[.05,.12,.104,.039],shadow if found else ochre)
  for j in range(5):
   x=.124+j*.141
   t([(x,-2.33+.019*j,.756+.049*j),(x+.124,-2.133+.019*j,1.145),(x*1.89,-1.96+.056*j,1.583+j*.081),(x*2.01,-1.74+.09*j,2.596)],[.01,.052,.037,.002],shadow if found else deep,9)
  # inset almond
  if found:
   ball((s*1.094,-2.213,.486),(.423,.144,.174),jade,ry(-s*.39),1.21,28)
   ball((s*1.061,-2.324,.493),(.161,.057,.17),iris)
   t([(.504,-2.252,.439),(.945,-2.366,.676),(1.473,-2.296,.789),(1.74,-2.01,.847)],[.075,.069,.064,.03],black)
  else:
   ball((s*1.019,-2.194,.403),(.176,.084,.066),sclera,ry(-s*.084))
   ball((s*.988,-2.28,.419),(.056,.026,.066),black)
  ball((s*2.126,-.04,-.167),(.262,.393,.719),bone,ry(s*.159))
  ball((s*2.291,-.276,-.125),(.121,.24,.47),red)
  if found:t([(1.836,.16,-.25),(2.28,-.06,.021),(3.52,.04,.696),(4.29,.17,1.47)],[.39,.38,.204,.003],ochre)
 if not found:
  for j in range(-5,6):
   x=j*.18;taper=abs(j)*.061
   cord([(x,-2.004,-2.09-taper),(x,-2.243+.24*taper,-2.74),(x*.79,-1.88,-3.17)],[.046,.108,.08],red if j%2 else meat,9)
 else:
  ball((0,-2.23,-3.095),(.757,.338,.29),bone,f=.72)
  loft([(-2.85,.23,.12,-2.486),(-2.67,.61,.226,-2.36),(-2.42,.816,.235,-2.31),(-2.1,.77,.233,-2.23),(-1.87,.412,.146,-2.23)],bone,44,.743)
 return end()
def groom():
 start('Eren | curtain, part and flyaways')
 ball((0,.41,1.07),(2.68,2.4,2.94),hair[0],k=48)
 for j in range(120):
  a=-.875+4.89*j/119
  x=cos(a);y=sin(a);r=R(2.42,2.95);length=R(19.86,23.68);skew=R(-.53,.53)
  p=[(.29*x,.39,3.93),(1.64*x,.22+1.58*y,3.61),(2.39*x,.21+2.34*y,2.49),(r*x,r*y,1.02)]
  for i in range(1,12):
   h=i/11;p.append((x*(r+.23)+skew*h+sin(3*a+6*h)*.095,y*r+1.63*h*h+.15*sin(a*6+8*h),1-h*length))
  w=R(.105,.22)
  cord(p,[.015,w,w,w]+[w*(1.031-(i/11)**2.6) for i in range(1,12)],rng.choice(hair[:3]),7,steps=2)
 for s in (-1,1):
  t=side(s)
  for j in range(94):
   a=R(0,1);x=R(.095,2.45)
   if x<.54 and j%7!=1:x+=1.96
   if j%9==0:x=.79+.04*sin(j)
   if .49<x<1.55 and j%13!=1:x+=1.18
   z=R(-5.6,-.9) if x<1.6 else R(-22,-6)
   t([(x*.21,.01,3.94),(x*.38,-1.71,3.43),(x*.76,-2.354+.16*x,2.31+sin(j)*.16),(x,-2.62+.17*x,1.26+sin(j)*.37),(x+R(-.14,.16),-2.77+.199*x,.49),(x+R(-.2,.15),-2.82+.19*x,z*.35),(x+R(-.19,.2),-2.79+.21*x,z)],[.005,.044,.041,.032,.019,.014,.001],rng.choice(hair),6,steps=3)
 return end()

def wallbody():
 start('Wall | torso and neck')
 loft([(22.4,.24,.31,.27),(23.18,2.88,2.71,.35),(24.92,5.62,3.83,.27),(27.6,5.98,4.1,0),(31.8,5.88,4.04,.06),(35.71,6.1,4.11,.31),(39.26,7.24,4.57,.46),(41.95,7.66,3.97,.6),(43.3,5.49,2.9,.82),(45.3,1.92,1.75,.15),(46.8,1.67,1.83,-.09),(48.34,1.09,1.06,-.34),(48.9,.06,.06,-.31)],deep,80,.89)
 loft([(41.22,2.89,2.16,-1.03),(43.48,2.17,2.39,-.44),(45.72,1.65,1.98,-.16),(47.13,1.56,1.79,-.37),(48.19,1.11,1.09,-.67),(48.87,.02,.03,-.7)],red)
 for s in (-1,1):
  t=side(s)
  t([(1.2,-.33,47.71),(1.45,-1.46,45.13),(.94,-2.67,43.38),(.12,-3.6,42.12)],[.1,.196,.201,.129],bone)
  t([(1.23,.219,46.46),(2.61,.48,44.66),(5.86,.29,43.37),(8.73,.29,42.39)],[.48,(2.36,1.32),(2.58,1.25),.32],meat,36)
  t([(.09,-3.87,42.06),(1.6,-3.79,42.49),(4.29,-3.51,42.88),(7.69,-1.88,42.83),(8.03,-1.13,42.26)],[.129,.22,.189,.21,.03],chalk)
  # pectoral fans
  t([(.055,-4.07,40.12),(.75,-4.27,40.06),(2.95,-4.03,39.96),(5.63,-3.42,40.46),(7.91,-1.71,41.69)],[.41,(1.19,2.21),(1.72,2.57),(1.45,2.12),(.58,.81)],meat,96,.681)
  for j in range(0):
   h=j/5;z=38.01+4.28*h
   t([(.14,-4.14,z+.26),(.91,-4.83-.27*sin(h*pi),z),(3.58,-4.99-.49*sin(h*pi),z+.13),(5.38,-4.42-.47*sin(h*pi),z+.52-h*.15),(7.63,-2.11,41.53+h*.65)],[.044,(.26,.49),(.25,.58),(.27,.47),.05],[red,meat,meat,red,meat,light][j],18)
  for j in range(4):
   x=5.96-j*.41;z=37.14-j*2.27
   t([(x+.68,-.82,z+.91),(x-.31,-2.38,z),(x-1.81,-3.61,z-.841),(2.03,-4.02,z-.703)],[.38,(1.25,1.13),(1.,1.08),.137],meat if j%2 else red,28,.83)
   t([(x+.7,-.64,z+.67),(x-.74,-3.41,z-.98),(2.18,-4.12,z-1.59)],[.03,.116,.07],ochre)
   w=1.42-.057*j
   ball((s*w,-4.09,36.66-j*2.09),(w-.052,.857,1.044),meat if j%2 else red,ry(-s*.088),.54,36)
  t([(1.4,-4.19,29.92),(1.49,-4.161,28.47),(1.37,-3.94,26.25),(.65,-2.57,23.49)],[.77,(.742,1.37),(.614,1.15),.36],meat,32,.71)
  t([(5.61,-1.21,34.47),(5.24,-2.221,30.62),(4.56,-3.06,27.37),(2.18,-3.56,25.07)],[.34,(1.09,1.05),(1.18,1.41),.179],red,36)
  t([(6.28,-1.2,26.92),(5.07,-3.02,26.51),(3.06,-3.92,25.74),(.98,-2.57,23.16)],[.09,.35,.27,.118],chalk)
  t([(2.26,-4.08,33.28),(2.62,-4.07,30.23),(2.38,-4.21,27.36),(.92,-2.88,23.28)],[.04,.16,.126,.06],ochre)
  for x in (2.22,4.83):
   t([(x*.46,2.83,43.47),(x,3.28,39.56),(x,3.1,35.81),(x*.56,3.19,28.43)],[.31,(1.62,2.37),(1.39,1.95),.29],red,26)
  ball((s*2.61,2.19,25.41),(3.01,2.08,2.89),red,k=34)
 cord([(0,-3.68,42.31),(0,-4.51,39.86),(0,-4.29,36.87),(0,-4.21,29.32),(0,-4.13,26.74),(0,-2.69,23.51)],[.28,.188,.11,.082,.13,.05],bone)
 end()
 for s in [-1,1]:
  start('Wall | arm '+str(s));t=side(s)
  t([(6.47,.14,42.31),(8.62,.06,41.17),(9.36,-.07,38.92),(9.52,.06,35.34),(9.65,.45,32.36),(9.62,-.14,30.12),(9.34,-.69,27.51),(8.78,-1.61,23.14)],[.81,2.26,2.11,1.68,1.13,1.68,1.37,.847],red,36)
  t([(6.09,-1.67,42.1),(8.36,-.96,41.72),(9.41,-.841,40.2),(10.06,-.47,37.29)],[.39,(2.063,2.29),(2.28,2.05),.29],meat,40)
  for a in [-1,1]:
   t([(8.62,-1.18*a,39.9),(9.34,-1.34*a,36.43),(9.52,-1.09*a,34.25),(9.62,-.47*a,32.53)],[.51,(.947,1.38),(.634,.89),.19],meat,24)
   t([(9.91,.21,32.49),(9.93,-.19-a*1.149,30.54),(9.57,-.76-a*1.01,28.06),(8.77,-1.62-a*.65,23.03)],[.641,(.728,1.17),(.57,1.07),.142],meat,28)
  t([(10.64,-.71,33.64),(10.88,-.16,32.32),(10.46,-1.35,28.7),(9.41,-1.96,23.06)],[.05,.33,.16,.105],bone)
  t([(8.74,-1.59,23.43),(8.67,-1.86,22.89),(8.663,-2,21.4),(8.64,-2,20.32)],[.69,(.96,.76),(1.39,.74),(.92,.39)],meat,26,.72)
  t([(8.71,-1.54,23.85),(8.68,-1.67,23.41),(8.71,-1.73,23.1)],[.88,.996,.85],bone)
  for j in range(4):
   y=-2.97+.614*j;z=18.091+abs(j-1.2)*.38
   t([(8.91,y,21.52),(8.74,y,20.29),(8.51,y,z+.48),(8.04,y,z),(7.74,y,z+.17)],[.38,.32,.271,.22,.113],red,16)
   t([(9.37,-1.91,22.99),(9.29,y,21),(8.92,y,20.02),(8.69,y,z+.41)],[.056,.105,.104,.04],bone)
  t([(8.59,-2.54,22.12),(8.01,-3.09,21.08),(7.62,-3.24,19.95)],[.46,.38,.18],bone)
  end()
  start('Wall | leg '+str(s))
  t([(3.14,.07,26.03),(3.42,.03,23.91),(3.52,-.15,20.79),(3.64,-.52,16.77),(3.66,-.42,13.33),(3.68,.44,10.35),(3.83,.52,6.94),(3.91,.18,2.17)],[1.98,(3.48,3.1),(3.64,3.16),(3.09,2.84),(2.21,2.15),(2.82,2.46),(2.36,1.89),1.48],red,40)
  for j in range(5):
   a=j*.78-1.54;x=sin(a);y=-cos(a)
   t([(3.31+2.16*x,2.09*y,25.65),(3.5+2.46*x,2.77*y,21.31),(3.65+2.2*x,2.63*y-.56,17.68),(3.67+1.34*x,1.84*y-.47,13.81)],[.71,(1.415,1.34),(1.23,1.32),.33],meat if j%2==0 else red,32)
  t([(5.65,-2.28,26.37),(4.16,-3.84,23.72),(2.24,-3.691,19.19),(1.82,-2.54,15.59),(3.12,-2.61,13.24)],[.13,.44,.33,.37,.21],bone,22)
  for a in (-1,1):
   t([(3.66+a*1.26,-.41,13.53),(3.66+a*1.47,.34,10.37),(3.85+a*1.15,.46,6.77),(3.87+a*.85,.09,2.73)],[.94,(2.61,1.32),(1.92,1.01),.187],meat,32)
  t([(3.71,-2.31,15.16),(3.66,-2.41,13.65),(3.69,-2.13,12.53),(3.78,-1.842,8.42),(3.88,-1.21,3.16)],[.32,(.66,1.46),(.51,1.23),(.34,.49),.25],bone,29,.71)
  t([(3.89,.14,3.97),(3.88,.14,3.36),(3.89,.07,2.63)],[1.51,1.81,1.67],bone)
  ball((3.86*s,-.97,1.31),(2.01,3.15,1.31),red,rx(.088),.72,36)
  for j in range(5):
   x=2.26+j*.84;y=-5.21+j*.29
   t([(3.85,-.81,2.91),(x,-2.76,1.46),(x,y+.63,.68),(x,y,.418)],[.17,.44,.441,.287],meat,20)
   t([(3.81,-1.52,3.52),(x,-2.68,1.93),(x,y+.11,.89)],[.105,.151,.056],chalk)
  end()
def skeleton():
 start('Eren | great dorsal arch')
 for j in range(58):
  a=j/57;y=510*a;z=114+119*sin(pi*(a+.08)*.89)-36*a
  w=53+49*sin(pi*a)**.68
  ball((0,y,z),(6.57,8.3,6.91),bone,rx(.6*cos(a*pi)),.71,16)
  cord([(0,y,z),(0,y+3,z+13),(0,y+14,z+27+31*sin(pi*a)),(0,y+25,z+41+68*sin(pi*a))],[4.51,3.2,1.6,.071],bone,12,steps=3)
  for s in [-1,1]:
   t=side(s)
   t([(1,y,z),(w*.34,y-1,z*.965),(w*.71,y-6,z*.822),(w*.905,y-10,z*.641),(w,y-16,z*.36),(w*1.035,y-22,z*.16),(w*1.08,y-25,0)],[(3.91,5.8),(3.19,4.39),(2.99,3.21),(2.49,2.41),(1.89,1.72),(1.06,.912),.028],bone,12,.92,4)
   t([(1,y,z),(9,y,z+5),(16,y+3,z+12)],[3.7,2.53,.129],chalk,9)
 for s in [-1,1]:
  t=side(s)
  t([(0,512,90),(15,511,88),(21,509,68),(21,498,42),(23,495,9)],[12,11,9,6,3.3],red,22)
  t([(22,491,41),(22,491,29),(23,490,4)],[5.5,3.43,2.73],bone)
  ball((s*23,487,3.9),(6,15,4.2),meat)
 end()
 start('Eren | exposed thorax and marionette tendons')
 cord([(0,13,149),(0,-12,151),(0,-34,148),(0,-54,136),(0,-67,116),(0,-71,97)],[6,5.4,4.33,4.65,4.95,4.11],bone,26)
 for j in range(16):
  a=j/15;y=-5-60*a;z=150-32*a**3
  ball((0,y,z),(5.47,5.1,5.76),bone,k=14)
  w=10+19*sin(a*pi*.87)
  for s in [-1,1]:
   t=side(s)
   t([(2,y,z),(w*.59,y-3,z-2),(w,y-4,z-14),(w*.91,y-5,z-25+9*a),(w*.55,y-5,z-31+12*a),(1.69,y-5,z-34+14*a)],[1.86,1.69,1.44,1.29,1.12,.72],chalk,12)
 for s in [-1,1]:
  t=side(s)
  t([(2,-59,114),(14,-60,111),(27,-61,116),(31,-61,118)],[2.51,2.09,2.41,2.89],bone)
  t([(29,-61,117),(34,-62,119),(47,-61,123),(63,-61,129),(67,-61,132)],[3.2,2.33,1.65,2.28,3.09],chalk)
  for d in [-1,1]:
   t([(67,-61,132),(67+d*1.17,-62,126),(67+d*1.71,-65,101),(66+d*.92,-67,83)],[2.12,1.37,.937,1.47],bone)
  for j in range(5):
   t([(66,-67,83),(62+j*1.81,-68,77),(61.5+j*2,-69,67+abs(j-2)),(61+j*2,-67,65+abs(j-2))],[1.47,.79,.63,.23],bone,10)
  for j in range(8):
   t([(66+j*.22,-61,131),(52+.27*j,-47,145),(4+j*.391,74+j*3,228+j*1.8)],[.36,.193,.104],red if j%3 else ochre,6)
   t([(25+j,-59,116),(17+j,-22,148),(1+j*.49,84+j*4,228+j*2)],[.37,.31,.16],red,6)
 end()


exec((wd/'spire.py').read_text(encoding='utf-8-sig'))
found=group('01  |  Eren • suspended skeleton')
skeleton()
exec((wd/'relief.py').read_text(encoding='utf-8-sig'))
rib=bpy.data.objects['02 | Descending spine, inverted thorax'].data
ar=np.empty((len(rib.vertices),3),'f');rib.vertices.foreach_get('co',ar.ravel());h=ar[:,2]
ar[:,1]-=np.interp(h,[79,113,120,133,150,164,180,191],[56,56,54,44,19,7,2,0])
rib.vertices.foreach_set('co',ar.ravel());rib.update()
ef=mask();eh=groom()
ar=np.empty((len(eh.data.vertices),3),'f');eh.data.vertices.foreach_get('co',ar.ravel())
ar[:,2]+=np.minimum(ar[:,2]+3,0)*1.23;eh.data.vertices.foreach_set('co',ar.ravel());eh.data.update()
for o in (ef,eh,bpy.data.objects['Eren | carved frontal mask']):o.scale=(1.026,1.104,1.134);o.location=(0,-133,104.19)
wall=group('02  |  Wall Titan')
wallbody();fibre_detail();wf=face(False);wf.scale=(.601,.628,.687);wf.location=(0,-1.17,48.03)
print('validating',[(m.name,m.validate()) for m in bpy.data.meshes])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(wd/'geometry.blend'),compress=True)

