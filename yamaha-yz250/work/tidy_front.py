from pathlib import Path
p=Path('work/build_front_assembly.py');s=p.read_text(encoding='utf-8-sig');s=s.replace("output=OUT/'YZ250_STAGE02_ROLLING_CHASSIS.blend'", "for o in bpy.data.objects:\n    if o.type=='EMPTY' or 'PHOTO' in o.name.upper() or o.name.startswith('GUIDE_'):\n        o.hide_set(True);o.hide_render=True\noutput=OUT/'YZ250_STAGE02_ROLLING_CHASSIS.blend'")
p.write_text(s,encoding='utf-8')
