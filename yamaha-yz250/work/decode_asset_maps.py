import bpy,pathlib,json
from mathutils import Vector
root=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\work\source_asset');files=list((root/'extracted').rglob('*.psd'))
for path in files:
 try:
  image=bpy.data.images.load(str(path));print(path.name,list(image.size),image.channels)
  if image.size[0]:image.filepath_raw=str(root/(path.stem+'.png'));image.file_format='PNG';image.save()
 except Exception as e:print('PSD error',path.name,str(e))
for name in ['Frame','ForkLower','ForkUpper_Fat','250_Stock','Swingarm','Seat_Regular']:
 o=bpy.data.objects[name];points=[o.matrix_world@Vector(v) for v in o.bound_box]
 print(name,'bounds',[[min(v[k] for v in points) for k in range(3)],[max(v[k] for v in points) for k in range(3)]])
