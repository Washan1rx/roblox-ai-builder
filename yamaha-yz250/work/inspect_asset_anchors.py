import bpy,pathlib,json,math
from mathutils import Vector
for name in ('ForkLower','Swingarm'):
 o=bpy.data.objects[name];points=[o.matrix_world@v.co for v in o.data.vertices]
 selected=sorted(points,key=lambda p:p.z)[:35] if name=='ForkLower' else sorted(points,key=lambda p:p.y)[:45]
 print(name,[(round(p.x,4),round(p.y,4),round(p.z,4)) for p in selected])
