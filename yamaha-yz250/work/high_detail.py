import bpy,math,pathlib,json,hashlib,bmesh
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
OUT=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_DETAIL_05');OUT.mkdir(exist_ok=True)
SOURCE=pathlib.Path(bpy.data.filepath);sourcehash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
collection=bpy.data.collections.new('YZ250_DETAIL_05');bpy.context.scene.collection.children.link(collection)
def material(name, color, metal=0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) or m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = rough
    return m

def obj(name, verts, faces, mat, smooth=True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    o = bpy.data.objects.new(name, mesh)
    collection.objects.link(o)
    o.data.materials.append(mat)
    o.color = mat.diffuse_color
    for f in mesh.polygons:
        f.use_smooth = smooth
    return o

def revolve(name, center, profile, mat, n=96):
    x, y, z = center
    v = []
    f = []
    k = len(profile)
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, offset in profile:
            v.append((x + r * math.cos(a), y + offset, z + r * math.sin(a)))
    for i in range(n):
        for j in range(k):
            f.append((i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k))
    return obj(name, v, f, mat)

def ring(name, center, radius, radial, width, mat):
    return revolve(name, center, [(radius + radial * math.cos(a * math.tau / 16), width * math.sin(a * math.tau / 16)) for a in range(16)], mat)

def cylinders_mesh(name, segments, radius, mat, sides=8):
    vs = []
    fs = []
    for start, end in segments:
        start, end = (Vector(start), Vector(end))
        direction = (end - start).normalized()
        ref = Vector((0, 1, 0))
        if abs(direction.dot(ref)) > 0.95:
            ref = Vector((1, 0, 0))
        u = direction.cross(ref).normalized() * radius
        v = direction.cross(u).normalized() * radius
        offset = len(vs)
        for p in (start, end):
            vs.extend([tuple(p + u * math.cos(i * math.tau / sides) + v * math.sin(i * math.tau / sides)) for i in range(sides)])
        fs.append(tuple((offset + i for i in reversed(range(sides)))))
        fs.append(tuple((offset + sides + i for i in range(sides))))
        for i in range(sides):
            j = (i + 1) % sides
            fs.append((offset + i, offset + j, offset + sides + j, offset + sides + i))
    return obj(name, vs, fs, mat)

def hide(o):
    o.hide_set(True)
    o.hide_render = True

def shell(name, points, mat, thick=0.003, bevel=0.003):
    pts = [Vector(p) for p in points]
    tri = tessellate_polygon([pts])
    vs = list(points)
    faces = [tuple((v if isinstance(v, int) else next((i for i, p in enumerate(pts) if (p - v).length < 1e-06)) for v in t)) for t in tri]
    o = obj(name, vs, faces, mat, False)
    if thick:
        m = o.modifiers.new('Wall', 'SOLIDIFY')
        m.thickness = thick
    if bevel:
        m = o.modifiers.new('Edge radius', 'BEVEL')
        m.width = bevel
        m.segments = 3
    return o

def solid_profile(name, outline, y0, y1, mat, bevel=0.005):
    n = len(outline)
    v = [(x, y, z) for y in (y0, y1) for x, z in outline]
    pts = [Vector((x, 0, z)) for x, z in outline]
    ts = tessellate_polygon([pts])
    faces = []
    for t in ts:
        ids = [vv if isinstance(vv, int) else next((i for i, p in enumerate(pts) if (p - vv).length < 1e-06)) for vv in t]
        faces += [tuple(reversed(ids)), tuple((i + n for i in ids))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    o = obj(name, v, faces, mat, False)
    m = o.modifiers.new('Forged edge radii', 'BEVEL')
    m.width = bevel
    m.segments = 3
    return o

def box(name, center, size, mat, bevel=0.004):
    x, y, z = center
    dx, dy, dz = [v / 2 for v in size]
    v = [(x + a * dx, y + b * dy, z + c * dz) for c in (-1, 1) for b in (-1, 1) for a in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = obj(name, v, f, mat, False)
    if bevel:
        m = o.modifiers.new('Machined radii', 'BEVEL')
        m.width = bevel
        m.segments = 3
    return o

def curve(name, points, radius, mat):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.bevel_depth = radius
    c.bevel_resolution = 4
    c.resolution_u = 16
    sp = c.splines.new('BEZIER')
    sp.bezier_points.add(len(points) - 1)
    for b, p in zip(sp.bezier_points, points):
        b.co = p
        b.handle_left_type = 'AUTO'
        b.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, c)
    collection.objects.link(o)
    o.data.materials.append(mat)
    return o
steel=material('D05_Stainless',(.31,.33,.36),.95,.22)
alu=material('D05_CastAluminium',(.32,.34,.37),.82,.38)
anodized=material('D05_BlackAnodized',(.008,.010,.014),.75,.29)
rubber=material('D05_GripRubber',(.003,.004,.005),0,.83)
seal=material('D05_SealRubber',(.006,.006,.007),0,.66)
brass=material('D05_Brass',(.45,.32,.13),.85,.3)
red=material('D05_KillSwitch',(.42,.006,.003),0,.3)
white=material('D05_WhiteMarkings',(.85,.88,.92),0,.4)
blue=bpy.data.materials['R04_YamahaBlue']
fontpath=pathlib.Path(r'C:\Windows\Fonts\arialbd.ttf');font=bpy.data.fonts.load(str(fontpath)) if fontpath.exists() else None
# General machined annulus around an arbitrary axis.
def oriented_ring(name,center,normal,radius,wire,mat,n=48,k=8):
    c=Vector(center);normal=Vector(normal).normalized();u=normal.cross(Vector((0,0,1)))
    if u.length<.001:u=normal.cross(Vector((1,0,0)))
    u.normalize();w=normal.cross(u);v=[];f=[]
    for i in range(n):
        a=i*math.tau/n;r=u*math.cos(a)+w*math.sin(a)
        for j in range(k):b=j*math.tau/k;v.append(tuple(c+r*(radius+wire*math.cos(b))+normal*wire*math.sin(b)))
    for i in range(n):
        for j in range(k):f.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k))
    return obj(name,v,f,mat)
