import bpy,pathlib,json,hashlib
from mathutils import Vector
root=pathlib.Path(bpy.data.filepath).parent
studio=bpy.data.collections.get('STUDIO_LIGHTS_AND_GROUND')
if studio:studio.hide_viewport=True
cam=bpy.context.scene.camera
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   for space in area.spaces:
    if space.type=='VIEW_3D' and space.region_3d:
     space.region_3d.view_location=(.73,0,.65);space.region_3d.view_distance=3.5;space.region_3d.view_rotation=cam.rotation_euler.to_quaternion();space.region_3d.view_perspective='PERSP';space.overlay.show_extras=False
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
record=json.loads((root/'VERIFIED.json').read_text(encoding='utf-8'));record['sha256']=hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest();record['rim_nipple_max_distance_m']={'front':.000356,'rear':.000601}
(root/'VERIFIED.json').write_text(json.dumps(record,indent=2),encoding='utf-8');(root.parent/'YZ250_CHAT_CONTROL'/'latest_result.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print('Saved final viewport and result record')
