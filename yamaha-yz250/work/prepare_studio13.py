import bpy,pathlib,json,math,hashlib
ROOT=pathlib.Path.cwd();OUT=ROOT/'outputs/YZ250_STUDIO_FIX_13';OUT.mkdir(exist_ok=True);textures=OUT/'textures';textures.mkdir(exist_ok=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=1;sc.cycles.use_denoising=False;sc.cycles.device='CPU';sc.render.bake.margin=4
native={'Frame','ForkLower','ForkUpper_Fat','Seat_Regular','Swingarm','250_Stock'};studio=set(bpy.data.collections['STUDIO'].all_objects);manifest={};bakes=[]
def srgb(x):return 12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055
for o in bpy.context.scene.objects:
 if o in studio or o.hide_render or o.type not in {'MESH','CURVE','FONT'}:continue
 mat=o.data.materials[0] if o.data.materials else None;bs=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if mat and mat.use_nodes else None
 c=list(bs.inputs['Base Color'].default_value[:3]) if bs else list(mat.diffuse_color[:3]) if mat else [.3,.3,.3]
 metal=bs.inputs['Metallic'].default_value if bs else 0;rough=bs.inputs['Roughness'].default_value if bs else .5
 manifest[o.name]={'rgb':[round(srgb(max(0,min(1,v)))*255) for v in c],'material':'Metal' if metal>.45 else 'SmoothPlastic','reflectance':.05 if metal>.6 else 0,'preserve_texture':o.name in native or o.name.startswith('C10_RENTHAL_PRINT'),'bake_file':o.name+'_Color.png' if o.name in native else None}
 if o.name not in native:continue
 image=bpy.data.images.new('STUDIO13_'+o.name,2048,2048,alpha=False);image.generated_color=(.1,.1,.1,1);image.colorspace_settings.name='sRGB'
 for index,old in enumerate(list(o.data.materials)):
  if not old:continue
  mat=old.copy();mat.name='STUDIO13_'+o.name+'_'+str(index);o.data.materials[index]=mat;nodes=mat.node_tree.nodes;links=mat.node_tree.links;bs=next((n for n in nodes if n.type=='BSDF_PRINCIPLED'),None);out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL');em=nodes.new('ShaderNodeEmission')
  if bs:
   inp=bs.inputs['Base Color']
   if inp.is_linked:links.new(inp.links[0].from_socket,em.inputs['Color'])
   else:em.inputs['Color'].default_value=inp.default_value
  for l in list(out.inputs['Surface'].links):links.remove(l)
  links.new(em.outputs[0],out.inputs['Surface']);target=nodes.new('ShaderNodeTexImage');target.image=image
  for n in nodes:n.select=False
  target.select=True;nodes.active=target
 bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.bake(type='EMIT',use_clear=True);image.filepath_raw=str(textures/(o.name+'_Color.png'));image.file_format='PNG';image.save();bakes.append(o.name);print('BAKED',o.name,flush=True)
(OUT/'MATERIAL_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');(OUT/'BUILD.json').write_text(json.dumps({'source':bpy.data.filepath,'source_sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'baked_assemblies':bakes,'source_preserved':True},indent=2),encoding='utf-8');print('STUDIO13_TEXTURES_READY',flush=True)
