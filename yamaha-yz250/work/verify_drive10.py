import bpy,bmesh,pathlib,json,hashlib,math
from mathutils import Vector
root=pathlib.Path(bpy.data.filepath).parent;build=json.loads((root/'BUILD.json').read_text());source=pathlib.Path(build['source']);assert hashlib.sha256(source.read_bytes()).hexdigest()==build['source_sha256']
original=pathlib.Path.home()/'Downloads/Yamahayz250.blend';assert hashlib.sha256(original.read_bytes()).hexdigest()=='0e9fc872d362746e401c70a11ac29ee495527fdc1282fc35ed9e09701c0b7cb9'
for name in ('Frame','Swingarm','250_Stock','ForkUpper_Fat','ForkLower','Seat_Regular'):assert bpy.data.objects[name].data.uv_layers.active
assert bpy.data.objects['Frame'].data.has_custom_normals and bpy.data.objects['Swingarm'].data.has_custom_normals
assert sorted(build['pruned_swingarm_components_vertices'])==[16,16,24]
assert build['removed_old_vent_components']==[32]
assert not any(o.name.startswith(('R09_CHAIN_GUIDE','R09_Chain_guide','RENT_HAL_NAME','PAD_R_MARK')) for o in bpy.data.objects)
star=bpy.data.objects['C10_REAR_44T_SPROCKET'];bm=bmesh.new();bm.from_mesh(star.data);assert all(e.is_manifold for e in bm.edges);bm.free()
assert len([o for o in bpy.data.objects if o.name.startswith('C10_SPROCKET_BOLT_')])==6
image=next(i for i in bpy.data.images if i.name.startswith('RENTHAL_P275_OFFICIAL_REFERENCE'));assert image.packed_file and image.size[0]>=1500
for side in ('-1','1','TOP'):assert bpy.data.objects['C10_RENTHAL_PRINT_'+side].data.uv_layers.active
# Compare the new ring radius / plane with the native chain vertices near its rear arc.
bpy.context.view_layer.update();arm=bpy.data.objects['Swingarm'];center=Vector(build['sprocket']['center']);chain=[]
for v in arm.data.vertices:
 p=arm.matrix_world@v.co;r=math.hypot(p.x-center.x,p.z-center.z)
 if p.x<center.x+.01 and p.y>.06 and .10<r<.125:chain.append(p)
assert len(chain)>=8
chain_y=sum(p.y for p in chain)/len(chain);assert abs(chain_y-center.y)<.012,(chain_y,center.y)
radius=sum(math.hypot(p.x-center.x,p.z-center.z) for p in chain)/len(chain);assert abs(radius-build['sprocket']['pitch_radius_m'])<.009,radius
studio=set(bpy.data.collections['STUDIO'].all_objects);visible=[o for o in bpy.context.scene.objects if o not in studio and not o.hide_render and o.type in {'MESH','CURVE','FONT'}]
for o in visible:
 if o.type=='MESH':assert all(math.isfinite(c) for v in o.data.vertices for c in v.co),o.name
points=[o.matrix_world@Vector(v) for o in visible for v in o.bound_box];span=[max(p[k] for p in points)-min(p[k] for p in points) for k in range(3)];assert 1.9<span[0]<2.2 and .75<span[1]<.85 and 1.1<span[2]<1.4
bpy.ops.object.select_all(action='DESELECT')
for o in visible:o.hide_set(False);o.select_set(True)
bpy.context.view_layer.objects.active=star;bpy.ops.object.convert(target='MESH');count=len(bpy.context.selected_objects)
bpy.ops.export_scene.fbx(filepath=str(root/'YZ250_SUPERMOTO_CLEAN_DRIVE_10.fbx'),use_selection=True,object_types={'MESH'},use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True,axis_forward='-Z',axis_up='Y')
report={'blend':bpy.data.filepath,'sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'version':10,'source_09_preserved':True,'original_preserved':True,'core_uvs_custom_normals':True,'renthal_official_artwork_packed':True,'sprocket_teeth':44,'sprocket_bolts':6,'chain_plane_y_m':chain_y,'sprocket_plane_y_m':center.y,'chain_rear_arc_radius_m':radius,'sprocket_pitch_radius_m':build['sprocket']['pitch_radius_m'],'removed_detached_components':build['pruned_swingarm_components_vertices'],'span_m':span,'fbx_mesh_objects':count,'roblox_import_tested':False}
(root/'VERIFIED.json').write_text(json.dumps(report,indent=2),encoding='utf-8');(root.parent/'YZ250_CHAT_CONTROL/latest_result.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('PASS10',json.dumps(report))
