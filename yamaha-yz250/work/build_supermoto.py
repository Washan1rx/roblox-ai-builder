import bpy,math,pathlib,json,hashlib,bmesh
from mathutils import Vector,Matrix
OUT=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_SUPERMOTO_06');OUT.mkdir(exist_ok=True)
SOURCE=pathlib.Path(bpy.data.filepath);sourcehash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
collection=bpy.data.collections.new('YZ250_SUPERMOTO_06');bpy.context.scene.collection.children.link(collection)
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

def oriented_ring(name, center, normal, radius, wire, mat, n=48, k=8):
    c = Vector(center)
    normal = Vector(normal).normalized()
    u = normal.cross(Vector((0, 0, 1)))
    if u.length < 0.001:
        u = normal.cross(Vector((1, 0, 0)))
    u.normalize()
    w = normal.cross(u)
    v = []
    f = []
    for i in range(n):
        a = i * math.tau / n
        r = u * math.cos(a) + w * math.sin(a)
        for j in range(k):
            b = j * math.tau / k
            v.append(tuple(c + r * (radius + wire * math.cos(b)) + normal * wire * math.sin(b)))
    for i in range(n):
        for j in range(k):
            f.append((i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k))
    return obj(name, v, f, mat)

def socket_bolt(name, base, axis, diam=0.006):
    base = Vector(base)
    axis = Vector(axis).normalized()
    u = axis.cross(Vector((0, 0, 1)))
    if u.length < 0.001:
        u = axis.cross(Vector((1, 0, 0)))
    u.normalize()
    w = axis.cross(u)
    rad = diam * 0.78
    h = diam * 0.65
    N = 24
    v = []
    f = []
    for ringid, (r, z) in enumerate([(rad, 0), (rad, h), (diam * 0.38, h), (diam * 0.38, h * 0.32)]):
        for i in range(N):
            a = i * math.tau / N
            rr = r
            if ringid >= 2:
                rr = r * math.cos(math.pi / 6) / math.cos((a + math.pi / 6) % (math.pi / 3) - math.pi / 6)
            v.append(tuple(base + axis * z + (u * math.cos(a) + w * math.sin(a)) * rr))
    for row in range(3):
        for i in range(N):
            j = (i + 1) % N
            f.append((row * N + i, row * N + j, (row + 1) * N + j, (row + 1) * N + i))
    f.append(tuple((3 * N + i for i in range(N))))
    f.append(tuple(reversed(range(N))))
    o = obj(name, v, f, steel, False)
    m = o.modifiers.new('Bolt edge chamfer', 'BEVEL')
    m.width = diam * 0.035
    m.segments = 2
    oriented_ring(name + '_WASHER', base - axis * diam * 0.08, axis, rad * 1.08, diam * 0.09, steel, 32, 6)
    return o

def text_on_plane(name, text, pos, right, up, size, mat):
    c = bpy.data.curves.new(name, 'FONT')
    c.body = text
    c.size = size
    c.align_x = 'CENTER'
    c.extrude = 0.00012
    c.bevel_depth = 4e-05
    if font:
        c.font = font
    r = Vector(right).normalized()
    u = Vector(up).normalized()
    normal = r.cross(u).normalized()
    o = bpy.data.objects.new(name, c)
    collection.objects.link(o)
    o.location = pos
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Matrix((r, u, normal)).transposed().to_quaternion()
    c.materials.append(mat)
    return o
