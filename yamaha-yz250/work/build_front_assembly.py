import bpy, math, json, pathlib, hashlib
from mathutils import Vector,Matrix
OUT=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_MOTORCYCLE_STAGE01')
collection=bpy.data.collections.new('YZ250_STAGE14_FRONT_ASSEMBLY');bpy.context.scene.collection.children.link(collection)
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

gold=material('S14_ForkGold',(.55,.37,.12),.75,.28)
chrome=material('S14_ForkChrome',(.57,.60,.64),.9,.2)
dark=material('S14_ForkCasts',(.12,.13,.15),.65,.38)
grip=material('S14_GripRubber',(.018,.019,.021),0,.9)
front=bpy.data.objects['FRONT_AXLE'].matrix_world.translation.copy()
head=bpy.data.objects['STEERING_HEAD_APPROX'].matrix_world.translation.copy()
# Direction from the project steering-head marker to front axle.
# Width and tube sizes are a modeling approximation, not OEM dimensions.
upper=Vector((head.x+.028,0,head.z+.05))
lower=Vector((front.x,0,front.z))
axis=(upper-lower).normalized()
for side in (-1,1):
    bottom=lower+Vector((0,side*.073,0));top=upper+Vector((0,side*.073,0))
    join=bottom+axis*.315
    cylinders_mesh('S14_FORK_UPPER_'+str(side),[(join,top)],.023,gold,48)
    cylinders_mesh('S14_FORK_SLIDER_'+str(side),[(bottom+axis*.035,join+axis*.06)],.014,chrome,40)
    cylinders_mesh('S14_FORK_AXLE_LUG_'+str(side),[(bottom-axis*.009,bottom+axis*.065)],.024,dark,32)
    seal=join+axis*.006
    cylinders_mesh('S14_FORK_SEAL_'+str(side),[(seal-axis*.006,seal+axis*.006)],.025,grip,32)
    # Front brake caliper near lower fork leg, same side as rotor.
    if side==-1:
        caliper=bottom+Vector((-.069,-.01,.061))
        cylinders_mesh('S14_FRONT_CALIPER',[(caliper+Vector((0,-.013,0)),caliper+Vector((0,.013,0)))],.031,dark,8)
for label,offset in [('UPPER',.025),('LOWER',.14)]:
    c=upper-axis*offset
    cylinders_mesh('S14_TRIPLE_CLAMP_'+label,[(c+Vector((0,-.10,0)),c+Vector((0,.10,0)))],.018,hubmat,12)
cylinders_mesh('S14_FRONT_AXLE',[(lower+Vector((0,-.10,0)),lower+Vector((0,.10,0)))],.010,chrome,32)
cylinders_mesh('S14_STEERING_STEM',[(upper-axis*.18,upper+axis*.02)],.018,dark,32)
# Swept continuous handlebar, not generated model code.
barcenter=upper+Vector((-.045,0,.047))
points=[barcenter+Vector((-.04,-.33,.005)),barcenter+Vector((-.035,-.22,.008)),barcenter+Vector((0,-.10,0)),barcenter,barcenter+Vector((0,.10,0)),barcenter+Vector((-.035,.22,.008)),barcenter+Vector((-.04,.33,.005))]
cylinders_mesh('S14_HANDLEBAR',list(zip(points,points[1:])),.011,chrome,24)
for side in (-1,1):
    a=barcenter+Vector((-.04,side*.23,.006));b=barcenter+Vector((-.04,side*.335,.006))
    cylinders_mesh('S14_GRIP_'+str(side),[(a,b)],.017,grip,32)
    cylinders_mesh('S14_BAR_RISER_'+str(side),[(upper+Vector((0,side*.035,0)),barcenter+Vector((0,side*.035,0)))],.013,dark,24)
# All parts attached as a modeling assembly, no joins to original objects.
bpy.context.view_layer.update()
assert len(collection.objects)==18,len(collection.objects)
for o in collection.objects:assert all(math.isfinite(v) for vertex in o.data.vertices for v in vertex.co)
for o in bpy.data.objects:
    if o.type=='EMPTY' or 'PHOTO' in o.name.upper() or o.name.startswith('GUIDE_'):
        o.hide_set(True);o.hide_render=True
output=OUT/'YZ250_STAGE02_ROLLING_CHASSIS.blend'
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
    cam.location=center+Vector(direction).normalized()*5;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/('CHASSIS_'+label+'.png'));bpy.ops.render.render(write_still=True)

print('FORK AND HANDLEBAR SAVED:',output)

