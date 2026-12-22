import bpy,sys,os
sys.path.insert(0,os.path.expanduser('~/.codex/skills/blender-asset-qa/scripts'))
import qa_check
for name,frames in [('Draught horse 01',(689,797,869)),('Draught horse 02',(950,1110,1201))]:
 for f in frames:
  bpy.context.scene.frame_set(f)
  r=qa_check.run(objects=[name],profile='render',uv=False,tol=.018,eps=.00001)
  print(name,f,'10 micron overlap test',r['pass'],r['errors'][:2],flush=True)
