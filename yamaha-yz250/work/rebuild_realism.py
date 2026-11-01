import bpy,math,pathlib,json,hashlib
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
OUT=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_REBUILD_04');OUT.mkdir(exist_ok=True)
SOURCE=pathlib.Path(bpy.data.filepath);sourcehash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
collection=bpy.data.collections.new('YZ250_REFERENCE_REBUILD_04');bpy.context.scene.collection.children.link(collection)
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


blue=material('R04_YamahaBlue',(.012,.035,.50),.05,.24)
seatmat=material('R04_BlueSeat',(.014,.032,.22),0,.82)
alu=material('R04_CastAluminium',(.43,.46,.49),.78,.32)
frame=material('R04_BrushedFrame',(.54,.57,.60),.82,.29)
black=material('R04_BlackPolymer',(.012,.014,.017),0,.48)
exhaustmat=material('R04_ExhaustBlackSteel',(.018,.020,.024),.5,.45)
cyan=material('R04_Cyan',(.015,.38,.65),.05,.3)
white=material('R04_DecalWhite',(.88,.91,.94),0,.35)
gold=material('R04_ChainSteel',(.42,.31,.12),.8,.4)
def hide(o):o.hide_set(True);o.hide_render=True
for o in list(bpy.data.objects):
    n=o.name
    if n.startswith('YZ250_S4_') and 'SEAT' not in n:hide(o)
    if n in ['20_MAIN_FRAME_DOWN_TUBE','21_MAIN_FRAME_TOP_RAIL','22_SUBFRAME_UPPER','23_SUBFRAME_LOWER','24_FRAME_LOWER_CRADLE','S12_EXPANSION_CHAMBER_COMPACT','S12_EXHAUST_JOINT_0','S12_EXHAUST_JOINT_1','S6_clutch cover','S6_clutch inspection cap','S6_ignition cover','S6_cylinder barrel','S6_cylinder head','S6_upper chain','S6_lower chain','S6_rear sprocket','S6_countershaft sprocket','S6_lower gearbox','30_AIRBOX_SIDE','31_FUEL_TANK_CORE']:hide(o)
    if n.startswith(('S6_cylinder cooling fin','S6_cover bolt')):hide(o)
seat=bpy.data.objects['YZ250_S4_01_SEAT_PROFILE'];hide(seat)
def shell(name,points,mat,thick=.003,bevel=.003):
    pts=[Vector(p) for p in points];tri=tessellate_polygon([pts]);vs=list(points)
    faces=[tuple((v if isinstance(v,int) else next(i for i,p in enumerate(pts) if (p-v).length<1e-6)) for v in t) for t in tri]
    o=obj(name,vs,faces,mat,False)
    if thick:m=o.modifiers.new('Wall','SOLIDIFY');m.thickness=thick
    if bevel:m=o.modifiers.new('Edge radius','BEVEL');m.width=bevel;m.segments=3
    return o
def panel(name,outline,side,mat=blue):
    pts=[Vector((x,0,z)) for x,z in outline]
    tri=tessellate_polygon([pts]);vs=[];faces=[]
    def shape(p):
        x,z=p.x,p.z
        y=side*(.105+(.055 if 'SHROUD' in name else 0)+.035*math.exp(-((x-.72)/.38)**2)+.012*math.sin((z-.65)*8))
        return (x,y,z)
    for t in tri:
        corners=[pts[v] if isinstance(v,int) else v for v in t];grid={};n=6
        for i in range(n+1):
            for j in range(n+1-i):
                pt=corners[0]*(1-(i+j)/n)+corners[1]*(i/n)+corners[2]*(j/n)
                grid[i,j]=len(vs);vs.append(shape(pt))
        for i in range(n):
            for j in range(n-i):
                faces.append((grid[i,j],grid[i+1,j],grid[i,j+1]))
                if i+j<n-1:faces.append((grid[i+1,j],grid[i+1,j+1],grid[i,j+1]))
    o=obj(name,vs,faces,mat,True)
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bm.to_mesh(o.data);bm.free()
    m=o.modifiers.new('Molded plastic thickness','SOLIDIFY');m.thickness=.003
    m=o.modifiers.new('Thin rolled edge','BEVEL');m.width=.0018;m.segments=3
    return o
