from forms import *
from collections import defaultdict
def sat(x):return max(0,min(1,x))
def ease(x):
 x=sat(x);return x*x*(3-2*x)
cuts=[
(0,(0,-152,4),(0,-86,12),(0,0,24),(2,0,34),26,25),
(4.5,(46,-52,9),(29,-46,5),(13,0,36),(5,0,30),24,21),
(8,(-18,-38,38),(10,-47,32),(0,2,45),(0,-10,40),42,32),
(12,(152,-139,78),(93,-247,67),(0,18,35),(0,-16,33),32,38),
(16,(-51,-134,69),(0,-145,82),(0,-55,82),(0,-85,83),38,48),
(20,(-276,-214,56),(-344,-321,97),(0,35,73),(0,16,84),26,22),
(25,(135,-109,3),(196,-139,4),(124,-52,29),(172,-78,32),23,24),
(29,(313,-407,164),(192,-550,268),(0,42,77),(0,86,38),24,23),
(33,(4,-43,-30),(-8,-77,-20),(0,4,-16),(2,-14,-12),23,26),
(37,(170,-225,42),(76,-209,18),(0,59,9),(0,80,8),36,33),
(41,(-55,36,10),(-7,36,13),(-19,6,11),(33,10,11),27,31),
(45,(-125,49,49),(-71,60,86),(0,7,4),(0,-4,13),31,28),
(49,(72,-101,7),(53,-118,9),(4,0,5),(-3,0,27),32,31),
(54,(-188,-98,63),(-136,-161,91),(-4,0,21),(9,4,20),32,26),
(58,(31,-14,5),(-14,-16,6),(21,47,19),(-9,27,29),26,22),
(63,(-215,-214,109),(-110,-183,67),(0,36,25),(0,4,32),23,25),
(68,(2,-120,4),(-3,-148,2.3),(0,-19,28),(0,-60,27),27,23),
(73,(91,-132,39),(44,-172,32),(14,-69,16),(0,-116,9),31,29),
(77,(-4,-157,4),(-3,-181,3),(0,-106,17),(-1,-159,6),23,25),
(81,(8,-312,66),(-19,-342,70),(0,-172,80),(0,-212,80),40,54),
(85,(264,-514,162),(379,-689,357),(0,-122,57),(0,-52,51),25,21),
(90.089,)]
def scene(t,export=False):
 i=max(j for j,a in enumerate(cuts[:-1]) if t>=a[0]);start,A,B,C,D,l,r=cuts[i]
 u=(t-start)/(cuts[i+1][0]-start);mix=lambda a,b:V(a)*(1-u)+V(b)*u
 cam=mix(A,B);aim=mix(C,D);lens=mix(l,r)
 noise=.011+sum(.21*exp(-abs(t-a)*2) for a in (4.9,6.5,8.4,10,13,24,27,41.6,43.2,46,50,52,55,61,69,71,74,79,80,86))
 aim+=np.linalg.norm(cam-aim)*noise*.019*V([sin(t*49),cos(t*68),sin(t*71)])
 rng=random.Random(123);R=rng.uniform
 groups=defaultdict(list);puffs=[];lights=[];sea=33<=t<68;sub=t<37 and sea
 def obj(key,p,M=I,scale=1,tone=1):
  groups[key].append((p,M*scale,tone))
 def box(key,p,d,M=I,tone=1):obj(key,p,M,d,tone)
 def puff(p,size,opacity,kind,seed):
  if opacity>.005:puffs.append((*p,size,opacity,kind,seed))
 def cloud(x,y,z,r,n,typ,alpha,seed,wind=1):
  for j in range(n):
   v=j+seed; a=(t*.143+v*.618033)%1
   puff((x+r*(sin(v*47)*.67+wind*a*.84),y+r*cos(v*7)*.61,z+r*(a*1.92-.21)),r*(.62+.63*a),alpha*sin(a*pi)**.57,typ,v)
 def chips(x,y,z,age,r,n,seed):
  if not 0<age<4:return
  for j in range(n):
   a=seed+j;h=z+r*(1+sin(a*124))*age-5*age**2
   if h<0:continue
   size=r*(.025+.111*(.5+.5*sin(a*2.78))**4)
   obj('shard'+str(j%12),(x+cos(a*31)*age*r,y+sin(a*83)*age*r,h),rx(a+age*3)@rz(age*4+a),size,.62+sin(a)*.31)
 def boom(x,y,z,a,seed,r=1,splash=False):
  if not 0<a<4.5:return
  size=r*(3+12*ease(a*2));bright=exp(-3.8*a)
  if not splash:
   lights.append((x,y,z,bright*r))
   for j in range(11):
    v=j+seed
    puff((x+sin(v*78)*size*.74,y+cos(v*31)*size*.62,z+size*(.5+sin(v*9)*.5)+a*7),size*(.51+.3*cos(v*42)),max(0,1-a*.97),3,v)
  cloud(x,y,z+5*a,size*(.74 if splash else 1.24),10,0 if splash else 2,min(.76,(4.5-a)*.38),seed)
  if splash:
   for j in range(42):
    v=seed+j;f=sin(v*32);h=(30+16*f)*a-14*a*a
    if h>0:puff((x+sin(v*72)*a*11,y+cos(v*17)*a*11,z+h*r),r*(1.1+a*1.25),.59*sat(1-a*.42),0,v)
  else:chips(x,y,z,a,16*r,27,seed)
 def giant(x,y,z,j,tm,walk=1,swim=0,size=1,ang=0):
  p=V([x,y,z]);dist=np.linalg.norm(p-cam)
  if not export and (p-cam)@(aim-cam)<-60*np.linalg.norm(aim-cam):return
  L=str(0 if dist<114 else (1 if dist<226 else 2))
  phase=tm*1.72+j*.74
  swing=sin(phase)*walk
  rot=rz(ang)@rx(swim*pi*.49)
  off=V([.57*swing,0,-1.13*swing*swing+.042])
  def put(name,q,M=I,d=1):obj(name,p+rot@(V(q)*size),rot@M,V(d)*size,.91+.1*cos(j*32))
  turn=rz(.106*swing)
  put('chest'+L,off,turn,[1+.055*sin(17*j),1,1])
  put('face'+L+str(j%3 if L=='0' else 0),off+[0,-.91,47.26],rz(.12*sin(j+tm))@rx(-.08+.07*cos(phase)-1.18*swim),[1+.09*sin(j*2),1,1])
  for s in [-1,1]:
   knee=max(0,s*cos(phase))*walk
   a=-s*.314*swing-.29*knee
   hip=V([2.67*s,0,25.64])+off
   M=rx(a)
   put('thigh'+L,hip,M)
   put('calf'+L,hip+M@[0,0,-12.2],rx(a+.68*knee))
   hand=turn@[s*7.29,0,40.36]+off
   M=turn@ry(-s*(.164+.08*sin(phase*.5+j)+.22*swim))@rx(-.08+s*swing*.357+swim*(2.87+.34*sin(phase)))
   put('arm'+L,hand,M);put('fore'+L,hand+M@[0,0,-8.62],M@rx(-.19-.14*max(0,-s*swing)),[s,1,1])
  if dist<390 and not sub and z>-29 and t>7.62:
   cloud(x,y+5,z+37*size,8,5,0,.12 if sea else .21,j+349)
   cloud(x,y-1,max(1,z+2),12,4,0 if sea else 1,.55,j+198)
 def leader(y,z=0):
  obj('founder',(0,y,z))
  obj('eren',(0,y-82,z+83+1.4*sin(t*1.6)),rz(.046*sin(t*.86))@rx(.064*cos(t*1.3)),[4.37,4.71,4.79])
  for j in range(18):cloud(52*sin(j*4),y+19*j,5+z,40,7,0,.63,j*19)
 if t<33 or t>=58:
  for j in range(0):
   ang=j*2.4
   x,y=cos(ang)*816,sin(ang)*816
   if t>=58 and y>0:continue
   obj('shard'+str(j%12),(x,y,-41),rz(ang)@rx(sin(j)*.53)@ry(cos(j)*.67),[147,166,122+99*sin(j*3.47)**2],.46)
 if not sea or t>=58:
  obj('ridge',(0,0,-6))
  box('floor',(0,-650 if t>=58 else 0,-1.12),(5300,1300 if t>=58 else 5200,2))
 if t<16:
  # District lanes with original Blender houses
  for j in range(12):
   for q in range(-9,10):
    if abs(q)<1 or (j<4 and abs(q)<5 and i!=0):continue
    x=14*q+R(-.4,.4);y=-28-j*19
    if i==0 and abs(q)==1:x-=1.45*q
    obj('town'+str((q+7*j)%6),(x,y,0),rz(pi*.5*(1 if q<0 else -1)),[1.03,1,R(.9,1.13)])
  for j in range(-10,11):
   x=j*17.5
   giant(x,6-7.7*max(0,t-9.1),0,j,max(t-9.1,0),ease(t-9.1),size=.983)
  # Tiled sandstone with jittered shared triangular cells
  for j in range(-34,34):
   for k in range(10):
    def vert(j,k):
     return V([5.4*j+1.97*sin(j*17.5+k*41),0,5*k+(1.84*cos(j*17+k*39) if k%10 else 0)])
    a,b,c,d=vert(j,k),vert(j+1,k),vert(j+1,k+1),vert(j,k+1)
    for n,(v1,v2,v3) in enumerate(((a,b,c),(a,c,d)) if (k+j)%2 else ((a,b,d),(b,c,d))):
     v=(v1+v2+v3)/3; x,_,z=v
     age=t-(4.74+.021*abs(x)+.035*(50-z)+R(-.4,.45));A=max(0,age)
     # lateral ejection and ballistic drop with ground rebound
     h=z+R(.5,4)*A-4.91*A*A;h=max(h,1+max(0,1-abs(h+6)/7)*2)
     p=(x+R(-4,4)*min(4,A),-min(A,4)*R(2,8),h)
     scale=1-.048*ease(age+2.61)
     M=V([v2-v1,[0,2.51,0],v3-v1]).T*scale
     obj('fracture',p,rx(min(A,4)*R(-1.7,1.7))@rz(min(A,4)*R(-1.8,1.8))@M,1,R(.86,1.06))
     if n==0 and k%2==0:chips(x,-1,z,age,4.1,5,j*77+k)
   for z,size in [(49.71,[5.44,3.32,1.12]),(15.02,[5.44,3.18,.97])]+([(25,[2.36,4.9,50])] if j%5==0 else []):
    a=max(0,t-5-.024*abs(j*5.4));M=rx(min(a*1.05,1.56))
    box('block',(j*5.4,-min(4,a)*(6 if z==25 else 8.7),max(size[2]*.5*cos(min(1.56,a*1.05))+1,z-4.9*a*a)),size,M,.84)
   a=t-5-.025*abs(j*5.4)
   if a>0:
    cloud(j*5.4,-5,42-min(a*6,39),8,3,1,.33*sat(a)*sat(3.2-a),j*10)
    cloud(j*5.4,-13,0,11+4*sat(a*.31),5,1,.52*sat(a-1),j*21)
  if t>11:leader(86-6*(t-11))
  if i==0:
   for s in [-1,1]:
    for q in range(14):
     y=-25-q*11.2
     box('block',(s*6.91,y,.16),(2.1,11.18,.48),tone=.83)
     if q%2==0:
      box('coal',(s*5.85,y,2.51),(.159,.159,5))
      box('metal',(s*5.85,y,4.53),(.72,.72,.96))
      box('spark',(s*5.85,y,4.53),(.74,.74,.72),tone=.47)
      box('coal',(s*5.85,y,5.11),(.97,.97,.21))
      box('metal',(s*5.85,y,.48),(.4,.4,.83))
 elif t<33:
  leader(15-(t-16)*6)
  for row in range(6):
   for j in range(-27,28):
    x=j*21+R(-1,1);y=29+row*37-7.7*(t-16)+R(-5,5)
    if abs(x)<88:y+=476
    giant(x,y,0,j+row*77,t,size=R(.95,1.045))
  for j in range(-35,36):
   for k in range(4):
    box('block',(j*10,132+k*6,R(-.3,2)),[8,5,R(3,9)],ry(R(-.8,.8))@rz(j),.75)
 elif sub:
  for q in range(4):
   for j in range(-8,9):
    giant(j*25,72-17*(t-33)+q*66,-17-10*(q%2),j+q*31,t,.41,1)
  for j in range(475):
   x=R(-75,75);y=R(-70,124);z=(R(0,46)+t*R(3,5))%46-46
   obj('spark',(x,y,z),I,R(.03,.21),.44)
 elif t<58:
  for row in range(2):
   for j in range(-3,4):
    x=j*146+row*56;y=-row*143
    if 41<=t<45 and row:continue
    if 49<=t<54 and row:continue
    a=max(0,t-49.66-abs(j)*.92-row*2)
    tilt=min(2.27,a*.47)
    M=rz(.038*sin(t+j)+.27*row)@ry(.021*sin(t+j)-min(.61,a*.146))@rx(.025*sin(2*t+j)+tilt)
    pos=V([x,y,-max(0,a-2)**2*1.59+4*sin(tilt)])
    obj('dreadnought',pos,M)
    for h in [-8,1]:cloud(*(pos+M@[h,0,23]),8,8,2,.72,h+j*11)
    for h in [-35,-24,26,37]:
     delay=abs(j)*.23+row*.16+(h+35)*.019
     age=t-(41.28+delay)
     if 43.43<t<45 and j==row==0:age=t-43.43-delay*.69
     p=pos+M@[h,16,11]
     if age>0 and age<3:
      boom(*p,age,31+h,.44)
      if age<1.36:box('spark',p+M@[0,age*182,age*(43-30*age)],[.49,9,.49],M@rx(.14))
     boom(x+h,y+105+R(-46,100),0,age-3.84,27+h,1,True)
    boom(x-13,y,9,a-.56,j,1.46);boom(x+23,y,11,a-1.41,j+13,1.12)
    boom(x-35,y+8,0,a-.05,j+67,1.19,True)
  if t>=45:
   for row in range(4):
    for j in range(-15,16):
     x=j*21;age=t-49.2-.13*abs(j)-row*1.18
     giant(x,47+row*37-max(0,age)*9,-57+56*ease(age*.42),j+row*50,t,ease(age-.7))
     if row<2:boom(x,39+row*34,0,age-.43,j*27,.93,True)
 else:
  front=63-8.36*(t-58)
  if t>=68:front=-26-10.26*(t-68)
  if t>=81:front=-164-8.8*(t-81)
  leader(front+78)
  for row in range(6):
   for j in range(-27,28):
    x=j*21+R(-1,1);y=front+row*31+R(-3,3)
    if abs(x)<86 and row>1:y+=450
    giant(x,y,-min(38,max(0,y*.44)),j+row*61,t,size=R(.966,1.03))
  for j in range(-25,26):
   if t<68:cloud(j*16,18,0,9,4,0,.34,j*13)
   box('block',(j*22,-2,1),(22,4,3.2))
  for q in range(24 if i==20 else 11):
   for j in range(-26 if i==20 else -17,27 if i==20 else 18):
    if not j:continue
    x=15*j+R(-.46,.46);y=-25-q*19
    if abs(x)>220 and i!=20:continue
    a=(y-front)*.097+R(-.46,.4);m=max(0,min(1.77,a));s=R(.9,1.08)
    key='spire' if (q*31+j)%49==0 else 'port'+str((q*11+j)%5)
    obj(key,(x,y-2*m,max(-16,-5*m*m)),rz(sin(j*7)*.18*m)@rx(m*.71),[s,1,s*(1-.44*m)],.97)
    if 0<a<4:
     cloud(x,y,2,12,7,1,.93,j+q*13)
     if abs(j)<7:chips(x,y,12,a,10,20,j+q*34)
    if a>0 and (j*7+q)%5==0:boom(x,y,8,a,j+q*43,1.17)
    if a>0 and (abs(j)<7 or i==20):
     for part in range(8):
      ph=j*131+q*77+part*13; sp=sin(ph*13)
      w=min(a,2.25)
      h=max(1.04+sin(ph)*.54,11.7+(2+sp*5)*w-6*w*w)
      obj('shard'+str(ph%12),(x+sin(ph*.81)*(5+w*2.31),y+cos(ph*2.23)*(4+w*2.94),h),rz(ph+w*2)@rx(sp+w*1.6),[2.56,3.7,2.63+sp],.73)
     if a<2.3 and abs(j)<6:chips(x,y,13,a,13,24,j*73+q)
    if a>.8 and (j+q)%3==0:
     cloud(x,y,7,28,13,2,.87,j*23+q)
     cloud(x,y,0,11,7,3,.94,j*23+q)
  if i==20:
   for j in range(-8,9):
    x=j*104;y=159+93*sin(j*10.32)
    obj('dreadnought',(x,y,-4),rz(j)@rx(1.12+sin(j)*.41),.83)
    cloud(x,y,5,45,12,2,.9,34*j)
    cloud(x,y,0,10,4,3,.95,34*j)
   for j in range(34):
    x=sin(j*2.14)*385;y=front+13+32*sin(j*31)
    cloud(x,y,10+26*abs(cos(j)),33,9,2,.87,j*77)
  if t<77:
   for j in range(16):
    x=sin(j*78)*6;y=-44-3.96*(t-63)-3*j
    if y<front-8:
     box('coal',(x,y,1.23),(.49,.34,.77),rx(.32));box('floor',(x,y-.14,1.8),(.28,.3,.34))
     for s in [-1,1]:
      a=s*.72*sin(9*t+j);box('coal',(x+s*.133,y-.43*sin(a),.95-.47*cos(a)),(.184,.21,.96),rx(a))
      box('floor',(x+s*.33,y+.31*sin(a),1.19),(.143,.172,.76),rx(-a))
 if not sub:
  for j in range(480):
   p=cam+unit(aim-cam)*34+V([((R(-46,46)+t*3)%92)-46,R(-42,42),((R(0,54)+t*R(.31,2.1))%54)-27])
   k=j%4==0 and (t<33 or t>=68)
   if (p-cam)@unit(aim-cam)<5:continue
   obj('spark' if k else 'coal',p,rx(t*3+j)@rz(j+t),[.011,.024,.071] if k else [.052,.017,.072],.92)
 return i,cam,aim,lens,groups,puffs,sorted(lights,key=lambda l:-l[3])[:6],sea,sub

