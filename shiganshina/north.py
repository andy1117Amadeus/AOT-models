# Extend straight flanks by one unbroken span of the supplied northern wall.
group('07  |  Northern district  •  Wall Maria')
D=300.
def coords(me):
 v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);return v.reshape(-1,3)
def update(me,p):
 me.vertices.foreach_set('co',np.ascontiguousarray(p,dtype=np.float32).ravel());me.update()
def part(me,ids,name):
 # Keep the material indices, weather attributes and hand-scaled tile UVs.
 data=bpy.data.meshes.new(name)
 ps=[me.polygons[i] for i in ids]
 vs=sorted(set(i for f in ps for i in f.vertices))
 re={v:i for i,v in enumerate(vs)}
 data.from_pydata([me.vertices[i].co[:] for i in vs],[],[[re[v] for v in f.vertices] for f in ps])
 used=sorted(set(f.material_index for f in ps))
 for i in used:data.materials.append(me.materials[i])
 data.polygons.foreach_set('material_index',np.array([used.index(f.material_index) for f in ps],dtype=np.int32))
 for key in ['Quarry','Patina']:
  src=me.attributes[key].data;new=data.attributes.new(key,'FLOAT','FACE')
  new.data.foreach_set('value',np.array([src[i].value for i in ids],np.float32))
 uv=me.uv_layers['Runoff'].data;lay=data.uv_layers.new(name='Runoff')
 lay.data.foreach_set('uv',np.array([uv[i].uv[:] for p in ps for i in p.loop_indices],np.float32).ravel())
 data.update()
 return data
def instance(me,name,x,y,a=0,scale=(1,1,1),z=0):
 ob=O.new(name,me);col.objects.link(ob);ob.location=(x,y,z);ob.rotation_euler.z=a;ob.scale=scale;return ob
p=coords(wall);first=np.where(p[:,0]>500)[0].min()
assert p[:first,1].max()<.12 and p[first:,1].min()>-8
section=part(wall,[f.index for f in wall.polygons if f.center.x>600.1],'Maria | 300m return')
v=coords(section);print('wall span',v.min(0),v.max(0),flush=True);v[:,0]-=600;update(section,v)
p[first:,1]+=D;update(wall,p)
for tag in ('Maria | winding tower','Interior plains | winding tower','Northern lock','North | main rail bed','North | garrison guns'):
 O[tag].location.y=D
for side in (-1,1):
 instance(section,'West flank' if side<0 else 'East flank',side*330,0 if side<0 else D,-side*pi/2)
 for j in range(9):instance(section,'Maria | beyond the district',900+j*D if side>0 else -1200-j*D,D)
 k=Kit();k.frame(330*side,0,pi/2)
 for yy in (-1,1):k.box(150,yy,50.102,300,.115,.14,iron)
 for i in range(200):k.box(i*1.5+.75,0,50.04,.24,2.92,.082,walnut)
 k.finish('Flank rails  |  '+str(side))
 for j in range(13):
  x=j*22+12
  k=battery(0,False,1,j);ob=k.finish('Flank gun  |  '+str(side)+' • '+str(j+1))
  ob.location=(330*side,x,0);ob.rotation_euler.z=side*pi/2
# Cut the channel through the northern grass plane. Bank lips hide the sloped edges.
terrain=O['Terrain'].data
v=coords(terrain);X,Y,Z=v.T;rr=np.hypot(X,Y)
inside=(abs(X)<332)&(Y>=-1)&(Y<D+4)
Z[inside]=-.21
Z[(Y>=-1)&(Y<D+950)&(abs(X-215)<12)]=-4.8
# Close the southern ravine where the original canal plane ends.
for y in np.unique(Y[Y<-1410]):
 ix=np.where(Y==y)[0]
 if len(ix)<6:continue
 side=ix[abs(X[ix]-215)>180]
 if len(side)<2:continue
 ids=ix[abs(X[ix]-215)<180]
 Z[ids]=np.maximum(Z[ids],np.interp(X[ids],X[side],Z[side])-min(9.,max(0.,(y+1720)*.029)))

# Lift the distant ridge, preserving the near farmland.
t=np.clip((rr-3400)/3400,0,1)
Z+=t*(385+142*np.sin(X*.002+Y*.0007)+102*np.cos(Y*.0036+X*.002)+46*np.sin(Y*.0085-X*.005)+24*np.cos(X*.022+Y*.012))
update(terrain,v)
canal=O['Canal'].data;v=coords(canal)
v[v[:,1]>100,1]=D+955;update(canal,v)
k=Kit();pave=M['Setts  /  Worn street']
for a,b in [(-325.64,208),(222,325.64)]:
 k.box((a+b)/2,145.5,-.36,b-a,300.22,.727,pave)
