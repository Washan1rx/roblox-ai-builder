import bpy,bmesh,json,pathlib
from mathutils import Vector
bpy.context.view_layer.update();report={}
for name in ['Seat_Regular','Frame','250_Stock']:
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
  if name!='Frame' or hi[2]>.9:items.append({'n':len(arr),'lo':lo,'hi':hi})
 report[name]=items;bm.free()
pathlib.Path('work/inspect11.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
sc=bpy.context.scene;cam=sc.camera
for n,c,d,scale in [('SEAT',(.68,0,.94),(.1,-1,.4),.58),('STAYS',(.85,0,.7),(.1,-1,.3),.35),('TAIL',(.1,-.14,.85),(-1,-.2,.1),.25)]:
 c=Vector(c);cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=c+Vector(d);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(pathlib.Path('work/'+n+'_BEFORE11.png').resolve());bpy.ops.render.render(write_still=True)
