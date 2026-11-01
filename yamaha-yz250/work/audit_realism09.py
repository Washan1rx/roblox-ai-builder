import bpy,pathlib,json,bmesh
from mathutils import Vector
out=pathlib.Path('work/audit09');out.mkdir(exist_ok=True);bpy.context.view_layer.update();report=[]
for o in bpy.context.scene.objects:
 if o.type in {'MESH','CURVE'} and not o.hide_render and o.name!='STUDIO_GROUND':
  pts=[o.matrix_world@Vector(p) for p in o.bound_box];report.append({'name':o.name,'bounds':[[round(min(p[k] for p in pts),4) for k in range(3)],[round(max(p[k] for p in pts),4) for k in range(3)]],'materials':[m.name for m in o.data.materials if m]})
(out/'objects.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
sc=bpy.context.scene;cam=sc.camera;sc.render.resolution_x=1600;sc.render.resolution_y=1200
for label,c,d,scale in [('LEFT',(.77,0,.65),(0,2,.1),2.3),('FRONT',(1.15,0,.68),(2,0,.12),1.6),('REAR',(.45,0,.65),(-2,0,.15),1.6),('COCKPIT',(1.05,0,1.12),(-.7,0,.8),.65)]:
 c=Vector(c);cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=c+Vector(d);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str((out/(label+'.png')).resolve());bpy.ops.render.render(write_still=True)
