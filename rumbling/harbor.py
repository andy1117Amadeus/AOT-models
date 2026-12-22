import sys,numpy as np
sys.path.insert(0,str(wd))
from forms import Shape,rx,ry,rz,lib
V3=np.array
R=random.Random(812);U=R.uniform
tim='483030';rock='817369';iv='d7c3a4';oak='6e4531';deep='1f222e';gray='544b48';slate='5b5555'
cache={}
def material(c):
 key=tuple(np.round(c,3))
 if key not in cache:
  m=D.materials.new('Patina %d'%len(cache));m.diffuse_color=(*[float(x)**2.2 for x in c],1)
  m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links.new
  p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.79
  if max(c)>.37:
   tc=n.new('ShaderNodeTexCoord');tc.location=(-910,0)
   a=n.new('ShaderNodeTexNoise');a.location=(-690,0);a.inputs['Scale'].default_value=3.1;a.inputs['Detail'].default_value=6
   l(tc.outputs['Object'],a.inputs[0])
   cr=n.new('ShaderNodeValToRGB');cr.location=(-455,0)
   for e,v in zip(cr.color_ramp.elements,[.46,1.23]):e.color=(*[x*v for x in m.diffuse_color[:3]],1)
   l(a.outputs[0],cr.inputs[0]);l(cr.outputs[0],p.inputs[0])
   bump=n.new('ShaderNodeBump');bump.location=(-210,-213);bump.inputs['Distance'].default_value=.047;bump.inputs['Strength'].default_value=.35
   l(a.outputs[0],bump.inputs['Height']);l(bump.outputs[0],p.inputs['Normal'])
  cache[key]=m
 return cache[key]
def complete(m,col):
 m.finish();a=lib[m.name];me=D.meshes.new(m.name)
 v,ix=np.unique(a[:,:3],axis=0,return_inverse=True)
 me.from_pydata(v.tolist(),[],ix.reshape(-1,3).tolist());me.update()
 colors,ids=np.unique(a[::3,6:],axis=0,return_inverse=True)
 for c in colors:me.materials.append(material(c))
 me.polygons.foreach_set('material_index',ids.astype('i').ravel());me.validate()
 return obj(m.name,me,col)
def copy(o,col,pos,ang=0,scale=1):
 q=obj(o.name,o.data,col);q.location=pos;q.rotation_euler.z=ang;q.scale=(scale,scale,scale) if type(scale) in (int,float) else scale;return q
