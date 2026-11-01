from pathlib import Path
s=Path('work/build_front_assembly.py').read_text(encoding='utf-8-sig')
helpers=s[s.index('def material('):s.index("gold=material(")]
render=s[s.index('# Diagnostic renders in memory only:'):s.index("print('FORK AND HANDLEBAR")]
script=r'''
import bpy,math,pathlib,json,hashlib,shutil
from mathutils import Vector,Matrix
OUT=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_REFERENCE_STAGE03');OUT.mkdir(exist_ok=True)
SOURCE=pathlib.Path(bpy.data.filepath);before=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
REFERENCE=pathlib.Path(r'C:\Users\vladr\AppData\Local\Temp\codex-clipboard-e4ad00de-d17c-4482-be76-a9dab51f87d6.png')
shutil.copy2(REFERENCE,OUT/'PRIMARY_REFERENCE.png')
im=bpy.data.images.load(str(OUT/'PRIMARY_REFERENCE.png'),check_existing=True);im.name='PRIMARY_REFERENCE_USER';im.pack()
collection=bpy.data.collections.new('YZ250_STAGE15_REFERENCE_DETAILS');bpy.context.scene.collection.children.link(collection)
'''+helpers+r'''
blue=material('S15_ReferenceYamahaBlue',(.018,.035,.55),.12,.27)
# Fix front-assembly proportions relative to the supplied photo.
upper=bpy.data.objects['STEERING_HEAD_APPROX'].matrix_world.translation+Vector((.028,0,.05))
front=bpy.data.objects['FRONT_AXLE'].matrix_world.translation
axis=(upper-front).normalized()
for side in (-1,1):
    o=bpy.data.objects['S14_FORK_UPPER_'+str(side)]
    for v in list(o.data.vertices)[48:]:v.co+=axis*.070
for o in bpy.data.collections['YZ250_STAGE14_FRONT_ASSEMBLY'].objects:
    if any(word in o.name for word in ('HANDLEBAR','GRIP','BAR_RISER','TRIPLE_CLAMP_UPPER')):o.location+=axis*.070
    if 'TRIPLE_CLAMP_LOWER' in o.name:o.location+=axis*.030
    if 'STEERING_STEM' in o.name:o.location+=axis*.040
plate=bpy.data.objects['YZ250_S4_08_FRONT_NUMBER_PLATE'];plate.location+=Vector((.130,0,-.100))
# Partial wraparound molded fork guards, open on the rear side.
right=Vector((0,1,0));forward=right.cross(axis).normalized()
for side in (-1,1):
    verts=[];faces=[];n=18
    for distance,radius in ((.055,.027),(.075,.033),(.265,.039),(.295,.035)):
        center=front+Vector((0,side*.073,0))+axis*distance
        for i in range(n+1):
            angle=math.radians(-112+i*224/n)
            verts.append(tuple(center+forward*math.cos(angle)*radius+right*math.sin(angle)*radius))
    for row in range(3):
        for i in range(n):a=row*(n+1)+i;faces.append((a,a+1,a+n+2,a+n+1))
    o=obj('S15_BLUE_FORK_GUARD_'+str(side),verts,faces,blue)
    mod=o.modifiers.new('Molded wall thickness','SOLIDIFY');mod.thickness=.0025
    bevel=o.modifiers.new('Rounded plastic edges','BEVEL');bevel.width=.002;bevel.segments=3
# Enlarge existing tread blocks, retaining their wheel positions and count.
for kind,axlename in [('FRONT','FRONT_AXLE'),('REAR','REAR_AXLE')]:
    o=bpy.data.objects['S13_'+kind+'_TREAD'];axle=bpy.data.objects[axlename].matrix_world.translation
    for start in range(0,len(o.data.vertices),8):
        block=list(o.data.vertices)[start:start+8];center=sum((v.co for v in block),Vector())/8
        radial=Vector((center.x-axle.x,0,center.z-axle.z)).normalized();tangent=Vector((-radial.z,0,radial.x))
        for v in block:
            delta=v.co-center
            v.co=center+radial*.0015+tangent*delta.dot(tangent)*1.20+Vector((0,delta.y*1.12,0))+radial*delta.dot(radial)*1.5
    o.data.update()
# Physical fork-guard mounts and a front brake hose.
c=bpy.data.curves.new('S15_BRAKE_HOSE','CURVE');c.dimensions='3D';c.bevel_depth=.003;c.bevel_resolution=3
sp=c.splines.new('BEZIER');sp.bezier_points.add(4)
pts=[(1.085,-.20,1.10),(1.22,-.13,.97),(1.37,-.115,.75),(1.45,-.125,.52),(1.416,-.095,.405)]
for b,p in zip(sp.bezier_points,pts):b.co=p;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
o=bpy.data.objects.new('S15_FRONT_BRAKE_HOSE',c);collection.objects.link(o);o.data.materials.append(rubber)
# Make the new visual reference discoverable inside the project.
text=bpy.data.texts.new('PRIMARY_REFERENCE_README');text.write('Primary visual target: PRIMARY_REFERENCE_USER image, packed into this blend.\nStage 03: fork guards, front plate/bar placement, larger tread blocks, brake hose.\nDimensions remain approximate: one perspective photo is insufficient for factory-accurate reconstruction.\n')
bpy.context.view_layer.update()
output=OUT/'YZ250_STAGE03_REFERENCE.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(output))
'''+render.replace("'CHASSIS_'+label+'.png'","label+'.png'")+r'''
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==before
(OUT/'changes.json').write_text(json.dumps({'source':str(SOURCE),'source_sha256':before,'output':str(output),'reference':str(OUT/'PRIMARY_REFERENCE.png'),'changes':['blue fork guards','front plate moved forward/down','handlebar and fork tops raised','larger tread blocks','front brake hose'],'accuracy':'visual approximation from a single perspective reference'},indent=2),encoding='utf-8')
print('REFERENCE STAGE SAVED',output)
'''
Path('work/build_reference_stage.py').write_text(script,encoding='utf-8');compile(script,'ref_stage','exec')
