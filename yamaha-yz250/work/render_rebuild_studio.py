import bpy,math,pathlib
from mathutils import Vector
OUT=pathlib.Path(bpy.data.filepath).parent
sc=bpy.context.scene
sc.render.engine=next(e for e in ('BLENDER_EEVEE','BLENDER_EEVEE_NEXT') if e in {v.identifier for v in sc.render.bl_rna.properties['engine'].enum_items})
sc.render.resolution_x=1500;sc.render.resolution_y=1100;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.use_compositing=False;sc.render.use_sequencer=False
sc.world=bpy.data.worlds.new('R04_StudioWorld');sc.world.use_nodes=True
bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.8,.8,.8,1);bg.inputs['Strength'].default_value=.35
studio=bpy.data.collections.new('STUDIO_LIGHTS_AND_GROUND');sc.collection.children.link(studio)
def relink(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 studio.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=200,location=(.7,0,-.012));floor=bpy.context.object;floor.name='STUDIO_GROUND';relink(floor)
m=bpy.data.materials.new('StudioFloor');m.diffuse_color=(.65,.65,.65,1);m.use_nodes=True;bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.65,.65,.65,1);bs.inputs['Roughness'].default_value=.75;floor.data.materials.append(m)
for name,pos,power,size in [('KEY',(1,-3,4),1100,4),('FILL',(-2,-1,2.2),700,3),('RIM',(.5,3,3.5),1300,3)]:
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;o=bpy.data.objects.new(name,data);studio.objects.link(o);o.location=pos;o.rotation_euler=(Vector((.7,0,.65))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;cam.name='STUDIO_CAMERA';relink(cam);sc.camera=cam;cam.data.type='PERSP';cam.data.lens=65
center=Vector((.73,0,.65));cam.location=center+Vector((1.1,-2,.65)).normalized()*5.5;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'STUDIO.png')
# Reference images remain packed; previous files untouched.
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_REBUILD_04.blend'))
bpy.ops.render.render(write_still=True)
print('STUDIO RENDER SAVED')
