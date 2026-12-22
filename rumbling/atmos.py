import mathutils
from mathutils import Matrix as Mat
def surface(name,c,rough=.68):
 m=D.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1.)
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough
 return m
def node(tree,kind,pos):
 a=tree.nodes.new('ShaderNode'+kind);a.location=pos;return a
def mathnode(tree,op,A,B,pos):
 a=node(tree,'Math',pos);a.operation=op
 for i,q in enumerate([A,B]):
  if type(q) in [float,int]:a.inputs[i].default_value=q
  else:tree.links.new(q,a.inputs[i])
 return a.outputs[0]
def ramp(tree,coords,points,pos):
 a=node(tree,'ValToRGB',pos);t=a.color_ramp
 for j,(q,c) in enumerate(points):
  p=t.elements[j] if j<2 else t.elements.new(q);p.position=q;p.color=(*c,1)
 tree.links.new(coords,a.inputs[0]);return a.outputs[0]
def horizon(under=False):
 world.use_nodes=True;n=world.node_tree;n.nodes.clear()
 L=n.links.new
 tc=node(n,'TexCoord',(-950,0));sep=node(n,'SeparateXYZ',(-740,0));L(tc.outputs['Normal'],sep.inputs[0])
 z=mathnode(n,'MULTIPLY_ADD' if False else 'MULTIPLY',sep.outputs[2],-1.,(-510,0))
 alt=mathnode(n,'ADD',z,.22,(-340,0))
 colors=[(.0,(.081,.035,.092)),(.24,(.196,.079,.113)),(.77,(.64,.244,.13))] if under else [(.03,(.369,.14,.147)),(.21,(2.01,.619,.311)),(.29,(1.141,.446,.33)),(.42,(.272,.214,.382)),(.64,(.065,.089,.233)),(1.,(.037,.046,.142))]
 sky=ramp(n,alt,colors,(-132,0))
 a=node(n,'VectorMath',(-709,460));a.operation='MULTIPLY';a.inputs[1].default_value=(1,1,2.74);L(tc.outputs['Normal'],a.inputs[0])
 q=node(n,'TexNoise',(-461,460));q.inputs['Scale'].default_value=3.61;q.inputs['Detail'].default_value=7.8;q.inputs['Roughness'].default_value=.68;q.inputs['Distortion'].default_value=.24;L(a.outputs[0],q.inputs[0])
 clouds=ramp(n,q.outputs[0],[(.29,(.219,.121,.212)),(.401,(.528,.289,.299)),(.475,(1,1,1)),(.549,(.452,.416,.688)),(.64,(.149,.178,.38))],(-177,490))
 mx=node(n,'MixRGB',(189,133));mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.88 if not under else .31;L(sky,mx.inputs[1]);L(clouds,mx.inputs[2])
 lightpath=node(n,'LightPath',(173,-332));g=mathnode(n,'ADD',lightpath.outputs['Is Camera Ray'],.235,(437,-177))
 bg=node(n,'Background',(932,91));L(mx.outputs[0],bg.inputs[0]);L(g,bg.inputs[1]);L(bg.outputs[0],node(n,'OutputWorld',(1130,0)).inputs[0])
 if not under:
  x=mathnode(n,'ADD',sep.outputs[0],.5,(-208,-629))
  band=ramp(n,x,[(.01,(.052,.084,.316)),(.18,(.11,.103,.297)),(.43,(.56,.261,.414)),(.74,(1.21,.476,.33)),(.967,(2.96,1.06,.216))],(0,-610))
  tint=node(n,'MixRGB',(410,304));tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.97;L(mx.outputs[0],tint.inputs[1]);L(band,tint.inputs[2])
  dp=node(n,'VectorMath',(-574,-820));dp.operation='DOT_PRODUCT';dp.inputs[1].default_value=V((.49,-1,-.07)).normalized();L(tc.outputs['Normal'],dp.inputs[0])
  h=mathnode(n,'MAXIMUM',dp.outputs['Value'],0.,(-268,-822))
  h=mathnode(n,'POWER',h,81.,(-65,-812))
  sunwash=node(n,'MixRGB',(693,402));sunwash.blend_type='ADD';sunwash.inputs[2].default_value=(3.22,1.6,.16,1);L(h,sunwash.inputs[0]);L(tint.outputs[0],sunwash.inputs[1]);L(sunwash.outputs[0],bg.inputs[0])
def vapor(name,tint,strength):
 m=D.materials.new(name);m.use_nodes=True;n=m.node_tree;n.nodes.clear();L=n.links.new
 tc=node(n,'TexCoord',(-1264,0));dist=node(n,'VectorMath',(-963,0));dist.operation='DISTANCE';L(tc.outputs[0],dist.inputs[0]);dist.inputs[1].default_value=(.5,.5,.5)
 q=node(n,'TexNoise',(-986,400));L(tc.outputs[0],q.inputs[0]);q.inputs['Scale'].default_value=4.82;q.inputs['Detail'].default_value=5;q.inputs['Roughness'].default_value=.714;q.inputs['Distortion'].default_value=.53
 z=mathnode(n,'MULTIPLY',dist.outputs['Value'],1.17,(-711,0))
 g=mathnode(n,'SUBTRACT',q.outputs[0],z,(-493,298))
 g=mathnode(n,'MAXIMUM',g,.0,(-303,200))
 g=mathnode(n,'MULTIPLY',g,strength,(-83,200))
 v=node(n,'VolumePrincipled',(162,169));v.inputs['Color'].default_value=(*tint,1);L(g,v.inputs['Density'])
 v.inputs['Anisotropy'].default_value=.126
 L(v.outputs[0],node(n,'OutputMaterial',(499,169)).inputs[1]);return m
