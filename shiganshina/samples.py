import bpy,collections
for name in ('Houses far','Houses street','Giant wall','Trees'):
 o=bpy.data.objects[name];m=o.data
 print(name,[(a.name,a.domain) for a in m.attributes],len(m.vertices))
 if name=='Trees':continue
 if name=='Giant wall':
  print(collections.Counter(round(v.co.z,2) for v in m.vertices if v.co.z>50))
  continue
 i=m.materials.find('Clay tile  /  Roof shader')
 faces=[p for p in m.polygons if p.material_index==i and p.area>17 and p.normal.z>.2]
 print('Planes',len(faces),collections.Counter(len(p.vertices) for p in faces))
 for p in faces[:4]:print(round(p.area,2),p.normal[:],[[round(x,2) for x in m.vertices[v].co] for v in p.vertices])
print('sky',bpy.context.scene.world.node_tree.nodes['Sky Texture'].sun_disc)
for mn in ['Clay tile  /  Roof shader','Clay tile  /  Beaver tail','Colossal ashlar  /  Face','Canal water']:
 m=bpy.data.materials[mn]
 print(mn,[(n.type,n.label) for n in m.node_tree.nodes if n.type in ('BSDF_PRINCIPLED','ATTRIBUTE','UVMAP')])

