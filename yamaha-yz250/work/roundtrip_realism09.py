import bpy,pathlib,json,math
from mathutils import Vector
root=pathlib.Path.cwd()/'outputs/YZ250_REALISM_09';report=json.loads((root/'VERIFIED.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(root/'YZ250_SUPERMOTO_REALISM_09.fbx'))
meshes=[o for o in bpy.data.objects if o.type=='MESH'];assert len(meshes)==report['fbx_mesh_objects']
for name in ('Frame','250_Stock','ForkLower','ForkUpper_Fat'):assert bpy.data.objects[name].data.uv_layers.active
assert bpy.data.objects.get('R09_FRONT_ROAD_TIRE') and not bpy.data.objects.get('SM06_FRONT_ROAD_TIRE')
pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box];span=[max(p[k] for p in pts)-min(p[k] for p in pts) for k in range(3)];assert max(abs(a-b) for a,b in zip(span,report['span_m']))<.001
assert all(math.isfinite(c) for o in meshes for v in o.data.vertices for c in v.co)
(root/'FBX_ROUNDTRIP.json').write_text(json.dumps({'reimported_in_blender':True,'mesh_objects':len(meshes),'span_m':span,'core_uvs':True,'hidden_legacy_tires_excluded':True},indent=2),encoding='utf-8');print('PASS09_FBX',len(meshes),span)
