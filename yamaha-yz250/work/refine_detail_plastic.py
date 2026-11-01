import bpy,math,pathlib,json,hashlib,bmesh
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
OUT=pathlib.Path(bpy.data.filepath).parent
collection=bpy.data.collections.new('D05_MOLDED_PLASTIC_AND_JOINTS');bpy.context.scene.collection.children.link(collection)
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
blue=bpy.data.materials['R04_YamahaBlue'];steel=bpy.data.materials['D05_Stainless'];seal=bpy.data.materials['D05_SealRubber'];alu=bpy.data.materials['D05_CastAluminium']
hide(bpy.data.objects['R04_FRONT_NUMBER_PLATE'])
sections=[(.912,.046,1.246),(.935,.082,1.245),(.985,.109,1.229),(1.045,.120,1.204),(1.105,.108,1.178),(1.133,.087,1.165)]
v=[];f=[];N=24
for z,halfwidth,x in sections:
    for j in range(N+1):
        t=-1+2*j/N
        # Curved face, with central convexity and the shoulder crease visible in the reference.
        bulge=.021*(1-t*t)+.006*math.exp(-((abs(t)-.7)/.12)**2)
        v.append((x+bulge,halfwidth*t,z-.005*abs(t)**4))
for i in range(len(sections)-1):
    for j in range(N):a=i*(N+1)+j;f.append((a,a+1,a+N+2,a+N+1))
o=obj('D05_MOLDED_FRONT_PLATE',v,f,blue,True)
m=o.modifiers.new('Compound curvature','SUBSURF');m.levels=3;m.render_levels=3
m=o.modifiers.new('Molded shell wall','SOLIDIFY');m.thickness=.0035
m=o.modifiers.new('Rounded rim','BEVEL');m.width=.001;m.segments=3
# Three ribs on the unseen rear of the plate, mounting pads and rubber straps.
for y in (-.07,0,.07):
    curve('D05_PLATE_REAR_RIB',[(1.232,y,.942),(1.212,y,1.0),(1.183,y,1.08),(1.164,y,1.119)],.0027,blue)
for side in (-1,1):
    box('D05_PLATE_REAR_MOUNT',(1.188,side*.075,1.047),(.028,.024,.040),blue,.004)
    curve('D05_PLATE_RUBBER_STRAP',[(1.177,side*.075,1.045),(1.15,side*.092,1.045),(1.134,side*.075,1.045)],.004,seal)
    socket_bolt('D05_PLATE_MOUNT',(1.216,side*.082,1.015),(1,0,0),.0045)
# Molded top cable loop, elliptical rather than an added solid tab.
v=[];f=[];n=48;k=10
for i in range(n):
    a=i*math.tau/n;p=Vector((1.163,.012*math.cos(a),1.143+.027*math.sin(a)))
    radial=Vector((0,math.cos(a),math.sin(a))).normalized()
    for j in range(k):b=j*math.tau/k;v.append(tuple(p+Vector((1,0,0))*.003*math.cos(b)+radial*.003*math.sin(b)))
for i in range(n):
    for j in range(k):f.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k))
obj('D05_FRONT_PLATE_CABLE_LOOP',v,f,blue)
# Fender molding has two shoulder grooves running fore/aft.
o=bpy.data.objects['R04_FRONT_FENDER']
for i,vertex in enumerate(o.data.vertices):
    t=-1+2*(i%13)/12;vertex.co.z+=.006*math.exp(-((abs(t)-.48)/.12)**2)
for m in o.modifiers:
    if m.type=='SUBSURF':m.levels=3;m.render_levels=3
# Close the body panel ledge under the seat, retaining curved plastic surfaces.
for side in (-1,1):
    v=[];f=[];steps=[(-.15,.93),(.05,.926),(.27,.928),(.48,.939),(.65,.948),(.78,.950)]
    for x,z in steps:
        outer=.105+.035*math.exp(-((x-.72)/.38)**2)+.012*math.sin((z-.65)*8)
        for j in range(5):
            t=j/4;v.append((x,side*(.073*(1-t)+outer*t),z+.012*(1-t)+.006*math.sin(t*math.pi)))
    for i in range(len(steps)-1):
        for j in range(4):a=i*5+j;f.append((a,a+1,a+6,a+5))
    o=obj('D05_BODY_SEAT_LEDGE_'+str(side),v,f,blue)
    m=o.modifiers.new('Rounded body join','SUBSURF');m.levels=2
    m=o.modifiers.new('Plastic shell','SOLIDIFY');m.thickness=.0028
# Fine weld beads near forged frame joins, sized as surface relief.
for side in (-1,1):
    for x,z,dx,dz in [(.666,.733,.030,-.025),(1.10,.917,.025,-.014),(.549,.45,.038,0)]:
        points=[]
        for i in range(61):
            t=i/60-.5
            points.append((x+dx*t,side*(.108+.0012*math.sin(i*math.pi/3)),z+dz*t))
        curve('D05_FRAME_TIG_BEAD_'+str(side),points,.0014,alu)
# Keep model and review setup in a useful state.
for o in collection.objects:
    if o.type=='MESH':
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
sc=bpy.context.scene;cam=sc.camera;center=Vector((.73,0,.65));cam.location=center+Vector((1.1,-2,.65)).normalized()*5.5;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'OVERALL.png')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_DETAIL_05.blend'))
views=[('OVERALL',center,Vector((1.1,-2,.65)),5.5),('CONTROLS_CLOSEUP',Vector((1.07,0,1.13)),Vector((.9,-1,1.1)),1.35),('FRONT_BODY_CLOSEUP',Vector((1.14,0,.99)),Vector((1.2,-1,.4)),1.5)]
for label,center,direction,distance in views:
    cam.location=center+direction.normalized()*distance;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
print('MOLDED PLASTIC DETAIL SAVED')
