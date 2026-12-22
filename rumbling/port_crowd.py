"""Port evacuation. All limb joints and footsteps are in metres."""
from forms import *
def prepare():
 r=random.Random(563)
 for seed in range(3):
  m=Shape('linden'+str(seed));m.bar((0,0,0),(0,0,6),.28,'443522',9)
  for i in range(34):
   t=i*2.4;x=sin(t)*r.uniform(.1,2.8);y=cos(t)*r.uniform(.1,2.8);z=r.uniform(5.4,10)-.28*(x*x+y*y)**.5
   m.bar((0,0,3),(x,y,z),.076,'49342a',5)
   m.egg((x,y,z),(1.44,1.34,1.74),r.choice(['3d5226','56642b','728338','788338','4f632c']),k=7)
  m.finish()
 for j in range(8):
  g=j<2
  fabric=['87856b','827e67','613636','a06546','394f60','a7916a','725460','4b644d'][j]
  leg=['575448','64604e','443735','524849','363a48','524741','403239','393838'][j]
  hair=['32221f','483128','291e18','6a3c25','bd874f','342120','623425','38322e'][j]
  skin=['ce926e','dba77f','ab6943','e3ac84','dca278','c69067','d39975','cc8760'][j]
  leather='44291b';silver='d4bd89';boot='302327';white='eddab2'
  def part(name):return Shape(name+str(j))
  m=part('coat')
  m.profile([(-.13,.191,.143,0),(.02,.184,.132,0),(.14,.158,.119,0),(.34,.211,.147,-.017),(.46,.239,.118,0),(.51,.139,.097,0),(.523,.082,.068,0)],fabric,14)
  m.egg((0,0,.521),(.085,.079,.113),skin,k=10)
  m.profile([(.44,.115,.082,0),(.506,.113,.1,0),(.543,.084,.077,0)],fabric if g else white,10)
  m.profile([(.039,.184,.143,0),(.099,.18,.137,0)],leather)
  m.box((0,-.142,.069),(.08,.028,.048),silver)
  for s in (-1,1):
   m.egg((s*.207,0,.411),(.088,.093,.094),fabric,k=10)
   if j in (0,3,6):m.bar((s*.072,-.15,.463),(0,-.16,.391),.014,white if not g else 'c9b996',6)
   if g:
    m.box((s*.108,-.147,.28),(.113,.029,.103),'73735f')
    m.box((s*.108,-.165,.33),(.12,.012,.042),'b2a986')
    m.box((s*.139,-.102,.093),(.093,.084,.099),leather)
    m.box((s*.19,-.031,.482),(.115,.099,.023),'595847')
   m.bar((s*.148,-.112,.465),(s*.125,-.141,.105),.018,leather if g else fabric,5)
   if j in (2,7):m.bar((s*.125,-.121,.287),(s*.133,-.122,.168),.03,'332c2d',5)
  for k in range(5):m.egg((0,-.165,.145+.053*k),(.009,.012,.01),silver,k=6)
  if g:
   m.box((0,.156,.301),(.31,.18,.35),'4f4c3b')
   m.bar((-.197,.2,.49),(.197,.2,.49),.077,'84755d',10)
   m.bar((-.078,.242,-.22),(.36,.266,.796),.024,'37241b',7)
   m.bar((.36,.266,.796),(.417,.27,.932),.013,'282836',7)
  else:
   m.bar((-.162,-.111,.477),(.17,-.168,.07),.02,leather,6)
   m.box((.185,-.068,.024),(.145,.173,.204),'7c5135')
   if j in (2,5,6):
    m.profile([(-.34,.242,.211,.061),(-.16,.2,.17,.021),(.05,.158,.13,0)],fabric)
  m.finish()
  m=part('runhead')
  m.profile([(-.133,.046,.058,-.047),(-.085,.086,.098,-.016),(.019,.107,.108,-.01),(.102,.104,.115,.005),(.151,.068,.072,.012),(.16,.008,.008,.011)],skin,14)
  m.egg((0,-.12,-.029),(.017,.026,.032),skin,k=8)
  m.egg((0,-.111,-.079),(.028,.009,.011+.007*(j%3)),'531f1e',k=8)
  m.egg((0,.042,.064),(.118,.106,.124),hair,k=12)
  for s in (-1,1):
   m.egg((s*.104,0,-.019),(.018,.024,.037),skin,k=6)
   m.egg((s*.044,-.112,.005),(.028,.011,.013),white,k=8)
   m.egg((s*.043,-.123,.004),(.011,.006,.012),'24191a',k=6)
   m.bar((s*.018,-.12,.032),(s*.078,-.099,.039),.009,hair,6)
   if g:
    m.bar((s*.116,-.028,.063),(s*.084,-.068,-.094),.011,leather,6)
    m.bar((s*.084,-.068,-.094),(0,-.074,-.134),.011,leather,6)
   else:
    m.egg((s*.091,.006,.071),(.028,.079,.083),hair,k=8)
    m.egg((s*.028,-.059,.115),(.078,.074,.056),hair,ry(s*.22),k=10)
  if g:
   m.profile([(.044,.142,.17,0),(.062,.135,.157,0),(.122,.124,.141,.004),(.178,.084,.103,.004),(.202,.014,.015,.004)],'958e71',16)
   m.egg((0,0,.049),(.16,.195,.012),'746a54',k=16)
   m.box((0,-.156,.101),(.028,.021,.041),silver)
  elif j in (2,5,6):
   m.egg((0,.13,.049),(.087,.08,.08),hair,k=10)
  m.finish()
  for label,width,col in [('thigh',.089,leg),('calf',.074,leg),('upper',.077,fabric),('lower',.061,fabric)]:
   m=part(label)
   m.profile([(z,width*w,width*w,0) for z,w in [(-.065,.62),(.057,1.05),(.4,1.),(.88,.79),(1.05,.72)]],col,9)
   if label=='calf':m.profile([(.53,.068,.077,0),(1.04,.048,.061,0)],boot,9)
   if label=='lower':m.egg((0,0,1.115),(.046,.049,.212),skin,k=8)
   m.finish()
  m=part('shoe')
  m.egg((0,-.05,.061),(.057,.129,.06),boot,k=10)
  m.box((0,-.054,.016),(.099,.223,.032),'201a19')
  m.finish()

