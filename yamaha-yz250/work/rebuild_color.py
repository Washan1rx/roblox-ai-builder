import bpy,pathlib
root=pathlib.Path(bpy.data.filepath).parent
sc=bpy.context.scene;sc.view_settings.exposure=-.65
changes=[('R04_YamahaBlue',(.003,.008,.28)),('R04_BlueSeat',(.003,.009,.095))]
for name,color in changes:
 m=bpy.data.materials.get(name)
 if m:
  m.diffuse_color=(*color,1);bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(*color,1)
for name in ('R04_FRONT_TIRE','R04_REAR_TIRE','R04_FRONT_TREAD_220_BLOCKS','R04_REAR_TREAD_220_BLOCKS'):
 m=bpy.data.objects[name].data.materials[0];m.diffuse_color=(.005,.006,.008,1);bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.005,.006,.008,1)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
bpy.ops.render.render(write_still=True)
print('COLOR PASS SAVED')