def solid_profile(name,outline,y0,y1,mat,bevel=.005):
    n=len(outline);v=[(x,y,z) for y in (y0,y1) for x,z in outline]
    pts=[Vector((x,0,z)) for x,z in outline];ts=tessellate_polygon([pts]);faces=[]
    for t in ts:
        ids=[(vv if isinstance(vv,int) else next(i for i,p in enumerate(pts) if (p-vv).length<1e-6)) for vv in t];faces+=[tuple(reversed(ids)),tuple(i+n for i in ids)]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=obj(name,v,faces,mat,False);m=o.modifiers.new('Forged edge radii','BEVEL');m.width=bevel;m.segments=3
    return o
def box(name,center,size,mat,bevel=.004):
    x,y,z=center;dx,dy,dz=[v/2 for v in size];v=[(x+a*dx,y+b*dy,z+c*dz) for c in (-1,1) for b in (-1,1) for a in (-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];o=obj(name,v,f,mat,False)
    if bevel:m=o.modifiers.new('Machined radii','BEVEL');m.width=bevel;m.segments=3
    return o
def curve(name,points,radius,mat):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=radius;c.bevel_resolution=4;c.resolution_u=16
    sp=c.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
    for b,p in zip(sp.bezier_points,points):b.co=p;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c);collection.objects.link(o);o.data.materials.append(mat);return o
# Curved thin body panels with an actual opening between the upper and lower shroud.
for side in (-1,1):
    panel('R04_REAR_PANEL_'+str(side),[(-.20,.916),(.12,.916),(.43,.935),(.70,.94),(.68,.875),(.47,.83),(.18,.70),(-.06,.837)],side)
    panel('R04_SHROUD_UPPER_'+str(side),[(.60,.916),(.89,.965),(1.13,.906),(1.15,.87),(1.00,.827),(.78,.851),(.61,.867)],side)
    panel('R04_SHROUD_LOWER_'+str(side),[(.91,.839),(1.065,.848),(1.016,.764),(.967,.65),(.898,.687),(.889,.739),(.80,.773),(.80,.795)],side)
    panel('R04_SHROUD_BRIDGE_'+str(side),[(1.10,.89),(1.15,.87),(1.04,.75),(.99,.71),(1.015,.79)],side)
    panel('R04_AIRBOX_'+str(side),[(.31,.848),(.61,.858),(.55,.68),(.38,.71)],side,black)
    # Twin profile spars rather than circular placeholder rods.
    solid_profile('R04_FRAME_SPAR_'+str(side),[(.49,.425),(.52,.625),(.63,.755),(.88,.88),(1.13,.949),(1.14,.907),(.91,.835),(.70,.715),(.60,.602),(.57,.425)],side*.083,side*.105,frame,.006)
    curve('R04_SUBFRAME_'+str(side),[(.49,side*.08,.67),(.22,side*.08,.89),(-.18,side*.075,.92)],.009,frame)
    curve('R04_CRADLE_'+str(side),[(.55,side*.08,.44),(.60,side*.09,.335),(.82,side*.09,.325),(.99,side*.08,.39),(1.08,side*.06,.72),(1.13,side*.065,.925)],.012,frame)
# Molded front/rear fenders with central ridge and changing width.
def fender(name,sections):
    v=[];f=[];n=12
    for x,z,w in sections:
        for i in range(n+1):
            t=-1+2*i/n;v.append((x,w*t,z-.026*abs(t)**1.6+.005*math.exp(-(t/.17)**2)))
    for a in range(len(sections)-1):
        for i in range(n):j=a*(n+1)+i;f.append((j,j+1,j+n+2,j+n+1))
    o=obj(name,v,f,blue);m=o.modifiers.new('Molded surface','SUBSURF');m.levels=2;m.render_levels=2
    m=o.modifiers.new('Plastic thickness','SOLIDIFY');m.thickness=.003
