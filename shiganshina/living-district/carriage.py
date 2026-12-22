group('15  |  Coach road  •  teams and waggons')
coats=[flat('Bay','733b26',.49),flat('Chestnut','a45933',.46),flat('Dapple grey','9d9186',.54)]
mane=flat('Mane','2b1c19',.55)
hoof=flat('Horn','362f2b',.39)
eye=flat('Jet','170f0c',.14)
def horse(i,t):
 k=Kit();coat=coats[i%3];u=t*tau
 bob=.029*sin(2*u-.5);sway=.032*cos(u)
 C=V((0,sway,1.25+bob))
 egg(k,C,(.906,.372,.417),coat,24,13)
 egg(k,C+V((-.588,0,.046)),(.44,.342,.398),coat,18,12)
 egg(k,C+V((.581,0,.031)),(.397,.354,.457),coat,18,12)
 for j in (-1,1):
  for front in (False,True):
   phase=t+(.5 if j>0 else 0)+(.24 if front else 0)
   x,z=step(phase,1.64,.63)
   a=C+V((.596 if front else -.625,j*.187,.026))
   f=V(((.68 if front else -.7)+x,.207*j,.132+.185*z))
   if front:
    p=a+V((-.09+x*.22,0,-.423+.075*z))
    q=limbjoin(p,f,.43,.429,1)
   else:
    p=a+V((.244+x*.38,0,-.367+.056*z))
    q=limbjoin(p,f,.481,.471,-1)
   rodshape(k,a,p,[(-.5,.089),(-.2,.149),(.25,.167),(.76,.116),(1.05,.085)],coat)
   rodshape(k,p,q,[(-.13,.09),(.14,.109),(.69,.067),(1.1,.068)],coat)
   egg(k,q,(.083,.073,.098),coat)
   rodshape(k,q,f,[(0,.062),(.19,.055),(.7,.045),(.89,.068),(1.09,.055)],mane if not i%2 else coat)
   if front==(j==1):rodshape(k,q,f,[(.706,.052),(.891,.074),(1.107,.067)],linen)
   loft(k,f,[(-.128,.105,.081,.031),(-.113,.111,.085,.031),(-.052,.094,.078,.018),(.01,.057,.061)],hoof)
 # Arched neck and nodding skull
 d=.051*cos(u*2+.31)
 neck=C+V((.552,0,.003))
 loft(k,neck,[(-.25,.232,.191,.075),(.024,.368,.292,.081),(.311,.363,.234,.166),(.522,.277,.184,.371),(.761+d,.211,.142,.58),(.802+d,.123,.106,.62)],coat,18)
 for n in range(12):
  a=n/11;z=.406+.416*a+d*a
  egg(k,neck+V((-.095+.617*a,-.07,z)),(.141,.115,.102),mane,9,6)
 H=neck+V((.696,.032*sin(u+.4),.647+d))
 mat=Matrix.Rotation(-.53+.046*sin(2*u),3,'Y')
 def head(x,y,z):return H+mat@V((x,y,z))
 loft(k,H,[(-.53,.072,.086,.013),(-.481,.125,.111,.002),(-.39,.124,.112,.001),(-.312,.114,.096),(-.11,.198,.132,-.016),(.035,.188,.149,-.009),(.158,.142,.128,-.026),(.219,.069,.082,-.046)],coat,16,rot=mat)
 egg(k,head(.012,0,-.455),(.127,.115,.09),shoes,12,8,mat)
 egg(k,head(.176,0,.003),(.032,.032,.113),linen,9,7,mat)
 for j in (-1,1):
  egg(k,head(.092,j*.082,-.422),(.036,.019,.021),eye,9,6,mat)
  egg(k,head(.076,j*.136,.031),(.036,.016,.028),eye,10,7,mat)
  k.rod(head(-.08,j*.089,.165),head(-.13,j*.143,.361),.058,coat,10,.009)
  k.rod(head(-.098,j*.137,.163),head(.042,j*.115,-.357),.018,shoes,8)
  egg(k,head(.026,j*.128,-.341),(.037,.02,.036),bronze)
  k.rod(head(.026,j*.132,-.341),C+V((.347,j*.414,.149)),.012,shoes)
  k.rod(C+V((.362,j*.417,.144)),V((-1.963,j*.103,1.774)),.012,shoes)
 for z,r,w in [(-.341,.135,.113),(.105,.19,.157)]:
  loft(k,H,[(z-.024,r,w),(z+.021,r,w)],shoes,16,rot=mat)
 for x,rx,rz in [(0,.414,.464),(.586,.396,.512)]:
  rows=[]
  for l in (-.052,.052):
   rows.append([C+V((x+l-.295*(x>0)*sin(a),rx*cos(a),.032+rz*sin(a))) for a in np.arange(20)*tau/20])
  k.loft(rows,shoes,False)
 for j in (-1,1):
  for x in (0,.557):
   egg(k,C+V((x,j*.394,.022)),(.072,.036,.072),bronze)
  k.rod(C+V((.529,.392*j,.026)),V((.309,.469*j,1.033)),.038,belt)
 loft(k,C,[(-.898,.043,.039,-1.209,.182*sin(u)),(-.726,.098,.086,-1.15,.157*sin(u)),(-.467,.103,.061,-1.131,.106*sin(u)),(.037,.086,.081,-1.026),(.177,.096,.065,-.885)],mane,11,.11)
 return k
