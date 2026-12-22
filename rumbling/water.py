# Directional gravity waves. All parameters in metres and seconds.
def sea_data(mode,seconds=0):
 if mode=='Basin':
  x=np.linspace(-620,620,1000)
  y=np.r_[np.linspace(-38,660,852),np.geomspace(661,50000,260)]
 else:
  x=np.r_[np.linspace(-500,-148,61),np.linspace(-147,236,1201),np.linspace(238,695,57)]
  y=np.r_[np.r_[np.linspace(-805,-171,159),np.linspace(-170,189,1056)],np.geomspace(190,38000,225)]
 X,Y=np.meshgrid(x.astype('f'),y.astype('f'));X*=np.maximum(1,Y*.00271)
 sea_factor=np.clip((Y-319)*.012,0,1) if mode=='Basin' else 1.
 Z=np.zeros_like(X)-1.;dx=np.zeros_like(X);dy=dx.copy();F=dx.copy()
 rand=random.Random(154)
 for length,amp,angle in [(51,.419,.46),(29,.247,-.215),(18,.203,.117),(12.2,.144,.61),(8.13,.111,-.51),(5.37,.083,.381),(3.91,.061,-.72),(2.53,.046,.037),(1.71,.031,.17)]:
  k=tau/length;s=sin(angle);c=cos(angle)
  phase=k*(X*s+Y*c)-sqrt(9.81*k)*seconds+rand.random()*tau+.523*np.sin(X*.086+Y*.061)
  a=amp*(.25+.75*sea_factor if length>6 else .66+.34*sea_factor)
  Z+=a*np.sin(phase);dx+=a*s*np.cos(phase)*.54;dy+=a*c*np.cos(phase)*.54
  F+=np.sin(phase)*k*a
 turbulence=np.zeros_like(X)
 if mode=='Fleet':
  for j in range(0,3):
   x=X-j*136;y=Y-j*34
   h=np.abs(y)-(7.5-3.62*np.clip((np.abs(x)-33)/21,0,1)**1.65)
   gate=np.clip((56-np.abs(x))*.21,0,1)
   turbulence+=np.exp(-np.abs(h)*.38)*gate
   a=np.maximum(0,x+53);d=np.abs(y)-.226*a-1.7
   ship=np.exp(-np.abs(d)*.28)*np.exp(-a*.019)*(x>-53)
   turbulence+=ship
   Z+=.69*ship+.59*np.sin(h*1.64+seconds*1.4)*np.exp(-np.abs(h)*.079)*gate
 if mode=='Line':
  for j in range(-5,6):
   d=np.sqrt((X-j*24.)**2+(Y-110.)**2)
   perturb=np.exp(-.043*d)
   Z+=1.15*np.sin(d*.64+1.21*j-2.34*seconds)*perturb
   turbulence+=perturb*np.clip((30-d)*.053,0,1)
  front=Y-80+np.sin(X*.236)*2.63+np.cos(X*.044)*3
  Z+=np.exp(-np.abs(front)*.28)*1.96
  turbulence+=np.exp(-np.abs(front)*.19)
 if mode=='Basin':
  turbulence+=np.exp(-np.abs(Y-604)*.18)*.34*np.clip((np.abs(X)-54)*.12,0,1)
  for j in (-1,1):turbulence+=np.exp(-np.abs(X-15*j)*.21)*np.exp(-np.abs(Y-40)*.09)*.12
 Z+=.132*turbulence*(np.sin(X*2.643+Y*3.2)+np.cos(Y*2.53+X*.96))
 co=np.stack([X+dx,Y+dy,Z],-1).astype('f')
 return co,np.clip(.55*F+turbulence*(.71+.173*np.sin(X*1.971+Y*.61)+.126*np.cos(Y*3.1+X*.462)),0.,1.).astype('f')
def watermat():
 mat=surface('Sea | pearl crests and twilight',(.037,.069,.168),.272)
 nt=mat.node_tree;p=nt.nodes.get('Principled BSDF');L=nt.links.new
 p.location=(315,45);nt.nodes.get('Material Output').location=(606,60)
 p.inputs['Specular IOR Level'].default_value=.39;p.inputs['IOR'].default_value=1.337
 tc=node(nt,'TexCoord',(-1170,0));v=node(nt,'VectorMath',(-912,0));v.operation='MULTIPLY';v.inputs[1].default_value=(.57,2.561,1.1);L(tc.outputs['Object'],v.inputs[0])
 q=node(nt,'TexNoise',(-705,0));q.inputs['Scale'].default_value=1.036;q.inputs['Detail'].default_value=6.7;q.inputs['Roughness'].default_value=.625;L(v.outputs[0],q.inputs[0])
 attr=node(nt,'Attribute',(-969,389));attr.attribute_name='Wash'
 a=mathnode(nt,'ADD',attr.outputs['Fac'],q.outputs['Fac'],(-442,417))
 col=ramp(nt,a,[(.216,(.015,.028,.088)),(.561,(.079,.097,.211)),(.766,(.084,.109,.21)),(.864,(.234,.247,.349)),(.94,(.77,.773,.871))],(-142,352))
 L(col,p.inputs['Base Color'])
 rough=ramp(nt,a,[(.451,(.19,)*3),(.74,(.275,)*3),(.982,(.56,)*3)],(-165,670));L(rough,p.inputs['Roughness'])
 b=node(nt,'Bump',(-141,-31));L(q.outputs[0],b.inputs['Height']);b.inputs['Strength'].default_value=.505;b.inputs['Distance'].default_value=.064;L(b.outputs[0],p.inputs['Normal'])
 return mat
wet=watermat()
sea=group('05  |  Basin • sheltered chop')
sealine=group('09  |  Wake • landfall')
seafleet=group('10  |  Wake • flotilla')
for mode,col in [('Basin',sea),('Line',sealine),('Fleet',seafleet)]:
 if 'save' not in args and not any(q in args for q in {'Basin':['basin','street','port'],'Line':['arrival','scale'],'Fleet':['broadside','breakers']}[mode]):continue
 co,foam=sea_data(mode,1.27);y,x=foam.shape
 i=np.arange(foam.size).reshape(y,x)[:-1,:-1]
 f=np.stack([i,i+1,i+1+x,i+x],-1).reshape(-1,4).astype('i')
 m=D.meshes.new('Swell • '+mode);m.vertices.add(foam.size);m.vertices.foreach_set('co',co.ravel());m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'));m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));m.update(calc_edges=True)
 m.attributes.new('Wash','FLOAT','POINT').data.foreach_set('value',foam.ravel());m.materials.append(wet);obj(mode,m,col)