# Socket bolt with a geometric six-sided recess (not a black dot).
def socket_bolt(name,base,axis,diam=.006):
    base=Vector(base);axis=Vector(axis).normalized();u=axis.cross(Vector((0,0,1)))
    if u.length<.001:u=axis.cross(Vector((1,0,0)))
    u.normalize();w=axis.cross(u);rad=diam*.78;h=diam*.65;N=24
    v=[];f=[]
    # Outer barrel, top ledge, hex recess top and recess floor, plus barrel bottom.
    for ringid,(r,z) in enumerate([(rad,0),(rad,h),(diam*.38,h),(diam*.38,h*.32)]):
        for i in range(N):
            a=i*math.tau/N
            rr=r
            if ringid>=2:rr=r*math.cos(math.pi/6)/math.cos((a+math.pi/6)%(math.pi/3)-math.pi/6)
            v.append(tuple(base+axis*z+(u*math.cos(a)+w*math.sin(a))*rr))
    for row in range(3):
        for i in range(N):j=(i+1)%N;f.append((row*N+i,row*N+j,(row+1)*N+j,(row+1)*N+i))
    f.append(tuple(3*N+i for i in range(N)));f.append(tuple(reversed(range(N))))
    o=obj(name,v,f,steel,False);m=o.modifiers.new('Bolt edge chamfer','BEVEL');m.width=diam*.035;m.segments=2
    oriented_ring(name+'_WASHER',base-axis*diam*.08,axis,rad*1.08,diam*.09,steel,32,6)
    return o

