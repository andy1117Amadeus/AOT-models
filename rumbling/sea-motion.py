"""Build an editable sequence from the saved review, without modifying that file."""
import bpy, math, random
from math import sin, cos, pi, tau
from mathutils import Vector as V
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parent
dest=root/'motion'
dest.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'model-review'/'rumbling-review.blend'),load_ui=False)
D=bpy.data
fps=24
shots=[D.scenes['Review | '+k] for k in ('basin','broadside','passage')]
master=D.scenes.new('00  |  Offshore')
bpy.context.window.scene=master
for s in list(D.scenes):
    if s not in shots+[master]: D.scenes.remove(s)
bay,fleet,dive=shots
for s,n,name in zip(shots+[master],[96,96,72,264],
                    ['01  |  The basin','02  |  Salvo','03  |  Passage',master.name]):
    s.name=name
    s.frame_start=1
    s.frame_end=n
    s.render.fps=fps
    s.render.resolution_x=1920
    s.render.resolution_y=1080
    s.render.resolution_percentage=100
    s.render.filepath='//frames/'+name[:2]+'-'
    s.render.image_settings.file_format='PNG'
    s.render.engine='CYCLES'
    s.cycles.samples=16
    s.cycles.use_denoising=True
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    if s!=master: s.render.use_sequencer=False

def put(o,f,**fields):
    for k,v in fields.items():
        setattr(o,k,v)
        o.keyframe_insert(data_path=k,frame=f)

def track(s,a,b):
    cam=s.camera
    for f,p in [(1,a),(s.frame_end,b)]:
        put(cam,f,location=p)

