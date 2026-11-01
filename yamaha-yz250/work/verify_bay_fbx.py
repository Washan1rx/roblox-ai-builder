import bpy,pathlib,json,math
from mathutils import Vector
root=pathlib.Path.cwd()/'outputs/YZ250_ENGINE_BAY_08';expected=json.loads((root/'VERIFIED.json').read_text())['fbx_mesh_objects']
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(root/'YZ250_SUPERMOTO_ENGINE_DETAIL.fbx'))
meshes=[o for o in bpy.data.objects if o.type=='MESH'];assert len(meshes)==expected,(len(meshes),expected)
for n in ('Frame','250_Stock','ForkLower','ForkUpper_Fat'):assert bpy.data.objects[n].data.uv_layers.active
pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box];span=[max(p[k] for p in pts)-min(p[k] for p in pts) for k in range(3)]
assert 1.8<span[0]<2.5 and .65<span[1]<1.05 and .9<span[2]<1.5,span
assert all(math.isfinite(x) for o in meshes for v in o.data.vertices for x in v.co)
(root/'FBX_ROUNDTRIP.json').write_text(json.dumps({'mesh_objects':len(meshes),'span_m':span,'core_uvs':True,'reimported_in_blender':True},indent=2),encoding='utf-8');print('PASS FBX ROUNDTRIP',len(meshes),span)
