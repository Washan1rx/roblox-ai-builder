import bpy,pathlib,json,math
from mathutils import Vector
root=pathlib.Path.cwd()/'outputs/YZ250_CLEAN_DRIVE_10';report=json.loads((root/'VERIFIED.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(root/'YZ250_SUPERMOTO_CLEAN_DRIVE_10.fbx'))
meshes=[o for o in bpy.data.objects if o.type=='MESH'];assert len(meshes)==report['fbx_mesh_objects'];assert bpy.data.objects.get('C10_REAR_44T_SPROCKET')
for name in ('Frame','250_Stock','Swingarm','C10_RENTHAL_PRINT_-1'):assert bpy.data.objects[name].data.uv_layers.active
pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box];span=[max(p[k] for p in pts)-min(p[k] for p in pts) for k in range(3)];assert max(abs(a-b) for a,b in zip(span,report['span_m']))<.001
(root/'FBX_ROUNDTRIP.json').write_text(json.dumps({'reimported_in_blender':True,'mesh_objects':len(meshes),'span_m':span,'sprocket_present':True,'pad_uvs_present':True,'roblox_import_tested':False},indent=2),encoding='utf-8');print('PASS10_FBX',len(meshes),span)
