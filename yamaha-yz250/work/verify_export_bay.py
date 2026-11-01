import bpy,pathlib,json,hashlib,math
from mathutils import Vector
root=pathlib.Path(bpy.data.filepath).parent;build=json.loads((root/'BUILD.json').read_text());source=pathlib.Path(build['source'])
assert hashlib.sha256(source.read_bytes()).hexdigest()==build['source_sha256']
original=pathlib.Path.home()/'Downloads/Yamahayz250.blend';assert hashlib.sha256(original.read_bytes()).hexdigest()=='0e9fc872d362746e401c70a11ac29ee495527fdc1282fc35ed9e09701c0b7cb9'
names=['Frame','250_Stock','ForkLower','ForkUpper_Fat','Seat_Regular','Swingarm']
for n in names:assert bpy.data.objects[n].data.uv_layers.active,n
images=[i for i in bpy.data.images if i.name.startswith("YZ's Hybrid Mod")];assert len(images)>=3 and all(i.packed_file and i.size[0]==2048 for i in images)
col=bpy.data.collections['ENGINE_BAY_DETAIL_08'];assert len(col.objects)>=50
bpy.context.view_layer.update();points=[]
for o in col.objects:
 assert all(math.isfinite(c) for c in o.matrix_world.translation),o.name
 if o.type=='MESH':assert len(o.data.polygons)>0 and all(math.isfinite(c) for v in o.data.vertices for c in v.co),o.name
 points.extend(o.matrix_world@Vector(v) for v in o.bound_box)
lo=[min(p[k] for p in points) for k in range(3)];hi=[max(p[k] for p in points) for k in range(3)]
assert .35<lo[0]<.7 and hi[0]<1.2 and lo[2]>.3 and hi[2]<1.1,(lo,hi)
# Export a static derivative. Conversion affects this process only; the verified blend stays intact.
bpy.ops.object.select_all(action='DESELECT');studio=set(bpy.data.collections['STUDIO'].all_objects)
for o in bpy.context.scene.objects:
 if o not in studio and not o.hide_render and o.type in {'MESH','CURVE','FONT'}:o.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in bpy.context.selected_objects if o.type=='MESH');bpy.ops.object.convert(target='MESH')
count=len(bpy.context.selected_objects)
bpy.ops.export_scene.fbx(filepath=str(root/'YZ250_SUPERMOTO_ENGINE_DETAIL.fbx'),use_selection=True,object_types={'MESH'},use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True,axis_forward='-Z',axis_up='Y')
report={'blend':bpy.data.filepath,'sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'reopened':True,'detail_objects':len(col.objects),'source_07_preserved':True,'original_preserved':True,'core_uv_maps_preserved':True,'packed_atlas_count':len(images),'detail_bounds':[lo,hi],'fbx_mesh_objects':count,'accuracy':'Artistic photo-based fit to the earlier hybrid game model, not factory CAD.'}
(root/'VERIFIED.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
(root.parent/'YZ250_CHAT_CONTROL/latest_result.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('VERIFIED',json.dumps(report))
