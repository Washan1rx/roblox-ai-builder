import bpy,pathlib,math,json,hashlib,shutil
from mathutils import Matrix,Vector
OUT=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_LICENSED_BASE_07');OUT.mkdir(exist_ok=True)
source=pathlib.Path(bpy.data.filepath);sourcehash=hashlib.sha256(source.read_bytes()).hexdigest()
assetroot=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\work\source_asset')
# Select one mutually exclusive option of every author-provided assembly.
keep={'Frame','250_Stock','ForkLower','ForkUpper_Fat','Seat_Regular','Swingarm'}
for o in list(bpy.data.objects):
    if o.name not in keep:bpy.data.objects.remove(o,do_unlink=True)
    else:o.hide_render=False;o.hide_set(False)
authorcoll=bpy.data.collections.new('YZ250_AUTHOR_ASSEMBLIES');bpy.context.scene.collection.children.link(authorcoll)
for o in list(bpy.data.objects):
    for col in list(o.users_collection):col.objects.unlink(o)
    authorcoll.objects.link(o);o.hide_viewport=False;o.hide_render=False;o.hide_set(False)
bpy.context.view_layer.update()
# Standardize feet-based author coordinates to meters, X forward / Y width / Z up.
scale=.3048;rear_y=-2.20;rear_z=-1.52
transform=Matrix.Translation(Vector((-rear_y*scale,.0278*scale,.30-rear_z*scale)))@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Scale(scale,4)
for o in bpy.data.objects:
    basis=Matrix.LocRotScale(o.location.copy(),o.rotation_euler.to_quaternion(),o.scale.copy())
    o.matrix_world=transform@basis
bpy.context.view_layer.update()
texdir=OUT/'textures';texdir.mkdir(exist_ok=True)
textures={}
for key,filename in [('color',"YZ's Hybrid Mod Diffuse.png"),('normal',"YZ's Hybrid Mod Norm.png"),('spec',"YZ's Hybrid Mod Spec.png")]:
    shutil.copy2(assetroot/filename,texdir/filename);im=bpy.data.images.load(str(texdir/filename));im.pack();textures[key]=im
    if key!='color':im.colorspace_settings.name='Non-Color'
for mat in bpy.data.materials:
    mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear();out=nodes.new('ShaderNodeOutputMaterial');bs=nodes.new('ShaderNodeBsdfPrincipled');mat.node_tree.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
    color=nodes.new('ShaderNodeTexImage');color.image=textures['color'];mat.node_tree.links.new(color.outputs['Color'],bs.inputs['Base Color'])
    normal=nodes.new('ShaderNodeTexImage');normal.image=textures['normal'];nm=nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.5;mat.node_tree.links.new(normal.outputs['Color'],nm.inputs['Color']);mat.node_tree.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
    spec=nodes.new('ShaderNodeTexImage');spec.image=textures['spec'];ramp=nodes.new('ShaderNodeMapRange');ramp.inputs['From Min'].default_value=0;ramp.inputs['From Max'].default_value=1;ramp.inputs['To Min'].default_value=.65;ramp.inputs['To Max'].default_value=.22;mat.node_tree.links.new(spec.outputs['Color'],ramp.inputs['Value']);mat.node_tree.links.new(ramp.outputs['Result'],bs.inputs['Roughness'])
    bs.inputs['Metallic'].default_value=.65 if any(t in mat.name.lower() for t in ('reflection','shine','factory')) else .08
# Add previously modeled road-wheel assemblies. They are independent of the discarded body.
wheel_source=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_SUPERMOTO_06\YZ250_SUPERMOTO_06.blend')
with bpy.data.libraries.load(str(wheel_source),link=False) as (src,dst):
    dst.objects=[n for n in src.objects if n.startswith(('SM06_FRONT_','SM06_REAR_','D05_FRONT_HUB','D05_REAR_HUB','D05_FRONT_18_HOLE','D05_REAR_18_HOLE','D05_FRONT_SEAL','D05_REAR_SEAL','D05_FRONT_AXLE','D05_REAR_AXLE','D05_FRONT_DISC_BOLT','D05_REAR_DISC_BOLT','D05_FRONT_COLLAR','D05_REAR_COLLAR')) or n in ('R04_FRONT_270mm_ROTOR','R04_REAR_240mm_ROTOR','R04_FRONT_ROTOR_CARRIER','R04_REAR_ROTOR_CARRIER')]
