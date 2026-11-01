import bpy,json
bpy.context.view_layer.update();o=bpy.data.objects['250_Stock'];vs=[o.matrix_world@v.co for v in o.data.vertices]
for i,v in enumerate(vs):
 if v.x<.15 and v.z>.78:print('V',i,[round(c,6) for c in v])
for p in o.data.polygons:
 pts=[vs[i] for i in p.vertices];c=sum(pts,pts[0]*0)/len(pts)
 if c.x<.15 and c.z>.78:print('P',p.index,list(p.vertices),[round(v,6) for v in c])
