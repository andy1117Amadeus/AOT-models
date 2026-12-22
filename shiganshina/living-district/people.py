group('14  |  People  •  residents and travellers')
shoes=flat('Walnut leather','44291e',.47)
belt=flat('Chestnut leather','6b3a1f',.5)
hair=[flat('Hair | '+str(i),h) for i,h in enumerate(('372720','70432d','b88a50','39261b','805035','78695b'))]
skins=[flat('Portrait | '+str(i),h,.6) for i,h in enumerate(('d29571','efbd93','bd7952','e8ad80','c48765'))]
lips=flat('Rosewood','85463e')
dyes=[flat('Dyed wool | '+str(i),h) for i,h in enumerate(('245257','96392b','354864','5e4a37','78513f','486145','bd9154','723142','415c6c','4a3855','95775a','484140'))]
linen=flat('Bleached flax','deccab')
linen2=flat('Blue linen','a5bab9')
def loft(k,c,rings,m,n=14,fold=0,rot=None):
 rows=[]
 for ring in rings:
  z,a,b,*sh=ring
  h=sh[0] if sh else 0;lat=sh[1] if len(sh)>1 else 0
  row=[]
  for i in range(n):
   t=tau*i/n;d=1+fold*(.67*sin(7*t)+.33*cos(9*t))
   p=V((h+a*cos(t)*d,lat+b*sin(t)*d,z))
   row.append(c+(rot@p if rot is not None else p))
  rows.append(row)
 k.loft(rows,m)
def rodshape(k,p,q,rs,m,n=11):
 a=V(p);b=V(q);ax=(b-a).normalized()
 t=ax.cross(V((0,1,0))).normalized();u=ax.cross(t)
 k.loft([[a+(b-a)*f+r*(t*cos(i*tau/n)+u*sin(i*tau/n)) for i in range(n)] for f,r in rs],m)
def limbjoin(start,end,len1,len2,forward):
 d=end-start;dist=d.length;n=d.normalized()
 x=(len1*len1-len2*len2+dist*dist)/(2*dist)
 z=sqrt(max(.00001,len1**2-x**2))
 return start+x*n+forward*z*V((-n.z,0,n.x)).normalized()
def step(phase,stride,support):
 # A planted foot is locked to the road. The swing accelerates out of toe-off.
 u=phase%1
 if u<support:return stride*(support/2-u),0.
 t=(u-support)/(1-support)
 return stride*(-support/2-(u-support)+t*t*(3-2*t)),sin(pi*t)**2
def portrait(k,id,p,sex,skin,h,hat,yaw):
 rot=Matrix.Rotation(yaw,3,'Z')
 def head(x,y,z):return p+rot@V((x,y,z))
 loft(k,p,[(-.114,.048,.047,.037),(-.09,.076,.064,.018),(-.047,.091,.081,.007),(-.005,.093,.088,.006),(.028,.096,.085),(.08,.094,.084,-.008),(.12,.071,.064,-.01),(.139,.035,.042,-.011)],skin,16,rot=rot)
 egg(k,head(.097,0,-.024),(.017,.013,.029),skin,9,5,rot)
 egg(k,head(.093,0,-.062),(.005,.025,.005),lips,8,5,rot)
 for d in (-1,1):
  egg(k,head(.087,.037*d,.002),(.007,.015,.007),shadow,8,5,rot)
  egg(k,head(.084,.037*d,.019),(.009,.021,.0048),h,8,5,rot)
  egg(k,head(-.011,.084*d,-.018),(.019,.014,.031),skin,8,6,rot)
 egg(k,head(-.046,0,.047),(.091,.099,.116),h,14,9,rot)
 egg(k,head(.007,0,.089),(.105,.098,.071),h,14,8,rot)
 for s in (-1,1):
  egg(k,head(.027,s*.08,.047),(.056,.022,.059),h,10,6,rot)
 if sex:
  egg(k,head(-.138,0,.051),(.073,.077,.079),h,12,7,rot)
  if id%3:
   loft(k,p,[(.043,.111,.106,-.004),(.058,.113,.106,-.006),(.092,.107,.107,-.02),(.153,.083,.069,-.057),(.173,.04,.043,-.081)],hat,16,rot=rot)
   for s in (-1,1):k.rod(head(-.086,.057*s,.103),head(-.19,.052*s,-.129),.023,hat,6,.01)
 elif id%4 in [0,1]:
  loft(k,p,[(.056,.16,.143),(.064,.164,.146),(.073,.113,.105),(.151,.104,.091),(.161,.084,.072)],hat,18,rot=rot)
  loft(k,p,[(.076,.118,.111),(.099,.117,.11)],belt,18,rot=rot)
 elif id%4==2:
  loft(k,p,[(.047,.122,.096,.022),(.056,.143,.103,.024),(.068,.111,.096),(.099,.129,.114,-.017),(.148,.083,.079,-.043)],hat,15,rot=rot)
 if not sex and id%3==0:
  egg(k,head(.048,0,-.091),(.064,.071,.058),h,12,7,rot)
  for s in (-1,1):egg(k,head(.094,s*.019,-.052),(.013,.027,.012),h,9,5,rot)
