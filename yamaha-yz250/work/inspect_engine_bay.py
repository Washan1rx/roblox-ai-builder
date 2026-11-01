import bpy,bmesh,json
from mathutils import Vector
bpy.context.view_layer.update();o=bpy.data.objects['Frame'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001);seen=set();items=[]
for v in bm.verts:
 if v in seen:continue
 stack=[v];seen.add(v);arr=[]
 while stack:
  n=stack.pop();arr.append(o.matrix_world@n.co)
  for e in n.link_edges:
   other=e.other_vert(n)
   if other not in seen:seen.add(other);stack.append(other)
 if len(arr)>12:
  lo=[min(p[k] for p in arr) for k in range(3)];hi=[max(p[k] for p in arr) for k in range(3)]
  if hi[0]>.3 and lo[0]<1.1 and lo[2]<.85:items.append({'vertices':len(arr),'bounds':[[round(v,4) for v in lo],[round(v,4) for v in hi]]})
print(json.dumps(items,indent=2));bm.free()
