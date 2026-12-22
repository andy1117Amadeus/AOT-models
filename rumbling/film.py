from stage import *
sys.path.insert(0,'gpu')
import moderngl as gl, time,subprocess
from PIL import Image
from functools import lru_cache
common="""#version 430
uniform mat4 vp,light;
uniform vec3 cam,sun,fwd,right,up;
uniform vec4 flashes[6];
uniform float tm,lens,rangeFog;
uniform int subm,water;
uniform sampler2D tex,raw,dep;
uniform sampler2DShadow shadowMap;
const vec3 gold=vec3(1,.53,.264);
float noise(vec2 p){return textureLod(tex,(p+.5)/256.,0.).r;}
float fb(vec2 p){
 mat2 m=mat2(1.62,1.28,-1.28,1.62);
 float a=.52*noise(p);p=m*p;a+=.26*noise(p);p=m*p;a+=.13*noise(p);p=m*p;a+=.065*noise(p);p=m*p;a+=.0325*noise(p);return a;
}
float sat(float x){return clamp(x,0.,1.);}
vec3 sky(vec3 d){
 float v=max(dot(d,sun),0.);
 if(subm==1)return vec3(.012,.16,.21)*(.42+2.*sat(d.z)) + vec3(.3,.67,.72)*pow(v,18.);
 float h=sat(d.z+.08);
 vec3 c=mix(vec3(1.,.419,.206),vec3(.23,.164,.258),smoothstep(.02,.68,h));
 float clouds=fb(d.xy/(.16+abs(d.z+.04))*1.74+vec2(tm*.038,7));
 float lit=fb(d.xy/(.16+abs(d.z+.04))*1.74+vec2(tm*.038,7)-sun.xy*.12);
 vec3 storm=mix(vec3(.74,.313,.19),vec3(.118,.091,.164),smoothstep(.4,.69,clouds));
 c=mix(c,storm+gold*max(0.,lit-clouds)*4.,smoothstep(.36,.555,clouds)*smoothstep(-.21,.09,d.z));
 return c+gold*(.18*pow(v,4.)+.68*pow(v,15.)+1.35*pow(v,143.)+3.*smoothstep(.9983,.9989,v));
}
vec3 fog(vec3 rgb,vec3 p){
 float r=length(cam-p);
 vec3 d=normalize(p-cam);
 if(subm==1)return mix(rgb,sky(d),1.-exp(-r/94.));
 float v=max(dot(sun,d),.0);
 vec3 mist=mix(vec3(.409,.229,.246),vec3(1.22,.603,.297),pow(v,3.));
 float a=exp(-r/rangeFog*(.66+.53*exp(-abs(p.z)*.023)));
 return mix(mist,rgb,a)+gold*pow(v,12.)*.093;
}
float shade(vec3 p,vec3 N){
 vec3 a=(light*vec4(p+N*.13,1.)).xyz*.5+.5;
 if(any(greaterThan(abs(a.xy-.5),vec2(.497))))return 1.;
 a.z-=.00019;
 vec2 b=vec2(.00026,0);
 return mix(.25*(texture(shadowMap,a+b.xyy)+texture(shadowMap,a-b.xyy)+texture(shadowMap,a+b.yxy)+texture(shadowMap,a-b.yxy)),1.,smoothstep(.37,.48,max(abs(a.x-.5),abs(a.y-.5))));
}
"""
quad="""
out vec2 uv;
void main(){
 vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 uv=p;gl_Position=vec4(p*2.-1.,.999999,1.);
}
"""
skyfrag="""
in vec2 uv;out vec4 outC;
void main(){
 vec2 q=(uv-.5)*vec2(36.,20.25)/lens;
 vec3 d=normalize(fwd+q.x*right+q.y*up);
 outC=vec4(sky(d),1.);
}
"""
vert="""
in vec3 vert,norm,col;in vec4 a,b,c;
in float tone;
out vec3 P,N,C,L;
void main(){
 vec4 p=vec4(vert,1.);
 P=vec3(dot(a,p),dot(b,p),dot(c,p));
 N=vec3(dot(a.xyz,norm),dot(b.xyz,norm),dot(c.xyz,norm));L=vert;
 C=col*tone;
 gl_Position=vp*vec4(P,1.);
}
"""
frag="""
in vec3 P,N,C,L;out vec4 outC;
void main(){
 vec3 n=normalize(N);vec3 v=normalize(cam-P);
 if(dot(n,v)<0.)n=-n;
 float ao=shade(P,n);
 float l=sat(dot(n,sun));
 vec2 st=L.xy+L.z*vec2(.4,1.6);
 float fleck=fb(st*3.);
 float albedo=.75+fleck*.46+.16*(noise(st*28.)-.5);
 if(abs(P.z+.12)<.028){
  vec2 p=P.xy*vec2(1.5,2.9);p.x+=.5*mod(floor(p.y),2.);
  vec2 k=fract(p);
  albedo*=.81+.19*noise(P.xy*4.)-.41*step(min(min(k.x,1.-k.x),min(k.y,1.-k.y)),.04);
 }
 vec3 s=normalize(v+sun);
 float spec=pow(sat(dot(n,s)),28.);
 vec3 tint=vec3(.41,.341,.426)*(.81+n.z*.36)+vec3(1.46,.94,.61)*ao*l;
 vec3 rgb=C*tint*albedo+vec3(.36,.199,.136)*spec*ao;
 rgb+=gold*pow(1.-sat(dot(n,v)),3.)*(.14+.53*l)*(.3+.7*ao);
 for(int j=0;j<6;j++){
  vec3 d=flashes[j].xyz-P;
  rgb+=C*vec3(4.,1.56,.4)*flashes[j].w*sat(dot(normalize(d),n))/(1.+dot(d,d)*.002);
 }
 if(C.r>1.24||C.g>1.35)rgb=C*1.56;
 if(subm==1)rgb=rgb*vec3(.64,1.,1.32)+vec3(.027,.22,.26)*smoothstep(.57,.74,fb(P.xy*.22+tm*.66));
 outC=vec4(fog(rgb,P),1.);
}
"""
overt="""
in vec2 a;out vec3 P;
void main(){
 vec2 p=cam.xy+a*(195.+dot(a,a)*900.+pow(max(abs(a.x),abs(a.y)),16.)*1480.);
 float h=sin(p.y*.317+tm*1.13)*.49+sin(p.x*.51-p.y*.21+tm*1.65)*.23+.21*sin(dot(p,vec2(.25,.16))-tm);
 P=vec3(p,h);gl_Position=vp*vec4(P,1.);
}
"""
ofrag="""
in vec3 P;out vec4 outC;
float H(vec2 p){
 float a=fb(p*vec2(.68,1.52)+vec2(.26,-.65)*tm);
 return a+.24*sin(.31*p.y+tm*1.13)+.125*sin(p.x*.51-p.y*.21+tm*1.65);
}
void main(){
 vec3 v=normalize(cam-P);
 if(tm>=58.&&P.y<0.)discard;
 vec2 p=P.xy;float h=H(p);
 vec3 n=normalize(vec3(h-H(p+vec2(.125,0)),h-H(p+vec2(0,.125)),.169));
 vec3 refl=reflect(-v,n);
 float q=sat(dot(refl,sun));
 float a=shade(P,n);
 float f=.11+.81*pow(1.-sat(dot(n,v)),3.);
 vec3 c=mix(vec3(.028,.12,.158)+vec3(.09,.12,.126)*h,vec3(.64,.32,.28)+gold*pow(q,9.),f);
 c+=gold*(2.5*pow(q,102.)+4.*pow(q,380.));
 float surf=tm>=58.?1.-smoothstep(0.,42.,abs(p.y)):0.;
 float foam=fb(p*vec2(.42,.91)+h*2.-tm*.37);
 c=mix(c,vec3(1.,.88,.75),smoothstep(.7,.91,foam+.29*surf+.21*P.z));
 if(subm==1)c=mix(vec3(.073,.28,.35),vec3(.56,1.,1.12),.25+foam*.75+h*.3);
 outC=vec4(fog(c*(.42+.58*a),P),1.);
}
"""
pv="""
in vec4 a;in vec3 b;
out vec2 xy;out vec3 stuff;out vec3 world;
void main(){
 vec2 q=vec2(gl_VertexID%2,gl_VertexID/2)*2.-1.;
 xy=q;stuff=b;world=a.xyz;
 gl_Position=vp*vec4(a.xyz+a.w*(q.x*right+q.y*up),1.);
}
"""
pf="""
in vec2 xy;in vec3 stuff;in vec3 world;
out vec4 outC;
void main(){
 float r2=dot(xy,xy);if(r2>=1.)discard;
 float id=stuff.z;float type=stuff.y;
 vec2 p=xy*(2.75+sin(id))+vec2(14.*sin(id*3.)+tm*.11,id*17.-tm*.82);
 float a=fb(p);float g=sat((1.-r2)*1.57-1.04+1.27*a)*smoothstep(0.,.23,1.-r2);
 vec3 col=mix(vec3(.44,.32,.33),vec3(1.28,.848,.594),sat(a*.82+xy.y*.42+.16));
 if(type>.5)col*=vec3(.71,.57,.52);
 if(type>1.5)col*=vec3(.29,.31,.41);
 if(type>2.5)col=mix(vec3(1.51,.22,.04),vec3(5.2,3.2,.63),g);
 float z=texture(dep,gl_FragCoord.xy/textureSize(dep,0)).r;
 float Zscene=.39/max(1.00013-z,.0001);
 float diff=Zscene-1./gl_FragCoord.w;
 float falloff=smoothstep(.0,type>2.5?1.5:6.5,diff);
 outC=vec4(fog(col,world),stuff.x*g*falloff);
}
"""
post="""
in vec2 uv;out vec4 outC;
float D(vec2 p){return .39/max(1.-texture(dep,p).x,.0001);}
void main(){
 vec2 pixel=1./textureSize(raw,0);vec2 q=uv-.5;
 vec3 c=texture(raw,uv).rgb;
 float d=D(uv);float occ=0.;vec3 glow=vec3(0.);
 for(int i=0;i<12;i++){
  float a=float(i)*2.4;vec2 k=vec2(cos(a),sin(a))*pixel;
  float diff=(d-D(uv+k*(1.7+float(i)*.84)))/d;
  occ+=smoothstep(.003,.023,diff)*(1.-smoothstep(.04,.19,diff));
  glow+=max(vec3(0.),texture(raw,uv+k*(3.+float(i)*1.97)).rgb-.8);
 }
 c*=1.-occ*.044;c+=glow*.018;
 c*=1.13-.81*dot(q,q);
 c=(c*(1.5*c+.104))/(c*(1.41*c+.52)+.19);
 c=pow(max(c,vec3(.00001)),vec3(.83,.86,.87));
 float grain=noise(uv/pixel+tm*159.)-.5;
 c=(c-.18)*1.089+.164; c+=grain*.031;
 float black=smoothstep(.0,.62,tm)*(1.-smoothstep(88.82,90.083,tm));
 outC=vec4(c*black,1.);
}
"""
def prism():
 m=Shape('fracture')
 v=V([[-1/3,0,-1/3],[2/3,0,-1/3],[-1/3,0,2/3]])
 a=v+[0,-.5,0];b=v+[0,.5,0]
 m.tri([a,b],'b49c82');m.ring([a,b],'7b6251',False);m.finish()