def text_on_plane(name,text,pos,right,up,size,mat):
    c=bpy.data.curves.new(name,'FONT');c.body=text;c.size=size;c.align_x='CENTER';c.extrude=.00012;c.bevel_depth=.00004
    if font:c.font=font
    r=Vector(right).normalized();u=Vector(up).normalized();normal=r.cross(u).normalized()
    o=bpy.data.objects.new(name,c);collection.objects.link(o);o.location=pos;o.rotation_mode='QUATERNION';o.rotation_quaternion=Matrix((r,u,normal)).transposed().to_quaternion();c.materials.append(mat)
    return o
# Perforated spoke flange, with real holes, around wheel's Y axis.
def spoke_flange(name,center,inner,outer,count,mat):
    center=Vector(center);v=[];f=[];N=16;hole_radius=.003
    for sector in range(count):
        angle=sector*math.tau/count;offset=len(v)
        for y in (-.0025,.0025):
            for hole in (False,True):
                for j in range(N):
                    a=j*math.tau/N;ca,sa=math.cos(a),math.sin(a)
                    if hole:r=(inner+outer)/2+sa*hole_radius;t=angle+ca*hole_radius/((inner+outer)/2)
                    else:
                        scale=1/max(abs(ca),abs(sa));r=(inner+outer)/2+sa*scale*(outer-inner)/2;t=angle+ca*scale*math.pi/count
                    v.append(tuple(center+Vector((r*math.cos(t),y,r*math.sin(t)))))
        for j in range(N):
            k=(j+1)%N
            f.extend([(offset+j,offset+k,offset+N+k,offset+N+j),(offset+2*N+j,offset+3*N+j,offset+3*N+k,offset+2*N+k),(offset+N+j,offset+N+k,offset+3*N+k,offset+3*N+j),(offset+j,offset+2*N+j,offset+2*N+k,offset+k)])
    o=obj(name,v,f,mat,False)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001);bm.to_mesh(o.data);bm.free()
    return o