def evacuation(t,cam,aim,obj):
 # Retreat south, away from the water. Reserve a clear corridor for the camera.
 forward=unit(aim-cam)
 for lane in range(11):
  side=1 if lane%2 else -1
  x0=(1.31+1.085*(lane//2))*side if lane<10 else 0.
  speed=4.72+.56*sin(31*lane)
  for n in range(-2,24):
   ident=lane+10*n
   y=-4.76-speed*(t-58)-4.11*n+1.2*sin(lane*71+n*11)+1.45*cos(lane*3.6)
   if y>1.09 or y<-255:continue
   x=x0+.237*sin(t*1.65+ident*103)+.09*cos(1.44*t+ident)
   if lane==10:
    if n%3==0:continue
    x=.16*sin(t*1.49+ident*43)+.87*min(1,max(0,(10-y+cam[1])/6))*(1 if n%2 else -1)
   elif abs(x)<1.75:
    x+=.46*side*sin(n*1.81+lane)*min(1,max(0,(y-cam[1]-4)/10))
   rel=V([x,y,.81])-cam
   d=forward@rel
   if d<.62 or d>154 or abs(rel[0])>d*.75+1.2:continue
   if y>=-26-10.26*(t-68)-10 and t>=68:continue
   variant=(ident%2 if n<=1 or (5*lane+3*n)%9<2 or lane==10 or (n==5 and lane==0) else 2+int(abs(sin(ident*3.372))*997)%6)
   key=str(variant)
   height=.967+.046*sin(ident*2.89)+.025*(variant<2)
   def road(yy):return -.12+2.72*min(1,max(0,(yy+10.8)/6.8))
   pos=V([x,y,road(y)])
   beat=(t*(1.63+speed*.035)+ident*.317)%1
   cycle=tau*beat
   pelvis=V([0.,0.,.908-.049*cos(2*cycle)])
   yaw=rz(.135*sin(ident+2*t))
   lean=rz(.163*sin(cycle))@rx(.322+.026*cos(cycle*2))
   def draw(name,p,A=I,k=1):
    obj(name+key,pos+yaw@p*height,yaw@A,height*k,.92+.12*sin(ident*4))
   def segment(name,p,q):
    v=q-p
    draw(name,p,basis(v),V([1,1,np.linalg.norm(v)]))
   draw('coat',pelvis,lean)
   draw('runhead',pelvis+lean@[0,0,.666],rz(.29*sin(t*2+ident)+(1.02*max(0,sin(t*2.26+ident))**4 if ident%5==0 else 0))@rx(.13+.04*cos(2*cycle)))
   for s in (-1,1):
    u=(beat+(.5 if s<0 else 0))%1
    length=speed/(1.63+speed*.035)/height
    foot=V([.122*s,0.,0.])
    if u<.285:
     foot[1]=(u-.1425)*length
    else:
     f=(u-.285)/.715
     foot[1]=(.1425-.285*f*f*(3-2*f)+.068*sin(tau*f))*length
     foot[2]=.298*sin(pi*f)**1.34
    foot[2]+=(road(y+(yaw@foot)[1]*height)-pos[2])/height
    hip=pelvis+V([s*.101,0,0])
    ankle=foot+V([0.,0.,.086])
    v=ankle-hip
    knee=(hip+ankle)*.5+unit(V([0.,v[2],-v[1]]))*sqrt(max(.002,.464**2-.25*(v@v)))
    segment('thigh',hip,knee);segment('calf',knee,ankle);draw('shoe',foot)
    shoulder=pelvis+lean@[.21*s,0,.419]
    swing=.89*cos(tau*(u-.05))
    elbow=shoulder+rx(swing+.23)@[.076*s,0,-.294]
    hand=elbow+rx(swing-1.34)@[-.061*s,0,-.257]
    segment('upper',shoulder,elbow);segment('lower',elbow,hand)
