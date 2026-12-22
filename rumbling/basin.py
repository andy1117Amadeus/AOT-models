# Perspective map of the supplied 840 x 472 reference.
basin=group('08  |  Marley • outer moles and docks')
from mathutils.geometry import tessellate_polygon
fl=785.;pitch=atan(140/fl);altitude=106.;cy=-fl*altitude/(365-96)
def uv(u,v,z=0):
 d=(altitude-z)/(sin(pitch)+(v-236)/fl*cos(pitch))
 return V3([(u-420)*d/fl,cy+d*(cos(pitch)-(v-236)/fl*sin(pitch)),z])
def screen(x,y,z=0):
 d=(y-cy)*cos(pitch)+(altitude-z)*sin(pitch)
 return (420+x*fl/d,236+fl*((altitude-z)*cos(pitch)-(y-cy)*sin(pitch))/d)
shore=[(-360,269),(0,283),(84,300),(149,316),(208,327),(257,345),(293,355),(319,364),(411,371),(462,353),(563,358),(589,349),(616,342),(674,330),(706,320),(713,302),(693,279),(670,267),(690,252),(786,250),(822,250),(840,246),(1320,219)]
def polygon(points,z,mat,h=-3):
 vs=[V(uv(x,y,z)) for x,y in points];vs2=[V((v.x,v.y,h)) for v in vs]
 for tri in tessellate_polygon([vs]):m.tri([vs[j] for j in tri],mat)
 for j,a in enumerate(vs):
  m.tri([a,vs[j-1],vs2[j-1],a,vs2[j-1],vs2[j]],rock)
def segment(a,b,w,z,ma,base=-2):
 start=uv(*a,z);end=uv(*b,z);d=end-start
 m.box(((start[0]+end[0])*.5,(start[1]+end[1])*.5,(z+base)*.5),(np.linalg.norm(d)+w*.05,w,z-base),ma,rz(atan2(d[1],d[0])))
def pier(a,b,w=4,c='887c70',z=1):
 segment(a,b,w,z,c)
 x=uv(*a,z);y=uv(*b,z);v=y-x
 across=rz(pi/2)@v/max(np.linalg.norm(v),.01)
 for s in (-1,1):
  for j in np.linspace(.02,.995,max(2,int(np.linalg.norm(v)/9))):
   p=x+v*j+across*w*s*.42
   m.bar(p,p+(0,0,.72),.194,deep,5)
def beacon(pair,h=11):
 p=uv(*pair,1)
 m.bar(p,p+[0,0,h],1.47,rock,9)
 for z,r0 in [(h*.76,1.54),(h*.84,1.91),(h,1.93)]:
  m.bar(p+[0,0,z],p+[0,0,z+.63],r0,tim,9)
 m.bar(p+[0,0,h+.51],p+[0,0,h+1.67],1.101,iv,8)
def crane(pix,h):
 p=uv(*pix,1);a,b,z=p
 for s in [-1,1]:
  for d in [-1,1]:
   m.bar((a+1.5*s,b+d*1.68,1),(a+1.15*s,b+d*.92,h),.187,deep,5)
   for k in range(5):
    m.bar((a+1.44*s,b+d*1.21,1+(h-1)*k/5),(a-1.44*s,b+1.21*d,1+(h-1)*(k+1)/5),.109,deep,5)
 m.box((a,b,h),(3.79,3,3.4),gray)
 for d in [-1,1]:
  m.bar((a-2,b+d,h),(a+7,b+d,h+3.83),.218,deep,6)
  m.bar((a,b,h+4.96),(a+7,b+d,h+3.83),.088,deep,6)
 m.bar((a,b,h),(a,b,h+5),.18,deep,5);m.bar((a+7,b,h+3.81),(a+7,b,h-4),.085,deep,5)
