group('11  |  Water  •  flow and reflected sky')
def liquid(label,tint,light,amount,speed,rough,transmit,noise=1.7):
 m=flat(label,tint,rough)
 t=m.node_tree;b=t.nodes.get('Principled BSDF')
 b.inputs['IOR'].default_value=1.333
 b.inputs['Transmission Weight'].default_value=transmit
 b.inputs['Coat Weight'].default_value=.39;b.inputs['Coat Roughness'].default_value=.066
 b.inputs['Emission Color'].default_value=(*light,1);b.inputs['Emission Strength'].default_value=amount
 def node(kind,x,y):
  n=t.nodes.new('ShaderNode'+kind);n.location=x,y;return n
 def link(a,o,b,i):t.links.new(a.outputs[o],b.inputs[i])
 tc=node('TexCoord',-1450,320)
 add=node('VectorMath',-1220,340);add.operation='ADD';link(tc,'Object',add,0)
 for i,vel in enumerate(speed):
  if vel:drive(add.inputs[1],'default_value',i,'frame*%.9f'%(-vel/24))
 scale=node('VectorMath',-1000,340);scale.operation='MULTIPLY';scale.inputs[1].default_value=(.81,1.67,1.1);link(add,0,scale,0)
 n=node('TexNoise',-770,330);link(scale,0,n,0)
 n.inputs['Scale'].default_value=noise;n.inputs['Detail'].default_value=3.7;n.inputs['Roughness'].default_value=.54;n.inputs['Distortion'].default_value=.33
 n.noise_dimensions='4D';n.inputs['W'].driver_add('default_value').driver.expression='frame*.008'
 bump=node('Bump',-260,210);bump.inputs['Strength'].default_value=.29;bump.inputs['Distance'].default_value=.046/noise
 link(n,'Fac',bump,'Height');link(bump,'Normal',b,'Normal');link(bump,'Normal',b,'Coat Normal')
 ramp=node('ValToRGB',-490,560)
 rgb=m.diffuse_color
 for e,p,q in zip(ramp.color_ramp.elements,(.27,.74),(.51,1.45)):
  e.color=tuple(q*x for x in rgb[:3])+(1,);e.position=p
 link(n,'Fac',ramp,0);link(ramp,0,b,'Base Color')
 return m
river=liquid('Current | deep green and sky','337879',(.017,.075,.095),.52,(.075,.76,0),.155,.14,1.63)
pool=liquid('Basin | transparent jade','347e80',(.035,.134,.164),.56,(.13,.12,0),.11,.29,2.3)
jets=liquid('Aerated water | silver streams','d5ebf1',(.3,.54,.62),.46,(.13,.02,-3.8),.085,.82,8)
film=liquid('Thin water | falling mantle','b3dfdf',(.21,.32,.33),.51,(0,0,-2.7),.078,.64,5)
foam=flat('Whitewater | churning foam','e1f4ef',.37)
bs=foam.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=(.54,.74,.78,1);bs.inputs['Emission Strength'].default_value=1.7
spray=flat('Air and water | spray','ebf8ff',.27)
bs=spray.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.6,.85,1,1);bs.inputs['Emission Strength'].default_value=2.1
# Keep the far plane beyond the district. Rebuild the town reach with a wave mesh.
can=O['Canal']
waterid=can.data.materials.find('Canal water')
prune(can,lambda f:f.material_index==waterid)
def grid(name,xv,yv,z,mat):
 X,Y=np.meshgrid(xv,yv);a=X.shape[1];q=np.arange(X.size).reshape(X.shape)[:-1,:-1].ravel()
 vs=np.stack((X,Y,np.full_like(X,z)),2).reshape(-1,3)
 return field(name,vs.tolist(),np.stack((q,q+1,q+a+1,q+a),1).tolist(),mat),vs
def waves(ob,vs,terms):
 ob.shape_key_add(name='Still water',from_mix=False)
 for i,(dz,period,phase) in enumerate(terms):
  k=ob.shape_key_add(name='Harmonic %02d'%i,from_mix=False)
  a=vs.copy();a[:,2]+=dz
  k.data.foreach_set('co',np.ascontiguousarray(a,dtype=np.float32).ravel())
  k.slider_min=-1;k.slider_max=1
  k.driver_add('value').driver.expression='sin(frame*%.9f+%.8f)'%(tau/period,phase)
