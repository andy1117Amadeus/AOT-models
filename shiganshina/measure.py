import bpy,numpy as np,collections
from mathutils import Vector
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 m=o.data
 a=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',a);a=a.reshape(-1,3)
 if o.name.startswith('House '):
  xy=a[:,:2];ang=np.linspace(0,np.pi/2,91)
  sz=np.array([np.ptp(xy[::35]@np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]),axis=0) for t in ang])
  i=sz.prod(axis=1).argmin()
  print(o.name,*(round(float(n),1) for n in sz[i]),i,round(a[:,2].max(),1),len(m.polygons))
 elif o.name=='Giant wall':
  idx=np.where(a[:,0]>500)[0].min()
  print('index ',idx,'before',a[:idx,1].max(),a[:idx].min(0),'after',a[idx:].min(0),a[idx:].max(0),a[idx-2:idx+8])
 elif o.name=='Houses street':
  for p in list(m.polygons)[:14]:print(m.materials[p.material_index].name,p.index,p.vertices[:],p.center[:])
  gaps=np.where(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1)>22)[0]
  print('gaps',len(gaps),gaps[:36])
  for i in gaps[:8]:print('gap',i,a[i-3:i+5])
 elif o.name=='Trees': print('trees',sum((abs(a[:,0])<334)&(a[:,1]>0)&(a[:,1]<240)))
 elif o.name=='Terrain': print('terrain',np.unique(a[abs(a[:,1])<12,1]))