white=material('SM06_WhitePlastic',(.80,.82,.85),.02,.24)
black=material('SM06_BlackMarkings',(.003,.004,.006),0,.42)
rubber=material('SM06_RoadRubber',(.004,.005,.007),0,.78)
metal=material('SM06_PolishedRims',(.46,.45,.40),.95,.17)
steel=bpy.data.materials['D05_Stainless'];blue=bpy.data.materials['R04_YamahaBlue'];seal=bpy.data.materials['D05_SealRubber']
fontpath=pathlib.Path(r'C:\Windows\Fonts\arialbi.ttf');font=bpy.data.fonts.load(str(fontpath)) if fontpath.exists() else None
# Keep hub/brake dimensions. Replace only off-road rim, tire, spokes, valve and tire lettering.
for kind,axle_name,width,rimwidth in [('FRONT','FRONT_AXLE',.11,.065),('REAR','REAR_AXLE',.14,.085)]:
    c=bpy.data.objects[axle_name].matrix_world.translation.copy();c.y=0;rim=.2159;outer=.300
    for o in list(bpy.data.objects):
        n=o.name
        if n.startswith('S13_'+kind) and any(t in n for t in ('RIM','TIRE','TREAD')):hide(o)
        if n.startswith('R04_'+kind) and any(t in n for t in ('TIRE','TREAD')):hide(o)
        if n.startswith('D05_'+kind) and any(t in n for t in ('CROSSED_SPOKES','SPOKE_ELBOWS','SPOKE_NIPPLES','VALVE','SIDEWALL')):hide(o)
    # Rim center well, bead seats, and rolled flange cross-section.
    profile=[(rim-.009,-rimwidth*.35),(rim-.006,-rimwidth*.49),(rim+.005,-rimwidth*.49),(rim+.007,-rimwidth*.42),(rim-.001,-rimwidth*.36),(rim-.004,-rimwidth*.13),(rim-.002,0),(rim-.004,rimwidth*.13),(rim-.001,rimwidth*.36),(rim+.007,rimwidth*.42),(rim+.005,rimwidth*.49),(rim-.006,rimwidth*.49),(rim-.009,rimwidth*.35)]
    rimobj=revolve('SM06_'+kind+'_17IN_RIM',c,profile,metal,128)
    half=[(rim-.003,width*.36),(rim+.019,width*.49),(outer-.035,width*.52),(outer-.019,width*.46),(outer-.008,width*.31),(outer-.001,width*.12),(outer,0)]
    tire=revolve('SM06_'+kind+'_ROAD_TIRE',c,half+[(r,-y) for r,y in reversed(half[:-1])],rubber,160)
    # Subdivision applied before groove cutting; no faceted sidewalls.
    mod=tire.modifiers.new('Road tire profile','SUBSURF');mod.levels=1
    bpy.context.view_layer.objects.active=tire;tire.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);tire.select_set(False)
    # Shallow physical drainage grooves cut into the road tire.
    cutters=bpy.data.curves.new('SM06_GrooveCutters','CURVE');cutters.dimensions='3D';cutters.bevel_depth=.0019;cutters.bevel_resolution=2;cutters.resolution_u=1
    for k in range(32):
        sp=cutters.splines.new('POLY');sp.points.add(20)
        for j,p in enumerate(sp.points):
            t=-1+2*j/20;y=t*width*.47
            a=k*math.tau/32+.14*t*t*(1 if k%2 else -1)
            r=outer-.026*abs(t)**1.8+.0005
            p.co=(*tuple(c+Vector((r*math.cos(a),y,r*math.sin(a)))),1)
    cutter=bpy.data.objects.new('SM06_TEMP_GROOVES',cutters);collection.objects.link(cutter)
    bpy.context.view_layer.objects.active=cutter;cutter.select_set(True);bpy.ops.object.convert(target='MESH');cutter=bpy.context.object
    bpy.context.view_layer.objects.active=tire;cutter.select_set(False);tire.select_set(True)
    boolean=tire.modifiers.new('Physical drainage grooves','BOOLEAN');boolean.operation='DIFFERENCE';boolean.solver='EXACT';boolean.object=cutter
    bpy.ops.object.modifier_apply(modifier=boolean.name);bpy.data.objects.remove(cutter,do_unlink=True);tire.select_set(False)
    # Crossed spokes stay connected to existing flange holes, shortened for 17-inch rims.
    hubwidth=.065 if kind=='FRONT' else .095;flangeR=.046 if kind=='FRONT' else .055
    spokes=[];nipples=[];hooks=[]
    for i in range(36):
        side=1 if i%2 else -1;j=i//2;ha=j*math.tau/18;ra=((i+(4 if j%2 else -4))%36)*math.tau/36
        a=c+Vector(((flangeR-.008)*math.cos(ha),side*hubwidth*.43,(flangeR-.008)*math.sin(ha)));elbow=a+Vector((0,side*.006,0))
        end=c+Vector(((rim-.008)*math.cos(ra),side*.012,(rim-.008)*math.sin(ra)));direction=(end-elbow).normalized()
        hooks.append((a,elbow));spokes.append((elbow,end-direction*.008));nipples.append((end-direction*.014,end+direction*.003))
    cylinders_mesh('SM06_'+kind+'_36_SPOKES',spokes,.00155,steel,12)
    cylinders_mesh('SM06_'+kind+'_SPOKE_ELBOWS',hooks,.00155,steel,12)
    cylinders_mesh('SM06_'+kind+'_36_NIPPLES',nipples,.0027,steel,8)
    angle=math.radians(105);radial=Vector((math.cos(angle),0,math.sin(angle)));valve=c+radial*(rim-.007)
    cylinders_mesh('SM06_'+kind+'_VALVE',[(valve,valve-radial*.022)],.0028,steel,24)
    oriented_ring('SM06_'+kind+'_VALVE_NUT',valve-radial*.005,radial,.004,.001,steel,12,4)
    cylinders_mesh('SM06_'+kind+'_VALVE_CAP',[(valve-radial*.019,valve-radial*.026)],.0035,seal,24)