def waves(s,mode):
    # Retain the modelled hull crests and breakwater wash. Bake the moving
    # wave field as absolute samples with smooth interpolation between them.
    o=s.objects[mode]
    m=o.data
    mat=m.materials[0].copy()
    count=len(m.vertices)
    xyz=np.empty(count*3,'f')
    m.vertices.foreach_get('co',xyz)
    foam=np.empty(count,'f')
    m.attributes['Wash'].data.foreach_get('value',foam)
    if mode=='Fleet':
        x=np.r_[np.linspace(-500,-148,61),np.linspace(-147,236,1201),np.linspace(238,695,57)]
        y=np.r_[np.linspace(-805,-171,159),np.linspace(-170,189,1056),np.geomspace(190,38000,225)]
        ix=np.unique(np.r_[0:180:5,180:845:2,845:len(x):4,len(x)-1])
        iy=np.unique(np.r_[0:360:8,360:800:2,800:len(y):5,len(y)-1])
    else:
        x=np.linspace(-620,620,1000)
        y=np.r_[np.linspace(-38,660,852),np.geomspace(661,50000,260)]
        ix=np.r_[0:1000:3]
        iy=np.r_[0:1112:3,1111]
    sel=np.ix_(iy,ix)
    base=xyz.reshape(len(y),len(x),3)[sel].copy()
    wash=foam.reshape(len(y),len(x))[sel].copy()
    X,Y=np.meshgrid(x[ix].astype('f'),y[iy].astype('f'))
    X*=np.maximum(1,Y*.00271)
    strength=np.clip((Y-319)*.012,0,1) if mode=='Basin' else 1.
    rand=random.Random(154)
    parts=[]
    for length,amp,angle in [(51,.419,.46),(29,.247,-.215),(18,.203,.117),(12.2,.144,.61),(8.13,.111,-.51),(5.37,.083,.381),(3.91,.061,-.72),(2.53,.046,.037),(1.71,.031,.17)]:
        k=tau/length
        u,v=sin(angle),cos(angle)
        phase=k*(X*u+Y*v)+rand.random()*tau+.523*np.sin(X*.086+Y*.061)
        a=amp*(.25+.75*strength if length>6 else .66+.34*strength)
        parts.append((phase,a,u,v,math.sqrt(9.81*k)))
    def field(t):
        d=np.zeros_like(base)
        for phase,a,u,v,w in parts:
            p=phase-w*(t+1.27)
            h=.54*a*np.cos(p)
            d[:,:,0]+=h*u
            d[:,:,1]+=h*v
            d[:,:,2]+=a*np.sin(p)
        return d
    mesh=D.meshes.new(mode+' | travelling waves')
    h,w=wash.shape
    i=np.arange(w*h,dtype='i').reshape(h,w)[:-1,:-1]
    q=np.stack([i,i+1,i+1+w,i+w],axis=-1).ravel()
    mesh.vertices.add(w*h)
    mesh.vertices.foreach_set('co',base.ravel())
    mesh.loops.add(q.size)
    mesh.loops.foreach_set('vertex_index',q)
    mesh.polygons.add(q.size//4)
    mesh.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i'))
    mesh.polygons.foreach_set('use_smooth',np.ones(q.size//4,bool))
    mesh.update(calc_edges=True)
    mesh.attributes.new('Wash','FLOAT','POINT').data.foreach_set('value',wash.ravel())
    mesh.materials.append(mat)
    o.data=mesh
    o.shape_key_add(name='Rest')
    keys=mesh.shape_keys
    keys.use_relative=False
    still=base-field(0)
    for j in range(1,25):
        key=o.shape_key_add(name='Wave %02d'%j,from_mix=False)
        key.data.foreach_set('co',(still+field(j/6)).ravel())
        key.interpolation='KEY_CARDINAL'
    put(keys,1,eval_time=0.)
    put(keys,97,eval_time=key.frame)
    noise=next(n for n in mat.node_tree.nodes if n.type=='TEX_NOISE')
    noise.noise_dimensions='4D'
    put(noise.inputs['W'],1,default_value=0.)
    put(noise.inputs['W'],97,default_value=1.8)
    print('SEA',mode,len(mesh.vertices),key.frame,flush=True)

waves(bay,'Basin')
waves(fleet,'Fleet')
track(bay,(-13,-330,111),(9,-287,101))
track(fleet,(-81,-91,12.7),(-63,-85,10.5))
track(dive,(24,-79,-34),(-15,-75,-36))

# Stagger the four turrets on each hull. Each burst has a short light
# pulse followed by two expanding clouds that shear downwind.
for o in list(fleet.objects):
    p=o.location.copy()
    if o.name.startswith('Battleship'):
        j=int(o.name.split()[-1])
        for f in range(1,99,4):
            phase=(f-1)*.048+j*1.6
            put(o,f,location=p+V((0,0,.26*sin(phase))),
                rotation_euler=(.014*sin(phase*1.46),.006*cos(phase),pi))
    if o.name.startswith('Coal smoke'):
        for f in (1,97):
            t=(f-1)/24
            put(o,f,location=p+V((-1.32*t,.55*t,.59*t)),rotation_euler=(0,0,o.rotation_euler.z+.34*t))
    if not o.name.startswith(('Muzzle flash','Gun smoke')): continue
    j=round(p.x/136)
    turret=round(p.x-136*j)
    start={-1:10,0:31,1:17,2:8,3:22}[j]+{-37:0,-26:4,24:12,35:16}[turret]
    z=9.3+2.35*(abs(turret)<29)
    if o.type=='LIGHT':
        o.location.z=z
        for dt,power in [(-1,0),(0,127000),(1,68000),(3,8600),(6,0)]:
            put(o.data,start+dt,energy=power)
    else:
        size=o.scale.copy()
        far=p.y<34*j-23
        p.z=z+.5
        for dt,r in [(-1,.0001),(0,.055),(4,.48),(12,1.),(34,1.28),(86,1.65)]:
            t=max(dt,0)/24
            drift=V((-2.9*t,(9 if far else 2)*math.exp(-7*t)-3.2*t,1.78*t))
            put(o,start+dt,scale=size*r,location=p+drift,rotation_euler=(.23*t,.14*t,.3*t))
fleet.timeline_markers.new('Forward guns',frame=31)
fleet.timeline_markers.new('Aft guns',frame=43)

# The body travels head first. The arms stay tucked and the leg bends
# are offset half a cycle at the hip with a delayed flex at the knee.
swimmers=[o for o in dive.objects if o.type=='EMPTY']
for j,o in enumerate(swimmers):
    p=o.location.copy()
    legs=[q for q in o.children if q.name.startswith('Wall | leg')]
    for leg in legs:
        leg.data=leg.data.copy()
        v=np.empty(len(leg.data.vertices)*3,'f')
        leg.data.vertices.foreach_get('co',v)
        shape=v.reshape(-1,3)
        leg.shape_key_add(name='Straight')
        bend=leg.shape_key_add(name='Knee flex')
        co=shape.copy()
        theta=.19*np.clip((14-shape[:,2])/4,0,1)
        dy=shape[:,1]
        dz=shape[:,2]-12
        co[:,1]=dy*np.cos(theta)-dz*np.sin(theta)
        co[:,2]=12+dz*np.cos(theta)+dy*np.sin(theta)
        bend.data.foreach_set('co',co.ravel())
    for f in range(1,76,3):
        t=(f-37)/24
        phase=3.65*t+1.24*j
        put(o,f,location=p+V((-(21+.65*j)*t,0,.58*sin(phase))),
            rotation_euler=(pi/2+.01*cos(phase),.032*sin(phase),-pi/2))
        for leg in legs:
            a=phase+(pi if '-1' in leg.name else 0)
            rot=.092*sin(a)
            put(leg,f,location=(0,24*sin(rot),24*(1-cos(rot))),rotation_euler=(rot,0,0))
            put(leg.data.shape_keys.key_blocks[1],f,value=.5+.48*sin(a-.98))

for o in list(dive.objects):
    if 'Condensation' in o.name:
        p=o.location.copy()
        size=o.scale.copy()
        put(o,1,location=p+V((22,0,-3)),scale=size*.62)
        put(o,73,location=p+V((-19,0,4)),scale=size*1.36)
    if 'Shell trails' in o.name:
        # Mask the portion of each falling trail above the waterline.
        for mat in o.data.materials:
            tree=mat.node_tree
            new=tree.nodes.new
            link=tree.links.new
            sep=new('ShaderNodeSeparateXYZ')
            link(new('ShaderNodeNewGeometry').outputs['Position'],sep.inputs[0])
            above=new('ShaderNodeMath')
            above.operation='GREATER_THAN'
            above.inputs[1].default_value=0
            link(sep.outputs['Z'],above.inputs[0])
            mix=new('ShaderNodeMixShader')
            link(above.outputs[0],mix.inputs[0])
            surf=tree.nodes['Material Output'].inputs['Surface']
            link(surf.links[0].from_socket,mix.inputs[1])
            link(new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
            link(mix.outputs[0],surf)
        for f,z in [(1,89),(9,44),(20,0),(52,-25),(74,-109)]:
            put(o,f,location=(-.526*z,0,z))

seq=master.sequence_editor_create()
for s,start in zip(shots,[1,97,193]):
    strip=seq.strips.new_scene(s.name,s,1,start)
    master.timeline_markers.new(s.name,frame=start)
    print('SHOT',s.name,strip.frame_final_start,strip.frame_final_end,flush=True)
audio=dest/'offshore.wav'
if audio.exists():
    score=seq.strips.new_sound('Opening 7 and effects',str(audio),2,1)
    score.sound.pack()
    assert score.sound.packed_file
    score.sound.filepath='//offshore.wav'
for a in D.actions:
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for k in curve.keyframe_points:k.interpolation='LINEAR'
for s in shots+[master]: s.frame_set(1)
bpy.context.window.scene=master
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.type='SEQUENCE_EDITOR'
        area.spaces.active.view_type='SEQUENCER_PREVIEW'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'offshore.blend'),compress=True)
