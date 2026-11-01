from pathlib import Path
p=Path('work/high_detail.py');s=p.read_text(encoding='utf-8-sig')
s=s.replace("center=bpy.data.objects[axle_name].matrix_world.translation;rim=", "center=bpy.data.objects[axle_name].matrix_world.translation.copy();center.y=0;rim=")
s=s.replace("front=bpy.data.objects['FRONT_AXLE'].matrix_world.translation\n", "front=bpy.data.objects['FRONT_AXLE'].matrix_world.translation.copy();front.y=0\n")
s=s.replace("sc.render.image_settings.file_format='PNG';sc.camera.data.lens=65", "sc.render.image_settings.file_format='PNG';sc.camera.data.lens=65;sc.render.filepath=str(OUT/'OVERALL.png')\nfor name in ('FRONT_AXLE','REAR_AXLE'):\n    o=bpy.data.objects[name];transform=o.matrix_world.copy();transform.translation.y=0;o.matrix_world=transform")
p.write_text(s,encoding='utf-8');compile(s,str(p),'exec')
