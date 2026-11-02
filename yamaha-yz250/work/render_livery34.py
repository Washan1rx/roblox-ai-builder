import bpy,pathlib
from mathutils import Vector
out=pathlib.Path.cwd()/'outputs/YZ250_LIVERY_34';sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.device='CPU';sc.cycles.use_denoising=True
sc.render.resolution_x=1280;sc.render.resolution_y=800;sc.render.resolution_percentage=100
center=Vector((.77,0,.66));cam=sc.camera
for name,d in [('PREVIEW_LEFT',Vector((1.2,-2,.8))),('PREVIEW_RIGHT',Vector((1.2,2,.8)))]:
 cam.location=center+d.normalized()*4.8;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
