import route
group('18  |  Walkthrough')
tour=O.new('Walkthrough • 24 fps',bpy.data.cameras.new('Moving camera'))
col.objects.link(tour);sc.camera=tour
tour.data.sensor_width=36;tour.data.clip_start=.08;tour.data.clip_end=30000
tour.rotation_mode='QUATERNION'
sc.timeline_markers.clear()
prev=None
for s,name in enumerate(['West aerial','The southern road','Gate passage','Torstrasse','The spring','Fischergasse','The canal','East aerial']):
 first=starts[s]
 sc.timeline_markers.new('%02d | %s'%(s+1,name),frame=first)
 for f in list(range(0,lengths[s]-1,3))+[lengths[s]-1]:
  eye,look,focal,exposure=route.pose(s,f)
  tour.location=eye;rot=(V(look)-V(eye)).to_track_quat('-Z','Y')
  if prev is not None and rot.dot(prev)<0:rot.negate()
  prev=rot.copy();tour.rotation_quaternion=rot
  tour.keyframe_insert('location',frame=first+f);tour.keyframe_insert('rotation_quaternion',frame=first+f)
  if f in (0,lengths[s]-1):
   tour.data.lens=focal;tour.data.keyframe_insert('lens',frame=first+f)
curves(tour);curves(tour.data)
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
sc.render.filepath='//takes/'
sc.view_settings.gamma=1.064;sc.view_settings.exposure=-3.56
sc.frame_set(1375)
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.clip_end=30000;v.region_3d.view_perspective='CAMERA'
  v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
