import bpy,json
for n in ('Frame','ForkUpper_Fat','ForkLower','250_Stock','Seat_Regular','Swingarm'):
 o=bpy.data.objects[n];print(n,'ACTIVE',o.data.uv_layers.active_index,[(u.name,u.active_render,len(u.data),[[round(min(d.uv[k] for d in u.data),4),round(max(d.uv[k] for d in u.data),4)] for k in (0,1)]) for u in o.data.uv_layers])