fender('R04_FRONT_FENDER',[(1.12,.909,.058),(1.19,.928,.075),(1.32,.951,.085),(1.46,.932,.11),(1.60,.885,.108),(1.71,.825,.065),(1.75,.805,.045)])
fender('R04_REAR_FENDER',[(-.34,.988,.065),(-.27,.989,.09),(-.10,.973,.11),(.10,.943,.095),(.24,.925,.07)])
# Shaped front number plate, held just ahead of the fork.
plate=[(1.235,-.071,.913),(1.245,-.106,.987),(1.194,-.112,1.103),(1.17,-.09,1.134),(1.17,.09,1.134),(1.194,.112,1.103),(1.245,.106,.987),(1.235,.071,.913)]
shell('R04_FRONT_NUMBER_PLATE',plate,blue,.004,.007)
# Water-jacketed cylinder and compact head, no external air-cooling fin stack.
solid_profile('R04_WATER_JACKET',[(.701,.572),(.80,.571),(.83,.615),(.812,.681),(.715,.684),(.689,.646)],-.065,.065,alu,.008)
box('R04_CYLINDER_HEAD',(.758,0,.698),(.132,.15,.038),alu,.009)
box('R04_HEAD_GASKET',(.758,0,.678),(.128,.143,.003),black,.001)
for side in (-1,1):
    for x in (.715,.802):cylinders_mesh('R04_HEAD_BOLT', [((x,side*.047,.714),(x,side*.047,.724))],.006,steel,6)
    # Radiator pair with end tanks, mesh fins, vertical tubes and frame.
    y=side*.115
    box('R04_RADIATOR_CORE_'+str(side),(.967,y,.758),(.10,.058,.221),black,.002)
    box('R04_RAD_TOP_'+str(side),(.967,y,.88),(.111,.066,.023),alu,.005)
    box('R04_RAD_BOTTOM_'+str(side),(.967,y,.636),(.111,.066,.023),alu,.005)
    for i in range(26):
        z=.653+i*.0081
        box('R04_RAD_FIN_'+str(side)+'_'+str(i),(.966,y,z),(.106,.061,.0013),alu,0)
    for i in range(5):box('R04_RAD_TUBE_'+str(side)+'_'+str(i),(.928+i*.019,y,.758),(.003,.065,.221),alu,.0008)
    curve('R04_COOLANT_HOSE_'+str(side),[(.765,side*.045,.708),(.86,side*.07,.718),(.908,y,.69),(.965,y,.644)],.009,black)
# Circular cast side covers, fasteners and water pump.
for side in (-1,1):
    center=(.746,side*.112,.481)
    revolve('R04_ENGINE_COVER_'+str(side),center,[(.008,side*.013),(.07,side*.013),(.083,side*.008),(.088,0),(.079,-side*.007),(.008,-side*.007)],alu,64)
    for i in range(9):
        a=i*math.tau/9;x=.746+.083*math.cos(a);z=.481+.083*math.sin(a)
        cylinders_mesh('R04_COVER_BOLT_'+str(side)+'_'+str(i),[((x,side*.119,z),(x,side*.125,z))],.0035,steel,6)
    curve('R04_ENGINE_CASE_SEAM_'+str(side),[(.642,side*.103,.405),(.618,side*.105,.50),(.652,side*.104,.57),(.78,side*.105,.575)],.0018,black)
cylinders_mesh('R04_WATER_PUMP',[((.855,-.103,.449),(.855,-.135,.449))],.027,alu,48)
curve('R04_WATER_PUMP_HOSE',[(.869,-.12,.47),(.923,-.11,.52),(.965,-.115,.636)],.008,black)
# Tapered expansion chamber. Shape is traced from the side and checked from front views.
controls=[(.823,-.07,.636,.020),(.90,-.11,.623,.026),(.976,-.155,.57,.043),(1.005,-.185,.493,.064),(.982,-.173,.47,.055),(.916,-.16,.446,.055),(.832,-.15,.448,.048),(.748,-.14,.48,.038),(.682,-.139,.525,.032),(.636,-.138,.611,.020),(.552,-.138,.671,.014),(.40,-.14,.732,.014),(.232,-.14,.802,.014)]
path=[];radii=[]
for i in range(len(controls)-1):
    p0=Vector(controls[max(0,i-1)][:3]);p1=Vector(controls[i][:3]);p2=Vector(controls[i+1][:3]);p3=Vector(controls[min(len(controls)-1,i+2)][:3])
    for k in range(8):
        t=k/8;pt=.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
        path.append(pt);radii.append(controls[i][3]*(1-t)+controls[i+1][3]*t)
path.append(Vector(controls[-1][:3]));radii.append(controls[-1][3]);v=[];f=[];segments=32
for i,(p,r) in enumerate(zip(path,radii)):
    tangent=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized();u=tangent.cross(Vector((0,1,0))).normalized();w=tangent.cross(u).normalized()
    for j in range(segments):a=j*math.tau/segments;v.append(tuple(p+r*(math.cos(a)*u+math.sin(a)*w)))
for i in range(len(path)-1):
    for j in range(segments):a=i*segments+j;b=i*segments+(j+1)%segments;f.append((a,b,b+segments,a+segments))
