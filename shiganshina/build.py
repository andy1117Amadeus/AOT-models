import os,sys
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
for filename in ('refine.py','north.py'):
 exec(compile(open(filename,encoding='utf-8-sig').read(),filename,'exec'))
from look import look
cameras();look()
# Remove degenerate triangles carried over in one of the linked roof meshes.
import bmesh
for me in {o.data for o in sc.objects if o.name.startswith('Block ')}:
 if any(f.area<1e-9 for f in me.polygons):
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-9],context='FACES')
  bm.to_mesh(me);bm.free();me.update()
sc.camera=next(o for o in sc.objects if o.name.startswith('A |'))
sc.render.resolution_x=2560;sc.render.resolution_y=1440
sc.render.image_settings.color_depth='8'
sc.cycles.samples=64;sc.cycles.adaptive_threshold=.012
sc.cycles.use_adaptive_sampling=True
sc['District']='Shiganshina | intact southern district • study after the supplied anime references'
sc['Layout']='330 m arc and 300 m returns to Wall Maria. The avenue runs north along +Y. Canal at X 215.'
sc['Cameras']='A district, V survey, M east, R south panorama, S canal, H market, C gate, T northern ward. Original cameras 1–7 retained.'
bpy.context.view_layer.update()
for ob in bpy.context.selected_objects:ob.select_set(False)
bpy.context.view_layer.objects.active=sc.camera
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active
   space.clip_end=30000;space.clip_start=.15
   space.overlay.show_overlays=False;space.shading.type='SOLID';space.shading.color_type='MATERIAL'
   space.shading.light='STUDIO';space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
   rv=space.region_3d;rv.view_distance=885;rv.view_location=(0,-18,12)
   rv.view_rotation=sc.camera.rotation_euler.to_quaternion()
   rv.view_perspective='CAMERA';rv.view_camera_zoom=9
bpy.context.preferences.filepaths.save_version=0
assert bpy.ops.wm.save_as_mainfile(filepath=os.path.join(home,'shiganshina-refined.blend'),compress=True)=={'FINISHED'}
if '--' in sys.argv:render()

