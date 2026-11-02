import bpy,pathlib,json
import math
p=pathlib.Path(r'C:\Users\vladr\Videos\NVIDIA\Desktop\Desktop 2026.11.02 - 11.37.38.02.mp4')
out=pathlib.Path.cwd()/'work/gate_test_video21';out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE';s.render.use_sequencer=True
ed=s.sequence_editor_create();strips=getattr(ed,'strips',getattr(ed,'sequences',None))
strip=strips.new_movie('Reference',str(p),channel=1,frame_start=1)
strip.transform.rotation=math.pi
fps=strip.fps
s.render.fps=round(fps);s.render.fps_base=round(fps)/fps
s.render.resolution_x=2560;s.render.resolution_y=1440;s.render.resolution_percentage=100
print('TRANSFORM',strip.transform.rotation,strip.transform.scale_x,strip.transform.scale_y,strip.use_flip_x,strip.use_flip_y)
print('METADATA',dict(strip.metadata()))
s.render.image_settings.file_format='PNG';s.view_settings.view_transform='Standard'
meta={'fps':fps,'frames':strip.frame_final_duration,'duration':strip.frame_final_duration/fps,'source_width':strip.elements[0].orig_width,'source_height':strip.elements[0].orig_height}
(out/'metadata.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta))
duration=meta['duration']
for i in range(0,int(duration),max(1,int(duration/12))):
 s.frame_set(1+round(i*fps));s.render.filepath=str(out/f'frame_{i:03d}.png');bpy.ops.render.render(write_still=True)
print('REFERENCE FRAMES READY')
