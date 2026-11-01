import bpy,pathlib,math,json
from mathutils import Vector
root=pathlib.Path(bpy.data.filepath).parent;out=root/'ALL_SIDES';out.mkdir(exist_ok=True)
sc=bpy.context.scene;cam=sc.camera;sc.render.resolution_x=1600;sc.render.resolution_y=1200;sc.render.resolution_percentage=100
center=Vector((.77,0,.64));views=[('01_RIGHT',(0,-1,.03),2.35),('02_FRONT_RIGHT',(1,-1,.26),2.35),('03_FRONT',(1,0,.02),1.62),('04_FRONT_LEFT',(1,1,.26),2.35),('05_LEFT',(0,1,.03),2.35),('06_REAR_LEFT',(-1,1,.25),2.35),('07_REAR',(-1,0,.02),1.62),('08_REAR_RIGHT',(-1,-1,.25),2.35),('09_TOP',(0,0,1),2.35)]
for label,direction,scale in views:
 d=Vector(direction).normalized();cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=center+d*4;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
print('ALL_SIDES_RENDERED',len(views))
