import bpy,pathlib,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=pathlib.Path(bpy.data.filepath).parent;build=json.loads((root/'BUILD.json').read_text());source=pathlib.Path(build['source']);assert hashlib.sha256(source.read_bytes()).hexdigest()==build['source_sha256']
original=pathlib.Path.home()/'Downloads/Yamahayz250.blend';assert hashlib.sha256(original.read_bytes()).hexdigest()=='0e9fc872d362746e401c70a11ac29ee495527fdc1282fc35ed9e09701c0b7cb9'
bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
def bvh(name):
 o=bpy.data.objects[name];mesh=bpy.data.meshes.new_from_object(o.evaluated_get(deps),depsgraph=deps);verts=[o.matrix_world@v.co for v in mesh.vertices];tree=BVHTree.FromPolygons(verts,[list(p.vertices) for p in mesh.polygons]);bpy.data.meshes.remove(mesh);return tree
overlaps=bvh('B08_Tank_underside').overlap(bvh('Seat_Regular'));assert len(overlaps)==0,('tank-seat intersecting triangles',len(overlaps))
for n in ('Frame','Seat_Regular','250_Stock','ForkUpper_Fat','Swingarm'):assert bpy.data.objects[n].data.uv_layers.active
assert bpy.data.objects['250_Stock'].data.has_custom_normals
assert not any(o.name.startswith(('B08_Head_stay_','B08_Stay_head_','B08_Stay_frame_','R09_SILENCER_OUTLET','R09_Silencer_recess')) for o in bpy.data.objects)
axis=Vector(build['outlet_axis']);center=Vector(build['outlet_center']);sleeve=bpy.data.objects['J11_HOLLOW_OUTLET_SLEEVE'];radii=[]
for v in sleeve.data.vertices[:96]:
 d=v.co-center;radii.append((d-axis*d.dot(axis)).length)
assert max(radii)-min(radii)<.000001
assert abs(sum(radii)/96-.012)<.000001
for side in ('-1','1'):
 assert bpy.data.objects.get('J11_HEAD_STAY_'+side) and bpy.data.objects.get('J11_STAY_HEX_BOTTOM_'+side)
assert bpy.data.objects.get('J11_HEAD_CAST_LUG') and bpy.data.objects.get('J11_LOWER_THROUGH_BOLT')
studio=set(bpy.data.collections['STUDIO'].all_objects);visible=[o for o in bpy.context.scene.objects if o not in studio and not o.hide_render and o.type in {'MESH','CURVE','FONT'}]
for o in visible:
 if o.type=='MESH':assert all(math.isfinite(c) for v in o.data.vertices for c in v.co),o.name
points=[o.matrix_world@Vector(v) for o in visible for v in o.bound_box];span=[max(p[k] for p in points)-min(p[k] for p in points) for k in range(3)];assert 1.9<span[0]<2.2 and .75<span[1]<.85 and 1.1<span[2]<1.4
bpy.ops.object.select_all(action='DESELECT')
for o in visible:o.hide_set(False);o.select_set(True)
bpy.context.view_layer.objects.active=bpy.data.objects['J11_ENDCAP_TRANSITION'];bpy.ops.object.convert(target='MESH');count=len(bpy.context.selected_objects)
bpy.ops.export_scene.fbx(filepath=str(root/'YZ250_SUPERMOTO_JOINT_REPAIR_11.fbx'),use_selection=True,object_types={'MESH'},use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True,axis_forward='-Z',axis_up='Y')
report={'blend':bpy.data.filepath,'sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'version':11,'source_10_preserved':True,'original_preserved':True,'tank_seat_intersecting_triangle_pairs':len(overlaps),'bore_radius_variation_m':max(radii)-min(radii),'bore_front_radius_m':sum(radii)/96,'head_stays_and_lug_present':True,'core_uvs_and_exhaust_custom_normals':True,'span_m':span,'fbx_mesh_objects':count,'roblox_import_tested':False}
(root/'VERIFIED.json').write_text(json.dumps(report,indent=2),encoding='utf-8');(root.parent/'YZ250_CHAT_CONTROL/latest_result.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('PASS11',json.dumps(report))
