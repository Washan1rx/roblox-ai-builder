import bpy,pathlib,json
from mathutils import Vector
root=pathlib.Path.cwd()/'outputs/YZ250_JOINT_REPAIR_11';report=json.loads((root/'VERIFIED.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(root/'YZ250_SUPERMOTO_JOINT_REPAIR_11.fbx'))
meshes=[o for o in bpy.data.objects if o.type=='MESH'];assert len(meshes)==report['fbx_mesh_objects']
for n in ('J11_ENDCAP_TRANSITION','J11_HOLLOW_OUTLET_SLEEVE','J11_HEAD_STAY_-1','J11_HEAD_STAY_1'):assert bpy.data.objects.get(n)
for n in ('Frame','Seat_Regular','250_Stock'):assert bpy.data.objects[n].data.uv_layers.active
pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box];span=[max(p[k] for p in pts)-min(p[k] for p in pts) for k in range(3)];assert max(abs(a-b) for a,b in zip(span,report['span_m']))<.001
(root/'FBX_ROUNDTRIP.json').write_text(json.dumps({'reimported_in_blender':True,'mesh_objects':len(meshes),'span_m':span,'repaired_parts_present':True,'core_uvs':True,'roblox_import_tested':False},indent=2),encoding='utf-8');print('PASS11_FBX',len(meshes),span)