def home(j,col):
 m=Shape('Liberio • Tenement %02d'%j);b=m.box;r=m.bar
 H=[7.8,10.9,8.3,11.3,7.6,10.35][j];c=['e8cbab','bfa283','f1ddb5','b8997c','d6c7ac','c29e87'][j];d=6;w=7
 b((0,0,H/2),(14,12,H),c)
 b((0,0,.63),(14.16,12.16,1.28),rock)
 for s in [-1,1]:
  m.tri([(w*s,-6,H),(w*s,6,H),(w*s,0,H+5.17)],c)
  b((s*7.053,0,H+2.43),(.2,.21,4.99),tim)
  for a in (-1,1):
   r((s*7.057,a*6,H),(s*7.057,0,H+5.221),.16,tim,6)
   r((s*7.061,a*3.4,H),(s*7.061,0,H+3.29),.12,tim,5)
  b((s*7.061,0,H+2.019),(.187,7.27,.17),tim)
  for k in range(4):
   if 1.17+3.09*k>H+.3:continue
   b((0,0,1.17+3.09*k),(14.32,12.31,.21),tim if j!=2 else rock)
  for x in np.linspace(-6.93,6.93,6):
   b((x,s*6.041,H*.5),(.157,.17,H),tim if j%3!=2 else iv)
  for x in np.linspace(-5.91,5.91,5):b((s*7.041,x,H*.5),(.17,.16,H),tim)
  for a in range(2):
   for i,x in enumerate(np.linspace(-5.54,5.54,5) if not a else np.linspace(-4.38,4.38,4)):
    for k in range(3 if H>=10 else 2):
     z=2.63+3.075*k
     def detail(y,ww,h,depth,ma,xc=x,zc=z):
      b((xc,s*(6+y),zc) if not a else (s*(7+y),xc,zc),(ww,depth,h) if not a else (depth,ww,h),ma)
     if k==0 and not a and i==2:
      detail(.13,1.64,1.89,.12,tim,zc=2.06)
      for q in range(13):
       th=pi*q/12
       b((.917*cos(th),s*6.194,2.93+.917*sin(th)),(.237,.34,.266),rock if q%3 else iv,ry(-th))
       r((.01,s*6.147,2.89),(.822*cos(th),s*6.147,2.93+.822*sin(th)),.114,tim,5)
      for q in range(6):b((0,s*(6.31+q*.33),.096*(6-q)),(2.46,.36,.192*(6-q)),rock)
      for sign in (-1,1):
       r((sign*1.16,s*6.27,2.24),(sign*1.16,s*8.1,1.23),.046,deep,6)
       for q in range(6):b((sign*1.16,s*(6.27+q*.345),1.7-.175*q),(.066,.066,1.11),deep)
      continue
     detail(.062,1.28,1.96,.18,iv);detail(.165,1.101,1.76,.058,deep)
     for idx in [-1,1]:detail(.21,.042,1.74,.046,iv,x+idx*.181)
     for idx in [-1,0,1]:detail(.213,1.11,.043,.052,iv,x,z+idx*.424)
     detail(.231,1.525,.143,.41,rock,zc=z-.99)
     if j in [0,3,4]:
      for sign in [-1,1]:detail(.149,.46,1.83,.165,oak,x+sign*.946)
     if k>0 and j%2==1:
      for h in (-.9,-.39):detail(.49,1.39,.056,.058,deep,zc=z+h)
      for h in range(-4,5):detail(.49,.042,.58,.047,deep,x+h*.164,z-.65)
  theta=-s*.707
  b((0,s*3.14,H+2.48),(14.81,8.44,.28),'99462d',rx(theta))
  for q in range(25):
   y=(q+.5)*6.46/25
   b((0,s*y,H+5.393-.854*y),(14.88,.37,.087),R.choice(['aa5035','a44d31','9b422f','ad5538','a85239']),rx(theta))
  for x in (-3.71,3.71):
   b((x,s*3.37,H+2.43),(1.73,2.38,1.88),c)
   b((x,s*4.598,H+2.56),(1.054,.134,1.25),deep)
   b((x,s*4.68,H+2.56),(.065,.073,1.25),iv)
   for sign in (-1,1):b((x+.47*sign,s*3.36,H+3.71),(1.39,2.96,.184),tim,ry(sign*.671))
 for x in [-4.78,2.52]:
  b((x,.61,H+5.62),(1.11,.95,3.64),c);b((x,.61,H+7.35),(1.36,1.31,.23),rock)
 r((-7.45,0,H+5.43),(7.45,0,H+5.43),.172,tim,8)
 return complete(m,col)
town=group('04  |  Port • gables, harbour and sea walls')
homes=[home(j,town) for j in range(6)]
for j,h in enumerate(homes):h.location=(j*15-137,-47,0)
for row in range(7):
 for sign in [-1,1]:
  for j in range(10):
   x=(15.8+j*15.21)*sign-row*3.2;y=-18-row*16.93
   h=copy(R.choice(homes),town,(x,y,0),pi if row==0 else 0,(U(.978,1.026),U(.94,1.038),U(.912,1.129)))
for i in range(8):
 for s in [-1,1]:
  copy(R.choice(homes),town,(s*13,-141-15*i,0),s*pi*.5)
m=Shape('Wharves | basin');b=m.box;r=m.bar
b((0,-179,-2),(640,360,4),'6f6460')
for j in range(-10,11):
 x=j*15.824
 for k in range(8):b((x,-8.98+k*.513,.25),(15.76,.478,.52),rock)
 for a in (-1,1):
  if abs(j)<=1:continue
  b((x+a*5.8,-6.78,.979),(.13,.13,1.17),deep)
  b((x+a*5.8,-6.78,4.02),(.116,.116,6.9),deep)
  b((x+a*5.8,-6.78,7.45),(.41,.41,.74),iv)
  b((x+a*5.8,-6.78,7.88),(.59,.59,.14),deep)
 if j!=0:b((x,-6.78,1.47),(15.8,.097,.087),deep)