# Rebuild hubs, crossed spokes, spoke nipples and axle hardware on both wheels.
wheel_specs=[]
for kind,axle_name,rim_name,width,hubwidth in [('FRONT','FRONT_AXLE','GUIDE_FRONT_RIM_21in',.08,.065),('REAR','REAR_AXLE','GUIDE_REAR_RIM_19in',.11,.095)]:
    center=bpy.data.objects[axle_name].matrix_world.translation.copy();center.y=0;rim=max(bpy.data.objects[rim_name].dimensions)/2
    for o in list(bpy.data.objects):
        if o.name.startswith('S13_'+kind) and any(word in o.name for word in ('HUB','SPOKES')):hide(o)
    flangeR=.046 if kind=='FRONT' else .055;barrelR=.026 if kind=='FRONT' else .032
    revolve('D05_'+kind+'_HUB_BARREL',center,[(.010,-hubwidth*.53),(.022,-hubwidth*.53),(barrelR,-hubwidth*.35),(barrelR*.83,0),(barrelR,hubwidth*.35),(.022,hubwidth*.53),(.010,hubwidth*.53)],alu,96)
    for side in (-1,1):
        c=center+Vector((0,side*hubwidth*.43,0))
        spoke_flange('D05_'+kind+'_18_HOLE_FLANGE_'+str(side),c,flangeR-.016,flangeR,18,alu)
        c2=center+Vector((0,side*hubwidth*.55,0))
        revolve('D05_'+kind+'_SEAL_'+str(side),c2,[(.010,-.001),(.019,-.001),(.019,.001),(.010,.001)],seal,64)
        c3=center+Vector((0,side*hubwidth*.65,0))
        revolve('D05_'+kind+'_AXLE_COLLAR_'+str(side),c3,[(.009,-.005),(.016,-.005),(.017,0),(.014,.006),(.009,.006)],steel,64)
        oriented_ring('D05_'+kind+'_COLLAR_GROOVE_'+str(side),c3,(0,1,0),.016,.0005,anodized)
    spokes=[];nipples=[];hooks=[]
    for i in range(36):
        side=1 if i%2 else -1;j=i//2
        hubangle=j*math.tau/18
        rimindex=(i+(4 if j%2 else -4))%36;rimangle=rimindex*math.tau/36
        flangept=center+Vector(((flangeR-.008)*math.cos(hubangle),side*hubwidth*.43,(flangeR-.008)*math.sin(hubangle)))
        elbow=flangept+Vector((0,side*.006,0))
        rimpt=center+Vector(((rim-.009)*math.cos(rimangle),side*.010,(rim-.009)*math.sin(rimangle)))
        direction=(rimpt-elbow).normalized()
        spokes.append((elbow,rimpt-direction*.007));hooks.append((flangept,elbow))
        nipples.append((rimpt-direction*.013,rimpt+direction*.002))
    cylinders_mesh('D05_'+kind+'_36_CROSSED_SPOKES',spokes,.00155,steel,12)
    cylinders_mesh('D05_'+kind+'_SPOKE_ELBOWS',hooks,.00155,steel,12)
    cylinders_mesh('D05_'+kind+'_36_SPOKE_NIPPLES',nipples,.0027,steel,8)
    for i in range(6):
        a=i*math.tau/6;c=center+Vector((.031*math.cos(a),-hubwidth/2-.017,.031*math.sin(a)))
        socket_bolt('D05_'+kind+'_DISC_BOLT_'+str(i),c,(0,-1,0),.006)
    for side in (-1,1):socket_bolt('D05_'+kind+'_AXLE_END_'+str(side),center+Vector((0,side*(hubwidth/2+.03),0)),(0,side,0),.014)
    # Tire valve passes through the rim, with threaded stem, locknut and cap.
    a=math.radians(105);radial=Vector((math.cos(a),0,math.sin(a)));valve=center+radial*(rim-.005)
    cylinders_mesh('D05_'+kind+'_VALVE_STEM',[(valve,valve-radial*.025)],.0026,brass,20)
    oriented_ring('D05_'+kind+'_VALVE_NUT',valve-radial*.005,radial,.0038,.001,steel,12,4)
    cylinders_mesh('D05_'+kind+'_VALVE_CAP',[(valve-radial*.019,valve-radial*.027)],.0034,seal,20)
    for k in range(8):oriented_ring('D05_VALVE_THREAD',valve-radial*(.007+k*.0012),radial,.0027,.00023,brass,20,4)
    wheel_specs.append({'wheel':kind,'spokes':36,'perforated_flange_holes':36,'disc_fasteners':6})
    # Molded sidewall lettering follows the circumference on both faces.
    outer=.3487 if kind=='FRONT' else .3423;radius=outer-.043
    labels=[('DUNLOP',math.radians(105),.012),('GEOMAX MX33F' if kind=='FRONT' else 'GEOMAX MX33',math.radians(230),.0085),('80/100-21' if kind=='FRONT' else '110/90-19',math.radians(310),.007)]
    for side in (-1,1):
        for label,angle,size in labels:
            spacing=size*.7/radius
            for j,char in enumerate(label):
                a=angle+side*(j-(len(label)-1)/2)*spacing
                radial=Vector((math.cos(a),0,math.sin(a)));tangent=Vector((-math.sin(a),0,math.cos(a)))*side
                pos=center+radial*radius+Vector((0,side*width*.527,0))
                text_on_plane('D05_'+kind+'_SIDEWALL_'+str(side)+'_'+str(j),char,pos,tangent,radial,size,seal)
# Detailed front caliper and torque bracket.
for o in list(bpy.data.objects):
    if o.name.startswith('S14_FRONT_CALIPER'):hide(o)
