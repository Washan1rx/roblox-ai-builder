import bpy, math, json, pathlib, hashlib
from mathutils import Vector,Matrix
SOURCE=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_AI_WORK\run_ub5mgupd\working_001.blend')
OUT=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_MOTORCYCLE_STAGE01')
OUT.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=sha(SOURCE)
collection=bpy.data.collections.new('YZ250_STAGE13_3D_WHEELS');bpy.context.scene.collection.children.link(collection)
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
specs=[]
for kind,axle,rim_name,tire_name,width in [('FRONT','FRONT_AXLE','GUIDE_FRONT_RIM_21in','GUIDE_FRONT_TIRE_NOMINAL',.08),('REAR','REAR_AXLE','GUIDE_REAR_RIM_19in','GUIDE_REAR_TIRE_NOMINAL',.11)]:
    center=bpy.data.objects[axle].matrix_world.translation.copy()
    outer=max(bpy.data.objects[tire_name].dimensions)/2
    rim=max(bpy.data.objects[rim_name].dimensions)/2
    prefix='S13_'+kind
    inner=rim-.008;baseouter=outer-.008
    mid=(inner+baseouter)/2;minor=(baseouter-inner)/2
    revolve(prefix+'_TIRE',center,[(mid+minor*math.cos(i*math.tau/24),width*.5*math.sin(i*math.tau/24)) for i in range(24)],rubber)
    tread(prefix+'_TREAD',center,outer,width)
    ring(prefix+'_RIM',center,rim,.008,width*.30,blue)
    for side in (-1,1):
        c=center.copy();c.y+=side*width*.24
        ring(prefix+'_RIM_LIP_'+str(side),c,rim,.004,.004,blue)
    hubwidth=.065 if kind=='FRONT' else .095;hubradius=.036 if kind=='FRONT' else .046
    cylinders_mesh(prefix+'_HUB',[(center+Vector((0,-hubwidth/2,0)),center+Vector((0,hubwidth/2,0)))],hubradius,hubmat,48)
    for side in (-1,1):
        c=center.copy();c.y+=side*hubwidth*.43
        ring(prefix+'_HUB_FLANGE_'+str(side),c,hubradius,.004,.005,hubmat)
    segments=[]
    for i in range(36):
        a=i*math.tau/36;side=1 if i%2 else -1
        startangle=a+(.35 if (i//2)%2 else -.35)
        start=center+Vector((hubradius*math.cos(startangle),side*hubwidth*.43,hubradius*math.sin(startangle)))
        end=center+Vector(((rim-.006)*math.cos(a),side*width*.13,(rim-.006)*math.sin(a)))
        segments.append((start,end))
    cylinders_mesh(prefix+'_36_SPOKES',segments,.0016,steel,8)
    # A flat annular rotor, rather than an opaque solid disc covering spokes.
    rr=.118 if kind=='FRONT' else .105;dc=center.copy();dc.y=-hubwidth/2-.012
    revolve(prefix+'_BRAKE_ROTOR',dc,[(rr-.023,-.0015),(rr,-.0015),(rr,.0015),(rr-.023,.0015)],disc)
    arms=[]
    for i in range(6):
        a=i*math.tau/6
        arms.append((dc+Vector((hubradius*.9*math.cos(a),0,hubradius*.9*math.sin(a))),dc+Vector(((rr-.014)*math.cos(a+.10),0,(rr-.014)*math.sin(a+.10)))))
    cylinders_mesh(prefix+'_ROTOR_ARMS',arms,.004,disc,8)
    specs.append({'wheel':kind,'axle':list(center),'outer_radius':outer,'rim_radius':rim,'width':width,'spokes':36})
# Hide the test cube; retain it in the file for reversibility.
if bpy.data.objects.get('TEST_CUBE'):
    bpy.data.objects['TEST_CUBE'].hide_set(True);bpy.data.objects['TEST_CUBE'].hide_render=True
# Keep photo reference and guides in the file, but don't let them masquerade as model geometry in reviews.
for o in bpy.data.objects:
    if o.name.startswith('GUIDE_'):o.hide_set(True);o.hide_render=True
# Validate the actual new wheel objects before saving.
assert len(collection.objects)==22,len(collection.objects)
for o in collection.objects:
    assert len(o.data.vertices)>0 and all(math.isfinite(v) for vertex in o.data.vertices for v in vertex.co)
# Leave useful selected wheel and whole-bike viewport, without changing reference visibility.
bpy.ops.object.select_all(action='DESELECT')
focus=bpy.data.objects['S13_FRONT_TIRE'];focus.select_set(True);bpy.context.view_layer.objects.active=focus
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_STAGE01_WHEELS.blend'))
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
assert sha(SOURCE)==before,'Source changed'
(OUT/'build_report.json').write_text(json.dumps({'source':str(SOURCE),'source_sha256':before,'wheels':specs,'new_objects':len(collection.objects),'output':str(OUT/'YZ250_STAGE01_WHEELS.blend'),'notes':'Axles and diameters from project guides; widths and detail layout are approximate artistic modeling choices, not factory measurements.'},indent=2),encoding='utf-8')
print('STAGE 01 WHEELS DONE; ORIGINAL HASH UNCHANGED',before)
