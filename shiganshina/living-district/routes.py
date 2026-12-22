# Remove the five stationary cart meshes from the old prop batch.
cartpoints=[(-28,-260),(-50,-150),(64,-209.6),(-6,-213),(198,-200)]
def oncart(f):
 x,y,z=f.calc_center_median()
 return any((x-a)**2+(y-b)**2<3.87**2 for a,b in cartpoints)
prune(O['Props'],oncart)
NORTH=pi*.5
wagon(2,2.54,-297,-NORTH-.022,1)
wagon(3,3.03,-266,-NORTH+.052,2)
wagon(3,-4.5,-244,NORTH+.208,4)
wagon(4,-12,-183,pi-.079,5)
wagon(6,225.5,-204,NORTH,3)
group('16  |  River hands')
for i,o in enumerate(boats[:6]):
 p=person([2,7,9,12,10,4][i],.04,helm=True)
 # The helmsman stands to port of the tiller.
 man=surf(p.finish('Helm %02d'%i));man.parent=o
 xyz(man,-.393,4.33,.921,-1.24)
 man.scale=(.976,)*3
 drive(man,'rotation_euler',1,'.031*sin(frame*.092+%d)'%i)
group('17  |  Foot traffic')
people={}
count=0
soles={}
contact_records=[]
def pavement(xx,s,bridge):
 if bridge:
  u=(xx-206.2)/17.6
  h=np.sin(np.linspace(0,pi,33))**1.5+.02
  return np.interp(u,np.linspace(0,1,33),h,left=0,right=0)
 return .0035 if s in (0,7) else 0.
def walking_feet(o):
 blocks=o.data.shape_keys.key_blocks
 # Sample the same linearly interpolated shape keys as the Blender mesh.
 v=np.zeros((len(blocks),len(o.data.vertices),3),np.float32)
 for key,target in zip(blocks,v):key.data.foreach_get('co',target.ravel())
 return v[:,np.min(v[:,:,2],axis=0)<.222,:]

def walk(s,id,x,y,ang,scale=1,bridge=False):
 global count
 a=starts[s];b=a+lengths[s]-1
 period=[24,27,25,28,23,26,25,28,26,25,27,24,25,26,27,24][id]
 if id not in people:
  phase=.1713*id
  o=surf(person(id,phase).finish('Citizen %02d'%id))
  absolute(o,(person(id,phase+n/18).v for n in range(1,19)),period)
  people[id]=o;soles[id]=walking_feet(o)
 else:o=clone(people[id],'Citizen %02d | %03d'%(id,count))
 count+=1
 o.scale=(scale,)*3;o.rotation_euler.z=ang
 def waypoint(f):
  t=(f-a)*scale*1.305/period
  xx=x+t*cos(ang);yy=y+t*sin(ang)
  w=18*((f-1)%period)/period
  v=soles[id];ii=int(w)
  points=scale*(v[ii]*(1-(w-ii))+v[ii+1]*(w-ii))
  z=pavement(xx+cos(ang)*points[:,0]-sin(ang)*points[:,1],s,bridge)
  zz=.0015+float(np.max(z-points[:,2]))
  assert (yy<0 and math.hypot(xx,yy)<325) or (0<yy<295 and abs(xx)<325),(s,id,xx,yy)
  return (f,(xx,yy,zz))
 path=[waypoint(f) for f in range(a,b+1)]
 move(o,path)
 o['take']=s;o['bridge']=bridge
 mark(o,a,b)
# Outbound traffic stays on the city side of the gate.
for i,x,y,d in [(13,-.74,-320,1),(4,.25,-319,1),(6,-2.75,-297,-1),(1,-1.7,-297.3,-1),(12,1,-303,1),(14,2,-286,-1),(0,-.6,-276,1),(2,-1.8,-272,1)]:
 walk(2,i,x,y,NORTH*d,1-.02*(i%4))
for i,x,y,angle in [(0,-.87,-287,.052),(3,.04,-286.5,.056),(5,-2.83,-269,pi+.013),(1,1.47,-260,pi+.042),(14,5.97,-295,.018),(6,-.43,-265,.171),(8,-2,-249,.221),(10,-3,-249,.221),(15,-7,-242,.315),(12,-8,-235,.291),(11,-9.5,-224,.29)]:
 walk(3,i,x,y,NORTH+angle,1.035 if i%2==0 else .967)
# Market perimeter on four sides
for j in range(14):
 walk(4,(3*j+5)%16,-2.95+(j%3)*1.58,-187+j*3.37,NORTH if j%3!=1 else -NORTH,.95+.021*(j%5))
for j in range(12):
 walk(4,(7*j+2)%16,-54+3.36*j,-139-(j%2)*2.9,0 if j%2==0 else pi,.943+.033*(j%4))
for j in range(10):
 walk(4,(7*j+1)%16,-50+3.85*j,-190-(j%2)*1.9,.041,.958+.03*(j%4))
for j in range(8):
 walk(4,(5*j+4)%16,-46-(j%2)*2.8,-183+j*3.82,NORTH if j%2 else -NORTH,.962+.026*(j%4))
# Fischergasse
for i,x,off,d in [(8,62,1.32,1),(0,62.65,.45,1),(2,76,-1.94,-1),(13,81.3,-1.94,-1),(11,93,-2.02,-1),(9,84,1.5,1),(15,104,.96,1),(14,112,-1.41,-1),(1,127,-.47,-1),(7,128,-1.53,-1),(6,147,.75,1)]:
 walk(5,i,x,-203-.16*(x-45)+off,atan2(-.16,1)+(pi if d<0 else 0),.964 if i%2 else 1.025)
for j in range(22):
 idx=j%4
 x=[202.6,205.61,223.48,227.5][idx]
 y=-219+10.47*(j//4)+2.1*idx
 walk(6,(j*7+9)%16,x,y,NORTH if idx%2 else -NORTH,.967+.016*(j%4))
for j in range(6):
 walk(6,(j*9+5)%16,201+j*1.82 if j%2 else 228-j*2,-159.26 if j%2 else -156.8,0 if j%2 else pi,1,True)
for s in (0,7):
 for j in range(32):
  walk(s,(j*9+6)%16,(-1)**j*(1.95+(j%3)*.88),18+7.71*j,NORTH*(-1)**j,.987+.026*(j%3))
print('Pedestrians',count,'walking instances',len(people),'gaits',flush=True)