for j in range(-5,6):
 if j==0:continue
 x=j*32;le=U(52,99)
 b((x,le/2,-1.49),(8,le,3.26),rock)
 for s in [-1,1]:
  for k in range(int(le/7)):
   r((x+3.63*s,7*k,-.12),(x+3.63*s,7*k,.94),.268,deep,7)
 if j%2==0:
  y=le-5
  for s in (-1,1):
   for a in (-1,1):
    r((x+2*s,y+2*a,0),(x+1.19*s,y+1.19*a,15),.17,deep,5)
    for k in range(5):r((x+1.71*s,y+1.65*a,3*k),(x-1.71*s,y+1.66*a,3*k+3),.096,deep,5)
  b((x,y,15.11),(4,4,3.11),tim)
  for s in [-1,1]:
   r((x,y+s,15),(x+13,y+s,20),.203,deep,6)
   r((x,y+s,23),(x+13,y+s,20),.084,deep,6)
  r((x,y,16),(x,y,23),.197,deep,6);r((x+13,y,20),(x+13,y,10),.072,deep,6)
for s in [-1,1]:
 b((s*200,91,-.81),(8,186,3.91),rock)
 b((s*118,184,-.81),(167,8,3.91),rock)
 for x in [200,35]:r((s*x,184,-2),(s*x,184,10),1.64,iv,12);r((s*x,184,10),(s*x,184,12),2.041,tim,12)
for j in range(12):
 for s in [-1,1]:
  y=-21-j*10
  b((s*7-j*1.69,y,.13),(1.7,10,.316),rock)
complete(m,town)

# street frontage, quay trees and yard details
m=Shape('Plane tree');r=m.bar
r((0,0,0),(.18,0,5.6),.29,'4a372c',8)
for j in range(13):
 h=U(4.6,8.941);x=U(-2.05,2.05);y=U(-1.87,1.87)
 r((0,0,3.31),(x,y,h),.083,'392a28',5)
 for k in range(7):
  p=(x+U(-1.08,1.08),y+U(-1.2,1.2),h+U(-.71,.72))
  m.egg(p,(U(.62,1.12),U(.61,1.23),U(.61,1.06)),R.choice(['525f30','40522c','657336','686d35','354126']),rz(k)@ry(j),6)
tree=complete(m,town);tree.location=(25,-10,0)
for j in range(-9,10):
 if j!=0:copy(tree,town,(j*15.37,-8.22,.161),U(-pi,pi),U(.64,.93))
for j in [1,3,5,6]:
 for s in [-1,1]:copy(tree,town,(s*6.45-j*3.2,-18-j*16.93,.071),U(-pi,pi),U(.75,1.16))
for j in range(-4,5):copy(R.choice(homes),town,(j*15,-128,0),pi,U(.9,1.14))
# mooring posts, cables, limestone edging
m=Shape('Bollards and street furniture')
for j in range(-19,20):
 x=j*8
 m.bar((x,-.76,0),(x,-.76,.76),.174,deep,9)
 m.bar((x,-.76,.69),(x,-.76,.79),.263,deep,9)
for j in range(7):
 x=-6.6-3.201*j;y=-14-16.93*j
 m.bar((x,y,0),(x,y,6.61),.085,deep,7)
 m.bar((x,y,6.48),(x+.86,y,6.26),.063,deep,6)
 m.box((x+.88,y,5.91),(.41,.41,.62),iv)
 m.box((x+.88,y,6.247),(.55,.55,.11),deep)
 for k in range(7):
  a=k/7;d=(k+1)/7
  m.bar((x-3.201*a,y-16.93*a,6.46-sin(pi*a)*.532),(x-3.201*d,y-16.93*d,6.46-sin(pi*d)*.532),.029,deep,5)
complete(m,town)