ys=np.unique(np.r_[np.arange(-1500,-400,4),np.arange(-400,-243,.9),np.arange(-243,-150,.081),np.arange(-150,319,.52),np.arange(319,1255,4)])
o,v=grid('Canal | travelling surface',np.linspace(207.86,222.14,107),ys,-2.184,river)
X,Y=v[:,0],v[:,1]
a=1.9*X-2.55*Y+.19*np.sin(X*3)
b=-3.41*X-5.8*Y+.56*np.sin(Y*.92)
waves(o,v,[(.044*np.sin(a),51,pi/2),(.044*np.cos(a),51,0),(.017*np.sin(b),29,pi/2),(.017*np.cos(b),29,0)])
spring=O['Spring  |  limestone terraces and eight jets']
wi=spring.data.materials.find('Canal water')
prune(spring,lambda f:f.material_index==wi)
prune(O['Market square'],lambda f:(f.calc_center_median().xy-V((-25,-160))).length<6.8)
fx,fy=-25,-160
# Clipped circular surface with propagating impact rings.
N=389
xy=np.linspace(-16.3,16.3,N)
X,Y=np.meshgrid(xy,xy)
p=np.arange(X.size).reshape(X.shape)[:-1,:-1].ravel()
p=p[np.hypot(X[:-1,:-1]+.042,Y[:-1,:-1]+.042).ravel()<16.20]
fs=np.stack((p,p+1,p+1+N,p+N),1)
idx,inv=np.unique(fs.ravel(),return_inverse=True)
X=X.ravel()[idx];Y=Y.ravel()[idx]
v=np.stack((X,Y,np.full_like(X,.769)),1)
o=field('Basin | crossing ring waves',v.tolist(),inv.reshape(-1,4).tolist(),pool)
xyz(o,fx,fy)
rr=np.hypot(X,Y)
terms=[]
for kk in range(2):
 ca=0;cb=0
 for j in range(8):
  a=tau*j/8
  u=np.hypot(X-9.78*cos(a),Y-9.78*sin(a))
  amp=(.051 if not kk else .022)*np.exp(-u*.31)
  arg=u*(7.3+kk*6.7)+j*1.92
  ca+=amp*np.sin(arg);cb+=amp*np.cos(arg)
 terms.extend([(ca,19-kk*6,pi/2),(cb,19-kk*6,pi)])
waves(o,v,terms+[(.015*np.sin(X*2.1+Y*3.44),31,0),(.015*np.cos(X*2.1+Y*3.44),31,pi/2)])
group('12  |  Market spring  •  jets and spillways')
k=Kit()
lathe(k,[(.62,3.82),(.87,3.82),(.94,3.61),(1.04,3.55),(1.08,3.32),(1.34,3.24),(1.38,3.47),(1.57,3.47),(1.59,3.22),(1.29,3.19)],lime,64)
for z,r,m in [(1.08,3.44,ash),(1.49,3.46,bronze),(1.63,3.35,cream)]:
 circle(k,0,0,z,r,.125,m)
k.pole(0,0,.78,1.53,3.24,pool,80)
lathe(k,[(1.45,1.55),(1.85,1.54),(1.96,1.31),(2.19,1.26),(2.79,.94),(3.12,1.35),(3.73,1.36),(3.94,1.54),(4.1,1.43),(4.34,.94),(4.72,.76),(5.03,1.24),(5.44,2.04),(5.63,2.08),(5.66,1.86),(5.37,1.79)],cream)
for z,r in [(1.91,1.57),(2.31,1.22),(3.07,1.4),(3.79,1.48),(4.17,1.34),(5.42,2.05),(5.66,2.04)]:
 circle(k,0,0,z,r,.138,bronze if z in (3.07,3.79,5.66) else ash)
k.pole(0,0,5.54,5.715,2.04,pool,64)
lathe(k,[(5.57,.81),(5.9,.74),(6.53,.41),(6.94,.52),(7.18,1.02),(7.32,1.06),(7.32,.95)],jade)
circle(k,0,0,7.29,1.04,.095,bronze)
k.pole(0,0,7.2,7.35,1.044,pool,64)
for j in range(8):
 a=tau*j/8
 k.frame(0,0,a)
 egg(k,(1.32,0,3.5),(.36,.399,.457),bronze)
 k.rod((1.37,0,3.44),(1.95,0,3.72),.23,jade,20,.156)
 k.rod((1.82,0,3.66),(2.01,0,3.76),.19,bronze,20)
 for s in (-1,1):egg(k,(1.609,s*.18,3.69),(.05,.065,.067),jade,10)