def person(id,t,seated=False,helm=False):
 k=Kit()
 female=id%5 in (1,3)
 skin=skins[(id*3+id//5)%len(skins)];h=hair[(id*5+id//3)%len(hair)]
 top=dyes[(id*7+1)%12];pants=dyes[(id*5+11)%12] if female else [slate,dyes[11],walnut][id%3]
 shirt=linen if id%3 else linen2
 hat=shirt if female and id%2 else top if female else [walnut,slate,dyes[3],dyes[5]][(id//2)%4]
 phase=t*tau;sw=.0 if seated else .027*sin(phase-.45);height=.917 if seated else .914-.021*cos(2*phase-.65)
 hip=V((0,sw,height));swing=0 if seated else cos(phase-.25)
 az=-.124*swing
 body=hip+V((.025,.33*sw,0))
 rz=Matrix.Rotation(az,3,'Z')
 def chest(x,y,z):return body+rz@V((x,y,z))
 for j in (-1,1):
  p=hip+V((.039*swing*j,.089*j,0))
  u=(t+(.5 if j<0 else 0))%1;dx,dz=step(u,1.305,.595)
  if seated:
   knee=V((.4,j*.14,.87));ankle=V((.49,.14*j,.474));tilt=0
  else:
   tilt=(.34*max(0,1-abs(u-.617)/.13)-.118*max(0,1-min(u,1-u)/.095))
   ankle=V((dx,.1*j,.089+.149*dz+max(tilt* .164,-tilt*.068)))
   knee=limbjoin(p,ankle,.445,.438,1)
  rodshape(k,p,knee,[(-.104,.079),(.12,.101),(.47,.086),(.87,.071),(1.06,.061)],pants)
  rodshape(k,knee,ankle,[(-.07,.061),(.2,.073),(.74,.052),(1,.045)],pants)
  rodshape(k,knee,ankle,[(.37,.078),(.43,.08),(.47,.072),(.8,.056),(1.07,.061)],shoes)
  q=Matrix.Rotation(tilt,3,'Y')
  loft(k,ankle,[(-.087,.137,.055,.051),(-.063,.139,.059,.05),(-.019,.126,.059,.039),(.047,.067,.057,.005)],shoes,12,rot=q)
  loft(k,ankle,[(-.091,.142,.064,.05),(-.061,.143,.064,.05)],shadow,12,rot=q)
 if female:
  h0=.029*cos(phase+.7)
  loft(k,hip,[(-.731,.34,.267,h0),(-.69,.342,.271,h0),(-.37,.279,.236),(-.096,.184,.193),(.07,.125,.132)],pants,32,.081)
  loft(k,hip,[(-.696,.351,.28,h0),(-.662,.348,.278,h0)],top,32,.078)
  if id%3:
   rows=[]
   for z,xx,yy,off in [(-.6,.363,.278,h0),(-.36,.308,.251,0),(-.08,.201,.202,0),(.081,.142,.16,0)]:
    rows.append([hip+V((xx*cos(a)+off+.009*sin(12*a),yy*sin(a),z)) for a in np.linspace(-.89,.89,19)])
   k.loft(rows,shirt,False)
 else:
  loft(k,hip,[(-.108,.136,.181),(-.033,.147,.186),(.123,.119,.142)],pants)
 loft(k,body,[(-.066,.141,.18),(.092,.116,.144),(.234,.123,.166),(.34,.146,.187),(.43,.125,.219),(.482,.087,.153),(.502,.083,.083)],top,18,.018,rz)
 loft(k,body,[(.068,.128,.159),(.127,.13,.162)],belt,16,rot=rz)
 k.box(*chest(.131,0,.101),.019,.084,.043,bronze)
 for a in np.linspace(.164,.409,5):
  egg(k,chest(.132 if a<.32 else .145,0,a),(.01,.011,.011),bronze,7,4)
 rodshape(k,chest(0,0,.433),chest(.031,0,.595),[(0,.077),(1,.066)],skin)
 loft(k,body,[(.412,.131,.176),(.471,.137,.148),(.51,.107,.112),(.528,.097,.093)],shirt if id%3 else red,15,rot=rz)
 for j in (-1,1):
  shoulder=chest(0,j*.197,.402)
  if seated:
   elbow=chest(.136,.218*j,.175);wrist=chest(.4,j*.092,.225)
  else:
   elbow=shoulder+V((-.145*swing*j-.027,.055*j,-.273+.022*swing**2))
   wrist=elbow+V((.086-.114*swing*j,-.018*j,-.229+.052*(1-swing*j)**2/3))
  if helm and j>0:
   elbow=chest(-.103,.331,.181);wrist=V((.182,.398,.839))
  sleeve=shirt if id%4 in (2,3) else top
  rodshape(k,shoulder,elbow,[(-.205,.043),(-.079,.077),(.222,.082),(.587,.071),(.92,.062),(1.021,.047)],sleeve)
  egg(k,elbow,(.073,.071,.072),sleeve,10,7)
  rodshape(k,elbow,wrist,[(-.123,.043),(.092,.065),(.495,.061),(.883,.045),(1.0,.04)],sleeve)
  rodshape(k,elbow,wrist,[(.813,.054),(.982,.052)],shirt)
  palm=wrist+(wrist-elbow).normalized()*.064
  egg(k,palm,(.048,.034,.07),skin,9,6)
  egg(k,palm+V((.037,-.011*j,.009)),(.022,.018,.034),skin,8,5)
  if id%4==0 and j==-1 and not seated:
   k.box(*chest(-.019,-.198,.015),.162,.074,.168,belt)
   k.beam(chest(-.025,-.219,.038),chest(.069,.153,.457),.038,shoes)
 portrait(k,id,chest(.036,0,.608),female,skin,h,hat,.16*sin(phase+.61)+.046*cos(id))
 return k
