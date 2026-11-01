import bpy,bmesh,json
bpy.context.view_layer.update()
for name in ['Frame','ForkLower','ForkUpper_Fat','250_Stock']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001);seen=set()
 for v in bm.verts:
  if v in seen:continue
  arr=[];stack=[v];seen.add(v)
  while stack:
   a=stack.pop();arr.append(o.matrix_world@a.co)
   for e in a.link_edges:
    b=e.other_vert(a)
    if b not in seen:seen.add(b);stack.append(b)
  lo=[min(p[k] for p in arr) for k in range(3)];hi=[max(p[k] for p in arr) for k in range(3)]
  if len(arr)>8 and (name in ['ForkLower','ForkUpper_Fat'] or lo[2]<.5 and max(abs(lo[1]),abs(hi[1]))>.14):print(name,len(arr),[[round(x,4) for x in lo],[round(x,4) for x in hi]])
 bm.free()
