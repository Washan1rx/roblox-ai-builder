import bpy,json,pathlib
latest=json.loads(pathlib.Path('outputs/YZ250_CHAT_CONTROL/latest_result.json').read_text(encoding='utf-8'))
bpy.ops.wm.open_mainfile(filepath=latest['blend'])
o=bpy.data.objects.get('Swingarm');print('SWING',o and len(o.data.vertices))
if o:
 print('MATERIALS',[(i,m.name) for i,m in enumerate(o.data.materials)])
 from collections import Counter
 print('FACES',dict(Counter(p.material_index for p in o.data.polygons)))
 import mathutils
 adj={v.index:set() for v in o.data.vertices}
 for e in o.data.edges:
  a,b=e.vertices;adj[a].add(b);adj[b].add(a)
 seen=set();islands=[]
 for v in adj:
  if v in seen:continue
  todo=[v];group=[];seen.add(v)
  while todo:
   n=todo.pop();group.append(n)
   for x in adj[n]:
    if x not in seen:seen.add(x);todo.append(x)
  coords=[o.matrix_world@o.data.vertices[i].co for i in group]
  lo=[min(v[j] for v in coords) for j in range(3)];hi=[max(v[j] for v in coords) for j in range(3)]
  islands.append({'vertices':len(group),'lo':lo,'hi':hi})
 print('ISLANDS',json.dumps(islands))
 for other in bpy.data.objects:
  if other.type=='MESH' and other.name in ['Swingarm','Frame','250_Stock']:
   print('OBJ',other.name,len(other.data.vertices),[m.name for m in other.data.materials])
