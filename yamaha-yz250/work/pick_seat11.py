import bpy
from mathutils import Vector
sc=bpy.context.scene;c=Vector((.68,0,.94));cam=sc.camera;cam.location=c+Vector((.1,-1,.4));cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();rotation=cam.rotation_euler.to_matrix();right=rotation@Vector((1,0,0));up=rotation@Vector((0,1,0));direction=rotation@Vector((0,0,-1))
for px,py in [(750,735),(800,735),(850,735),(900,735),(970,735),(800,725),(800,750)]:
 origin=cam.location+right*(px/1600-.5)*.58+up*(.5-py/1200)*(.58*.75);hit,p,n,idx,o,m=sc.ray_cast(deps,origin,direction)
 print(px,py,hit,o.name if o else None,idx,[round(v,5) for v in p])
 if hit and o.type=='MESH' and idx<len(o.data.polygons):print('VERTS',[(i,[round(x,5) for x in o.matrix_world@o.data.vertices[i].co]) for i in o.data.polygons[idx].vertices])
