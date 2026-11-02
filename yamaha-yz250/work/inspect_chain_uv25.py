import bpy,json,pathlib
latest=json.loads(pathlib.Path('outputs/YZ250_CHAT_CONTROL/latest_result.json').read_text(encoding='utf-8'))
bpy.ops.wm.open_mainfile(filepath=latest['blend'])
o=bpy.data.objects['Swingarm'];uv=o.data.uv_layers.active.data
faces=[]
for p in o.data.polygons:
 coords=[o.matrix_world@o.data.vertices[i].co for i in p.vertices]
 if all(v.y>.06 for v in coords) and any(v.x>.65 or v.x<-.06 for v in coords):
  faces.append({'verts':[list(v) for v in coords],'uv':[list(uv[i].uv) for i in p.loop_indices]})
print('CHAINFACES',json.dumps(faces[:12]))
for m in o.data.materials:
 if m.use_nodes:
  for n in m.node_tree.nodes:
   if n.type=='TEX_IMAGE':print('TEX',n.image.name,n.image.filepath,tuple(n.image.size))
