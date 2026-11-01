import bpy,bmesh,json,pathlib
from mathutils import Vector
bpy.context.view_layer.update();report={}
for name in ('Frame','Swingarm','ForkUpper_Fat'):
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);seen=set();items=[]
 for v in bm.verts:
  if v in seen:continue
  stack=[v];seen.add(v);arr=[]
  while stack:
   a=stack.pop();arr.append(a)
   for e in a.link_edges:
    b=e.other_vert(a)
    if b not in seen:seen.add(b);stack.append(b)
  pts=[o.matrix_world@v.co for v in arr];lo=[min(p[k] for p in pts) for k in range(3)];hi=[max(p[k] for p in pts) for k in range(3)]
  if name=='Swingarm' or name=='Frame' and (lo[2]>.9 or hi[0]<.4):items.append({'n':len(arr),'lo':lo,'hi':hi})
 report[name]=items;bm.free()
for o in bpy.context.scene.objects:
 if o.type=='CURVE' and not o.hide_render:
  print('CURVE',o.name,[[list(p.co) for p in s.bezier_points] for s in o.data.splines])
pathlib.Path('work/audit10.json').write_text(json.dumps(report,indent=2));print('COMPONENTS',json.dumps(report))
