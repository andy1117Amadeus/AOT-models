import bpy,sys,os,numpy as np
sc=bpy.context.scene
obs=bpy.data.objects
meshes=set()
for ob in bpy.data.collections['Living district  |  Water and daily life'].all_objects:
 if ob.type!='MESH' or ob.data in meshes:continue
 m=ob.data;meshes.add(m)
 a=np.empty(3*len(m.vertices),np.float32);m.vertices.foreach_get('co',a)
 assert np.isfinite(a).all() and len(m.polygons) and all(m.materials),ob.name
 assert not m.validate(verbose=False),ob.name
print('Validated meshes',len(meshes),'linked libraries',len(bpy.data.libraries),'unpacked images',[im.name for im in bpy.data.images if not im.packed_file and im.source=='FILE'])
assert len(sc.timeline_markers)==8 and sc.frame_end==2784
def geometry(name,f):
 sc.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 ob=obs[name].evaluated_get(dg)
 assert not ob.hide_render,name
 m=ob.data;a=np.empty(3*len(m.vertices),np.float32)
 m.vertices.foreach_get('co',a)
 return a.reshape((-1,3))
for name,f in [('Citizen 01',640),('Draught horse 02',950),('Gravity | eight running jets',1370),('Basin | crossing ring waves',1380),('Canal | travelling surface',2180),('Splash | crowns and rebound',1500)]:
 diff=np.abs(geometry(name,f)-geometry(name,f+7)).max()
 print('7-frame peak local displacement',name,float(diff),flush=True)
 assert diff>.001,name
for name,f in [('Lighter  01',2140),('Lighter  06',2140),('Carrier 02 | route',915),('Citizen 01',625)]:
 sc.frame_set(f);x=obs[name].matrix_world.translation.copy()
 sc.frame_set(f+240);d=(obs[name].matrix_world.translation-x).length
 print('10s distance',name,d)
 assert d>8
sc.frame_set(660);r=obs['Wheel | iron tyre'].rotation_euler.y
sc.frame_set(689);q=obs['Wheel | iron tyre'].rotation_euler.y
print('wheel distance',(q-r)*.563)
assert abs((q-r)*.563-29*1.64/29)<.001
walkers=[o for o in sc.objects if 'take' in o and o.name.startswith('Citizen')]
assert all(o['take']!=1 for o in walkers)
gaps=[];count=0
for f in (253,421,600,601,685,775,898,901,1111,1297,1356,1512,1722,1750,1938,2126,2137,2222,2310,2461,2501,2701):
 sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 if 253<=f<=600:
  assert all(o.hide_render for o in walkers)
  assert not any(not o.hide_render and o.type=='MESH' and o.name.startswith(('Draught horse','Carrier ')) for o in sc.objects)
 for obj in walkers:
  if obj.hide_render:continue
  ob=obj.evaluated_get(dg)
  x,y,z=ob.matrix_world.translation
  assert (y<0 and np.hypot(x,y)<325) or (0<y<295 and abs(x)<325)
  m=ob.data;v=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',v.ravel())
  pts=v[v[:,2]<.29]@np.array(ob.matrix_world.to_3x3()).T+np.array((x,y,z))
  if obj['bridge']:
   floor=np.interp(pts[:,0],np.linspace(206.2,223.8,33),.02+np.sin(np.linspace(0,np.pi,33))**1.5,left=0,right=0)
  else:floor=.0035 if y>0 else 0
  gaps.append(np.min(pts[:,2]-floor))
  count+=1
print('Tested',count,'planted contacts, minimum and maximum clearance in metres',min(gaps),max(gaps),flush=True)
assert min(gaps)>-.002 and max(gaps)<.01
sys.path.insert(0,os.path.expanduser('~/.codex/skills/blender-asset-qa/scripts'))
sc.frame_set(689)
import qa_check
for name in ['Draught horse 01','Citizen 01','Wheel | iron tyre','Carrier 01 | coachwork','Helm 00']:
 r=qa_check.run(objects=[name],profile='render',uv=False,tol=.018)
 print('QA',name,r['pass'],r['errors'][:3],r['warnings'][:3],flush=True)
