import bpy,pathlib
from mathutils import Vector
sc=bpy.context.scene;cam=sc.camera;out=pathlib.Path(bpy.data.filepath).parent/'ALL_SIDES';c=Vector((.77,0,.62))
for label,d in [('03_FRONT',(1,0,.02)),('07_REAR',(-1,0,.02))]:
 cam.data.type='ORTHO';cam.data.ortho_scale=1.86;cam.location=c+Vector(d).normalized()*4;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x=1600;sc.render.resolution_y=1200;sc.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
