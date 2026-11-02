from pathlib import Path
import bpy,math,sys
src=sys.argv[sys.argv.index('--')+1]
out=Path.cwd()/'work/gate_test_entry32';out.mkdir(exist_ok=True)
s=bpy.context.scene;clip=s.sequence_editor_create().strips.new_movie('Reference',src,channel=1,frame_start=1)
clip.transform.rotation=math.pi;s.render.engine='BLENDER_EEVEE';s.render.use_sequencer=True
s.render.resolution_x=2560;s.render.resolution_y=1440;s.render.resolution_percentage=50
s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG'
for t in [0,1,2,3,4,5,6,7,8,10,12,14,16,18,20,22,23.5]:
 s.frame_set(1+round(t*clip.fps));s.render.filepath=str(out/f'reference_{t:.1f}.png');bpy.ops.render.render(write_still=True)
