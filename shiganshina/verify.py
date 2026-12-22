import bpy,sys,os,json,numpy as np
sys.path.insert(0,os.path.expanduser('~/.codex/skills/blender-asset-qa/scripts'))
import qa_check
s=bpy.context.scene
root=bpy.data.collections['Shiganshina  |  Second pass']
objects=[o for o in root.all_objects if o.type=='MESH']
stats={}
inspected=set()
for o in objects:
 m=o.data
 stats[o.name]=[len(m.vertices),len(m.polygons)]
 if m in inspected:continue
 inspected.add(m)
 a=np.empty(3*len(m.vertices),dtype='f');m.vertices.foreach_get('co',a)
 assert np.isfinite(a).all()
 assert all(m.materials) or not m.polygons
 stats[o.name]=[len(m.vertices),len(m.polygons)]
 small=sum(f.area<1e-9 for f in m.polygons)
 if small:print("zero area",o.name,small)
 assert not m.validate(verbose=False),o.name
print('New geometry',len(objects),'objects',sum(d[1] for d in stats.values()),'polygons')
print('Cameras',len([o for o in s.objects if o.type=='CAMERA']),s.camera.name)
print('files',len(bpy.data.images),[i.name for i in bpy.data.images if not i.packed_file],len(bpy.data.libraries))
for name in ('Lighter  01','Southern approach | winding tower','Stair lantern  |  89 175','Canal gantry  |  118','Clock dial  |  1','Spring  |  limestone terraces and eight jets'):
 r=qa_check.run(objects=[name],profile='render',uv=False,tol=.018)
 print(name,'pass',r['pass'],'errors',len(r['errors']),r['errors'][:6],'warnings',r['warnings'][:3],'skipped',r['skipped'],flush=True)
 stats[name+' check']=r
with open('geometry-review.json','w') as f:json.dump(stats,f,indent=1,default=str)