for j in range(32):
 a=tau*j/32
 k.frame(0,0,a);egg(k,(1.60,0,5.31),(.27,.12,.13),ash,10)
xyz(k.finish('Carved limestone | fountain and eight mouths'),fx,fy)

rng=np.random.default_rng(850)
def flowmesh(name,make,fs,mat,period=36,samples=18):
 a=make(0)
 ob=field(name,a.tolist(),fs,mat)
 absolute(ob,(make(i/samples) for i in range(1,samples+1)),period)
 return xyz(ob,fx,fy)
# A stream in flight under gravity with a time-dependent muzzle velocity.
def stream(p,s,t,th=0):
 d=1.515*s
 theta=2*pi*(p*6-4*t)+th*3.82
 x=1.98+(5.154+.022*np.sin(theta))*d
 z=3.745+(5.456+.037*np.cos(theta*1.5))*d-4.905*d*d
 return x,z
def tubes():
 n=10;ns=115
 j,s,w=np.meshgrid(np.arange(8),np.linspace(0,1,ns),np.arange(n)*tau/n,indexing='ij')
 a=j*tau/8
 ix=np.arange(j.size).reshape(j.shape)[:,:-1,:];other=np.roll(ix,-1,axis=-1)
 fs=np.stack((ix,other,other+n,ix+n),-1).reshape(-1,4).tolist()
 def deform(t):
  x,z=stream(s,s,t,j)
  v=5.456-9.81*s*1.515;ang=np.arctan2(v,5.154)
  # A faster, thinner stream towards the foot, with strands splitting off.
  theta=tau*(s*11.0-t*8)+j*3
  r=.071*np.sqrt(7.49/np.hypot(5.154,v))*(1+(.05+.18*s)*np.sin(theta+3*w)+.085*np.cos(w*2+theta*.5))
  q=r*np.sin(w)
  h=x-q*np.sin(ang);l=r*np.cos(w)+s*.024*np.sin(theta*.5)
  return np.stack([h*np.cos(a)-l*np.sin(a),h*np.sin(a)+l*np.cos(a),z+q*np.cos(ang)],-1).reshape(-1,3)
 flowmesh('Gravity | eight running jets',deform,fs,jets,36,36)
tubes()
def sheets(z0,r0,z1,v0,segs,width,mat):
 j,p,s=np.meshgrid(np.arange(segs),np.linspace(-.5,.5,8),np.linspace(0,1,21),indexing='ij')
 k=np.arange(j.size).reshape(j.shape)[:,:-1,:-1]
 fs=np.stack([k,k+21,k+22,k+1],-1).reshape(-1,4).tolist()
 def mantle(t):
  a=tau*(j+p*width*(1-.22*s))/segs+.018*s*np.sin(tau*(j*.27-2*t+3*s))
  tm=np.sqrt(2*(z0-z1)/9.81)*s
  r=r0+tm*(v0+.064*np.cos(j*11+p*3)+.062*np.sin(tau*(3*s-5*t+j*.135)))+.039*np.cos(p*8+j*2+s*6)
  z=z0-4.905*tm**2+.035*np.sin(tau*(s*2-t*4+p*3+j*.3))
  return np.stack([r*np.cos(a),r*np.sin(a),z],-1).reshape(-1,3)
 flowmesh('Spillway | %.2f m'%z0,mantle,fs,mat,32,20)
