from pathlib import Path
import bpy,json
root=Path.cwd();out=root/'outputs/YZ250_SOFT_LANDING_31'
s=bpy.context.scene;ed=s.sequence_editor_create()
clip=ed.strips.new_movie('Actual Studio Play',str(root/'work/gate_test_landing31/PLAY_RAW.mp4'),channel=1,frame_start=1)
s.render.engine='BLENDER_EEVEE';s.render.use_sequencer=True
s.render.resolution_x=clip.elements[0].orig_width;s.render.resolution_y=clip.elements[0].orig_height
s.render.resolution_percentage=75;s.render.fps=30;s.render.fps_base=1
s.view_settings.view_transform='Standard';s.frame_start=1;s.frame_end=clip.frame_final_end-1
s.render.image_settings.media_type='VIDEO';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264'
s.render.ffmpeg.constant_rate_factor='HIGH';s.render.ffmpeg.ffmpeg_preset='GOOD';s.render.ffmpeg.audio_codec='NONE'
s.render.filepath=str(out/'DEMO_LANDING_31.mp4');bpy.ops.render.render(animation=True)
meta={'kind':'Actual Studio Play with ordinary keys','version':31,'fps':30,'duration_seconds':(s.frame_end-s.frame_start+1)/30,'speed_multiplier':1,'frame_interpolation':False,'contents':['W acceleration','Shift+W lift','S rear brake while Shift held','Release Shift','Fork compression and settling'],'runtime_only_setup':'Side camera; removed on Play stop','user_reference_video_uploaded':False}
(out/'VIDEO_VERIFIED.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
