"""Read-only local video analysis. Frames stay in the excluded gate_test directory.
Run using Blender --background --factory-startup --python this.py -- VIDEO TIMES...
"""
import bpy, sys, pathlib, math, array

args = sys.argv[sys.argv.index('--')+1:]
source = pathlib.Path(args[0])
times = [float(t) for t in args[1:]]
out = pathlib.Path.cwd()/'work/gate_test_video21'
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.use_sequencer = True
ed = scene.sequence_editor_create()
strips = getattr(ed, 'strips', getattr(ed, 'sequences', None))
strip = strips.new_movie('Reference', str(source), channel=1, frame_start=1)
strip.transform.rotation = math.pi
fps = strip.fps
scene.render.fps = round(fps)
scene.render.fps_base = round(fps)/fps
scene.render.resolution_x = 2560
scene.render.resolution_y = 1440
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'

glyphs = ['111101101101111','010110010010111','111001111100111','111001111001111','101101111001001','111100111001111','111100111101111','111001001001001','111101111101111','111101111001111']
def label(pixels, width, x, y, value):
    for char in value:
        glyph = glyphs[int(char)] if char.isdigit() else '000000000000010'
        for r in range(5):
            for c in range(3):
                if glyph[r*3+c] == '1':
                    for dy in range(4):
                        for dx in range(4):
                            i = ((y+(4-r)*4+dy)*width+x+c*4+dx)*4
                            pixels[i:i+4] = array.array('f', [1,1,1,1])
        x += 20

for batch_start in range(0, len(times), 8):
    batch = times[batch_start:batch_start+8]
    width, height = 1280, 400*math.ceil(len(batch)/2)
    canvas = array.array('f', [0,0,0,1])*(width*height)
    for idx,t in enumerate(batch):
        scene.frame_set(1+round(t*fps))
        path = out/f'sample_{round(t*1000):06d}.png'
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(str(path), check_existing=False)
        raw = array.array('f', [0])*(2560*1440*4)
        img.pixels.foreach_get(raw)
        # Keep the speed number at native resolution for accurate HUD transcription.
        hud = [raw[(yy*2560+2280)*4:(yy*2560+2535)*4] for yy in range(100,210)]
        img.scale(640,360)
        small = array.array('f', [0])*(640*360*4)
        img.pixels.foreach_get(small)
        x = (idx%2)*640
        y = height-(idx//2+1)*400
        for r in range(360):
            start = ((y+r)*width+x)*4
            canvas[start:start+640*4] = small[r*640*4:(r+1)*640*4]
        for r,row in enumerate(hud):
            start = ((y+8+r)*width+x+375)*4
            canvas[start:start+len(row)] = row
        label(canvas,width,x+12,y+370,f'{t:.2f}')
        bpy.data.images.remove(img)
    sheet = bpy.data.images.new('Storyboard', width=width, height=height)
    sheet.pixels.foreach_set(canvas)
    sheet.filepath_raw = str(out/f'sheet_{batch_start:03d}.png')
    sheet.file_format = 'PNG'
    sheet.save()
    bpy.data.images.remove(sheet)
print('STORYBOARDS READY')