def wheel():
 k=Kit()
 def pt(a,r,y=0):return (r*cos(a),y,r*sin(a))
 for lo,hi,d,m in [(.466,.542,.048,oak),(.539,.563,.054,iron)]:
  k.loft([[pt(tau*i/48,r,y) for i in range(48)] for r,y in [(lo,d),(hi,d),(hi,-d),(lo,-d),(lo,d)]],m,False)
 for i in range(16):k.beam((0,0,0),pt(i*tau/16,.495),.039,oak)
 for r,leny,mat in [(.125,.137,walnut),(.091,.147,iron),(.048,.167,bronze)]:
  k.rod((0,-leny,0),(0,leny,0),r,mat,14)
 return k.finish('Wheel | iron tyre')
def coach(i):
 k=Kit()
 for j in (-1,1):
  k.beam((.95,j*.574,.75),(3.49,j*.467,1.042),.079,oak)
  k.beam((-1.43,j*.442,.68),(1.39,j*.442,.68),.124,walnut)
  k.rod((j*.881,-.944,.563),(j*.881,.944,.563),.082,iron)
  for z in range(4):
   k.box(-.407,j*.669,.91+z*.134,2.01,.066,.129,oak if z<3 else walnut)
   if j==1:k.box(-1.397,0,.91+z*.134,.061,1.367,.129,oak)
  for x in (-1.35,-.697,.073,.515):
   k.box(x,j*.735,1.103,.072,.045,.664,walnut)
   for hh in (.907,1.313):k.rod((x,j*.675,hh),(x,j*.766,hh),.022,bronze,9)
   k.box(x,j*.736,1.449,.081,.058,.059,bronze)
  k.box(1.318,j*.226,.921,.105,.081,.212,iron)
  k.box(.775,.449*j,1.117,.3,.133,.544,walnut)
  k.box(.913,.636*j,1.452,.784,.093,.114,oak)
  k.box(.731,.595*j,1.334,.11,.1,.281,walnut)
  k.pole(1.228,.622*j,1.19,1.463,.039,walnut)
  k.pole(1.228,.622*j,1.463,1.693,.067,gold)
  k.pole(1.228,.622*j,1.691,1.772,.089,iron,8,.02)
 for x in np.arange(-1.367,1.471,.152):
  k.box(x,0,.801,.148,1.386,.11,oak)
 k.box(.757,0,1.379,.467,1.253,.126,belt)
 k.box(.437,0,1.568,.113,1.351,.491,oak)
 k.box(1.318,0,1.004,.266,.616,.095,walnut)
 for x in (-.994,-.312):
  for j in (-1,1):
   k.pole(x,.315*j,.843,1.552,.279,oak,14)
   for z in (.97,1.3,1.522):k.pole(x,.315*j,z,z+.039,.288,iron,14)
 if i%3!=1:
  def hoop(x,r,edge=0):
   return [(x,r*cos(a),1.413+edge+1.18*r*sin(a)) for a in np.linspace(0,pi,25)]
  k.loft([hoop(x,.723+.019*cos((x+1.4)*tau/.46)) for x in np.linspace(-1.4,.44,41)],flax if i%3==0 else canvas,False)
  for x in np.linspace(-1.4,.44,5):
   k.loft([hoop(x-.024,.751,-.021),hoop(x+.024,.751,-.021)],belt,False)
  for x in (-1.387,.429):
   k.add(hoop(x,.739,.009),[tuple(range(25))],flax if i%3==0 else canvas)
 return k.finish('Carrier %02d | coachwork'%i,.004)
teamcache={};rim=None
def wagon(s,x,y,ang,i):
 global rim
 a=starts[s];b=a+lengths[s]-1
 period=28+i%3
 root=xyz(empty('Carrier %02d | route'%i),x,y,.001,ang)
 delta=(b-a)*1.64/period
 move(root,[(a,(x,y,.001)),(b,(x+cos(ang)*delta,y+sin(ang)*delta,.001))])
 def attach(ob,x=0,y=0,z=0):
  ob.parent=root;xyz(ob,x,y,z);mark(ob,a,b)
 attach(coach(i))
 attach(surf(person([0,4,7][i%3],0,True).finish('Carrier %02d | coachman'%i)),.757,0,.625)
 if i%3 not in teamcache:
  h=surf(horse(i,0).finish('Draught horse %02d'%i))
  absolute(h,(horse(i,n/period).v for n in range(1,period+1)),period)
  teamcache[i%3]=h
 else:h=clone(teamcache[i%3],'Draught horse %02d'%i)
 attach(h,3.18)
 for j in (-1,1):
  for l in (-1,1):
   if rim is None:rim=w=wheel()
   else:w=clone(rim,'Wheel | iron tyre')
   attach(w,j*.881,l*.817,.563)
   drive(w,'rotation_euler',1,'(frame-%d)*%.9f'%(a,1.64/period/.563))