front=bpy.data.objects['FRONT_AXLE'].matrix_world.translation.copy();front.y=0
caliper=front+Vector((-.093,-.052,.057))
box('D05_FRONT_CALIPER_BRIDGE',caliper,(.034,.030,.066),alu,.007)
box('D05_FRONT_CALIPER_OUTER',caliper+Vector((-.006,-.019,0)),(.028,.014,.060),alu,.006)
for z in (-.017,.017):
    c=caliper+Vector((0,-.029,z))
    cylinders_mesh('D05_CALIPER_PISTON_HOUSING',[(c,c+Vector((0,-.008,0)))],.014,alu,48)
    oriented_ring('D05_CALIPER_CAST_LIP',c+Vector((0,-.009,0)),(0,1,0),.012,.0013,alu)
    socket_bolt('D05_CALIPER_PIN',caliper+Vector((.011,-.03,z)),(0,-1,0),.006)
box('D05_BRAKE_PAD_VISIBLE',caliper+Vector((.008,.011,0)),(.018,.004,.05),anodized,.002)
curve('D05_CALIPER_MOUNT',[(front.x-.01,-.07,front.z+.07),(caliper.x+.015,-.07,caliper.z+.028),(caliper.x+.015,-.07,caliper.z-.028)],.007,alu)
socket_bolt('D05_CALIPER_UPPER_BOLT',caliper+Vector((.015,-.034,.028)),(0,-1,0),.008)
socket_bolt('D05_CALIPER_LOWER_BOLT',caliper+Vector((.015,-.034,-.028)),(0,-1,0),.008)
banjo=caliper+Vector((0,-.025,.036));oriented_ring('D05_BANJO_EYE',banjo,(0,1,0),.006,.002,brass);socket_bolt('D05_BANJO_BOLT',banjo+Vector((0,-.003,0)),(0,-1,0),.006)
cylinders_mesh('D05_BLEED_NIPPLE',[(caliper+Vector((-.012,0,.033)),caliper+Vector((-.012,0,.047)))],.003,steel,8)
# Retain the existing hose but connect its lower end to the new banjo.
if bpy.data.objects.get('S15_FRONT_BRAKE_HOSE'):
    hose=bpy.data.objects['S15_FRONT_BRAKE_HOSE'];hose.data.splines[0].bezier_points[-1].co=banjo
# Smooth handlebar sweep, textured grips, lever perches and controls.
for o in list(bpy.data.objects):
    if o.name.startswith(('S14_HANDLEBAR','S14_GRIP','S14_BAR_RISER')):hide(o)
barcenter=Vector((1.075,0,1.115))
barpoints=[(1.035,-.395,1.137),(1.045,-.245,1.135),(1.075,-.14,1.115),(1.075,0,1.115),(1.075,.14,1.115),(1.045,.245,1.135),(1.035,.395,1.137)]
curve('D05_SWEPT_HANDLEBAR',barpoints,.011,anodized)
for side in (-1,1):
    curve('D05_BAR_RISER_'+str(side),[(1.13,side*.038,1.05),(1.083,side*.038,1.10),(1.075,side*.038,1.115)],.013,alu)
    box('D05_BAR_CLAMP_'+str(side),(1.075,side*.038,1.121),(.035,.038,.020),anodized,.006)
    for dx in (-.012,.012):socket_bolt('D05_BAR_CLAMP_BOLT',(1.075+dx,side*.038,1.132),(0,0,1),.006)
    cylinders_mesh('D05_GRIP_BASE_'+str(side),[((1.038,side*.267,1.136),(1.035,side*.39,1.137))],.0165,rubber,64)
    for i in range(43):
        y=side*(.270+i*.0027);oriented_ring('D05_GRIP_RIB_'+str(side)+'_'+str(i),(1.037,y,1.136),(0,1,0),.0168,.00065,rubber,48,6)
    oriented_ring('D05_GRIP_FLANGE_'+str(side),(1.038,side*.267,1.136),(0,1,0),.020,.002,rubber)
    socket_bolt('D05_GRIP_END_BOLT_'+str(side),(1.035,side*.394,1.137),(0,side,0),.006)
    perch=Vector((1.055,side*.245,1.136))
    box('D05_CONTROL_PERCH_'+str(side),perch,(.034,.028,.026),anodized,.005)
    pivot=perch+Vector((.032,side*.006,0))
    socket_bolt('D05_LEVER_PIVOT_'+str(side),pivot+Vector((0,0,.013)),(0,0,1),.006)
    leverpoints=[pivot,pivot+Vector((.03,side*.023,-.003)),pivot+Vector((.045,side*.085,-.002)),pivot+Vector((.04,side*.135,.001))]
    curve('D05_BRAKE_LEVER' if side==-1 else 'D05_CLUTCH_LEVER',leverpoints,.0045,steel)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.0068,location=leverpoints[-1]);o=bpy.context.object;o.name='D05_LEVER_BALL_'+str(side)
    for c in list(o.users_collection):c.objects.unlink(o)
    collection.objects.link(o);o.data.materials.append(steel)
    # Knurled cable adjuster and lock wheel.
    adjust=perch+Vector((.024,-side*.014,0))
    cylinders_mesh('D05_CABLE_ADJUSTER_'+str(side),[(adjust,adjust+Vector((.018,0,0)))],.004,steel,24)
    for j in range(6):oriented_ring('D05_ADJUSTER_THREAD',adjust+Vector((.002+j*.002,0,0)),(1,0,0),.0042,.00035,steel,24,6)
