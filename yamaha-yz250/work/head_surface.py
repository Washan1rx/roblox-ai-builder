import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o=bpy.data.objects['Frame'];bpy.context.view_layer.update();vs=[o.matrix_world@v.co for v in o.data.vertices];bvh=BVHTree.FromPolygons(vs,[list(p.vertices) for p in o.data.polygons])
for x in [.70,.75,.8,.82,.84,.86,.88,.9,.92,.94,.96,.98]:
 for y in [0]:
  start=Vector((x,y,.9));hits=[]
  for i in range(12):
   hit,n,idx,d=bvh.ray_cast(start,Vector((0,0,-1)),.6)
   if hit is None:break
   hits.append(round(hit.z,4));start=hit-Vector((0,0,.0001))
  print('HEAD',x,hits)