f+=[tuple(reversed(range(segments))),tuple((len(path)-1)*segments+j for j in range(segments))]
obj('R04_TAPERED_EXPANSION_CHAMBER',v,f,exhaustmat)
# Footpegs and controls visibly present on both sides.
for side in (-1,1):
    box('R04_FOOTPEG_'+str(side),(.568,side*.166,.395),(.065,.075,.013),steel,.002)
    for i in range(5):cylinders_mesh('R04_PEG_TOOTH',[((.541+i*.013,side*.18,.40),(.541+i*.013,side*.18,.411))],.0025,steel,6)
# Factory-style name decals; geometric lettering, no invented texture details.
fontpath=pathlib.Path(r'C:\Windows\Fonts\arialbi.ttf');font=bpy.data.fonts.load(str(fontpath)) if fontpath.exists() else None
for side in (-1,1):
    rotation=Matrix(((1 if side==-1 else -1,0,0),(0,0,side),(0,1,0))).to_quaternion()
    for text,pos,size in [('YZ',(.91,side*.208,.883),.057),('250',(.979,side*.204,.79),.022)]:
        c=bpy.data.curves.new('R04_DECAL_'+text,'FONT');c.body=text;c.size=size;c.align_x='CENTER';c.extrude=.00015
        if font:c.font=font
        o=bpy.data.objects.new('R04_DECAL_'+text+'_'+str(side),c);collection.objects.link(o);o.location=pos;o.rotation_mode='QUATERNION';o.rotation_quaternion=rotation;c.materials.append(white if text=='YZ' else cyan)
# Color accent strips follow shroud outlines on each side.
for side in (-1,1):
    shell('R04_GRAPHIC_WHITE_'+str(side),[(.67,side*.207,.898),(.85,side*.209,.911),(1.06,side*.208,.883),(.93,side*.209,.882),(.80,side*.208,.886)],white,.0003,.0002)
    shell('R04_GRAPHIC_CYAN_'+str(side),[(.85,side*.207,.815),(1.026,side*.208,.839),(.986,side*.207,.818),(.865,side*.207,.799)],cyan,.0003,.0002)

# Smooth closed seat cushion rather than the previous flat polygon strip.
sections=[(-.15,.955,.04),(-.10,.96,.085),(.05,.947,.09),(.28,.939,.091),(.52,.946,.087),(.75,.963,.08),(.86,.983,.05)]
v=[];f=[];count=24
for x,z,width in sections:
    for j in range(count):
        a=j*math.tau/count
        v.append((x,width*math.cos(a),z+.022*math.copysign(abs(math.sin(a))**.5,math.sin(a))))
for i in range(len(sections)-1):
    for j in range(count):a=i*count+j;b=i*count+(j+1)%count;f.append((a,b,b+count,a+count))
f+=[tuple(reversed(range(count))),tuple((len(sections)-1)*count+j for j in range(count))]
o=obj('R04_SEAT_CUSHION',v,f,seatmat);m=o.modifiers.new('Cushion rounding','SUBSURF');m.levels=2
# A compact tank mostly inside the shrouds, with cap visible at the seat front.
box('R04_FUEL_TANK',(.82,0,.889),(.28,.17,.13),black,.035)
cylinders_mesh('R04_FUEL_CAP',[((.90,0,.956),(.90,0,.977))],.026,black,48)
for side in (-1,1):
    cylinders_mesh('R04_COVER_FACE_'+str(side),[((.746,side*.125,.481),(.746,side*.128,.481))],.068,alu,64)
