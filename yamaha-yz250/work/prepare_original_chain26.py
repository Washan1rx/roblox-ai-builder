"""Animate the UV strip already used by the original chain, keeping its mesh intact."""
import bpy,pathlib,array,json
root=pathlib.Path.cwd();out=root/'outputs/YZ250_ORIGINAL_CHAIN_26';out.mkdir(exist_ok=True)
source=root/'outputs/YZ250_STUDIO_FIX_13/textures/Swingarm_Color.png'
im=bpy.data.images.load(str(source),check_existing=False)
w,h=im.size;raw=array.array('f',[0])*(w*h*4);im.pixels.foreach_get(raw)
# All original chain side faces use this repeated horizontal UV band.
x0,x1=round(.097*w),round(.235*w);y0,y1=round(.463*h),round(.488*h)
for phase in range(4):
 data=array.array('f',raw)
 for y in range(y0,y1+1):
  for x in range(x0,x1):
   src=x0+(x-x0+round(phase*38/4))%(x1-x0)
   data[(y*w+x)*4:(y*w+x+1)*4]=raw[(y*w+src)*4:(y*w+src+1)*4]
 frame=bpy.data.images.new('OriginalChainPhase',width=w,height=h,alpha=True)
 frame.pixels.foreach_set(data);frame.file_format='PNG';frame.filepath_raw=str(out/f'CHAIN_PHASE_{phase}.png');frame.save();bpy.data.images.remove(frame)
(out/'UV_ANIMATION.json').write_text(json.dumps({'source':str(source.relative_to(root)),'rectangle_pixels':[x0,y0,x1,y1],'phases':4,'mesh_replaced':False,'new_chain_geometry':False},indent=2),encoding='utf-8')
print('Original chain UV frames prepared')
