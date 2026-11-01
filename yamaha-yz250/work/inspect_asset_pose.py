import bpy,json
print('frame',bpy.context.scene.frame_current)
for o in bpy.data.objects:
 print(o.name,'loc',list(o.location),'rotation',list(o.rotation_euler),'scale',list(o.scale),'parent',o.parent.name if o.parent else '', 'animation',str(o.animation_data),'constraints',[c.type for c in o.constraints])
 print('matrix rows',*[list(row) for row in o.matrix_world])
