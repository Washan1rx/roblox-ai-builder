import bpy,bmesh
from mathutils import Vector
bpy.context.view_layer.update();o=bpy.data.objects['ForkUpper_Fat'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001);uv=bm.loops.layers.uv.active;seen=set()
for v in bm.verts:
 if v in seen:continue
 stack=[v];seen.add(v);arr=[];faces=set()
 while stack:
  n=stack.pop();arr.append(o.matrix_world@n.co);faces.update(n.link_faces)
  for e in n.link_edges:
   other=e.other_vert(n)
   if other not in seen:seen.add(other);stack.append(other)
 if len(arr)<15:continue
 match=sum(.63<sum(l[uv].uv.x for l in f.loops)/len(f.loops)<1 and .56<sum(l[uv].uv.y for l in f.loops)/len(f.loops)<.70 for f in faces)
 if match:print(len(arr),'faces',len(faces),'padregion',match,'bounds',[[round(min(p[k] for p in arr),3) for k in range(3)],[round(max(p[k] for p in arr),3) for k in range(3)]])
