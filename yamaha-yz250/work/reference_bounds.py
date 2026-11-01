import bpy,json
from mathutils import Vector
for name in ['YZ250_S4_08_FRONT_NUMBER_PLATE','YZ250_S4_09_FRONT_FENDER','S14_HANDLEBAR','S14_FORK_SLIDER_-1','S14_FORK_UPPER_-1']:
 o=bpy.data.objects[name];v=[o.matrix_world@Vector(p) for p in o.bound_box];print(name,'BOUNDS',[[min(x[k] for x in v) for k in range(3)],[max(x[k] for x in v) for k in range(3)]])
