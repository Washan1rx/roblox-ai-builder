import bpy,pathlib,json
from mathutils import Vector
root=pathlib.Path(bpy.data.filepath).parent
# Inspect new body bounds and UV sections to position marks on plastic, not on mechanical parts.
o=bpy.data.objects['Frame'];uv=o.data.uv_layers.active;regions=[]
for p in o.data.polygons:
 coords=[uv.data[i].uv for i in p.loop_indices];u=sum(v.x for v in coords)/len(coords);v=sum(v.y for v in coords)/len(coords)
 if .30<u<.72 and ((.27<v<.47) or (.04<v<.19)):
  center=o.matrix_world@p.center
  if center.z>.7 and center.x>.55:regions.append((list(center),u,v))
print('Shroud candidate centers:',regions[:60])
print('View settings',bpy.context.scene.view_settings.view_transform,bpy.context.scene.view_settings.look,'transparent',bpy.context.scene.render.film_transparent)
