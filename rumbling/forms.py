import numpy as np, random, os, sys
from math import *
from pathlib import Path
os.chdir(Path(__file__).parent)
V=np.array
def unit(a):return a/np.maximum(1.e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def rx(a):
 c,s=cos(a),sin(a);return V([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a):
 c,s=cos(a),sin(a);return V([[c,-s,0],[s,c,0],[0,0,1]])
def ry(a):return rz(pi/2)@rx(a)@rz(-pi/2)
def basis(direction):
 z=unit(V(direction)); x=unit(np.cross([0,1,0] if abs(z[1])<.95 else [0,0,1],z));return V([x,np.cross(z,x),z]).T
def rgb(c):
 if type(c)==str:return V(list(bytes.fromhex(c)))/255
 return V(c)
I=np.eye(3)
lib={}
class Shape:
 def __init__(self,name):
  self.rows=[];self.name=name
 def finish(self):
  ar=np.concatenate(self.rows).astype('f')
  assert np.isfinite(ar).all()
  lib[self.name]=ar
 def tri(self,p,c,n=None):
  p=V(p).reshape(-1,3,3)
  if n is None:n=np.repeat(unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])),3,axis=0)
  self.rows.append(np.c_[p.reshape(-1,3),n.reshape(-1,3),np.broadcast_to(rgb(c),(len(p)*3,3))])
 def box(self,p,d,c,M=I):
  v=V([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*d*.5@M.T+p
  self.tri(v[[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7]],c)
 def ring(self,v,c,smooth=True):
  v=V(v);u=np.roll(v,-1,axis=1)
  p=np.stack([v[:-1],u[:-1],u[1:],v[:-1],u[1:],v[1:]],axis=2)
  if smooth:
   a=unit(np.cross(u-np.roll(v,1,axis=1),np.gradient(v,axis=0)));b=np.roll(a,-1,axis=1)
   n=np.stack([a[:-1],b[:-1],b[1:],a[:-1],b[1:],a[1:]],axis=2)
  else:n=None
  self.tri(p,c,n)
 def tube(self,path,r,c,k=8,smooth=True):
  v=V(path);ax=unit(np.gradient(v,axis=0))
  h=V([1,0,0]) if abs(ax[0,0])<.9 else V([0,1,0])
  X=[]
  for a in ax:
   h=unit(h-a*(a@h));X.append(h)
  X=V(X);Y=np.cross(ax,X);t=np.arange(k)*tau/k
  self.ring(v[:,None,:]+(X[:,None,:]*np.cos(t)[:,None]+Y[:,None,:]*np.sin(t)[:,None])*np.broadcast_to(r,len(ax))[:,None,None],c,smooth)
 def bar(self,a,b,r,c,k=8):
  a=V(a);b=V(b);self.tube([a,a+(b-a)*.001,b-(b-a)*.001,b],[.001,r,r,.001],c,k,False)
 def egg(self,p,d,c,M=I,k=12):
  t=np.arange(k)*tau/k;z=np.linspace(-1.56,1.56,k//2+1)[:,None]
  q=np.stack([np.cos(t)*np.cos(z),np.sin(t)*np.cos(z),np.sin(z)+t*0],axis=-1)
  self.ring(q*d@M.T+p,c)
 def profile(self,rows,c,k=16):
  t=np.arange(k)*tau/k
  self.ring([np.stack([w*np.cos(t),y+d*np.sin(t),z+t*0],axis=1) for z,w,d,y in rows],c)
red='a53930'; wine='561e21';light='cf5741'; flesh='e79b73';bone='f0c197'; dark='25161c';pale='f6d6a8'; tendon='d18562'
def face(m,found=False,variant=0):
 # centre at local origin. Brow at z=.66
 e=m.egg;t=m.tube
 c='baa995' if found else red
 m.profile([(-3.18,.58,.55,-1.42),(-2.95,1.35,1,-1.02),(-1.92,1.85,1.51,-.36),(-.9,2.22,1.83,-.04),(.1,2.41,2.14,.04),(1.33,2.53,2.31,.02),(2.53,2.09,2.04,.22),(3.27,1.31,1.43,.19),(3.56,.06,.08,.13)],c,24)
 for s in [-1,1]:
  def line(points,r,c,k=8):t([(x*s,y,z) for x,y,z in points],r,c,k)
  e((s*2.36,.14,-.22),(.36,.58,.91),tendon if not found else pale,ry(s*.17))
  e((s*2.5,-.25,-.18),(.23,.25,.56),wine)
  e((s*.99,-1.95,.28),(.98,.39,.73),dark,ry(-s*.19))
  e((s*.96,-2.28,.25),(.59,.21,.225 if not found else .327),pale,ry(-s*.24))
  e((s*.9,-2.465,.25),(.178,.088,.19),[.17,1.62,.77] if found else '371717')
  e((s*.91,-2.55,.25),(.076,.041,.11),dark)
  e((s*.96,-2.59,.32),(.041,.03,.044),[2,1.65,1.14])
  line([(.07,-2.27,.71),(.47,-2.4,.57),(1.36,-2.23,.91+variant*.12),(2.11,-1.45,.79),(2.26,-1.01,.36)],[.17,.29,.41,.29,.08],c if found else tendon)
  line([(.18,-2.16,-.02),(1.06,-2.2,-.39),(1.85,-1.65,-.21),(2.28,-.9,-.65),(1.77,-1.05,-1.79)],[.1,.22,.39,.28,.11],c if found else flesh)
  for j in range(6):
   a=j/6
   line([(.42+a*1.45,-2.43+a*.83,.96),(.42+1.58*a,-2.35+a*.7,1.71),(.29+1.33*a,-1.67+a*.54,2.69),(.32+.71*a,-.59,3.36)],[.05,.14,.13,.028],(wine if j%2 else light) if not found else '5e4b41')
   line([(2.31-.06*j,-.51-.19*j,-.36),(2.01-.14*j,-.72-.201*j,-1.24),(1.46-j*.135,-.99-.204*j,-2.48)],[.1,.15,.073],(light if j%2 else red) if not found else dark)
  line([(.18,-2.24,.39),(.41,-2.28,-.56),(.86,-2.04,-1.1),(1.59,-1.63,-1.51)],[.16,.27,.19,.09],c if found else light)
  line([(.06,-2.05,-2.93),(.84,-2.05,-2.79),(1.42,-1.51,-2.33),(1.81,-1.25,-1.34)],[.21,.29,.23,.1],bone)
  e((s*.25,-2.44,-.72),(.18,.18,.19),dark)
 e((0,-2.2,-.13),(.291,.54,.84),bone if not found else c,rx(-.28))
 e((0,-2.03,-1.75),(1.55,.49,.636),dark)
 for j in range(-7,8):
  x=j*.203;a=abs(j)/7
  for s in [-1,1]:
   e((x,-2.51+.59*a*a,-1.76+.086*a*a+s*(.201 if found else .18+variant*.032)),(.101+.012*(1-a),.164,.236-.064*a),pale if j%3 else bone,rz(-x*.54),8)
 if found:
  rng=random.Random(7);R=rng.uniform
  e((0,.41,1.99),(2.95,2.79,2.25),'17151a',k=22)
  for i in range(166):
   a=i*2.4;r=R(2.63,3.2);x,y=cos(a),sin(a)
   length=R(9,16) if y>-.82 else (R(1.25,3.86) if abs(x)<.148 else R(.81,1.84))
   path=[(x*.3,.3,4.2),(x*2.05,y*2.02,3.58),(x*r,y*r,2.06)]
   for j in range(8):
    h=(j+1)/8;path.append((x*(r+h*.48)+.26*sin(a*5+5*h)+h*.88,y*r+h*h*2+sin(i)*h,2.06-length*h))
   t(path,[.09,.27,.21]+[.209*(1-j/8) for j in range(8)],rng.choice(['1c171a','241b1b','141218','32201b']),6)
def titan(lod):
 hi=lod==0;k=[16,10,6][lod];L=str(lod)
 m=Shape('chest'+L);e=m.egg;t=m.tube
 m.profile([(23,1,1,0),(24,3.91,2.69,0),(26,5.3,3.31,.3),(28,4.62,3.35,.16),(31,4.3,3.04,.16),(33,5.16,3.67,.08),(36.7,6.38,4.16,.1),(39.4,7.11,4.33,0),(41.4,6.78,3.62,.43),(43.67,2.9,2.72,.34),(45,2.2,2.11,-.19)],wine,k)
 for s in [-1,1]:
  e((s*3.23,-2.96,39),(3.61,1.84,2.33),red,ry(-s*.08),k)
  e((s*3.43,2.68,38.2),(3.37,1.75,4.2),red,ry(s*.36),k)
  e((s*3.24,.57,41.87),(4.85,2.55,1.97),red,ry(s*.32),k)
  e((s*3,1.6,26.41),(2.68,2.39,2.92),red,k=k)
  t([(s*.31,-3.93,40.83),(s*3.68,-3.33,41.52),(s*6.95,-1.41,41.38)],[.19,.39,.18],bone,k)
  t([(s*2,-.67,46.2),(s*1.72,-2.08,43),(s*.35,-3.81,40.58)],[.66,.85,.22],light,k)
  for j in range(4):
   e((s*1.36,-3.59+.27*j,35.79-2.17*j),(1.38,1.03,1.19),red,ry(-s*.12),k)
   e((s*(4.82-.49*j),-2.13,35.43-2.12*j),(1.05,1.31,2.12),light if j%2 else red,ry(s*.61),k)
  if lod<2:
   for j in range(9):
    a=j/8
    t([(s*.45,-4.12,37.54+a*3.22),(s*2.68,-4.95+1.02*(a-.5)**2*3,37.31+a*3.52),(s*5.23,-4.36+.43*a,38.18+2*a),(s*7.27,-1.7,40.89)],[.035,.088,.072,.03],[light,wine,red][j%3],5)
   for j in range(5):
    t([(s*6.3,-1.01,38-j),(s*4.7,-3.01,36.4-j*1.19),(s*2.31,-3.47,34.31-j*1.33)],[.18,.25,.04],tendon,6)
   t([(s*4.91,-1,28),(s*3.26,-2.87,26.96),(s*.45,-2.49,24.63)],[.35,.3,.24],flesh)
   t([(s*.2,4.08,40),(s*.18,4.44,37),(s*.17,3.21,30)],.16,bone)
 t([(0,-4.59,40.79),(0,-4.05,36),(0,-3.31,29)],[.19,.11,.13],bone)
 m.finish()
 for j in range(3 if hi else 1):
  m=Shape('face'+L+str(j))
  if hi:face(m,False,j)
  else:
   m.egg((0,0,0),(2.48,2.31,3.46),red,k=k)
   for s in [-1,1]:
    m.egg((s*.95,-1.94,.262),(.92,.43,.57),dark,ry(-s*.18),k)
    m.egg((s*.95,-2.3,.26),(.46,.13,.21),bone,k=6)
   m.egg((0,-1.92,-1.51),(1.31,.44,.44),bone,k=8)
  m.finish()

 for name,length,r1,r2,r3 in [('thigh',12.2,2.69,2.97,1.67),('calf',11.78,1.65,2.14,1.15),('arm',8.62,2.38,2.02,1.27),('fore',7.94,1.29,1.74,.96)]:
  m=Shape(name+L);D=length
  m.profile([(-D-.51,.35,.41,0),(-D,r3,r3,0),(-D*.82,r3*1.07,r3*1.15,0),(-D*.39,r2,1.18*r2,.19),(-D*.12,r1,r1,0),(0,r1*.88,r1,0),(r1*.66,.2,.2,0)],red,k)
  if name=='arm':m.egg((0,0,-.51),(2.63,2.78,2.89),red,k=k)
  if lod<2:
   for j in range(13 if hi else 6):
    a=j*tau/(13 if hi else 6)
    m.tube([(sin(a)*r1*.81,cos(a)*r1*.91,0),(sin(a+.19)*r2*.93,cos(a+.19)*r2*1.08+.21,-D*.35),(sin(a+.1)*(r3*.48+r2*.45),cos(a+.1)*(r3*.54+r2*.51),-D*.61),(sin(a)*r3*.86,cos(a)*r3*.9,-D)],[r1*.11,r2*.209,r3*.22,r3*.15],[light,red,wine,red][j%4],6)
   m.tube([(0,-r3,-D),(.31,-r2*1.1,-D*.44),(.2,-r1,0)],[.39,.23,.26],tendon,6)
  m.egg((0,0,-D),(r3,r3*1.09,r3*.96),tendon if name=='thigh' else red,k=k)
  if name=='fore':
   m.egg((0,-.32,-D-1.24),(1.11,1.41,1.68),red,k=k)
   for j in range(4):
    y=-1.28+.6*j
    m.tube([(0,y,-D-1.96),(0,y,-D-3.21),(-.63,y,-D-4.07),(-1,y,-D-3.84)],[.38,.32,.26,.16],tendon,6)
  if name=='calf':
   m.egg((0,-1.03,-D-.68),(1.57,3.04,1.04),red,k=k)
   for j in range(5):m.egg((-1.17+j*.582,-3.19+.14*j,-D-1.17),(.362,.98,.52),tendon,k=6)
  m.finish()

def founder():
 m=Shape('founder');t=m.tube;e=m.egg
 # colossal spine and descending cage
 def h(y):return 94+89*sin((y+18)/433*pi)
 for j in range(38):
  y=11*j;z=h(y);a=j/37;w=23+45*sin(pi*a)**.55
  e((0,y,z),(8,9,9),bone,rx(.53*cos(a*pi)),12)
  t([(0,y,z),(0,y+3,z+19),(0,y+13,z+28+26*sin(pi*a)),(0,y+16,z+37+36*sin(pi*a))],[5,4.1,2.1,.13],pale,9)
  for s in [-1,1]:
   t([(s*3,y,z),(s*.53*w,y-1,z-9),(s*w*.91,y-4,z*.78),(s*w*1.12,y-9,z*.52),(s*w*1.13,y-14,z*.31),(s*w*1.05,y-23,z*.116),(s*w*.92,y-31,-1)],[5.93,5.8,4.3,3.05,2.78,2.04,.28],bone,10)
   t([(s*4,y,z),(s*14,y-2,z+5),(s*20,y+3,z+9)],[5,3,.1],tendon)
 for s in [-1,1]:
  t([(s*8,16,118),(s*6,-14,132),(s*6,-46,127),(s*6,-66,104),(s*2,-80,87)],[7,6,6,5,4],bone)
  t([(s*4,-44,118),(s*18,-45,117),(s*32,-49,113),(s*43,-53,104)],[6,5,3,4],pale)
  t([(s*43,-53,104),(s*45,-54,94),(s*49,-59,64),(s*49,-60,60)],[4,2,1.75,3.1],bone)
  for d in [-1,1]:
   t([(s*49,-60,60),(s*49+d,-64,53),(s*48+d,-67,29)],[2.6,1.16,1.48],bone)
  for q in range(5):t([(s*48,-67,30),(s*(45+q*1.53),-69,24),(s*(45+q*1.52),-69,16+abs(q-2)),(s*(44+q*1.36),-67,15+abs(q-2))],[1.4,.66,.52,.21],bone,6)
  for j in range(13):
   t([(s*(15+j*2.4),-50,113-j*.78),(s*(14+j*2),-25,120+j),(s*(3+j*.66),12+j*3,132+j*4)],[.62,.26,.09],red,5)
 for j in range(15):
  a=j/14;y=-6-j*4.64;z=122-23*a**4
  e((0,y,z),(6,4.91,6.66),bone)
  for s in [-1,1]:
   w=12+10*sin(pi*a)
   t([(s*3,y,z),(s*w*.8,y-3,z-5),(s*w,y-4,z-16),(s*w*.67,y-3,z-31+9*a),(s*3,y,z-33+10*a)],[3,2.17,1.58,1.21,.48],pale)
 m.finish()
 m=Shape('eren');face(m,True);m.finish()
def navy():
 m=Shape('dreadnought');b=m.box;r=m.bar
 iron='434554';g='787678';w='b7a691'
 # bow at +x, guns facing +y
 hull=[]
 for z,l,d in [(-8,49,5),(-2,53,7),(0,54,7.3),(5,56,8),(5.5,56,8)]:
  hull.append([(x*l,y*d,z+max(x-.6,0)*4) for x,y in [(1,0),(.68,.84),(.49,1),(-.69,1),(-.94,.72),(-1,.44),(-1,-.44),(-.94,-.72),(-.69,-1),(.49,-1),(.68,-.84)]])
 m.ring(hull[:3],'512629',False);m.ring(hull[2:],iron,False)
 for a,d in zip(hull[-1],hull[-1][1:]+hull[-1][:1]):
  m.tri([a,d,(0,0,5.5)],'90725a')
  for z in (0,.97):r(V(a)+[0,0,z],V(d)+[0,0,z],.082,w,4)
 for s in (-1,1):
  for i in range(-22,22):
   x=i*1.51
   for z in [2.03,3.6]:r((x,7.42*s,z),(x,7.99*s,z),.265,'171c27',7)
   r((x,s*7.91,5.4),(x,s*7.91,6.5),.065,w,4)
  for x in (-35,-24,26,37):
   z=6+(abs(x)<29)*2.35
   r((x,0,5),(x,0,z+1.33),4.06,g,14)
   b((x,0,z+2.25),(8.6,7.25,3.01),iron);b((x,0,z+3.84),(8.7,7.3,.31),g)
   r((x+s*1.57,2,z+2.44),(x+s*1.57,16,z+4.29),.53,g,10)
   r((x+s*1.57,2,z+2.44),(x+s*1.57,8,z+3.25),.78,iron,10)
   r((x+s*1.57,15.53,z+4.22),(x+s*1.57,16.14,z+4.31),.62,dark,10)
  for j in range(7):
   x=-15+j*5
   b((x,5.34*s,7),(3.48,2.81,3),g);r((x,5.32*s,7),(x,10*s,8),.29,iron)
 b((0,0,8),(42,10,5),iron)
 for x in (-8,1):
  r((x,0,10),(x-1,0,23),2.68,g,18)
  for j in [12,16,19,21,22,23]:r((x-(j-10)/13,0,j),(x-(j-10)/13,0,j+.45),2.84,dark,16)
 for x in [13,-17]:
  for j in range(3 if x>0 else 1):
   z=12+j*3
   b((x,0,z),(8-j,9-j,3),g);b((x,0,z+.86),(8.22-j,9.24-j,.87),dark);b((x,0,z+1.45),(9-j,10-j,.36),w)
   for i in range(-3,4):b((x+i*.89,4.65-j/2,z+.87),(.18,.24,1),w)
  r((x,0,10),(x,0,34),.35,iron)
  for j in range(3):
   r((x,-6+j,23+4*j),(x,6-j,23+4*j),.19,g)
   for s in [-1,1]:r((x,0,33),(x+s*(17+j*5),s*2,8+j*3),.065,iron,4)
  r((x,0,23),(x,0,24),1.8,iron)
 for z in (26,29,33):r((-17,0,z),(13,0,z),.074,iron,4)
 m.finish()
def town():
 data=np.load('district.npz')
 for i,key in enumerate(['h6','h8','h12','h18','h30','h40']):
  m=Shape('town'+str(i));tri=data[key];tri[:,:,2]-=tri[:,:,2].min()
  for mat in np.unique(data[key+'m']):
   c=next((v for a,v in [('Roof','ad4930'),('Ridge','743421'),('Plaster','eac6a1'),('Stone','927866'),('Glass','25303a'),('Light','ffc06b')] if a in mat),'473434')
   m.tri(tri[data[key+'m']==mat],c)
  m.finish()
 for j in range(5):
  m=Shape('port'+str(j));b=m.box
  cream='efd4ad';black='2b2a32';stone='957b6c'
  H=10+j*2;col=['deb388','eed2aa','bd7762','d9c3a2','c99671'][j]
  b((0,0,H*.5),(12,13,H),col)
  for z in (.53,3.65,H-.56,H):b((0,0,z),(12.68,13.68,.43),stone if z<1 else cream)
  for s in (-1,1):
   for a in range(2):
    for x in (-4,-1.33,1.33,4):
     for z in np.arange(2,H-1.2,3.58):
      def det(y,d,w,h,c,hh=z):b((x,s*(6.5+y),hh) if a else (s*(6+y),x,hh),(w,d,h) if a else (d,w,h),c)
      det(.05,.18,1.67,2.64,cream);det(.16,.12,1.31,2.31,black);det(.27,.36,1.99,.21,cream,z-1.27)
      det(.26,.12,.083,2.31,stone);det(.28,.1,1.37,.11,stone,z+.44)
   b((s*3.25,0,H+1.01),(7,14,.35),'a04931',ry(s*.32))
  b((2,-3,H+1.67),(1,1,3.2),stone);b((2,-3,H+3.26),(1.28,1.28,.37),cream)
  for y in [-6.5,6.5]:m.tri([(-6,y,H),(6,y,H),(0,y,H+2.06)],col)
  m.finish()
 m=Shape('spire');b=m.box
 b((0,0,12),(8,8,24),'af836a')
 for z in (4,15,20,25,27):b((0,0,z),(9.2,9.2,.71),'efdcb5')
 for a in range(4):
  M=rz(pi/2*a)
  for i in [-2,0,2]:
   b(M@[i,4,22.59],(1.36,.39,3.51),dark,M)
 m.tube([(0,0,26),(0,0,29),(0,0,31.6),(0,0,33.4),(0,0,37)],[4.79,4.52,3.3,.66,.09],'456461',16);m.finish()
def build():
 for i in range(3):titan(i)
 founder();navy();town()
 for name,col in [('block','a18e78'),('floor','75634e'),('metal','48414a'),('coal','201b24'),('spark',[5,2,.62])]:
  m=Shape(name);m.box((0,0,0),(1,1,1),col);m.finish()
 # random broken courses
 rng=random.Random(2);R=rng.uniform
 for j in range(12):
  m=Shape('shard'+str(j))
  rings=[]
  for z in (-.5,.5):
   rings.append([(x+R(-.16,.16),y+R(-.12,.12),z+R(-.14,.14)) for x,y in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
  m.ring(rings,'907665',False)
  for r in rings:m.tri(V(r)[[0,1,2,2,3,0]],'b29b7c')
  m.finish()
 m=Shape('ridge')
 rows=[]
 a=np.linspace(0,tau,512,endpoint=False)
 for j in range(15):
  r=626+j*33
  z=(42+13*np.sin(a*26+j*.7)+27*np.sin(a*16)+17*np.cos(a*7+j*.41)+7*np.cos(a*64)+np.array([R(-7,7) for _ in a]))*min(1,j/6)+j*2
  rows.append(np.stack([np.cos(a)*r,np.sin(a)*r,z],1))
 m.ring(rows,'605461',False);m.finish()
 np.savez('forms.npz',**lib)
 print(len(lib),sum(len(v)//3 for v in lib.values()))
if __name__=='__main__':build()
