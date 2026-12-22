from forms import *
from port_crowd import evacuation
sites=np.load('district-cut/linden-sites.npy')
from collections import defaultdict
def sat(x):return max(0,min(1,x))
def ease(x):
 x=sat(x);return x*x*(3-2*x)
cuts=[
(0,(-106,-249,92),(-40,-168,63),(2,-64,26),(1,-20,26),33,36),
(3.5,(-18,-76,9),(-7,-50,13),(-2,0,24),(0,0,37),32,30),
(5.25,(75,-66,40),(44,-77,34),(6,0,32),(-5,0,24),29,27),
(8,(-14,-29,42),(5,-37,43),(0,3,43),(0,-10,45),40,32),
(11.75,(169,-194,85),(135,-287,121),(2,-20,23),(2,2,60),36,34),
(16,(-6,-176,88),(3,-176,102),(0,-133,108),(0,-157,105),32,43),
(19.5,(-384,-312,39),(-464,-395,142),(0,40,112),(0,84,133),28,31),
(24.5,(164,-310,3),(210,-343,4),(147,-225,28),(194,-258,31),30,34),
(28.5,(408,661,350),(493,545,415),(0,152,93),(0,82,95),32,34),
(33,(1,-632,12),(-12,-704,17),(0,50,105),(0,29,126),33,36),
(36,(0,0,0),(0,0,0),(0,0,1),(0,0,1),35,35),
(47,(-121,75,68),(-98,61,39),(0,4,1),(0,-4,6),33,28),
(49.5,(76,-96,7),(40,-129,9),(4,0,7),(-3,0,28),34,31),
(53.75,(-188,-98,63),(-136,-161,91),(-4,0,21),(9,4,20),32,26),
(58,(27,-9,5),(-6,-8,4),(22,49,21),(-6,31,30),28,21),
(62.5,(-54,-411,42),(11,-478,29),(-12,118,85),(0,99,87),37,44),
(66,(.1,-98,1.33),(-.38,-114,1.79),(0,-52,6),(0,-66,13),30,26),
(69.5,(96,-114,78),(71,-145,46),(21,-47,9),(0,-90,10),39,32),
(74,(4,-137,23),(1,-153,15),(-18,-107,14),(-17,-113,6),40,44),
(77.75,(5,-181,3),(-4,-219,4),(0,-147,16),(0,-188,23),27,26),
(81,(-2,-323,104),(0,-350.6,104),(0,-302,104),(0,-336,104),39,57),
(84.75,(389,-716,175),(590,-639,465),(0,-53,78),(0,-68,52),34,34),
(90.08333333,)]
def scene(t,export=False):
 i=max(j for j,a in enumerate(cuts[:-1]) if t>=a[0]);start,A,B,C,D,l,r=cuts[i]
 u=(t-start)/(cuts[i+1][0]-start);mix=lambda a,b:V(a)*(1-u)+V(b)*u
 cam=mix(A,B);aim=mix(C,D);lens=mix(l,r)
 noise=.011+sum(.21*exp(-abs(t-a)*2) for a in (4.9,6.5,8.4,10,13,24,27,41.6,43.2,46,50,52,55,61,69,71,74,79,80,86))
 aim+=np.linalg.norm(cam-aim)*noise*.019*V([sin(t*49),cos(t*68),sin(t*71)])
 rng=random.Random(123);R=rng.uniform
 groups=defaultdict(list);puffs=[];lights=[];sea=t>=47;sub=False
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
   size=r*(.025+.111*(.5+.5*sin(a*2.78))**4)*(.44 if i==18 else 1)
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
  p=V([x,y,z]);rel=p+V([0,0,25])-cam;dist=np.linalg.norm(rel)
  fwd=unit(aim-cam);dep=rel@fwd
  if dep<-32 or np.linalg.norm(rel-dep*fwd)>max(0,dep)*(27 if i==21 else 23)/lens+34:return
  L='' if dist<88 else '_1' if dist<176 else '_2' if dist<315 else '_3'
  phase=tm*1.72+j*.74
  swing=sin(phase)*walk
  rot=rz(ang)
  off=V([.36*swing,0,.22*cos(phase*2)*walk+.05])
  def put(name,pivot,M=I,offset=off):
   pv=V(pivot)
   obj(name+L,p+rot@((pv-M@pv+offset)*size),rot@M,size,.95+.11*cos(j*32))
  turn=rz(.069*swing)
  put('torso',(0,0,26),turn)
  put('cranium',(0,-.9,47),rz(.092*sin(j+tm))@rx(-.036+.071*cos(phase)))
  for s in [-1,1]:
   knee=max(0,-s*cos(phase))*walk
   a=s*.335*swing
   if i==18 and j==-1 and s==1:
    obj('leg1'+L,p+off,rot,size,-1.0)
   else:
    M=rx(a)@np.diag([1,1,(1-.148*knee)/cos(a)])
    put('leg'+str(s),(s*3.42,0,25.4),M)
   put('arm'+str(s),(s*8,0,41),turn@ry(-s*.017)@rx(-.026-s*swing*.31))
  if 47<=t<68 and z<-3 and z>-43 and dist<680:
   for q in range(5):
    v=q*71+j*97
    puff((x+sin(v)*8,y-5+sin(2*v)*4,1.15+1.1*sin(t*3+v)),4.6+sin(v),.56,0,v)
   cloud(x,y-2,1,7,4,0,.31,j*37)
  if i==21 and z>-24 and abs(x)<835:
   # Short hot trails leave the heads and shoulders clear on the wide aerial.
   puff((x+sin(j)*6,y-6,4+2*sin(t*2.+j)),15+sin(j*71)*2,.43,0,j+721)
   if j%3==0:puff((x-4,y+3,11+3*sin(t*1.7+j)),12,.21,0,j+843)
  if i!=21 and dist<520 and z>-29 and t>6.92:
   cloud(x,y+6,z+31*size,9,5,0,.16 if sea else .22,j+349)
   cloud(x,y-1,max(1,z+1),12,5,0 if sea or t>=58 else 1,.24 if sea and z<-5 else .5,j+198)
 def leader(head,z=0):
  # Coordinates are relative to the leading skull. Its suspension hangs 133 m forward.
  base=V([0,head+133,z+1.05*sin(t*1.54)])
  sway=.006*sin(t*.99)
  obj('vault',base,ry(sway))
  obj('thorax',base,ry(sway))
  pivot=V([0,-133,104.19])
  M=ry(sway)@rz(.062*sin(t))*1.
  for key in ['mask','locks']:
   obj(key,base+ry(sway)@pivot-M@pivot,M)
  if i not in (5,20):
   for j in range(20):
    cloud((-1)**j*108,head+100+27*j,6+z,44,8,0,.32 if i==21 else .65,j*29)
   for k in range(-5,6):cloud(38*k,head+63,20,34,7,0,.083 if i==21 else .48,k*41)
 if not sea or t>=58:
  if t<36:obj('ridge',(0,0,-6))
  box('floor',(0,-1650 if t>=58 else 0,-1.12),(6300,3300 if t>=58 else 5200,2))
 if t<16:
  obj('bulwark',(0,0,0))
  if i in (0,2,4):
   for j,(px,py,scl) in enumerate(sites):
    if py>-305 and (t<7.7 or py<-42):
     obj('linden'+str(j%3),(px,py,0),rz(j*2.4),scl)
   obj('quarter',(0,0,0));obj('ward',(0,0,0))
  # Troops at the breach face along the inner normal of the curved wall.
  for j in range(-15,16):
   phi=j*22.9/330
   radius=339.5-7.7*max(0,t-9.1)
   giant(radius*sin(phi),radius*cos(phi)-330,0,j,max(t-9.1,0),ease(t-9.1),size=.985,ang=-phi)
  # Original masonry encloses a two-stage core. Per-cell time and angular
  # velocity are stable between camera angles, including below the gate.
  for j in range(-64,64):
   for k in range(10):
    def vert(j,k):
     return V([5.4*j+1.69*sin(j*17.5+k*41),0,5*k+(1.65*cos(j*17+k*39) if k%10 else 0)])
    a,b,c,d=vert(j,k),vert(j+1,k),vert(j+1,k+1),vert(j,k+1)
    for n,(v1,v2,v3) in enumerate(((a,b,c),(a,c,d)) if (k+j)%2 else ((a,b,d),(b,c,d))):
     v=(v1+v2+v3)/3;x,_,z=v
     phi=x/330
     seed=j*31+k*67+n*43
     if abs(x)<9.1 and z<17:continue
     if abs(x)>64+max(t-6,0)*48:continue
     age=t-(4.82+.019*abs(x)+.034*(50-z)+.42*sin(seed*1.43))
     if age<-1.2:continue
     A=max(0,age);spin=sin(seed*5.17)
     w=min(A,3.48)
     h=z+(1.8+2.14*cos(seed))*A-4.91*A*A
     lag=max(0,-h)/22
     if h<0:h=1.16+.56*sin(seed)+max(0,sin(lag*9.2))*2.1*exp(-lag*2.3)
     p=V([330*sin(phi),330*cos(phi)-330,h])
     ori=rz(-phi)
     delta=ori@V([3.95*spin*w,-w*(6+2.2*sin(seed*1.73)),0])
     M=V([v2-v1,[0,3.3,0],v3-v1]).T
     obj('fracture',p+delta,ori@rx(w*(.31+1.1*cos(seed)))@rz(w*spin*1.44)@M,1-.16*ease(A*.74),.79+.17*cos(seed*53))
     if n==0 and k%2==0:
      chips(p[0],p[1]-4,z,age,6.8,7,seed)
     if abs(x)<55:
      dt=max(0,t-7.57-.025*abs(x)-.021*(50-z)-.39*sin(j*5+k*27+n))
      vtime=min(dt,3.1)
      pos=V([333*sin(phi),333*cos(phi)-330,max(.84,z-6.5*dt*dt)])+ori@V([2.7*spin*vtime,-vtime*(4+1.8*spin),0])
      obj('fracture',pos,ori@rx(spin*vtime*2)@rz(spin*vtime)@M,.998-.2*ease(dt),.72)
      if dt>0 and n==0:
       chips(p[0],p[1],z,dt,4,4,j*101+k)
       if k in (5,8):cloud(p[0],p[1]-2,z-7*dt,6,3,1,.26*ease(dt*2)*ease(2.1-dt),j*51+k)
  if t>=8:leader(75-7*(t-11))
  if t>3.4:
   for j in range(-70,71):
    x=j*4.75;phi=x/330;cx=324*sin(phi);cy=324*cos(phi)-330
    v=j*73
    age=t-4.42-.019*abs(x)-.21*sin(v)
    if -.56<age<2.16:
     cloud(cx,cy-2,44-min(33,age*11),5.1,5,0,.34*ease(age+.56)*ease(2.16-age),31*j)
     if age<1.06:cloud(cx,cy-1,46,4.4,4,3,.39*ease(age+.54)*ease(1.06-age),9*j)
    if 0<age<4:
     chips(cx,cy-2,49,age,7.7,10,v)
     chips(cx,cy-2,28,age-.56,6.6,6,v+9)
    if .1<age<3.98:
     cloud(cx,cy-8,44-4.4*age*age,6.6+age*1.8,5,1,.46*ease(age)*ease(3.98-age),29*j)
    impact=age-2.36
    if 0<impact<6:
     cloud(cx,cy-13,2,10+impact*2.76,7,1,.53*ease(impact*2.3)*ease(6-impact),j*10)
     cloud(cx,cy-6,7,9+impact*2,6,0,.26*ease(impact*1.44)*ease(6-impact),j*21)
     chips(cx,cy-12,1,impact,6.1,8,v+8)
 elif t<36:
  head=-133-7*(t-16)
  leader(head)
  if i==5:
   cam[1]=head-42+24*u;aim[1]=head
   cam[2]+=sin(t*1.54);aim[2]+=sin(t*1.54)
  for row in range(7):
   for j in range(-26,27):
    x=j*23.5+R(-.89,.89);y=8+row*37-7.7*(t-16)+R(-4,4)
    if row<3:y-=174
    elif abs(x)<140:y+=660
    giant(x,y,0,j+row*77,t,size=R(.95,1.045))
  for j in range(-35,36):
   for k in range(4):box('block',(j*10,132+k*6,R(-.3,2)),[8,5,R(3,9)],ry(R(-.8,.8))@rz(j),.75)
 elif t<58:
  for row in range(2):
   for j in range(-3,4):
    x=j*146+row*56;y=-row*143
    if i==12 and row:continue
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
  if t>=47:
   for row in range(4):
    for j in range(-15,16):
     x=j*24;age=t-49.2-.13*abs(j)-row*1.18
     depth=18.2+row*2.31+1.08*sin(.73*j)
     giant(x,47+row*37-max(0,age)*9,-57+(57-depth)*ease(age*.42),j+row*50,t,ease(age-.7))
     if row<2:boom(x,39+row*34,0,age-.43,j*27,.93,True)
 else:
  front=63-8.36*(t-58)
  if t>=68:front=-26-10.26*(t-68)
  if t>=81:front=-159.38-8.8*(t-81)
  if i==14 and t>=60.25:
   v=t-60.25
   cam=V([.13,-33.4-3.18*v,1.14])
   aim=V([.16,-16.1-3.18*v,2.41+v*.68])
   lens=27.
  if i==20:
   cam[1]=front+35-24+11*u;aim[1]=front+35
   cam[2]+=1.05*sin(t*1.54);aim[2]+=1.05*sin(t*1.54)
  leader(front+35)
  for row in range(12 if i==21 else 7):
   for j in range(-90 if i==21 else -27,65 if i==21 else 28):
    x=j*23.5+R(-1,1)+1.46*sin(row*7.91);y=front+row*31+R(-3,3)+1.16*sin(j*7.91)
    # Continuous ranks across the beach. Leave only the actual rib contact strips.
    if i==21:
     x=23.16*j+.48*sin(row*1.73+j*4.1)
     y=front+24.5*row+1.58*sin(j*.9+row)
    depth=min(31,8.4*ease((y+6.2)/6.2)+6.1*ease(max(0,y)/48)+max(0,y)*.071)
    giant(x,y,-depth,j+row*137,t,size=R(.968,1.025))
  for j in range(-25,26):
   if t<68:cloud(j*16,18,0,9,4,0,.34,j*13)
   if i in (14,15,21) and abs(j)<9 and j!=0:
    pier=43+18*sin(j*73.1)
    box('block',(j*23,0.5*pier,.22),(4.71,pier,2.4),tone=.71)
    for q in range(1,int(pier/5)):
     for s in [-1,1]:box('coal',(j*23+s*1.88,q*5,1.68),(.22,.22,.83))
   box('block',(j*22,-2,1),(22,4,3.2))
   if j==0:
    pitch=atan(2.72/6.8)
    box('block',(0,-7.4,1.24-.21/cos(pitch)),(13.94,7.34,.42),rx(pitch),.81)
    for side in (-1,1):
     box('block',(7.11*side,-7.4,1.36),(.39,7.46,.83),rx(pitch))
     for q in range(7):
      box('block',((7.6+q*.49)*side,-4.4,.53),(.44,1.,1.1),tone=.84)
  # Rows of harbour buildings. Separate slate, ridge, plaster and window sections.
  if i!=20:
   forward=unit(aim-cam)
   for q in range(26 if i==21 else 14):
    for j in range(-28 if i==21 else -17,29 if i==21 else 18):
     if not j or (abs(j)%9==0) or (q%7==0 and q>0 and abs(j)>3) or (abs(j)>3 and (j*13+q*37)%23<2):continue
     x=16*j+.35*sin(q*47+j*22);y=-20-q*18.6
     rel=V([x,y,7])-cam;dp=rel@forward
     if dp<-12 or (abs(rel[0]*forward[1]-rel[1]*forward[0])>max(0,dp)*21/lens+45):continue
     # The street collapses in staggered waves as the front reaches each lot.
     seed=j*97+q*47
     delay=.29*sin(seed*19)+.14*cos(seed)
     a=(y-front)*.101+delay
     if i==18 and j==-1 and q==5:
      a=(t-75.57)*1.88
     if i==18 and j==-1 and q>=6:continue
     scale=1+.156*sin(seed*9)
     typ=(q*11+j)%6
     pos=V([x,y,0.])
     if a<-.24:
      if i==21:obj('port'+str(typ%5),pos,I,[1,1,scale])
      else:obj('villa'+str(typ),pos,I,[1,1,scale])
      if (q*19+j)%53==0 and abs(j)>2:obj('spire',pos+[0,-1,.1],I,.92)
      continue
     if (q*19+j)%53==0 and abs(j)>2 and a<2.3:
      w=max(0,a+.24)
      obj('spire',pos+[0,-1,.1-8*w*w],ry(.53*w),.92)
     if i==21 and dp>325 and a<2.25:
      val=max(0,a)
      obj('port'+str(typ%5),pos+[0,0,-4.83*val*val],rx(.58*val),[1,1,scale])
     elif a<2.25:
      for k in range(8):
       v=seed+k*71;w=min(2.1,max(0,a+.16-.27*sin(v*2)**2+.06*(k//4)))
       m=sin(2*v);n=cos(v*9)
       pivot=V([3.4*(-1 if k%2==0 else 1),3*(-1 if k%4<2 else 1),4.8+(k//4)*7.3])
       A=rz(m*.37*w)@rx((.34+.53*m)*w)@ry(n*.66*w)@np.diag([1,1,scale*(1-.94*ease((w-.22)/1.49))])
       delta=V([2.66*w*n,-w*(3.5+m),max(-24,(.42+1.48*m)*w-6.8*w*w)])
       obj('split%d_%d'%(typ,k),pos+delta+pivot*V([1,1,scale])-A@pivot,A)
     if a>0:
      for part in range(9 if dp<255 else 4):
       v=seed*3+part*13; sp=sin(v*13)
       w=min(a,2.15)
       h=max(1.12+sin(v)*.63,2.4+(1+sp*2)*w-6*w*w)
       obj('shard'+str(v%12),(x+sin(v*.81)*(4+w*2.1),y+cos(v*2.23)*(4+w*2.54),h),rz(v+w*2)@rx(sp+w*1.6),[3.8,4.6,3.26+sp],.74)
     if -.1<a<3.7:
      cloud(x,y,3,10+3*a,7,1,.53*ease(a+.16)*ease(3.7-a),seed)
      if dp<245:
       chips(x,y,12,a,10,27,j+q*34)
       chips(x,y-3,7,a-.34,15,22,j+q*55)
       for k in range(12):
        v=seed+k*71;w=max(0,a-.065*(k%7))
        if w>0:
         box('timber' if k%3 else 'tile',(x+sin(v)*(3+w*7),y+cos(v)*(3+w*7),max(.32,11+sin(v*9)*5+5*w-6.3*w*w)),[.31,.34,3.41+1.61*sin(v)],rz(v+w*1.9)@rx(v+min(w,1.84)*3))
     if a>0 and (j*7+q)%7==0:boom(x,y,8,a,j+q*43,1.17)
     if a>.48 and (j+q)%4==0:
      cloud(x,y,6,21,8,2,(.22 if i==21 else .77)*ease(a-.48),seed)
      cloud(x,y,0,9,6,3,.86*ease(a-.48),seed)
  if i==18:
   age=t-75.64
   if age>0:
    chips(-15,-111,11,age,15,105,377)
    chips(-12,-115,5,age-.25,12,78,723)
    cloud(-15,-110,1,10,14,1,.53*ease(age*3),112)
    cloud(-19,-113,6,7,12,1,.44*ease(age*2),128)
    aim+=V([sin(t*85),0,sin(t*67)])*.24*exp(-1.75*age)
  if 58<=t<81 and i!=18:evacuation(t,cam,aim,obj)
  if i==21:
   for j in range(-8,9):
    x=j*104;y=159+93*sin(j*10.32)
    obj('dreadnought',(x,y,-4),rz(j)@rx(1.12+sin(j)*.41),.83)
    cloud(x,y,5,45,12,2,.9,34*j)
    cloud(x,y,0,10,4,3,.95,34*j)
   for j in range(34):
    x=sin(j*2.14)*385;y=front+13+32*sin(j*31)
    cloud(x,y,6+12*abs(cos(j)),26,6,2,.31,j*77)
   for j in range(124):
    x=sin(73*j)*403;y=front+47+(j*37%132)
    if j%4==0:cloud(x,y,2,12+4*cos(j),6,3,.35,j*724)
    if j%2==0:cloud(x,y-47,4,18+7*sin(j),5,1,.42,j*429)
    cloud(x,y,7,16,6,2,.31,j*62)
    if j%5==0:cloud(x,y,20,17,5,2,.25,j*93)
 if not sub:
  rng.seed(771)
  for j in range(390):
   p=cam+unit(aim-cam)*34+V([((R(-46,46)+t*3)%92)-46,R(-42,42),((R(0,54)+t*R(.31,2.1))%54)-27])
   k=j%4==0 and (t<33 or t>=68)
   if (p-cam)@unit(aim-cam)<5:continue
   obj('spark' if k else 'coal',p,rx(t*3+j)@rz(j+t),[.011,.024,.071] if k else [.052,.017,.072],.92)
 return i,cam,aim,lens,groups,puffs,sorted(lights,key=lambda l:-l[3])[:6],sea,sub