# White rear panels, front plate, fork guards and lower graphic panel match requested style.
for o in bpy.data.objects:
    if o.name.startswith(('R04_REAR_PANEL_','R04_SHROUD_LOWER_','S15_BLUE_FORK_GUARD_')) or o.name=='D05_MOLDED_FRONT_PLATE':
        o.data.materials.clear();o.data.materials.append(white)
    if o.name.startswith('R04_DECAL_250'):hide(o)
# Black seat crown, Yamaha-blue sides.
seat=bpy.data.objects['R04_SEAT_CUSHION'];seat.data.materials.clear();seat.data.materials.append(blue);seat.data.materials.append(black)
for f in seat.data.polygons:
    z=sum(seat.data.vertices[i].co.z for i in f.vertices)/len(f.vertices)
    localmax=max(seat.data.vertices[i].co.z for i in f.vertices);localmin=min(seat.data.vertices[i].co.z for i in f.vertices)
    # Upper half of the closed cushion section.
    f.material_index=1 if f.normal.z>.55 else 0
# Renthal-style bar pad: rounded foam, separate cover, trim and actual geometric lettering.
foam=material('SM06_PadFoam',(.035,.037,.032),0,.85)
cover=material('SM06_PadVinyl',(.003,.005,.007),.08,.35)
box('SM06_BAR_PAD_FOAM',(1.075,0,1.137),(.084,.222,.087),foam,.021)
box('SM06_BAR_PAD_COVER',(1.075,0,1.137),(.087,.206,.082),cover,.018)
for side in (-1,1):
    # Faces are oriented toward the rider and toward the front.
    x=1.075+side*.0445;right=(0,side,0);up=(0,0,1)
    text_on_plane('SM06_RENTHAL_NAME_'+str(side),'RENTHAL',(x,0,1.109),right,up,.025,white)
    text_on_plane('SM06_RENTHAL_R_'+str(side),'R',(x,0,1.135),right,up,.039,white)
    curve('SM06_PAD_EDGE_'+str(side),[(x,-.088,1.106),(x,.088,1.106),(x,.095,1.155),(x,.084,1.173),(x,-.084,1.173),(x,-.095,1.155),(x,-.088,1.106)],.0009,white)
# White lower-shroud graphic lettering. These are editable letters, not a photographed plane.
for side in (-1,1):
    text_on_plane('SM06_GYTR_'+str(side),'GYTR',(.922,side*.212,.764),(1 if side==-1 else -1,0,0),(0,0,1),.025,black)
    text_on_plane('SM06_YAMAHA_SMALL_'+str(side),'YAMAHA',(.935,side*.212,.744),(1 if side==-1 else -1,0,0),(0,0,1),.008,black)
# Lower chassis as a unit to the new road tire radius; preserve internal relative positions.
# Only root model objects are shifted, excluding the studio lights, floor and camera.
studio=bpy.data.collections.get('STUDIO_LIGHTS_AND_GROUND');studio_objs=set(studio.all_objects) if studio else set()
for o in list(bpy.context.scene.objects):
    if o not in studio_objs and o.type not in {'LIGHT','CAMERA'} and o.parent is None:
        o.location.z-=.044
# Update wheel markers are part of the same assembly shift; both centers now z=.300.
for o in collection.objects:
    if o.type=='MESH':
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
# Current reference shots are recorded without deleting the factory-photo references.
notes=bpy.data.texts.new('SUPERMOTO_TARGET_RU');notes.write('User approved Roblox screenshot style: 17-inch road wheels, white panels and fork guards, Renthal-style bar pad.\nThis is a new variant, preserving the motocross versions. Logo lettering is an approximation, not an exact reproduced Renthal artwork. No game import performed.\n')
sc=bpy.context.scene;cam=sc.camera;sc.render.resolution_x=1600;sc.render.resolution_y=1200;sc.render.resolution_percentage=100
center=Vector((.73,0,.61));cam.location=center+Vector((1.1,-2,.65)).normalized()*5.2;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'OVERALL.png')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_SUPERMOTO_06.blend'))
views=[('OVERALL',center,Vector((1.1,-2,.65)),5.2),('SIDE_LEFT',center,Vector((0,1,.05)),5.2),('COCKPIT',Vector((1.06,0,1.06)),Vector((-.7,0,.85)),.95)]
for label,center,direction,distance in views:
    cam.location=center+direction.normalized()*distance;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==sourcehash
(OUT/'variant_report.json').write_text(json.dumps({'source':str(SOURCE),'source_sha256':sourcehash,'output':str(OUT/'YZ250_SUPERMOTO_06.blend'),'style':'User-approved Roblox supermoto reference','wheels':'17-inch nominal rims, 0.30m tire radius, 0.11m/0.14m width, physical shallow grooves','limitations':'Still WIP; original frame/plastic silhouette refinement and authentic UV/graphic work not complete; Renthal lettering is approximate.'},indent=2),encoding='utf-8')
print('SUPERMOTO VARIANT SAVED')
