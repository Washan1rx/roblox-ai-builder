import bpy,bmesh
from mathutils import Vector
for name in ('ForkUpper_Fat','ForkLower'):
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001);seen=set();items=[]
 for v in bm.verts:
  if v in seen:continue
  stack=[v];seen.add(v);arr=[]
  while stack:
   n=stack.pop();arr.append(o.matrix_world@n.co)
   for e in n.link_edges:
    other=e.other_vert(n)
    if other not in seen:seen.add(other);stack.append(other)
  if len(arr)>12:items.append((len(arr),[[round(min(p[k] for p in arr),3) for k in range(3)],[round(max(p[k] for p in arr),3) for k in range(3)]]))
 print(name,sorted(items,reverse=True));bm.free()
