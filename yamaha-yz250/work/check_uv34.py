import bpy
from mathutils import Vector
from mathutils.geometry import barycentric_transform
o=bpy.data.objects['Frame'];o.data.calc_loop_triangles();uv=o.data.uv_layers.active.data
for side in (-1,1):
 print('SIDE',side)
 for x,z in ((1.0,.90),(1.05,.90),(1.0,.93)):
  hit,loc,n,face=o.ray_cast(o.matrix_world.inverted()@Vector((x,side*.7,z)),o.matrix_world.inverted().to_3x3()@Vector((0,-side,0)))
  for t in o.data.loop_triangles:
   if t.polygon_index!=face:continue
   a,b,c=[o.data.vertices[i].co for i in t.vertices];u,v,w=[Vector((*uv[i].uv,0)) for i in t.loops]
   q=barycentric_transform(loc,a,b,c,u,v,w)
   print(x,z,tuple(q));break
