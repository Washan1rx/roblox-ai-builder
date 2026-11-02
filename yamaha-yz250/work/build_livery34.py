import bpy, pathlib, json, hashlib
root=pathlib.Path.cwd();out=root/'outputs/YZ250_LIVERY_34';sc=bpy.context.scene
source=pathlib.Path(bpy.data.filepath)
fork=bpy.data.objects['ForkLower']
black=fork.data.materials[3].copy();black.name='LIVERY34_BlackForkGuards'
bs=next(n for n in black.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
for link in list(bs.inputs['Base Color'].links):black.node_tree.links.remove(link)
bs.inputs['Base Color'].default_value=(.008,.009,.012,1);black.diffuse_color=(.008,.009,.012,1)
fork.data.materials.append(black)
guard_index=len(fork.data.materials)-1
uv=fork.data.uv_layers.active.data
for face in fork.data.polygons:
 points=[uv[i].uv for i in face.loop_indices]
 u=sum(p.x for p in points)/len(points);v=sum(p.y for p in points)/len(points)
 if .71<u<.88 and .23<v<.405:face.material_index=guard_index
sc.render.engine='CYCLES';sc.cycles.samples=1;sc.cycles.device='CPU';sc.render.bake.margin=4
image=bpy.data.images.new('ForkLower_Color_34',2048,2048,alpha=False)
temp=[]
for i,old in enumerate(list(fork.data.materials)):
 mat=old.copy();fork.data.materials[i]=mat;temp.append((i,old,mat))
 nodes=mat.node_tree.nodes;links=mat.node_tree.links
 bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED');output=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
 em=nodes.new('ShaderNodeEmission');inp=bs.inputs['Base Color']
 if inp.is_linked:links.new(inp.links[0].from_socket,em.inputs['Color'])
 else:em.inputs['Color'].default_value=inp.default_value
 links.new(em.outputs[0],output.inputs['Surface'])
 target=nodes.new('ShaderNodeTexImage');target.image=image;nodes.active=target
bpy.ops.object.select_all(action='DESELECT');fork.hide_set(False);fork.select_set(True);bpy.context.view_layer.objects.active=fork
bpy.ops.object.bake(type='EMIT',use_clear=True)
image.filepath_raw=str(out/'textures/ForkLower_Color_34.png');image.file_format='PNG';image.save()
for i,old,mat in temp:fork.data.materials[i]=old
upper=bpy.data.objects['ForkUpper_Fat']
blue=bpy.data.materials.new('LIVERY34_BlueFrontPlate');blue.use_nodes=True
bs=next(n for n in blue.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.006,.013,.515,1);bs.inputs['Roughness'].default_value=.28
upper.data.materials.append(blue);idx=len(upper.data.materials)-1;uv=upper.data.uv_layers.active.data
for face in upper.data.polygons:
 points=[uv[i].uv for i in face.loop_indices];u=sum(p.x for p in points)/len(points);v=sum(p.y for p in points)/len(points)
 if .39<u<.545 and v<.155:face.material_index=idx
image=bpy.data.images.new('ForkUpper_Fat_Color_34',2048,2048,alpha=False);temp=[]
for i,old in enumerate(list(upper.data.materials)):
 mat=old.copy();upper.data.materials[i]=mat;temp.append((i,old,mat));nodes=mat.node_tree.nodes;links=mat.node_tree.links
 bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED');output=next(n for n in nodes if n.type=='OUTPUT_MATERIAL');em=nodes.new('ShaderNodeEmission');inp=bs.inputs['Base Color']
 if inp.is_linked:links.new(inp.links[0].from_socket,em.inputs['Color'])
 else:em.inputs['Color'].default_value=inp.default_value
 links.new(em.outputs[0],output.inputs['Surface']);target=nodes.new('ShaderNodeTexImage');target.image=image;nodes.active=target
bpy.ops.object.select_all(action='DESELECT');upper.hide_set(False);upper.select_set(True);bpy.context.view_layer.objects.active=upper
bpy.ops.object.bake(type='EMIT',use_clear=True);image.filepath_raw=str(out/'textures/ForkUpper_Fat_Color_34.png');image.file_format='PNG';image.save()
for i,old,mat in temp:upper.data.materials[i]=old
frame=bpy.data.objects['Frame'];atlas=bpy.data.images.load(str(out/'textures/Frame_Color_34.png'));atlas.pack()
for i,old in enumerate(list(frame.data.materials)):
 mat=bpy.data.materials.new('LIVERY34_Frame_'+str(i));mat.use_nodes=True
 bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=atlas
 mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
 orig=next((n for n in old.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if orig:
  bs.inputs['Metallic'].default_value=orig.inputs['Metallic'].default_value
  bs.inputs['Roughness'].default_value=orig.inputs['Roughness'].default_value
 frame.data.materials[i]=mat
for o in bpy.data.objects:
 if o.name.startswith(('USER_YZ_','USER_WHITE_SHROUD_SWEEP_')):o.hide_render=True;o.hide_set(True)
 if o.name in ('SM06_FRONT_17IN_RIM','SM06_REAR_17IN_RIM'):
  for i,old in enumerate(list(o.data.materials)):
   mat=old.copy();bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
   bs.inputs['Base Color'].default_value=(.006,.013,.515,1);o.data.materials[i]=mat
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'YZ250_LIVERY_34.blend'))
(out/'BUILD.json').write_text(json.dumps({'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'geometry_changed':False,'frame_atlas':'imagegen built-in','fork_guards':'native Blender material + emission bake','labels':['YZ 250F','YAMAHA'],'small_unreadable_reference_text_not_invented':True},indent=2),encoding='utf-8')
print('LIVERY34_READY',flush=True)
