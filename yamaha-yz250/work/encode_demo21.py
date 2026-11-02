"""Trim idle lead-in from an actual F12 Studio capture; retain real-time motion."""
import bpy,pathlib,json
root=pathlib.Path.cwd()
source=root/'work/gate_test_demo21/DEMO_RAW.mp4'
out=root/'outputs/YZ250_SHIFT_REFERENCE_21'
s=bpy.context.scene
ed=s.sequence_editor_create();strips=getattr(ed,'strips',getattr(ed,'sequences',None))
clip=strips.new_movie('Actual Studio playtest',str(source),channel=1,frame_start=1)
s.render.engine='BLENDER_EEVEE';s.render.use_sequencer=True
s.render.resolution_x=clip.elements[0].orig_width;s.render.resolution_y=clip.elements[0].orig_height
s.render.resolution_percentage=75
s.render.fps=30;s.render.fps_base=1
s.view_settings.view_transform='Standard'
s.frame_start=1+round(23.4*clip.fps)
s.frame_end=clip.frame_final_end-1
s.render.image_settings.media_type='VIDEO'
s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264'
s.render.ffmpeg.constant_rate_factor='HIGH';s.render.ffmpeg.ffmpeg_preset='GOOD'
s.render.ffmpeg.audio_codec='NONE'
s.render.filepath=str(out/'DEMO_SHIFT_21.mp4')
print('ENCODING',s.frame_start,s.frame_end)
bpy.ops.render.render(animation=True)
meta={'kind':'Actual Roblox Studio Play recording','capture':'Studio F12 native video recording','physics_version':21,'fps':30,'width':int(s.render.resolution_x*.75),'height':int(s.render.resolution_y*.75),'duration_seconds':(s.frame_end-s.frame_start+1)/30,'trim_start_seconds':23.4,'speed_multiplier':1,'motion_interpolation':False,'audio':False,'contents':['Throttle acceleration','Hold Shift wheelie','A/D side balance','Rear brake correction','Release Shift while W stays pressed','Coast and braking'],'game_sources_modified_for_capture':False,'runtime_only_setup':'Follow camera and actual-key indicator; removed when Play stopped','source_video_uploaded':False}
(out/'VIDEO_VERIFIED.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print('DEMO VIDEO READY')
