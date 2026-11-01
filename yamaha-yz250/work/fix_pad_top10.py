import bpy,pathlib
from mathutils import Vector
o=bpy.data.objects['C10_RENTHAL_PRINT_TOP'];corners=[Vector((430/1520,1-1105/1520)),Vector((1262/1520,1-831/1520)),Vector((1262/1520,1-615/1520)),Vector((430/1520,1-861/1520))]
for loop in o.data.loops:
 j,i=divmod(loop.vertex_index,33);u=1-i/32;t=j/12;o.data.uv_layers.active.data[loop.index].uv=corners[0]*(1-u)*(1-t)+corners[1]*u*(1-t)+corners[2]*u*t+corners[3]*(1-u)*t
root=pathlib.Path(bpy.data.filepath).parent;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath);sc=bpy.context.scene;cam=sc.camera;c=Vector((.93,0,1.01));cam.data.type='ORTHO';cam.data.ortho_scale=.56;cam.location=c+Vector((-.1,0,1));cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(root/'TOP_CLEAN.png');bpy.ops.render.render(write_still=True)