def look(cam,aim):
 f=unit(aim-cam);r=unit(np.cross(f,[0,0,1]));u=np.cross(r,f)
 m=np.eye(4);m[:3,:3]=V([r,u,-f]);m[:3,3]=-m[:3,:3]@cam
 return m
class Studio:
 def __init__(self,w):
  self.size=size=(w,w*9//16)
  ctx=self.ctx=gl.create_standalone_context(require=430)
  print(ctx.info['GL_RENDERER'],flush=True)
  def prog(v,f):return ctx.program(vertex_shader=common+v,fragment_shader=common+f)
  self.g=prog(vert,frag);self.ss=prog(vert,'void main(){}')
  self.sk=prog(quad,skyfrag);self.o=prog(overt,ofrag);self.p=prog(pv,pf);self.end=prog(quad,post)
  self.sky=ctx.vertex_array(self.sk,[]);self.finish=ctx.vertex_array(self.end,[])
  self.va={}
  lib.update(dict(np.load('forms.npz')));prism()
  for key,mesh in lib.items():
   buf=ctx.buffer(mesh);inst=ctx.buffer(reserve=130000)
   self.va[key]=(inst,ctx.vertex_array(self.g,[(buf,'3f 3f 3f','vert','norm','col'),(inst,'4f 4f 4f 1f /i','a','b','c','tone')]),ctx.vertex_array(self.ss,[(buf,'3f 24x','vert'),(inst,'4f 4f 4f 4x /i','a','b','c')]))
  self.sm=ctx.depth_texture((3072,3072));self.sm.repeat_x=self.sm.repeat_y=False
  self.sf=ctx.framebuffer(depth_attachment=self.sm)
  self.ct=ctx.texture(size,4,dtype='f2');self.dp=ctx.depth_texture(size);self.dp.compare_func=''
  self.ct.repeat_x=self.ct.repeat_y=False
  self.fb=ctx.framebuffer([self.ct],self.dp)
  self.dd=ctx.depth_texture(size);self.dd.compare_func=''
  self.tmp=ctx.framebuffer([ctx.texture(size,4,dtype='f2')],self.dd)
  self.out=ctx.framebuffer([ctx.texture(size,4)])
  self.no=ctx.texture((256,256),1,np.random.default_rng(452).integers(0,256,(256,256),dtype='u1'))
  self.pbuf=ctx.buffer(reserve=1024*1024)
  self.pv=ctx.vertex_array(self.p,[(self.pbuf,'4f 3f /i','a','b')])
  x=np.linspace(-1,1,300);d=np.stack(np.meshgrid(x,x),-1)
  a=np.stack([d[:-1,:-1],d[1:,:-1],d[1:,1:],d[:-1,:-1],d[1:,1:],d[:-1,1:]],2)
  self.ov=ctx.vertex_array(self.o,[(ctx.buffer(a.astype('f')),'2f','a')])
 def frame(self,t):
  i,cam,aim,lens,groups,puffs,lights,sea,sub=scene(t)
  ctx=self.ctx;view=look(cam,aim);r,u,neg=view[:3,:3]
  sun=unit(V([.64,.63,.39] if t<33 else [-.44,1.,.255]))
  proj=V([[lens/18,0,0,0],[0,lens/10.125,0,0],[0,0,-1.00026,-.7801],[0,0,-1,0]])
  vp=proj@view
  radius=max(91,np.linalg.norm(aim-cam)*.88);focus=(aim*3+cam)/4
  light=np.diag([1/radius,1/radius,-1/995,1])@look(focus,focus-sun)
  keys=[]
  for key,items in groups.items():
   buf,v,s=self.va[key];batch=np.empty((len(items),13),'f')
   pos,rot,col=zip(*items)
   d=batch[:,:12].reshape(-1,3,4);d[:,:,:3]=rot;d[:,:,3]=pos;batch[:,12]=col
   buf.write(batch);keys.append((len(items),v,s))
  def setu(sh):
   for k,x in dict(vp=vp,light=light,cam=cam,sun=sun,fwd=-neg,right=r,up=u,tm=t,lens=float(lens),tex=0,raw=1,dep=2,shadowMap=3,subm=int(sub),water=int(sea),rangeFog=max(315,radius*1.53)).items():
    if k in sh:
     if isinstance(x,np.ndarray):sh[k].write(x.T.astype('f').tobytes())
     else:sh[k].value=x
   if 'flashes' in sh:sh['flashes'].write(V(lights+[(0,0,0,0)]*(6-len(lights)),'f'))
  self.sf.use();self.sf.clear(depth=1);ctx.enable_only(gl.DEPTH_TEST)
  self.ss['vp'].write(light.T.astype('f').tobytes())
  for n,v,s in keys:s.render(instances=n)
  self.fb.use();self.fb.clear();self.no.use(0);self.sm.use(3)
  for sh in (self.sk,self.g,self.o,self.p):setu(sh)
  self.sky.render(vertices=3)
  for n,v,s in keys:v.render(instances=n)
  if sea or t>=68:self.ov.render()
  if puffs:
   ctx.copy_framebuffer(self.tmp,self.fb);self.fb.use();self.dd.use(2)
   pa=V(puffs,'f');z=(pa[:,:3]-cam)@(-neg)
   visible=(z>pa[:,3]*.25)&(z<range_ if (range_:=max(radius*3.2,480)) else True)
   visible&=(np.abs((pa[:,:3]-cam)@r)<z*18/lens+pa[:,3])&(np.abs((pa[:,:3]-cam)@u)<z*10.125/lens+pa[:,3])
   ids=np.argsort(-z);pa=pa[ids[visible[ids]]]
   if len(pa):
    ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
    self.fb.depth_mask=False;self.pbuf.write(pa);self.pv.render(gl.TRIANGLE_STRIP,vertices=4,instances=len(pa));self.fb.depth_mask=True
  self.out.use();ctx.enable_only(0);self.ct.use(1);self.dp.use(2);setu(self.end);self.finish.render(vertices=3)
  return self.out.read(components=3,alignment=1)
if __name__=='__main__':
 w=int(sys.argv[1]);s=Studio(w);clock=time.time()
 if sys.argv[2]=='film':
  os.makedirs('reels',exist_ok=True)
  for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
   dest=f'reels/{i:02d}.mp4'
   if len(sys.argv)>3 and str(i) not in sys.argv[3:]:continue
   if os.path.exists(dest) and len(sys.argv)==3:continue
   proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%s.size,'-r','24','-i','-','-vf','vflip','-pix_fmt','yuv420p','-c:v','libx264','-threads','6','-preset','veryfast','-crf','15',dest+'.part.mp4'],stdin=subprocess.PIPE)
   for f in range(round(a[0]*24),round(b[0]*24)):
    proc.stdin.write(s.frame(f/24))
    if f%24==0:print(i,f,round(time.time()-clock,1),flush=True)
   proc.stdin.close();assert proc.wait()==0;os.replace(dest+'.part.mp4',dest)
 else:
  for stamp in sys.argv[2:]:
   data=s.frame(float(stamp));Image.frombytes('RGB',s.size,data).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save('test'+stamp+'.jpg',quality=94)
   print(stamp,round(time.time()-clock,2),flush=True)
