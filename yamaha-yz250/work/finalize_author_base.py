import bpy,pathlib,math,json,hashlib
from mathutils import Vector,Matrix
root=pathlib.Path(bpy.data.filepath).parent;col=bpy.data.collections['USER_RENTHAL_PAD']
for o in list(col.objects):
 if o.name.startswith('RENT_HAL_NAME_'):bpy.data.objects.remove(o,do_unlink=True)
fontpath=pathlib.Path(r'C:\Windows\Fonts\arialbi.ttf');white=bpy.data.materials['UserGraphicWhite']
for side in (-1,1):
 c=bpy.data.curves.new('Pad_Renthal_Word','FONT');c.body='RENTHAL';c.size=.028;c.align_x='CENTER';c.extrude=.0001
 if fontpath.exists():c.font=bpy.data.fonts.load(str(fontpath))
 o=bpy.data.objects.new('RENT_HAL_NAME_'+str(side),c);col.objects.link(o);o.location=(1.04+side*.0395,0,1.141)
 right=Vector((0,side,0));up=Vector((0,0,1));o.rotation_mode='QUATERNION';o.rotation_quaternion=Matrix((right,up,right.cross(up))).transposed().to_quaternion();c.materials.append(white)
# Remove unused missing editor-reference images from the old file.
for image in list(bpy.data.images):
 if image.users==0 and image.size[0]==0:bpy.data.images.remove(image)
# Store author/source information alongside the deliverable as well as inside it.
credits='''Base model: YZ Hybrid Mod / YZ Premixers\nAuthor release: https://forum.mxsimulator.com/viewtopic.php?t=19679\nReleased by yzmxer608 (yzed).\nOriginal 2010 Yamaha model: DJ/Wilson.\n250 expansion chamber: HAMMERDOWN, edited by yzmxer608.\nOther original credits: DJ, p2sta, JvDL; see release post for full acknowledgements.\nAuthor permission excerpt: Feel free to use whatever you want however you want, just give proper credit.\n\nAdaptation in this project: restored materials, meter-scale orientation, road wheels, axle alignment, gold fork material, blue/white shroud marks and replacement bar pad.\nThe model is based on an older-generation community game asset, not a newly built or factory-accurate 2026 YZ250.\nBrand names/artwork belong to their respective owners.\n'''
(root/'CREDITS_AND_SOURCE.txt').write_text(credits,encoding='utf-8')
sc=bpy.context.scene;cam=sc.camera;target=Vector((.77,0,.66));cam.location=target+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(root/'FINAL_PREVIEW.png')
bpy.ops.wm.save_as_mainfile(filepath=str(root/'YZ250_SUPERMOTO_AUTHOR_BASE.blend'))
# Export a static model copy, excluding lights, cameras, floor and unused source variants.
bpy.ops.object.select_all(action='DESELECT');deps=bpy.context.evaluated_depsgraph_get();temporary=[];exported=[]
studio=bpy.data.collections['STUDIO'];excluded=set(studio.all_objects)
for o in list(sc.objects):
 if o in excluded or o.hide_render or o.type not in {'MESH','CURVE','FONT'}:continue
 if o.type in {'CURVE','FONT'}:
  mesh=bpy.data.meshes.new_from_object(o.evaluated_get(deps),depsgraph=deps)
  copy=bpy.data.objects.new(o.name+'_EXPORT',mesh);sc.collection.objects.link(copy);copy.matrix_world=o.matrix_world.copy();temporary.append(copy);copy.select_set(True);exported.append(copy)
 else:o.select_set(True);exported.append(o)
try:
 bpy.ops.export_scene.fbx(filepath=str(root/'YZ250_SUPERMOTO_STATIC.fbx'),use_selection=True,object_types={'MESH'},use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True,axis_forward='-Z',axis_up='Y')
 print('FBX exported mesh objects:',len(exported))
except Exception as e:print('FBX export error:',str(e));raise
finally:
 for o in temporary:bpy.data.objects.remove(o,do_unlink=True)
# Final review images, from actual Blender geometry.
for label,c,d,distance in [('FINAL_PREVIEW',target,Vector((1.1,-2,.65)),5.3),('FINAL_COCKPIT',Vector((1.04,0,1.10)),Vector((-.65,0,.8)),1.05)]:
 cam.location=c+d.normalized()*distance;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(root/(label+'.png'));bpy.ops.render.render(write_still=True)
print('DELIVERABLES SAVED')
