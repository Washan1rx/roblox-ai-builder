import bpy
for name in ('Frame','ForkLower','Seat_Regular'):
 o=bpy.data.objects.get(name)
 print('LIVERY_MATERIALS',name,[(i,m.name if m else None) for i,m in enumerate(o.data.materials)])
 print('UVS',name,[(x.name,x.active_render) for x in o.data.uv_layers])