# Replace toroidal tires with a more realistic crown/shoulder profile and five tread rows.
for kind,axle_name,rim_name,tire_name,width in [('FRONT','FRONT_AXLE','GUIDE_FRONT_RIM_21in','GUIDE_FRONT_TIRE_NOMINAL',.08),('REAR','REAR_AXLE','GUIDE_REAR_RIM_19in','GUIDE_REAR_TIRE_NOMINAL',.11)]:
    hide(bpy.data.objects['S13_'+kind+'_TIRE']);hide(bpy.data.objects['S13_'+kind+'_TREAD'])
    c=bpy.data.objects[axle_name].matrix_world.translation;R=max(bpy.data.objects[tire_name].dimensions)/2;rim=max(bpy.data.objects[rim_name].dimensions)/2
    half=[(rim-.006,width*.28),(rim+.012,width*.43),(R-.043,width*.52),(R-.020,width*.49),(R-.010,width*.36),(R-.008,0)]
    profile=half+[(r,-y) for r,y in reversed(half[:-1])]
    o=revolve('R04_'+kind+'_TIRE',c,profile,rubber,128)
    m=o.modifiers.new('Tire profile smoothing','SUBSURF');m.levels=1
    vs=[];fs=[]
    for row in range(5):
        shoulder=abs(row-2)==2;y=(row-2)*width*.235
        radius=R-(.021 if shoulder else .004)
        for k in range(44):
            a=(k+(row%2)*.5)*math.tau/44
            radial=Vector((math.cos(a),0,math.sin(a)));tangent=Vector((-math.sin(a),0,math.cos(a)));across=Vector((0,1,0))
            normal=(radial+across*(.70*(1 if y>0 else -1) if shoulder else 0)).normalized()
            lateral=normal.cross(tangent).normalized();p=c+radial*radius+across*y;offset=len(vs)
            for h in (-1,1):
                for t,w in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    vs.append(tuple(p+normal*h*.0055+tangent*t*(.013 if row%2 else .015)+lateral*w*width*.105))
            fs.extend([tuple(offset+i for i in f) for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))])
    o=obj('R04_'+kind+'_TREAD_220_BLOCKS',vs,fs,rubber,False);m=o.modifiers.new('Molded tread radii','BEVEL');m.width=.001;m.segments=2
# Actual perforations in annular brake rotors, sized from official specifications.
for kind,axle_name,radius,hubwidth in [('FRONT','FRONT_AXLE',.135,.065),('REAR','REAR_AXLE',.120,.095)]:
    hide(bpy.data.objects['S13_'+kind+'_BRAKE_ROTOR'])
    center=bpy.data.objects[axle_name].matrix_world.translation;center.y=-hubwidth/2-.012
    vs=[];faces=[];holes=30;inn=radius-.031;out=radius
    for sector in range(holes):
        angle=sector*math.tau/holes;start=len(vs);N=16
        for thickness in (-.0016,.0016):
            for hole in (False,True):
                for j in range(N):
                    a=j*math.tau/N;ca,sa=math.cos(a),math.sin(a)
                    if hole:r=(inn+out)/2+sa*.0041;theta=angle+ca*.0041/((inn+out)/2)
                    else:
                        scale=1/max(abs(ca),abs(sa));r=(inn+out)/2+sa*scale*(out-inn)/2;theta=angle+ca*scale*math.pi/holes
                    r+=.0015*math.sin(theta*10)*(max(0,(r-inn)/(out-inn)))
                    vs.append(tuple(center+Vector((r*math.cos(theta),thickness,r*math.sin(theta)))))
        for j in range(N):
            k=(j+1)%N
            faces.extend([(start+j,start+k,start+N+k,start+N+j),(start+2*N+j,start+3*N+j,start+3*N+k,start+2*N+k),(start+N+j,start+N+k,start+3*N+k,start+3*N+j),(start+j,start+2*N+j,start+2*N+k,start+k)])
    o=obj('R04_'+kind+'_270mm_ROTOR' if kind=='FRONT' else 'R04_REAR_240mm_ROTOR',vs,faces,disc,False)
    # Hub carrier arms reach the new annulus.
    old=bpy.data.objects['S13_'+kind+'_ROTOR_ARMS'];hide(old)
    seg=[]
    for i in range(6):
        a=i*math.tau/6;seg.append((center+Vector((.035*math.cos(a),0,.035*math.sin(a))),center+Vector(((inn+.008)*math.cos(a+.08),0,(inn+.008)*math.sin(a+.08)))))
    cylinders_mesh('R04_'+kind+'_ROTOR_CARRIER',seg,.0045,disc,8)
# Correct drive-side chain, with separate side plates and rollers.
A=Vector((0,.157,.344));B=Vector((.5404,.157,.4245));ra=.113;rb=.035
for name in ('S6_countershaft sprocket','S6_rear sprocket','S6_upper chain','S6_lower chain'):
    if bpy.data.objects.get(name):hide(bpy.data.objects[name])
revolve('R04_REAR_SPROCKET',A,[(.065,-.003),(.108,-.003),(.114,0),(.108,.003),(.065,.003)],alu,96)
revolve('R04_FRONT_SPROCKET',B,[(.012,-.003),(.034,-.003),(.038,0),(.034,.003),(.012,.003)],steel,48)
d=B-A;u=d.normalized();perp=Vector((-u.z,0,u.x));ratio=(ra-rb)/d.length
nu=u*ratio+perp*math.sqrt(1-ratio*ratio);nl=u*ratio-perp*math.sqrt(1-ratio*ratio)
if nu.z<nl.z:nu,nl=nl,nu
points=[]
def line(a,b,n):
    for i in range(n):points.append(a.lerp(b,i/n))
