# Stylized sculpt. Front is negative Y, X points screen right.
ink=pigment('Sumi edge','211827',.86)
blue=pigment('Facial mask','403953',.87)
plane=pigment('Nasal plane','e8be93',.85)
half=pigment('Ochre half-tone','aa7667',.83)
lip=pigment('Gum','74272b',.71)
warm=pigment('Flesh glint','df7051',.72)
rimskin=pigment('Fascial ridge','cb8b75',.71)
def shape(z,knots):
 return np.interp(z,[k[0] for k in knots],[k[1] for k in knots])
def gauss(x):return np.exp(-x*x)
def cap(z):return shape(z,[(-3.24,.24),(-3.13,.796),(-2.83,1.225),(-2.26,1.591),(-1.44,1.91),(-.72,2.136),(.15,2.31),(1.23,2.389),(2.09,2.24),(2.74,1.914),(3.13,1.44),(3.47,.72),(3.55,.05)])
def surface(x,z):
 w=cap(z);a=np.abs(x)
 y=shape(z,[(-3.24,-1.81),(-3,-2.11),(-2.1,-2.28),(-1.5,-2.21),(-.62,-2.134),(.44,-2.1),(1.36,-2.14),(2.37,-1.99),(3.55,-.44)])
 y=y+(1-(1-np.minimum(1,a/w)**2)**.53)*np.minimum(w,2.1)
 y-=.71*gauss(a/.258)*gauss((z+.61)/1.037)
 y-=.243*gauss((z+1.39)/.33)*gauss(a/.56)
 y+=.346*gauss((a-1.18)/.64)*gauss((z-.48)/.43)
 y-=.193*gauss((a-1.29)/.74)*gauss((z+.214)/.32)
 y-=.198*gauss((z-.54-.34*a)/.25)
 y-=.134*gauss((z+1.03-.43*a)/.54)
 return y
def line2(path,r,m,s):
 a=smooth(path,7);x,z=a.T;w=np.interp(np.linspace(0,1,len(x)),np.linspace(0,1,len(r)),r)
 cord(list(zip(x*s,surface(x,z)-.03,z)),w,m,8,steps=1)