k.box(0,D,0,10,10.4,.014,pave)
for x,s in ((208,-1),(222,1)):
 k.box(x+s*.45,155,-2.44,.91,290.1,5.11,ash)
 k.box(x+s*.26,155,.221,.68,290.02,.208,lime)
 k.box(x+s*3.3,D+475,-2.68,6.63,950.3,5.3,ash)
 for i in range(59):
  y=12+i*4.8
  k.box(x+s*.11,y,-1.25,.5,.43,2.84,lime)
  k.pole(x+s*.29,y,.32,.78,.15,iron)
k.finish('Stone quays  |  north reach')
for j,y in enumerate((29,113,201,271,378,512)):
 obj=O['Canal gantry  |  118']
 instance(obj.data,'North reach  |  overhead walk',0,y+118)
for j,y in enumerate((65,156,242)):
 k=Kit();k.frame(215,y)
 for i in range(-17,18):
  z=1.27*(1-(i/18)**2)
  k.box(i*.45,0,z-.21,.458,6.6,.52,ash)
  for side in (-1,1):
   k.box(i*.45,3.14*side,z+.45,.46,.41,1.07,lime)
   k.box(i*.45,3.14*side,z+1.06,.466,.55,.16,cream)
 for x in (-7.57,7.57):
  for s in (-1,1):
   k.box(x,3.1*s,-.41,1.08,1.03,4.01,ash)
   k.box(x,3.1*s,1.71,1.27,1.24,.34,lime)
 k.finish('North reach  |  footbridge '+str(j+1))
for i,y in enumerate((10,50,84,132,181,218,255,284)):
 ob=O['Lighter  %02d'%(1+i%6)]
 instance(ob.data,'North reach  |  grain boats',0,y-sum(b[1] for b in ob.bound_box)/8)
# Reuse mid-detail houses. Each parcel begins after the previous chimney cap.
group('08  |  North wards  •  linked townhouses')
me=O['Houses street'].data
p=coords(me)
fstart=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_start',fstart)
vi=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',vi)
starts=np.minimum.reduceat(vi,fstart)
jump=np.where((p[:-1,2]>6.2)&(abs(p[1:,2]-.05)<.0002))[0]+1
edges=sorted({0,len(me.polygons)}|{int(f) for f in np.where(np.isin(starts,jump))[0] if me.materials[me.polygons[f].material_index].name.startswith("Door  /") and me.polygons[f].normal.z<-.99})
print('parcels',len(edges),flush=True)
library=[]
for i,(a,b) in enumerate(zip(edges,edges[1:])):
 if not (540<b-a<5400):continue
 lo=starts[a];hi=starts[b] if b<len(starts) else len(p)
 sub=p[lo:hi]
 if len(sub)<800:continue
 if np.ptp(sub[:,:2],axis=0).max()>24 or sub[:,2].max()>23:continue
 # Determine the front by the door slab orientation.
 door=next((f for f in range(a,min(b,a+1200)) if me.materials[me.polygons[f].material_index].name.startswith('Door  /') and me.polygons[f].area>1.9),None)
 if door==None:continue
 poly=me.polygons[door];normal=poly.normal.xy.normalized()
 if normal.length<.9:continue
 if (poly.center.xy-V(sub[:,:2].mean(0))).dot(normal)<0:normal.negate()
 phi=atan2(normal.x,-normal.y);rot=np.array([[cos(phi),-sin(phi)],[sin(phi),cos(phi)]])
 xy=sub[:,:2]@rot;w,d=np.ptp(xy,axis=0)
 if not(6<w<15.5 and 8<d<18.9 and .44<w/d<1.38):continue
 if (poly.center.xy.dot(normal)*-1-xy[:,1].min())>1.1:continue
 house=part(me,range(a,b),'Burgher house  %02d'%len(library))
 v=coords(house);v[:,:2]=v[:,:2]@rot-(xy.min(0)+xy.max(0))*.5;update(house,v)
 library.append((house,w,d))
 if len(library)>=48:break
print('house types',len(library),flush=True)
assert len(library)>5

def row(x,y,L,depth,ang,street):
 # Local -Y points into the street. Setbacks leave a mews between paired rows.
 count=max(2,round(L/R.uniform(8.6,11.7)))
 lots=np.array([R.uniform(.84,1.11) for _ in range(count)])
 lots*=L/sum(lots);u=-L*.5
 prev=None
 for idx,w in enumerate(lots):
  d=depth*R.uniform(.8,.98)
  pool=sorted(library,key=lambda t:abs(w-t[1])+abs(d-t[2])+(7 if prev==t[0] else 0))
  mesh,W,H=R.choice(pool[:7]);prev=mesh
  xx=u+w/2;yy=d/2+R.uniform(0,.18)
  instance(mesh,street+' | %02d'%(idx+1),x+cos(ang)*xx-sin(ang)*yy,y+sin(ang)*xx+cos(ang)*yy,ang,((w+.045)/W,d/H,R.uniform(.93,1.045)))
  u+=w
 return count