# Brake master cylinder reservoir, cap seam, screws and hose.
master=Vector((1.068,-.215,1.147))
box('D05_MASTER_CYLINDER',master,(.051,.037,.029),anodized,.004)
box('D05_RESERVOIR_GASKET',master+Vector((0,0,.016)),(.052,.038,.0015),rubber,.001)
box('D05_RESERVOIR_CAP',master+Vector((0,0,.019)),(.053,.039,.004),alu,.002)
for dx in (-.017,.017):socket_bolt('D05_RESERVOIR_CAP_SCREW',master+Vector((dx,0,.022)),(0,0,1),.0035)
text_on_plane('D05_RESERVOIR_WARNING','BRAKE FLUID',master+Vector((0,0,.0225)),(1,0,0),(0,1,0),.004,anodized)
curve('D05_MASTER_HOSE',[(1.085,-.215,1.145),(1.18,-.19,1.12),(1.23,-.15,1.0)],.003,seal)
# Kill switch and wire run on left grip.
box('D05_KILL_SWITCH_HOUSING',(1.04,.252,1.16),(.027,.021,.022),anodized,.004)
box('D05_KILL_SWITCH_BUTTON',(1.04,.252,1.173),(.014,.012,.004),red,.002)
curve('D05_KILL_SWITCH_WIRE',[(1.04,.252,1.157),(1.068,.18,1.10),(1.075,.06,1.075),(1.07,.02,.88)],.0016,seal)
curve('D05_THROTTLE_CABLE',[(1.05,-.255,1.145),(1.11,-.16,1.20),(1.05,-.06,1.1),(.81,.02,.88),(.63,.02,.684)],.0024,seal)
curve('D05_CLUTCH_CABLE',[(1.08,.235,1.137),(1.18,.15,1.05),(1.05,.08,.83),(.71,.085,.58)],.0025,seal)
# Flanges, external casting ribs and fasteners around cylinder and engine cases.
for side in (-1,1):
    for i in range(9):
        angle=i*math.tau/9;position=(.746+.083*math.cos(angle),side*.129,.481+.083*math.sin(angle))
        socket_bolt('D05_ENGINE_CASE_BOLT_'+str(side)+'_'+str(i),position,(0,side,0),.005)
    for x,z in [(.704,.635),(.815,.634),(.708,.595),(.808,.595)]:socket_bolt('D05_WATER_JACKET_BOLT',(x,side*.068,z),(0,side,0),.005)
    curve('D05_CAST_RIB_'+str(side),[(.641,side*.107,.44),(.65,side*.111,.548),(.704,side*.112,.565)],.003,alu)
