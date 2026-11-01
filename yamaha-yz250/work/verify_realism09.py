import bpy,bmesh,pathlib,json,hashlib,math
from mathutils import Vector
root=pathlib.Path(bpy.data.filepath).parent;build=json.loads((root/'BUILD.json').read_text());source=pathlib.Path(build['source'])
assert hashlib.sha256(source.read_bytes()).hexdigest()==build['source_sha256']
original=pathlib.Path.home()/'Downloads/Yamahayz250.blend';assert hashlib.sha256(original.read_bytes()).hexdigest()=='0e9fc872d362746e401c70a11ac29ee495527fdc1282fc35ed9e09701c0b7cb9'
bpy.context.view_layer.update();tires={}
for kind in ('FRONT','REAR'):
 o=bpy.data.objects['R09_'+kind+'_ROAD_TIRE'];bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free();assert bad==0,(kind,bad)
 pts=[o.matrix_world@Vector(v) for v in o.bound_box];ground=min(p.z for p in pts);assert 0<ground<.002,ground
 tires[kind]={'vertices':len(o.data.vertices),'faces':len(o.data.polygons),'nonmanifold_edges':bad,'ground_clearance_m':ground}
disc=bpy.data.objects['R04_FRONT_270mm_ROTOR'];assert min((disc.matrix_world@v.co).y for v in disc.data.vertices)>.04
for name in ('Frame','250_Stock','ForkLower','ForkUpper_Fat','Seat_Regular','Swingarm'):assert bpy.data.objects[name].data.uv_layers.active
assert bpy.data.objects['Frame'].data.has_custom_normals
assert build['removed_footpeg_vertices']==20
images=[i for i in bpy.data.images if i.name.startswith("YZ's Hybrid Mod")];assert len(images)>=3 and all(i.packed_file and i.size[0]==2048 for i in images)
studio=set(bpy.data.collections['STUDIO'].all_objects);visible=[o for o in bpy.context.scene.objects if o not in studio and not o.hide_render and o.type in {'MESH','CURVE','FONT'}]
for o in visible:
 if o.type=='MESH':assert all(math.isfinite(x) for v in o.data.vertices for x in v.co),o.name
points=[o.matrix_world@Vector(v) for o in visible for v in o.bound_box];span=[max(p[k] for p in points)-min(p[k] for p in points) for k in range(3)]
assert 1.8<span[0]<2.5 and .65<span[1]<1.05 and 1.1<span[2]<1.5,span
# Static FBX export includes visible bike assemblies, excluding old hidden tires and studio.
bpy.ops.object.select_all(action='DESELECT')
for o in visible:o.hide_set(False);o.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in visible if o.type=='MESH');bpy.ops.object.convert(target='MESH');count=len(bpy.context.selected_objects)
bpy.ops.export_scene.fbx(filepath=str(root/'YZ250_SUPERMOTO_REALISM_09.fbx'),use_selection=True,object_types={'MESH'},use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True,axis_forward='-Z',axis_up='Y')
report={'blend':bpy.data.filepath,'sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'reopened':True,'source_08_preserved':True,'original_preserved':True,'uvs_and_packed_atlas':True,'body_custom_normals':True,'front_disc_side':'left','tires':tires,'span_m':span,'fbx_mesh_objects':count,'scope':'Photo-based refinement of the existing hybrid game asset; factory CAD accuracy is not claimed.'}
(root/'VERIFIED.json').write_text(json.dumps(report,indent=2),encoding='utf-8');(root.parent/'YZ250_CHAT_CONTROL/latest_result.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
refs=json.loads((root/'REFERENCES.json').read_text());refs['supermoto_build_photos']='https://oemdirtbikeparts.com/product/dirt-bike-supermoto-street-conversion/yamaha-2022-yz250/';(root/'REFERENCES.json').write_text(json.dumps(refs,indent=2),encoding='utf-8')
print('PASS09',json.dumps(report))