sheets(7.358,1.015,5.61,.93,13,.9,film)
sheets(5.72,2.022,1.41,1.05,29,.727,film)
sheets(1.632,3.39,.73,1.19,36,.86,jets)
# Advect droplets and foam. Particle birth and death happen under the surface or inside the jets.
def drops(name,num,typ,period=32):
 j=rng.integers(0,8,num);a=tau*j/8
 phase=rng.random(num);u=rng.random(num);v=rng.random(num);h=rng.random(num);l=rng.random(num)
 angle=tau*h;size=.008+.026*l*l
 octa=np.array([[1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[0,0,.34 if typ==2 else 1.24],[0,0,-.34 if typ==2 else -1.24]])
 faces=np.array([(i,(i+1)%4,4) for i in range(4)]+[((i+1)%4,i,5) for i in range(4)])
 fs=(6*np.arange(num)[:,None,None]+faces[None,:,:]).reshape(-1,3)
 def positions(t):
  q=(t+phase)%1;fade=np.clip(np.minimum(q,1-q)*13,0,1)
  if typ==0:
   x,z=stream(q,q,t,j)
   w=q**1.42
   r=x+w*(h-.5)*.77;z+=w*(u-.54)*1.22
   b=v*w*.72-.36*w
   x=r*np.cos(a)-b*np.sin(a);y=r*np.sin(a)+b*np.cos(a);rad=size*(.31+.52*w)
  if typ==1:
   # Splash crowns, ejected radially at each impact
   rt=.08+q*(.45+u*.95)
   x=9.791*np.cos(a)+rt*np.cos(angle);y=9.791*np.sin(a)+rt*np.sin(angle)
   z=.773+(1.2+v*2.84)*q*(1-q)
   rad=size*(1-q*.75)
  if typ==2:
   r=9.79;d=(.38+q*1.023)*u**.56+.083
   x=r*np.cos(a)+d*np.cos(angle);y=r*np.sin(a)+d*np.sin(angle)
   z=.784+.036*np.cos(14*d-4*tau*t);rad=(.044+l*.073)*(1-q*.72)
  if typ==3:
   r=q*(.38+u*.75)
   x=r*np.cos(angle);y=r*np.sin(angle);z=7.29+(4.44+4.84*v)*q*(1-q)
   rad=size*1.39
  if typ==4:
   r=2.06+q*(.75+u*.54)
   x=r*np.cos(angle);y=r*np.sin(angle);z=5.67-4.27*q*q;rad=size*.74
  C=np.stack((x,y,z),-1)
  return (C[:,None,:]+octa[None,:,:]*np.maximum(.0001,rad*fade)[:,None,None]).reshape(-1,3)
 flowmesh(name,positions,fs.tolist(),[jets,spray,foam,jets,spray][typ],period,period)
drops('Silver beads | broken streams',3700,0,36)
drops('Splash | crowns and rebound',2100,1,14)
drops('Foam | circulating at impact',2400,2,28)
drops('Spring | vertical spray',1100,3,30)
drops('Spindrift | overflow',688,4,23)
# River craft move along two opposing lanes between bridge abutments.
group('13  |  River  •  travelling wakes')
wakefoam=liquid('Wake | veil of spindrift','92c3c3',(.17,.26,.28),.49,(0,.8,0),.22,.18,5)
def trail(side):
 n=73
 u=np.linspace(0,1,n);d=1.59*np.sqrt(np.clip(1-((6.1-u*10.65)/6.34)**2,0,1))
 d=np.maximum(d,1.59+1.91*(u-.56))
 vs=[];fs=[]
 for k in range(2):
  for i,f in enumerate(u):
   x=d[i]+k*(.058+f*.19)+.06*sin(1.57*i+.8*k);y=6.01-10.65*f
   width=(.096+.084*np.sin(i*1.24)+.039*np.cos(i*2.7)**2)*(1-f*.75)/(k+1)
   z=-.012+.021*np.cos(i*.95+k)-.034*k-.038*f
   vs.extend([(side*(x+sg*width),y,z+.019*(sg==0)) for sg in (-1,0,1)])
   if i:
    for j in range(2):
     ix=len(vs)-6+j;fs.append((ix,ix+1,ix+4,ix+3))
 ob=field('Bow curl',vs,fs,wakefoam)
 base=arr(ob);y=base[:,1]
 waves(ob,base,[(.028*np.sin(y*4),24,0),(.028*np.cos(y*4),24,pi/2)])
 return ob
trails=[trail(-1),trail(1)]
boats=[O['Lighter  %02d'%i] for i in range(1,7)]+sorted([o for o in sc.objects if o.name.startswith('North reach  |  grain boats')],key=lambda o:o.name)
for i,ob in enumerate(boats):
 if ob.data.users>1:ob.data=ob.data.copy()
 v=arr(ob);mid=(v.max(0)+v.min(0))/2;mid[2]=-2.2
 v-=mid;setarr(ob,v)
 dir=1 if i%2==0 else -1
 # The quay camera sees both craft pass during its ascent. No passage beneath low bridges.
 if i<6:
  x,y0,y1=[(211.65,-211.6,-184.5),(218.19,-114,-141),(211.8,-143,-102),(218.64,-79,-92),(211.66,-49,-21),(218.30,-190,-214)][i]
 else:
  x=212.18 if dir==1 else 217.93
  y0,y1=[(17,30),(53,42),(79,99),(142,121),(170,188),(228,210),(253,266),(288,278)][i-6]
 t0=starts[6]-62 if i<6 else 1
 t1=starts[6]+lengths[6]+48 if i<6 else 2784
 z=-2.16
 # The cabin belongs at the stern.
 ob.rotation_euler.z=pi if dir==1 else 0
 move(ob,[(t0,(x,y0,z)),(t1,(x,y1,z))])
 drive(ob,'location',2,'-2.16+.029*sin(frame*.091+%.3f)+.014*cos(frame*.153)'%i)
 drive(ob,'rotation_euler',0,'.007*sin(frame*.086+%d)'%i)
 drive(ob,'rotation_euler',1,'.016*cos(frame*.078+%d)'%i)
 for j,t in enumerate(trails):
  w=t if i==0 else clone(t,'Bow curl %02d'%i)
  w.parent=ob;w.rotation_euler.z=pi;w.location.z=-.006
  if i<6:mark(w,t0,t1)
  else:w.scale=(.94,.98,.47)
print('Water and boats',len(boats),flush=True)

# Lanterns catch the light under the gantries. Beaded stern boards close the original cabin ends.
gold=flat('Lantern glass','ffc365',.29)
gb=gold.node_tree.nodes.get('Principled BSDF')
gb.inputs['Emission Color'].default_value=(1,.43,.115,1);gb.inputs['Emission Strength'].default_value=6.0
canvas=flat('Ochre canvas','a58357')
rope=flat('Flax rope','a78859')
for i,ob in enumerate(boats[:6]):
 k=Kit()
 for s in (-1,1):
  y=2.02+s*1.36
  k.add([(-1.19,y,1.973),(1.19,y,1.973),(0,y,2.55)],[(0,1,2)],oak)
  k.box(0,y,2.015,2.39,.088,.102,cream)
  for j in range(10):
   k.box(-1.0125+j*.225,y,1.39,.215,.043,1.182,oak if j%3 else canvas)
  k.box(0,y+s*.036,1.559,1.16,.044,.606,walnut)
  for j in range(4):
   k.box((j-1.5)*.26,y+s*.067,1.554,.228,.038,.46,gold)
   k.box((j-1.5)*.26,y+s*.097,1.58,.243,.036,.038,walnut)
  k.beam((s*1.335,3.65,2.039),(0,3.65,2.571),.083,oak)
  k.box(s*1.11,3.42,1.39,.085,.093,1.22,bronze)
  k.pole(s*1.32,-.135,1.02,2.1,.046,walnut)
  for j in range(6):
   u=-2.91+j*1.19
   k.pole(s*(1.577-.025*u*u),u,.7,1.14,.046,walnut)
   if j:
    k.rod((s*(1.577-.025*u*u),u,1.09),(s*(1.577-.025*(u-1.19)**2),u-1.19,1.09),.025,rope)
  k.rod((s*1.31,-.131,1.09),(s*1.31,-.135,1.83),.064,bronze)
 k.pole(.86,2.85,2.04,2.99,.085,iron);k.pole(.86,2.85,2.95,3.036,.14,bronze)
 for j in range(5):
  k.frame(.59,4.12,0);circle(k,0,0,1.056+.055*j,.299,.051,rope,22)
 k.frame()
 k.pole(0,5.65,.05,1.76,.078,bronze)
 k.box(0,6.025,.31,.108,.61,1.47,oak)
 k.beam((0,5.65,1.698),(.28,4.15,1.74),.095,walnut)
 # Vary the stowed cargo cloth by hull.
 k.box(.616,-2.26,1.88,.91,1.56,.14,[red,slate,flax][i%3])
 ob2=k.finish('Deck furniture | %02d'%i);ob2.parent=ob
for name,x,y,z,energy,size in [('Canal | warm southern bounce',214,-220,6.9,7400,12),('Canal | break in the clouds',219,-198,8,5800,12)]:
 light=bpy.data.lights.new(name,'AREA');light.energy=energy;light.shape='DISK';light.size=size;light.color=(1,.88,.74)
 ob=O.new(name,light);col.objects.link(ob);xyz(ob,x,y,z)