# Carburetor: throat, float bowl, top cap, rubber intake boots and clamps.
if bpy.data.objects.get('S6_carburetor'):hide(bpy.data.objects['S6_carburetor'])
cylinders_mesh('D05_CARB_THROAT',[((.55,0,.615),(.704,0,.615))],.025,alu,64)
box('D05_CARB_BODY',(.625,0,.62),(.063,.065,.068),alu,.008)
box('D05_CARB_FLOAT_BOWL',(.625,0,.578),(.068,.069,.028),alu,.006)
cylinders_mesh('D05_CARB_CAP',[((.625,0,.65),(.625,0,.68))],.023,anodized,48)
curve('D05_INTAKE_BOOT',[(.55,0,.615),(.49,0,.64),(.43,0,.70)],.029,rubber)
for x in (.557,.69):oriented_ring('D05_INTAKE_CLAMP',(x,0,.615),(1,0,0),.0265,.002,steel,64,8)
cylinders_mesh('D05_IDLE_ADJUSTER',[((.625,-.034,.62),(.625,-.047,.62))],.004,brass,16)
curve('D05_CARB_OVERFLOW',[(.625,-.024,.574),(.60,-.07,.50),(.60,-.075,.36)],.0016,seal)
# Folding kickstarter and gear/brake foot controls.
kick=[(.613,-.12,.49),(.60,-.137,.54),(.67,-.14,.665),(.67,-.185,.675)]
curve('D05_KICK_STARTER',kick,.0075,alu)
cylinders_mesh('D05_KICKSTART_RUBBER',[((.67,-.17,.675),(.67,-.225,.675))],.011,rubber,32)
socket_bolt('D05_KICKSTART_PIVOT',(.613,-.14,.49),(0,-1,0),.008)
for side in (-1,1):
    # Hollow footpeg perimeter with visible teeth instead of a solid slab.
    if bpy.data.objects.get('R04_FOOTPEG_'+str(side)):hide(bpy.data.objects['R04_FOOTPEG_'+str(side)])
    y=side*.173
    curve('D05_FOOTPEG_CAGE_'+str(side),[(.533,y-side*.036,.396),(.533,y+side*.035,.396),(.598,y+side*.035,.396),(.598,y-side*.036,.396),(.533,y-side*.036,.396)],.004,steel)
    for i in range(6):
        x=.539+i*.0105
        cylinders_mesh('D05_PEG_TEETH', [((x,y+side*.032,.396),(x,y+side*.032,.408)),((x,y-side*.031,.396),(x,y-side*.031,.408))],.0024,steel,6)
    socket_bolt('D05_FOOTPEG_HINGE',(.566,side*.132,.396),(0,0,1),.008)
curve('D05_REAR_BRAKE_PEDAL',[(.57,-.125,.41),(.64,-.15,.38),(.79,-.16,.385)],.0055,alu)
box('D05_BRAKE_PEDAL_TOE',(.79,-.175,.385),(.03,.04,.009),steel,.002)
curve('D05_SHIFT_LEVER',[(.64,.115,.45),(.66,.147,.40),(.77,.155,.395)],.005,alu)
cylinders_mesh('D05_SHIFT_RUBBER',[((.77,.155,.395),(.77,.20,.395))],.008,rubber,32)
# Rear shock with threaded preload collars and a real helical spring.
for o in list(bpy.data.objects):
    if o.name.startswith(('S6_shock coil spring','S6_rear shock damper','S6_rear shock piston')):hide(o)