def arc(c,r,start,end,n):
    while end>start:end-=math.tau
    for i in range(n):a=start+(end-start)*i/n;points.append(c+Vector((r*math.cos(a),0,r*math.sin(a))))
line(A+nu*ra,B+nu*rb,90)
arc(B,rb,math.atan2(nu.z,nu.x),math.atan2(nl.z,nl.x),35)
line(B+nl*rb,A+nl*ra,90)
arc(A,ra,math.atan2(nl.z,nl.x),math.atan2(nu.z,nu.x),90)
lengths=[0]
for a,b in zip(points,points[1:]+points[:1]):lengths.append(lengths[-1]+(b-a).length)
count=round(lengths[-1]/.0127);sample=[];cursor=0
for i in range(count):
    dist=i*lengths[-1]/count
    while cursor+1<len(lengths)-1 and lengths[cursor+1]<dist:cursor+=1
    sample.append(points[cursor].lerp(points[(cursor+1)%len(points)],(dist-lengths[cursor])/(lengths[cursor+1]-lengths[cursor])))
vs=[];fs=[];rollers=[]
for i,p in enumerate(sample):
    q=sample[(i+1)%count];t=(q-p).normalized();n=Vector((-t.z,0,t.x));mid=(p+q)*.5
    for side in (-1,1):
        c=mid+Vector((0,side*.006,0));offset=len(vs)
        for depth in (-.0015,.0015):
            for aa,bb in ((-1,-1),(1,-1),(1,1),(-1,1)):vs.append(tuple(c+t*aa*.006+n*bb*.0035+Vector((0,depth,0))))
        fs.extend([tuple(offset+k for k in f) for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))])
    rollers.append((p+Vector((0,-.009,0)),p+Vector((0,.009,0))))
obj('R04_CHAIN_SIDE_PLATES',vs,fs,gold,False)
cylinders_mesh('R04_CHAIN_ROLLERS',rollers,.003,steel,10)
# Subtle rubber and cloth microtexture: geometry remains independent of lighting.
for mat,scale,depth in [(rubber,500,.0003),(seatmat,650,.00025)]:
    nodes=mat.node_tree.nodes;bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale
    bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=depth
    mat.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);mat.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
# Keep cast cover names legible in close views.
for side in (-1,1):
    c=bpy.data.curves.new('R04_CastYamaha','FONT');c.body='YAMAHA';c.size=.015;c.align_x='CENTER';c.extrude=.0004
    o=bpy.data.objects.new('R04_CAST_YAMAHA_'+str(side),c);collection.objects.link(o);o.location=(.746,side*.13,.48);o.rotation_mode='QUATERNION';o.rotation_quaternion=Matrix(((1 if side==-1 else -1,0,0),(0,0,side),(0,1,0))).to_quaternion();c.materials.append(frame)

# Correct mesh normals on all new closed parts.
import bmesh
for o in collection.objects:
    if o.type!='MESH':continue
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()

# Keep source and previous model safe, with reversible hidden old parts.
for o in bpy.data.objects:
    if o.type=='EMPTY' or o.name.startswith('GUIDE_') or 'PHOTO' in o.name.upper():hide(o)
bpy.context.view_layer.update()
bpy.context.scene.name='YZ250_REFERENCE_REBUILD_04'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_REBUILD_04.blend'))
# Neutral model inspection views, no reference photograph in frame.
sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=1600;sc.render.resolution_y=1100;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.use_compositing=False;sc.render.use_sequencer=False
sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True
sc.display.shading.background_type='WORLD';sc.world=bpy.data.worlds.new('R04_InspectionWorld');sc.world.color=(.12,.12,.12)
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=2.7;center=Vector((.73,0,.65))
for label,direction in [('RIGHT',(0,-1,0)),('LEFT',(0,1,0)),('FRONT',(1,0,0)),('THREE_QUARTER',(1,-2,.65))]:
    cam.location=center+Vector(direction).normalized()*5;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==sourcehash
(OUT/'changes.json').write_text(json.dumps({'source':str(SOURCE),'source_sha256':sourcehash,'new_objects':len(collection.objects),'output':str(OUT/'YZ250_REBUILD_04.blend'),'status':'Reference-driven shape rebuild, still WIP. No factory accuracy claim.'},indent=2),encoding='utf-8')
print('REBUILD 04 SAVED',len(collection.objects),'objects')
