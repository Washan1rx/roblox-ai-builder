import bpy,pathlib,json,math
from mathutils import Vector
root=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_LICENSED_BASE_07')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/'YZ250_SUPERMOTO_STATIC.fbx'))
meshes=[o for o in bpy.data.objects if o.type=='MESH'];assert len(meshes)==85,len(meshes)
assert bpy.data.objects.get('Frame') and bpy.data.objects.get('250_Stock')
for n in ('Frame','250_Stock','ForkLower','ForkUpper_Fat'):assert bpy.data.objects[n].data.uv_layers.active
pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box];lo=[min(p[k] for p in pts) for k in range(3)];hi=[max(p[k] for p in pts) for k in range(3)];span=[b-a for a,b in zip(lo,hi)]
assert 1.8<span[0]<2.5 and .65<span[1]<1.05 and .9<span[2]<1.5,span
assert all(math.isfinite(x) for o in meshes for v in o.data.vertices for x in v.co)
(root/'FBX_ROUNDTRIP.json').write_text(json.dumps({'mesh_objects':len(meshes),'span_m':span,'uvs':'verified on core assemblies','validation':'Reimported in Blender; no Roblox Studio import performed'},indent=2),encoding='utf-8')
print('PASS FBX roundtrip:',len(meshes),'meshes, dimensions',span)