wheelcoll=bpy.data.collections.new('SUPERMOTO_WHEELS');bpy.context.scene.collection.children.link(wheelcoll)
for o in dst.objects:
    if o is None:continue
    if o.hide_render:continue
    wheelcoll.objects.link(o)
    # Source wheel centers: rear (0,0,.30), front (1.485,0,.30).
    # Author body front axle approximated at transformed Y=2.65.
    if 'FRONT' in o.name:o.location.x+=(2.65-rear_y)*scale-1.485
# Studio scene uses real materials; no screenshot/photo planes.
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
sc.render.engine=next(e for e in ('BLENDER_EEVEE','BLENDER_EEVEE_NEXT') if e in {v.identifier for v in sc.render.bl_rna.properties['engine'].enum_items})
sc.render.resolution_x=1600;sc.render.resolution_y=1200;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.use_compositing=False;sc.render.use_sequencer=False
sc.world=bpy.data.worlds.new('AssetStudioWorld');sc.world.use_nodes=True;bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.75,.75,.75,1);bg.inputs['Strength'].default_value=.18
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=0
studio=bpy.data.collections.new('STUDIO');sc.collection.children.link(studio)
def linkstudio(o):
    for c in list(o.users_collection):c.objects.unlink(o)
    studio.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=200,location=(.7,0,-.002));floor=bpy.context.object;floor.name='STUDIO_GROUND';linkstudio(floor)
m=bpy.data.materials.new('StudioGround');m.diffuse_color=(.6,.6,.6,1);m.use_nodes=True;bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.6,.6,.6,1);bs.inputs['Roughness'].default_value=.7;floor.data.materials.append(m)
for name,pos,power,size in [('KEY',(1,-3,4),700,4),('FILL',(-2,-1,2.3),300,3),('RIM',(.5,3,3.5),800,3)]:
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;o=bpy.data.objects.new(name,data);studio.objects.link(o);o.location=pos;o.rotation_euler=(Vector((.7,0,.65))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;linkstudio(cam);sc.camera=cam;cam.data.lens=65
center=Vector((.73,0,.66));cam.location=center+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'PREVIEW.png')
credits=bpy.data.texts.new('AUTHOR_CREDITS_AND_PERMISSION');credits.write('Asset: YZ Hybrid Mod / YZ Premixers\nAuthor: yzmxer608 (yzed), original 2010 Yamaha model by DJ/Wilson; 250 expansion chamber by HAMMERDOWN, edited by yzmxer608. Further credits: DJ, p2sta, JvDL and other contributors named in the original release.\nSource: https://forum.mxsimulator.com/viewtopic.php?t=19679\nAuthor permission: Feel free to use whatever you want however you want, just give proper credit.\nAdaptation: standard materials restored, scale/orientation conversion, supermoto wheels assembled in Codex.\nThis is an older Yamaha hybrid game model, not a factory-accurate 2026 Yamaha CAD.\n')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_AUTHOR_BASE_07.blend'))
for label,direction in [('PREVIEW',(1.1,-2,.65)),('SIDE',(0,-1,.03)),('OPPOSITE',(-1.1,2,.65))]:
    cam.location=center+Vector(direction).normalized()*5.3;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
assert hashlib.sha256(source.read_bytes()).hexdigest()==sourcehash
(OUT/'source_report.json').write_text(json.dumps({'source':str(source),'source_sha256':sourcehash,'author_post':'https://forum.mxsimulator.com/viewtopic.php?t=19679','kept_assemblies':sorted(keep),'scale':scale,'status':'Candidate base under inspection'},indent=2),encoding='utf-8')
print('AUTHOR BASE PREVIEW READY')
