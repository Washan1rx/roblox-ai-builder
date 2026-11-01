
import bpy,math,pathlib,json,hashlib,shutil
from mathutils import Vector,Matrix
OUT=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_REFERENCE_STAGE03');OUT.mkdir(exist_ok=True)
SOURCE=pathlib.Path(bpy.data.filepath);before=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
REFERENCE=pathlib.Path(r'C:\Users\vladr\AppData\Local\Temp\codex-clipboard-e4ad00de-d17c-4482-be76-a9dab51f87d6.png')
shutil.copy2(REFERENCE,OUT/'PRIMARY_REFERENCE.png')
im=bpy.data.images.load(str(OUT/'PRIMARY_REFERENCE.png'),check_existing=True);im.name='PRIMARY_REFERENCE_USER';im.use_fake_user=True;im.pack()
collection=bpy.data.collections.new('YZ250_STAGE15_REFERENCE_DETAILS');bpy.context.scene.collection.children.link(collection)
def material(name,color,metal=0,rough=.5):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) or m.node_tree.nodes.new('ShaderNodeBsdfPrincipled');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    return m
rubber=material('S13_TireRubber',(.025,.027,.031),0,.88)
blue=material('S13_BlueAnodizedRim',(.025,.075,.36),.7,.3)
steel=material('S13_SpokeSteel',(.44,.47,.51),.85,.26)
hubmat=material('S13_HubAluminium',(.25,.27,.3),.75,.37)
disc=material('S13_BrakeSteel',(.46,.47,.49),.85,.38)
def obj(name,verts,faces,mat,smooth=True):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);collection.objects.link(o);o.data.materials.append(mat);o.color=mat.diffuse_color
    for f in mesh.polygons:f.use_smooth=smooth
    return o
# Mesh of revolution around Y; closed profile gives manifold ring.
def revolve(name,center,profile,mat,n=96):
    x,y,z=center;v=[];f=[];k=len(profile)
    for i in range(n):
        a=2*math.pi*i/n
        for r,offset in profile:v.append((x+r*math.cos(a),y+offset,z+r*math.sin(a)))
    for i in range(n):
        for j in range(k):f.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k))
    return obj(name,v,f,mat)
def ring(name,center,radius,radial,width,mat):
    return revolve(name,center,[(radius+radial*math.cos(a*math.tau/16),width*math.sin(a*math.tau/16)) for a in range(16)],mat)
def cylinders_mesh(name,segments,radius,mat,sides=8):
    vs=[];fs=[]
    for start,end in segments:
        start,end=Vector(start),Vector(end);direction=(end-start).normalized();ref=Vector((0,1,0))
        if abs(direction.dot(ref))>.95:ref=Vector((1,0,0))
        u=direction.cross(ref).normalized()*radius;v=direction.cross(u).normalized()*radius
        offset=len(vs)
        for p in (start,end):
            vs.extend([tuple(p+u*math.cos(i*math.tau/sides)+v*math.sin(i*math.tau/sides)) for i in range(sides)])
        fs.append(tuple(offset+i for i in reversed(range(sides))))
        fs.append(tuple(offset+sides+i for i in range(sides)))
        for i in range(sides):j=(i+1)%sides;fs.append((offset+i,offset+j,offset+sides+j,offset+sides+i))
    return obj(name,vs,fs,mat)
def tread(name,center,outer,width):
    vs=[];fs=[];center=Vector(center)
    for row in range(3):
        y=(row-1)*width*.30
        for i in range(44):
            angle=(i+(.5 if row!=1 else 0))*math.tau/44
            radial=Vector((math.cos(angle),0,math.sin(angle)));tangent=Vector((-math.sin(angle),0,math.cos(angle)));across=Vector((0,1,0))
            c=center+radial*(outer-.004)+across*y
            n=len(vs)
            for h in (-1,1):
                for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    vs.append(tuple(c+radial*h*.004+tangent*a*.011+across*b*width*.135))
            fs.extend([tuple(n+j for j in ids) for ids in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))])
    o=obj(name,vs,fs,rubber,False);bevel=o.modifiers.new('Soft tread edges','BEVEL');bevel.width=.0013;bevel.segments=2
    return o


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
# Diagnostic renders in memory only: photo and all helpers excluded.
for o in bpy.data.objects:
    if o.type=='EMPTY' or 'PHOTO' in o.name.upper() or 'GUIDE' in o.name.upper():o.hide_render=True
sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=1300;sc.render.resolution_y=950;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.use_compositing=False;sc.render.use_sequencer=False
sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True
sc.display.shading.background_type='WORLD';sc.world=bpy.data.worlds.new('S13_PreviewWorld');sc.world.color=(.15,.15,.15)
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=2.7
center=Vector((.73,0,.64))
for label,direction in [('SIDE',(0,-1,0)),('THREE_QUARTER',(1,-2,.65)),('FRONT',(1,0,0))]:
    cam.location=center+Vector(direction).normalized()*5;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)


assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==before
(OUT/'changes.json').write_text(json.dumps({'source':str(SOURCE),'source_sha256':before,'output':str(output),'reference':str(OUT/'PRIMARY_REFERENCE.png'),'changes':['blue fork guards','front plate moved forward/down','handlebar and fork tops raised','larger tread blocks','front brake hose'],'accuracy':'visual approximation from a single perspective reference'},indent=2),encoding='utf-8')
print('REFERENCE STAGE SAVED',output)