a=Vector((.475,0,.515));b=Vector((.455,0,.755));axis=(b-a).normalized();u=Vector((1,0,0));w=axis.cross(u).normalized();u=w.cross(axis).normalized()
cylinders_mesh('D05_SHOCK_BODY',[(a+axis*.07,b-axis*.02)],.020,alu,64)
cylinders_mesh('D05_SHOCK_SHAFT',[(a,a+axis*.13)],.007,steel,48)
points=[]
for i in range(481):
    t=i/480;theta=t*11*math.tau;points.append(tuple(a+axis*(.029+t*.175)+(u*math.cos(theta)+w*math.sin(theta))*.029))
curve('D05_11_TURN_REAR_SPRING',points,.0046,seal)
for i in range(15):oriented_ring('D05_SHOCK_PRELOAD_THREAD',b-axis*(.028+i*.0017),axis,.0205,.0005,steel,48,6)
for t in (.026,.052):oriented_ring('D05_SPRING_COLLAR',b-axis*t,axis,.026,.003,alu,64,8)
# Bodywork mount washers and socket heads placed on the panel surfaces.
for side in (-1,1):
    for x,z,is_shroud in [(.18,.738,False),(.62,.892,False),(.94,.893,True),(.93,.706,True),(.82,.792,True)]:
        y=side*(.105+(.055 if is_shroud else 0)+.035*math.exp(-((x-.72)/.38)**2)+.012*math.sin((z-.65)*8)+.004)
        oriented_ring('D05_BODY_MOUNT_GROMMET',(x,y,z),(0,side,0),.007,.0015,seal,40,8)
        socket_bolt('D05_BODY_MOUNT_BOLT',(x,y+side*.001,z),(0,side,0),.005)
# Gas cap with grip tabs and vent hose.
for i in range(14):
    angle=i*math.tau/14
    box('D05_CAP_GRIP',(.90+.026*math.cos(angle),.026*math.sin(angle),.968),(.006,.006,.012),anodized,.001)
curve('D05_FUEL_VENT',[(.90,0,.983),(.935,0,1.025),(1.065,0,1.047)],.0025,seal)
# Recalculate normals; maintain source model unchanged.
for o in collection.objects:
    if o.type=='MESH':
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
bpy.context.view_layer.update()
# Reduce material washout for close-up inspection.
world=bpy.context.scene.world
if world and world.use_nodes:
    bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Strength'].default_value=.16
for name,power in [('KEY',650),('FILL',250),('RIM',700)]:
    light=bpy.data.objects.get(name)
    if light:light.data.energy=power
sc=bpy.context.scene;sc.view_settings.exposure=0;sc.render.resolution_x=1600;sc.render.resolution_y=1200;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.camera.data.lens=65;sc.render.filepath=str(OUT/'OVERALL.png')
for name in ('FRONT_AXLE','REAR_AXLE'):
    o=bpy.data.objects[name];transform=o.matrix_world.copy();transform.translation.y=0;o.matrix_world=transform
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_DETAIL_05.blend'))
# Four review cameras: overall and close-up views. No photographic elements in renders.
cam=sc.camera
views=[('OVERALL',Vector((.73,0,.65)),Vector((1.1,-2,.65)),5.5),('FRONT_WHEEL_CLOSEUP',Vector((1.46,-.01,.43)),Vector((.7,-2,.4)),1.6),('ENGINE_CLOSEUP',Vector((.76,-.04,.58)),Vector((1,-2,.35)),1.65),('CONTROLS_CLOSEUP',Vector((1.07,0,1.13)),Vector((.9,-1,1.1)),1.35)]
for label,center,direction,distance in views:
    cam.location=center+direction.normalized()*distance;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==sourcehash
(OUT/'details_report.json').write_text(json.dumps({'source':str(SOURCE),'source_sha256':sourcehash,'output':str(OUT/'YZ250_DETAIL_05.blend'),'new_objects':len(collection.objects),'wheels':wheel_specs,'quality_status':'High detail pass on external mechanical assemblies. Full vehicle silhouette, authentic UV/graphics, plastic surface refinement remain incomplete.'},indent=2),encoding='utf-8')
print('DETAIL 05 SAVED',len(collection.objects),'new objects')