mist=vapor('Condensation • pearl',(.916,.947,1),.369)
smoke=vapor('Coal smoke',(.146,.128,.171),.92)
spray=vapor('Gun smoke',(.725,.647,.629),.53)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=12)
proto=bpy.context.object;blank=proto.data;bpy.data.objects.remove(proto,do_unlink=True)
fogshapes={}
def cloud(c,p,scale,mat):
 if mat not in fogshapes:
  me=blank.copy();me.materials.append(mat);fogshapes[mat]=me
 o=obj(mat.name,fogshapes[mat],c);o.location=p;o.scale=scale;o.rotation_euler.z=U(-.4,.4);return o
exec((wd/'water.py').read_text(encoding='utf-8-sig'))
def instance(c,master,p,s=1,rot=None):
 a=obj('Formation',None,c);a.location=p;a.scale=(s,s,s)
 for src in master.objects:
  b=obj(src.name,src.data,c);b.parent=a;b.matrix_basis=src.matrix_basis.copy()
 if rot is not None:a.rotation_euler=rot
 return a
# Separate linked collections for each approval frame
line=group('06  |  Arrival • white steam')
for j in range(-8,9):
 x=j*24.;y=112+U(-4,8)
 instance(line,wall,(x,y,-7+U(-2,2)),U(.93,1.054),(0,0,U(-.124,.124)))
 for k in range(5):
  cloud(line,(x+U(-17,17),y-17+U(-8,7),U(.3,3.41)),(U(8,20),U(9,16),U(7,13)),mist)
 if j%2==0:cloud(line,(x+7,y-4,17),(8,7,16),mist)
 cloud(line,(x+U(-14,11),y+20,U(9,16)),(26,17,U(18,34)),mist)
fleet=group('07  |  Battleships • broadside')
from forms import navy
navy()
a=lib['dreadnought'];me=D.meshes.new('Dreadnought')
v,ix=np.unique(a[:,:3],axis=0,return_inverse=True)
me.from_pydata(v.tolist(),[],ix.reshape(-1,3).tolist());me.update();colors,ids=np.unique(a[::3,6:],axis=0,return_inverse=True)
for c in colors:me.materials.append(material(c))
me.polygons.foreach_set('material_index',ids.astype('i').ravel());me.validate()
for j in range(-1,4):
 x=j*136;y=34*j
 o=obj('Battleship %d'%j,me,fleet);o.location=(x,y,-1);o.rotation_euler.z=pi
 for k in range(13):cloud(fleet,(x+2-5.6*k,y+2.06*k,23+2.42*k),(5+k*.91,4+.48*k,6+.27*k),smoke)
 for k in [24,35,-26,-37]:
  cloud(fleet,(x+k,y-19,11),(7,8,6),spray)
  cloud(fleet,(x+k,y-27,13),(10,10,7),spray)
  l=D.lights.new('Muzzle','POINT');l.energy=2185;l.color=(1,.256,.067);l.shadow_soft_size=1.71
  o=obj('Muzzle flash',l,fleet);o.location=(x+k,y-18,10)
swim=group('03  |  Passage • reference 02.20')
for j in range(5):
 # rotate into horizontal streamlined position, head leads toward screen left
 a=instance(swim,wall,(25+39*(j%2)-11*j,j*29,-23-13*j),1.0,(pi/2,0,-pi/2))
traces=Shape('Shell trails')
for k in range(13):
 x=U(-67,59);y=U(-24,84)
 traces.bar((x,y,3),(x+52,y,-96),U(.048,.22),'d8daff',6)
 for j in range(16):
  z=-U(4,88)
  traces.egg((x-.526*z+U(-.45,.45),y+.25,z),(U(.08,.33),.27,U(.23,.64)),'b9bfef',k=6)
tr=complete(traces,swim)
for m in tr.data.materials:
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(.38,.4,.61,1);p.inputs['Emission Strength'].default_value=1.22
for j in range(9):
 cloud(swim,(U(21,41),U(7,28),U(-48,-20)),(6,7,10),mist)



grand=group('11  |  The Rumbling • silhouette and scale')
instance(grand,found,(0,325,1.0))
for j in range(-7,8):
 instance(grand,wall,(j*24.+12,181+U(-6,6),-7.),U(.92,1.02),(0,0,.11*sin(j*4)))
 cloud(grand,(j*24.,163.,26.),(27,23,37),mist)
for s in [-1,1]:
 for j in range(5):
  cloud(grand,(s*(94+U(9,96)),233+24*j,U(42,116)),(U(42,84),U(36,56),U(21,39)),mist)


distance=vapor('Distant cloud • half light',(.78,.81,.89),.172)
for j in range(-3,4):
 cloud(grand,(j*47,437,73+U(-22,25)),(93,43,75),distance)
for j in range(6):
 cloud(grand,(U(-101,101),347,U(76,144)),(68,46,31),distance)
for j in range(-7,8):
 cloud(grand,(j*29,172+U(-18,20),U(31,55)),(42,23,23),distance)

