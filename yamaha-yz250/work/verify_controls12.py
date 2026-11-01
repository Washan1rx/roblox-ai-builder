import bpy,bmesh,pathlib,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=pathlib.Path(bpy.data.filepath).parent;build=json.loads((root/'BUILD.json').read_text());source=pathlib.Path(build['source']);assert hashlib.sha256(source.read_bytes()).hexdigest()==build['source_sha256']
original=pathlib.Path.home()/'Downloads/Yamahayz250.blend';assert hashlib.sha256(original.read_bytes()).hexdigest()=='0e9fc872d362746e401c70a11ac29ee495527fdc1282fc35ed9e09701c0b7cb9'
assert sorted(build['native_components_replaced'])==[80,80,88]
assert not any(o.name.startswith(('R09_Bar_end_','R09_Reservoir_lid_','R09_Lever_pivot_')) for o in bpy.data.objects)
bpy.context.view_layer.update();parts={}
for name in ('H12_ROUND_GRIP_-1','H12_ROUND_GRIP_1','H12_LOWER_FORK_CLAMP_-1','H12_LOWER_FORK_CLAMP_1'):
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free();assert bad==0,(name,bad);parts[name]={'faces':len(o.data.polygons),'nonmanifold_edges':bad}
for n in ('Frame','250_Stock','Seat_Regular','ForkUpper_Fat','ForkLower','Swingarm'):assert bpy.data.objects[n].data.uv_layers.active
assert bpy.data.objects['ForkUpper_Fat'].data.has_custom_normals
native=bpy.data.objects['ForkUpper_Fat'];tree=BVHTree.FromPolygons([native.matrix_world@v.co for v in native.data.vertices],[list(p.vertices) for p in native.data.polygons]);errors=[]
for screw in build['control_screws']:
 hit=Vector(screw['surface']);p,n,i,d=tree.find_nearest(hit);assert d<.00001,(screw['name'],d);errors.append(d)
images=[i for i in bpy.data.images if i.name.startswith("YZ's Hybrid Mod") or i.name.startswith('RENTHAL_P275_OFFICIAL_REFERENCE')];assert len(images)>=4 and all(i.packed_file for i in images)
studio=set(bpy.data.collections['STUDIO'].all_objects);visible=[o for o in bpy.context.scene.objects if o not in studio and not o.hide_render and o.type in {'MESH','CURVE','FONT'}]
for o in visible:
 if o.type=='MESH':assert all(math.isfinite(c) for v in o.data.vertices for c in v.co),o.name
pts=[o.matrix_world@Vector(v) for o in visible for v in o.bound_box];span=[max(p[k] for p in pts)-min(p[k] for p in pts) for k in range(3)];assert 1.9<span[0]<2.2 and .75<span[1]<.85 and 1.1<span[2]<1.4
bpy.ops.object.select_all(action='DESELECT')
for o in visible:o.hide_set(False);o.select_set(True)
bpy.context.view_layer.objects.active=bpy.data.objects['H12_ROUND_GRIP_-1'];bpy.ops.object.convert(target='MESH');count=len(bpy.context.selected_objects)
bpy.ops.export_scene.fbx(filepath=str(root/'YZ250_SUPERMOTO_CONTROLS_REPAIR_12.fbx'),use_selection=True,object_types={'MESH'},use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True,axis_forward='-Z',axis_up='Y')
report={'blend':bpy.data.filepath,'sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'version':12,'source_11_preserved':True,'original_preserved':True,'parts':parts,'seated_control_screws':len(errors),'max_screw_surface_error_m':max(errors),'legacy_grips_and_lower_clamp_replaced':True,'core_uvs_and_custom_normals':True,'packed_source_images':len(images),'span_m':span,'fbx_mesh_objects':count,'roblox_import_tested':False}
(root/'VERIFIED.json').write_text(json.dumps(report,indent=2),encoding='utf-8');(root.parent/'YZ250_CHAT_CONTROL/latest_result.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('PASS12',json.dumps(report))
