import bpy,bmesh,math,pathlib
from mathutils import Vector
o=bpy.data.objects['Frame'];bpy.context.view_layer.update();bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001);seen=set();i=0
for v in bm.verts:
 if v in seen:continue
 stack=[v];seen.add(v);arr=[]
 while stack:
  a=stack.pop();arr.append(o.matrix_world@a.co)
  for e in a.link_edges:
   b=e.other_vert(a)
   if b not in seen:seen.add(b);stack.append(b)
 if len(arr)>12:
  lo=Vector(tuple(min(p[k] for p in arr) for k in range(3)));hi=Vector(tuple(max(p[k] for p in arr) for k in range(3)))
  if hi.x>.3 and lo.x<1.1 and lo.z<.85:
   c=(lo+hi)/2;print('PART',i,len(arr),list(c));d=bpy.data.curves.new(str(i),'FONT');d.body=str(i);d.size=.024;ob=bpy.data.objects.new('label',d);bpy.context.scene.collection.objects.link(ob);ob.location=(c.x,-.23,c.z);ob.rotation_euler=(math.pi/2,0,0);i+=1
sc=bpy.context.scene;cam=sc.camera;c=Vector((.76,0,.65));cam.location=c+Vector((0,-1.4,0));cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=.72;sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=1200;sc.render.resolution_y=1100;sc.render.filepath=str(pathlib.Path('work/bay_labels.png').resolve());bpy.ops.render.render(write_still=True)
