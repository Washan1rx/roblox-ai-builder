import bpy,pathlib
from mathutils import Vector
out=pathlib.Path('work').resolve();sc=bpy.context.scene;cam=sc.camera
for side in (-1,1):
 c=Vector((.76,0,.65));cam.location=c+Vector((.15,side*1.4,.32));cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=.72
 sc.render.resolution_x=1200;sc.render.resolution_y=1000;sc.render.filepath=str(out/('bay_before_'+str(side)+'.png'));bpy.ops.render.render(write_still=True)
