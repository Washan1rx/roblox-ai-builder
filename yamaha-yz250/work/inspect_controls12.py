import bpy,bmesh,json,pathlib
from mathutils import Vector
bpy.context.view_layer.update();o=bpy.data.objects['ForkUpper_Fat'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);seen=set();items=[]
for v in bm.verts:
 if v in seen:continue
 stack=[v];seen.add(v);arr=[]
 while stack:
  a=stack.pop();arr.append(a)
  for e in a.link_edges:
   b=e.other_vert(a)
   if b not in seen:seen.add(b);stack.append(b)
 pts=[o.matrix_world@v.co for v in arr];lo=Vector(tuple(min(p[k] for p in pts) for k in range(3)));hi=Vector(tuple(max(p[k] for p in pts) for k in range(3)))
 if hi.z>1.04 or len(arr)==310:items.append({'n':len(arr),'lo':list(lo),'hi':list(hi)})
bm.free();pathlib.Path('work/controls12.json').write_text(json.dumps(items,indent=2));print(json.dumps(items))
sc=bpy.context.scene;cam=sc.camera
for name,c,d,scale in [('GRIP',(.999,-.31,1.184),(-.45,-1,.4),.27),('PLATE',(1.14,0,1.01),(1,0,.1),.40)]:
 c=Vector(c);cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=c+Vector(d);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(pathlib.Path('work/'+name+'_BEFORE12.png').resolve());bpy.ops.render.render(write_still=True)
