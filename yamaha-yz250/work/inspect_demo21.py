"""Inspect the native Studio recording; keep analytical frames out of GitHub."""
import bpy,json,pathlib,sys
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
src=pathlib.Path(args[0]) if args else pathlib.Path.cwd()/'work/gate_test_demo21/DEMO_RAW.mp4'
out=pathlib.Path.cwd()/'work/gate_test_demo21';out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
ed=s.sequence_editor_create();strips=getattr(ed,'strips',getattr(ed,'sequences',None))
clip=strips.new_movie('Studio capture',str(src),channel=1,frame_start=1)
fps=clip.fps;duration=clip.frame_final_duration/fps
w=clip.elements[0].orig_width;h=clip.elements[0].orig_height
meta={'fps':fps,'frames':clip.frame_final_duration,'duration_seconds':duration,'width':w,'height':h,'metadata':dict(clip.metadata())}
(out/'metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print(json.dumps(meta))
s.render.engine='BLENDER_EEVEE';s.render.use_sequencer=True
s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
s.render.fps=round(fps);s.render.fps_base=round(fps)/fps
s.view_settings.view_transform='Standard'
s.render.image_settings.file_format='PNG'
for t in [0,round(duration*.25,2),round(duration*.45,2),round(duration*.6,2),round(duration*.75,2),round(duration*.97,2)]:
 s.frame_set(1+round(t*fps));s.render.filepath=str(out/f'frame_{t:.2f}.png');bpy.ops.render.render(write_still=True)
