import bpy,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
for name in ['Frame','Seat_Regular','250_Stock']:
 o=bpy.data.objects[name];verts=[o.matrix_world@v.co for v in o.data.vertices];tree=BVHTree.FromPolygons(verts,[list(p.vertices) for p in o.data.polygons]);hits=[]
 for x in [.64,.68,.72,.76]:
  for z in [.92,.94,.96]:
   p,n,idx,d=tree.ray_cast(Vector((x,-.4,z)),Vector((0,1,0)),.8)
   if p is not None:hits.append([x,z,round(p.y,5),idx])
 print('HITS',name,hits)
 if name=='Frame':
  for i,p in enumerate(o.data.polygons):
   pts=[verts[j] for j in p.vertices];c=sum(pts,Vector())/len(pts)
   if .61<c.x<.80 and .92<c.z<.985 and abs(c.y)>.055:print('FACE',i,[[round(k,5) for k in p] for p in pts])
