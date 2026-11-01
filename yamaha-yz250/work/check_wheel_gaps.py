import bpy,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
for kind in ('FRONT','REAR'):
 center=bpy.data.objects[kind+'_AXLE'].matrix_world.translation
 for name in ('S13_'+kind+'_RIM','D05_'+kind+'_36_SPOKE_NIPPLES'):
  o=bpy.data.objects[name];rs=[math.hypot((o.matrix_world@v.co).x-center.x,(o.matrix_world@v.co).z-center.z) for v in o.data.vertices];print(name,min(rs),max(rs), 'center',list(center),'matrix',list(o.matrix_world.translation))