def mask():
 start('Eren | carved frontal mask')
 z=np.linspace(-3.24,3.55,264)[:,None]
 phi=np.arange(416)[None,:]*tau/416
 x=cap(z)*np.sin(phi)
 y=np.where(np.cos(phi)>0,surface(x,z),surface(cap(z),z)-np.cos(phi)*np.minimum(2.37,cap(z)))
 v=np.stack(np.broadcast_arrays(x,y,z),axis=-1)
 grid(v,plane)
 o=end();me=o.data
 a=np.abs(x[:-1]);h=z[:-1]
 m=np.zeros(a.shape,dtype='i')
 def paint(cond,c):
  if c.name not in me.materials:me.materials.append(c)
  m[cond]=me.materials.find(c.name)
 edge=shape(a,[(0,.11),(.15,.171),(.33,.09),(.5,-.19),(.81,-.064),(1.13,-.284),(1.45,-.336),(1.7,-.16),(2.2,.223)])
 paint((h>edge)|(a>1.77+.08*h),blue)
 paint((h>edge+.16)&(h<1.2+.23*a)&(a>.42)&(a<1.86),ink)
 paint((h>1.54+.4*a)&(a<1.63),blue)
 paint((a<.14+np.maximum(h-1.04,0)*.284)&(h>.274)&(h<1.1+3.2*a),ink)
 paint((a<.194+.096*gauss((h-.06)/.28))&(h<.24-.43*a)&(h>-1.23+.46*a),plane)
 paint((a>.174)&(a<.29+.21*gauss((h+.33)/.316))&(h<.18)&(h>-1.46+1.13*a),blue)
 paint((h<-.07-a*.21)&(h>-1.99-.31*a)&(a>1.57),half)
 paint((h<-1.94-.48*a)&(h>-2.204-.52*a),blue)
 paint((h<-2.75+.7*np.maximum(0,a-.69)),half)
 paint(np.broadcast_to(np.cos(phi)<0,m.shape),blue)
 me.polygons.foreach_set('material_index',m.ravel())
 palette=np.array([list(c.diffuse_color) for c in me.materials])
 raw=palette[m];values=(raw+np.roll(raw,1,axis=1))*.5
 values=(np.vstack((values[:1],values))+np.vstack((values,values[-1:])))*.5
 attribute=me.color_attributes.new(name='Tonal planes',type='FLOAT_COLOR',domain='POINT')
 attribute.data.foreach_set('color',values.astype('f').ravel())
 skin=pigment('Mask • shaded planes','d7b897',.87)
 nt=skin.node_tree;v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Tonal planes';v.location=(-300,150)
 nt.links.new(v.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
 me.materials.clear();me.materials.append(skin);me.polygons.foreach_set('material_index',np.zeros(len(m.ravel()),'i'))
 start('Eren | hollow orbits, zygomatic arch and molars')
 for s in (-1,1):
  t=side(s)
  def draw(l,w,m=ink):line2(l,w,m,s)
  # slanted lenticular eyes
  for inc,c,d in [(.107,ink,.055),(.047,bone,.108),(0,jade,.166)]:
   u=np.linspace(-.999,.999,32)[:,None];a=np.arange(24)*tau/24
   x=1.215+(.344+inc)*u
   z=.467+.141*u+(.155+inc)*np.sqrt(1-u*u)*np.sin(a)
   y=surface(x,z)-d-.126*np.sqrt(1-u*u)*np.cos(a)
   grid(np.stack(np.broadcast_arrays(s*x,y,z),-1),c)
  draw([(.51,.521),(.993,.66),(1.68,.962),(2.09,1.518)],[.012,.087,.064,.009])
  draw([(.451,.571),(.832,.91),(1.196,1.39),(1.78,1.75)],[.034,.056,.022,.002])
  draw([(.21,.8),(.705,1.42),(.961,2.13)],[.05,.031,.002])
  draw([(.012,.013),(.127,.19),(.311,.102),(.409,-.15),(.339,-.45),(.292,-.92)],[.015,.046,.037,.061,.043,.009],blue)
  for zz in (.123,-.102,-.382):
   draw([(.255,zz),(.148,zz-.11),(.079,zz-.264)],[.057,.035,.001],blue)
  draw([(.46,-.24),(.371,-.625),(.362,-1.017),(.194,-1.364)],[.011,.071,.056,.001],blue)
  draw([(.54,-1.18),(.571,-1.426),(.242,-1.672),(.021,-1.825),(.025,-2.14)],[.012,.046,.091,.092,.057],blue)
  draw([(.018,-2.133),(.38,-2.17),(.87,-2.106),(.979,-1.942)],[.066,.048,.03,.007],ink)
  draw([(.05,-1.052),(.164,-.926),(.182,-.526)],[.016,.02,.004],ink)
  for j in range(22):
   x=R(.59,1.771);z=R(-.594,-.333)
   draw([(x,z),(x-.024,z-.055),(x-.046,z-.13)],[.001,.007,.001],half)
  # the jaw opens laterally, the centre remains a narrow shield of bone
  def tooth(q):
   x=.883+q*.952;z=-2.37+1.68*q
   return x,z,.098+.31*sin(pi*q)**.74
  for col,offset in [(ink,0),(lip,.07)]:
   p=[];ws=[]
   for q in np.linspace(.0,1,19):
    x,z,w=tooth(q)
    p.append((x,surface(x,z)-.067-offset,z));ws.append((.13,max(.008,w-offset)))
   t(p,ws,col,16,.82,steps=2)
  for j in range(10):
   q=(j+.5)/10
   x,z,w=tooth(q)
   for h in [-1,1]:
    a=x+.087*h;b=z-.062*h
    ball((s*a,surface(x,z)-.28,b),(.091,.108,.108+.025*sin(q*pi)),white if j%3 else bone,rz(s*.52)@ry(-.34*s),.638,16)
  t([(1.913,.21,-.18),(2.41,-.32,.3),(3.43,.14,1.071),(4.37,.53,1.77)],[(.36,.57),(.28,.51),(.19,.24),.005],ochre,24)
  t([(2.19,-.54,.047),(2.75,-.411,.508),(3.61,-.029,1.143),(4.35,.46,1.76)],[.146,.156,.066,.008],blue,12)
 return end()
def fibre_detail():
 start('Wall | fascia and striations')
 from mathutils.bvhtree import BVHTree
 me=bpy.data.objects['Wall | torso and neck'].data
 bvh=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])
 def adhere(path):
  out=[]
  for x,y,z in path:
   p,n,i,d=bvh.ray_cast((x,-12,z),(0,1,0))
   out.append((x,y,z) if p is None else (x,p.y-.003,z))
  return out
 for s in (-1,1):
  t=side(s)
  # linework on pectoral fan
  for j in range(17):
   a=(j+.5)/17;v=(a-.5)*1.79;w=R(.004,.014);c=rng.choice([red,red,light,deep,light])
   p=[]
   for b in np.linspace(.0,1,10):
    x=.39+R(.0,.08)+6.33*b
    z=40.14+v*(2.058+.47*sin(pi*b))+.994*b*b-.411*sin(pi*b)+.21*a
    y=-5.877+.098*(x-2.95)**2+.88*abs(v)**2.78-.086*sin(b*pi)
    p.append((x,y,z))
   t(adhere(p),[.002]+[w*R(.4,1.38) for _ in range(8)]+[.001],c,6,steps=2)
  for j in range(4):
   x=1.42-j*.057;z=36.66-2.09*j
   t([(.032,-4.31,z+.931),(x*.61,-4.57,z+1.01),(x*1.24,-4.5,z+1.03),(x*1.864,-4.29,z+.89),(x*2.11,-4.012,z+.65)],[.041,.074,.066,.084,.019],rimskin)
   t([(x*1.881,-4.32,z+.983),(x*1.984,-4.16,z+.26),(x*1.992,-4.14,z-.251),(x*1.841,-4.236,z-.932)],[.083,.091,.088,.067],bone)
   for q in range(17):
    u=R(-.92,.9);a=x+u*(x-.083);b=R(.31,.86)
    v=-4.965+.329*abs(u)**3.5
    t(adhere([(a-.12*s,v+.11,z+b),(a-.09,v+.019,z+.376),(a,v,z+.013),(a+.076,v+.093,z-b)]),[.001,.009,R(.005,.014),.001],rng.choice([red,deep,light,meat]),6,steps=2)
   t([(2.51,-4.24,z+.044),(3.88,-3.89,z+.191),(5.16,-3.18,z+.51),(5.97,-1.76,z+.99)],[.012,.051,.044,.003],rimskin)
  t([(.16,-4.92,37.93),(.132,-4.741,35.67),(.1,-4.568,33.814),(.066,-4.586,30.266),(.093,-4.609,27.43),(.055,-2.84,23.94)],[.022,.11,.071,.076,.101,.01],bone)
  t([(2.18,-4.54,30.29),(2.496,-4.339,28.36),(2.14,-4.123,26.74),(.69,-2.88,23.61)],[.109,.128,.076,.046],bone)
  for j in range(9):
   a=j/9
   t(adhere([(1.068,-1.07,46.314),(.41+a,-2.11,45.04),(.49+a*1.14,-3.43,43.47),(.087+a*.33,-3.95,42.36)]),[.004,.019,.017,.003],rng.choice([red,deep,light]),7)
  for j in range(8):
   a=.43*j
   t([(2.21+a,-2.86,24.84),(1.93+a,-3.704-.47*sin(a),21.3),(2.26+a,-3.99+.056*j,18.43),(3.19+a*.43,-2.771,14.6)],[.01,.063,.038,.001],red if j%2 else light,7)
 end()
