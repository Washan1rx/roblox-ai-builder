import bpy
from mathutils import Vector
bpy.context.view_layer.update();o=bpy.data.objects['ForkUpper_Fat'];uv=o.data.uv_layers.active;items=[]
for f in o.data.polygons:
 a=[uv.data[i].uv for i in f.loop_indices];u=sum(p.x for p in a)/len(a);v=sum(p.y for p in a)/len(a)
 if .63<u<1 and .56<v<.70:items.append(o.matrix_world@f.center)
print('Pad UV matches',len(items),'bounds',[[min(p[k] for p in items) for k in range(3)],[max(p[k] for p in items) for k in range(3)]] if items else [])