total=0;trees=[]
avenues=[(-316,-253),(-245,-197),(-187,-115),(-107,-60),(-52,-10),(10,56),(64,126),(135,195),(233,271),(280,316)]
crossings=[(4,29),(35,60),(71,103),(111,149),(163,196),(204,236),(249,285)]
for i,(l,r) in enumerate(avenues):
 for j,(a,b) in enumerate(crossings):
  if i in (4,5) and j==3:continue
  mid=(l+r)/2;cy=(a+b)/2;st='Block %02d.%d'%(i+1,j+1)
  if i in (4,5,8,9) or ((i+j)%4==2 and r-l<50):
   # Split large parcels into two long rows and a private garden.
   dep=min(16.2,(r-l)/2-1)
   total+=row(l,cy,b-a,dep,-pi/2,st+' W')
   total+=row(r,cy,b-a,dep,pi/2,st+' E')
   for yy in (a+4,cy+2,b-4):trees.append((mid,yy,R.uniform(.6,1.21)))
  else:
   dep=min((b-a)/2-.36,16.4)
   total+=row(mid,a,r-l,dep,0,st+' S')
   total+=row(mid,b,r-l,dep,pi,st+' N')
   if b-a>=30:
    for xx in np.arange(l+6,r-4,13):trees.append((xx,cy,R.uniform(.75,1.15)))
print('New houses',total,flush=True)
group('09  |  Processional way  •  parade ground')
for y in range(9,284,10):
 if min(abs(y-z) for z in (32,65,107,156,200,242))<4:continue
 for x in (-7,7,201,229):
  trees.append((x,y,R.uniform(.62,.95)))
for x in range(-305,316,13):
 if abs(x-215)>18 and abs(x)>16:trees.append((x,291,R.uniform(.71,1)))
for x in (-46,48):
 for y in range(116,150,8):trees.append((x,y,.82))
grove('Boulevard  |  gardens and parade lindens',trees)
k=Kit();k.frame(0,131)
for z,r,h,m in [(0,10,.3,ash),(.3,9,.3,lime),(.6,8,.29,cream),(.89,5,.6,ash),(1.49,4.6,.53,lime),(2.02,3.65,3.6,cream),(5.62,4.22,.65,ash),(6.27,3.47,.47,lime)]:
 k.pole(0,0,z,z+h,r,m,8,phase=pi/8)
k.pole(0,0,6.74,29,2.62,cream,4,1.35,pi/4)
k.pole(0,0,29,31.72,1.36,bronze,4,.04,pi/4)
for x in (-4.1,4.1):
 for y in (-4.1,4.1):finial(k,x,y,.84,1.14)
k.finish('Parade square  |  memorial')
# Shelter belts outside the walls follow contour lines and the field boundaries.
group('10  |  Farmland  •  shelter belts')
treeobs=[];p=coords(terrain)
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
def plant(x,y,r):
 if (y<0 and x*x+y*y<378**2) or (y>=0 and y<326 and abs(x)<360) or abs(x-215)<16 or abs(x)<12 or abs(y-D)<11 or abs(y-40)<6 or abs(y+361)<5:return
 hit,point,_,_=O['Terrain'].ray_cast((x,y,110),(0,0,-1))
 if hit:treeobs.append((x,y,r,point.z))
for i in range(134):
 x,y=R.uniform(-920,920),R.uniform(-840,1000)
 if abs(x)<350 and -340<y<340:continue
 for j in range(R.randrange(5,17)):plant(x+R.gauss(0,13),y+R.gauss(0,10),R.uniform(.51,1.23))
for n in range(-8,9):
 for j in range(-46,68):
  u=n*95+R.gauss(0,1.76);v=8*j+R.gauss(0,2)
  u-=28.5*sin(v/230)
  if sin(j*.12+n*2.3)<-.14 or R.random()<.26:continue
  x=.9703*u-.24192*v;y=.24192*u+.9703*v
  plant(x,y,R.uniform(.27,.84))
grove('Meadows  |  field edges',[(x,y,r) for x,y,r,z in treeobs])
forest=O['Meadows  |  field edges'].data
for i,t in enumerate(treeobs):forest.vertices[i].co.z=t[3]-.11
forest.update()
print('extra trees',len(treeobs),flush=True)
