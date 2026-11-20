"""Local Pillow + FFmpeg 2D animation demo. No external AI/API needed."""
import argparse
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 576, 1024
FPS = 24

def render_frame(t):
    off = t >= 5
    im = Image.new('RGB', (W,H), (7,13,29) if off else (14,24,52))
    d = ImageDraw.Draw(im)
    # stars and moon
    for i in range(28):
        x=(i*137+43)%W; y=(i*71+27)%420
        d.ellipse((x,y,x+2,y+2),fill=(95,111,140))
    d.ellipse((420,75,485,140),fill=(173,183,201) if off else (242,234,190))
    # layered skyline and buildings
    for i,(x,y,w,h) in enumerate([(0,360,118,470),(103,290,133,540),(224,400,120,430),(333,245,154,585),(472,345,140,485)]):
        d.rectangle((x,y,x+w,y+h),fill=(23,31,47) if off else (37,48,72),outline=(68,75,91))
        for wx in range(x+15,x+w-10,28):
            for wy in range(y+26,y+h-20,39):
                d.rectangle((wx,wy,wx+13,wy+20),fill=(21,29,43) if off else ((255,204,92) if (wx+wy)//7%5 else (98,155,195)))
    # street, pavement, road marks
    d.rectangle((0,815,W,890),fill=(61,65,76) if not off else (38,42,54))
    d.rectangle((0,890,W,H),fill=(32,36,47) if not off else (20,24,34))
    for x in range(10,W,120):
        d.rounded_rectangle((x,961,x+67,967),radius=3,fill=(130,131,120) if not off else (65,69,75))
    # street lights
    for x in (80,496):
        d.line((x,790,x,564),fill=(110,116,129),width=9)
        d.line((x,564,x+36,564),fill=(110,116,129),width=7)
        d.ellipse((x+24,559,x+49,577),fill=(37,42,53) if off else (255,225,125))
        if not off:
            d.polygon([(x+29,577),(x-35,814),(x+110,814),(x+45,577)],fill=(65,63,56))
    # walking character; freezes and looks up after blackout
    walking = not off
    cx = int(130 + min(t,5)*39)
    cy = 765 + (int(3*math.sin(t*14)) if walking else 0)
    swing = math.sin(t*9) if walking else 0
    skin=(229,170,119); coat=(49,139,190); pants=(42,57,84)
    # legs and shoes
    for side in (-1,1):
        sx=cx+side*17
        dx=int(side*20*swing) if walking else side*7
        d.line((sx,cy+60,sx+dx,cy+124),fill=pants,width=17)
        d.ellipse((sx+dx-15,cy+116,sx+dx+16,cy+134),fill=(13,18,29))
    # torso
    d.rounded_rectangle((cx-36,cy-24,cx+36,cy+72),radius=14,fill=coat)
    # arms
    for side in (-1,1):
        ax=cx+side*35
        dx=int(-side*17*swing) if walking else side*6
        d.line((ax,cy-7,ax+dx,cy+57),fill=coat,width=19)
        d.ellipse((ax+dx-8,cy+48,ax+dx+8,cy+64),fill=skin)
    # head and face
    d.ellipse((cx-34,cy-100,cx+34,cy-30),fill=skin)
    d.pieslice((cx-35,cy-102,cx+35,cy-43),180,355,fill=(31,34,44))
    look=-7 if off else 5
    for ex in (-13,13):
        d.ellipse((cx+ex+look//3-3,cy-72,cx+ex+look//3+3,cy-65),fill=(15,22,34))
    d.arc((cx-10,cy-60,cx+10,cy-47),10,160,fill=(78,55,53),width=2)
    # blackout alert
    if off:
        d.rounded_rectangle((91,158,485,251),radius=15,fill=(83,21,35),outline=(229,64,75),width=4)
        try: font=ImageFont.truetype('DejaVuSans-Bold.ttf',48)
        except OSError: font=ImageFont.load_default()
        d.text((W//2,204),'BLACKOUT',font=font,anchor='mm',fill=(255,231,231),stroke_width=1)
        d.text((W//2,275),'POWER FAILURE',anchor='mm',fill=(238,116,119))
    return im

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--output',default='city_blackout_test.mp4')
    ap.add_argument('--duration',type=float,default=10)
    args=ap.parse_args()
    dest=Path(args.output).resolve(); dest.parent.mkdir(parents=True,exist_ok=True)
    cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-vcodec','rawvideo','-s',f'{W}x{H}','-pix_fmt','rgb24','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p',str(dest)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(round(args.duration*FPS)):
            proc.stdin.write(render_frame(i/FPS).tobytes())
        proc.stdin.close()
        code=proc.wait()
        if code: raise RuntimeError(f'ffmpeg failed: {code}')
    except BaseException:
        proc.kill(); proc.wait(); raise
    print(f'Created {dest} ({args.duration}s, {W}x{H}, {FPS} fps)')

if __name__=='__main__': main()