m=Shape('Outer harbour | stepped quay and asymmetric docks')
polygon(shore+[(1420,2600),(-930,2600)],.76,'69606a')
for a,b in zip(shore,shore[1:]):segment(a,b,2.18,1.1,'a3917a')
for path in [[(-158,277),(145,200),(150,185),(350,190),(410,183)],[(449,185),(680,194),(698,201),(803,216),(877,224)],[(788,165),(965,168)],[(808,193),(850,194)]]:
 for a,b in zip(path,path[1:]):segment(a,b,5.17,1.36,'827567')
for pair in [(150,185),(450,185),(685,195),(788,165),(774,211),(826,216)]:beacon(pair,14)
for a,b,w in [((12,291),(124,254),4.61),((83,301),(137,280),3.38),((142,315),(184,285),4.18),((173,321),(213,288),3.6),((207,329),(245,288),3.4),((253,345),(289,291),4.13),((296,356),(339,291),5.11),((322,364),(336,339),2.64),((341,367),(358,329),2.67),((373,369),(402,288),5.58),((439,364),(442,344),1.99),((473,355),(465,308),3.72),((513,357),(504,303),4.01),((559,360),(539,298),4.17),((606,347),(581,277),5.4),((700,286),(624,285),3.82),((672,264),(590,260),5.1)]:
 pier(a,b,w)
for pair in [(27,284),(59,273),(77,267),(265,326),(279,307),(312,320),(320,304),(469,341),(467,328),(508,337),(506,316),(504,303),(694,267),(705,265),(722,265),(746,264)]:crane(pair,U(6,11))
for path in [[(87,334),(170,352),(289,374),(350,401),(425,410),(474,401),(560,414),(606,407),(611,335)],[(611,364),(695,358),(770,333)],[(390,409),(398,502)]]:
 for a,b in zip(path,path[1:]):segment(a,b,6.08,.821,'968879',.77)
complete(m,basin)
def hpos(u,v,scale=.65,a=0):
 p=uv(u,v,.771)
 return copy(R.choice(homes),basin,p,a,scale)
for u,v in [(66,323),(81,325),(136,328),(157,330),(178,338),(191,342),(267,362),(281,366),(351,394),(365,396),(380,396),(387,396),(507,402),(519,403),(531,404),(542,404),(555,406),(638,353),(652,352),(667,351),(777,275),(791,275),(805,275),(819,275)]:
 hpos(u,v,.345,pi/2)
def boundary(x):
 return np.interp(x,[-155,0,87,155,256,320,420,473,570,605,647,709,758,814,965],[273,307,328,346,383,401,423,415,422,417,400,366,322,298,280])
for j in range(37):
 for k in range(-37,38):
  x=10.7*k+2*sin(j*.65);y=110-j*11.29+sin(k*.52)*3.67;u,v=screen(x,y,1.)
  if not (-44<u<893 and boundary(u)+4<v<614):continue
  if j%8==5 or k%8==0:continue
  a=U(-.096,.096)+(.21 if x<0 else -.13)+R.choice([0,0,pi/2])
  copy(R.choice(homes),basin,(x,y,.781),a,(U(.576,.654),U(.647,.727),U(.483,.812)))
  if R.random()<.19:copy(tree,basin,(x+5,y+4,.76),U(0,pi),U(.51,.96))
m=Shape('Belfry | western hillside')
m.box((0,0,12.5),(6.91,6.91,25),iv)
for h in (5,13,20,25):
 m.box((0,0,h),(7.43,7.43,.46),rock)
for i in range(4):
 for j in [-1,1]:
  m.box(rz(pi*.5*i)@[j*1.39,3.51,22],(1.24,.34,3.24),deep,rz(pi*.5*i))
m.tube([(0,0,25),(0,0,26),(0,0,34.31),(0,0,37.35)],[5.51,4.96,.44,.038],'693335',4,False)
o=complete(m,basin);o.location=uv(83,416,1);o.rotation_euler.z=pi/4
for u,v in [(234,455),(693,473),(761,364),(18,353)]:copy(o,basin,uv(u,v,.78),.74,U(.46,.82))
