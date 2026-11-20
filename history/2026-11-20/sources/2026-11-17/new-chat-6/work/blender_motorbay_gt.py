"""Model an original fastback around the existing Motor Bay service hardpoints."""
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector


out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.world = bpy.data.worlds.new("Studio ambient")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.31, .40, .53, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = .42
surfaces, cylinders, materials = [], [], {}
PAINT, LOW, GLASS = "42737C", "325860", "252F37"
DARK, METAL, RUBBER = "161B20", "A4B0B4", "222527"
wheel_z = (-4.95, 4.7718)
wheel_y = 1.8476
group = "Body"


def point(v):
    x,y,z = v
    return Vector((x,-z,y)) * .28


def material(hexcode, style):
    key = (hexcode, style)
    if key not in materials:
        m = bpy.data.materials.new(style + " " + hexcode)
        m.use_nodes = True
        shader = m.node_tree.nodes["Principled BSDF"]
        rgb = tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4))
        m.diffuse_color = (*rgb, 1)
        shader.inputs["Base Color"].default_value = (*rgb,1)
        shader.inputs["Metallic"].default_value = {"paint":.44,"metal":.68,"glass":.10}.get(style,.03)
        shader.inputs["Coat Weight"].default_value = {"paint":.24,"glass":.21,"lens":.34}.get(style,0)
        shader.inputs["Roughness"].default_value = {"paint":.38,"glass":.29,"metal":.32,"lens":.24,"rubber":.86}.get(style,.68)
        if style == "lens":
            shader.inputs["Emission Color"].default_value = (*rgb,1)
            shader.inputs["Emission Strength"].default_value = .30
        materials[key] = m
    return materials[key]


def shape(name, vertices, faces, tint=PAINT, style="paint", *, export=True, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([point(v) for v in vertices], [], faces)
    mesh.update()
    normals = bmesh.new()
    normals.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(normals, faces=list(normals.faces))
    normals.to_mesh(mesh)
    normals.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(material(tint, style))
    for face in mesh.polygons:
        face.use_smooth = smooth
    if export:
        mesh.calc_loop_triangles()
        surfaces.append(dict(name=name, group=group, tint=tint, style=style, triangles=[
            [[round(val/.28,5) for val in (co.x,co.z,-co.y)]
             for i in tri.vertices for co in [mesh.vertices[i].co]]
            for tri in mesh.loop_triangles]))


def grid(name, rows, tint=PAINT, style="paint", smooth=False):
    n = len(rows[0])
    shape(name, [p for row in rows for p in row],
          [(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1)
           for i in range(len(rows)-1) for j in range(n-1)], tint, style, smooth=smooth)


def panel(name, vertices, tint, style="trim"):
    shape(name, vertices, [tuple(range(len(vertices)))], tint, style)


def drum(name,x,y,z,depth,radius,tint,style="metal"):
    cylinders.append(dict(name=name,group=group,pos=(x,y,z),size=(depth,2*radius,2*radius),tint=tint,style=style))
    n = 40
    vertices = [(x+dx,y+radius*math.cos(a*math.tau/n),z+radius*math.sin(a*math.tau/n))
                for dx in (-depth/2,depth/2) for a in range(n)]
    shape(name,vertices,[tuple(range(n)),tuple(range(n,2*n))]+
          [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],tint,style,export=False)


# Profile at each station: half width, rocker height, shoulder height, centre crown.
profiles = [
    (-7.68,2.55,1.43,2.55,2.66),(-7.43,2.93,1.28,2.68,2.77),
    (-6.90,3.18,1.24,2.82,2.90),(-6.10,3.28,1.25,2.97,3.02),
    (-4.95,3.39,1.26,3.14,3.15),(-3.76,3.27,1.22,3.19,3.26),
    (-2.80,3.17,1.19,3.18,3.33),(-1.70,3.10,1.18,3.14,3.30),
    (-.50,3.07,1.18,3.10,3.26),(1.00,3.11,1.19,3.11,3.26),
    (2.55,3.26,1.20,3.16,3.27),(3.78,3.39,1.24,3.24,3.33),
    (4.77,3.43,1.25,3.27,3.36),(5.85,3.38,1.26,3.26,3.36),
    (6.72,3.24,1.27,3.24,3.36),(7.34,3.05,1.30,3.20,3.33),
    (7.58,2.77,1.39,3.09,3.22),
]


def profile(z):
    for a,b in zip(profiles,profiles[1:]):
        if a[0]-1e-5 <= z <= b[0]+1e-5:
            t = max(0,min(1,(z-a[0])/(b[0]-a[0])))
            return [v+(w-v)*t for v,w in zip(a[1:],b[1:])]
    raise ValueError(z)


def lower(z, sill):
    rad = 1.245
    for c in wheel_z:
        if abs(z-c) <= rad:
            # Wheel well is open from the sill and follows the tire clearance.
            return max(sill,wheel_y+math.sqrt(rad*rad-(z-c)**2))
    return sill


arch_points = [c + sign*1.245 for c in wheel_z for sign in (-1,1)]
zs = sorted(set([p[0] for p in profiles] + arch_points +
                [c+sign*1.26 for c in wheel_z for sign in (-1,1)] +
                [c + 1.245*math.cos(i*math.pi/14) for c in wheel_z for i in range(1,14)]))
grid("Hood and deck crown", [[(u*w, h+(top-h)*(1-u*u), z)
                              for u in (-1,-.87,-.64,-.4,0,.4,.64,.87,1)]
                             for z in [p[0] for p in profiles]
                             for w,_,h,top in [profile(z)]], smooth=True)


def deck(x,z,lift=.012):
    w,_,h,top=profile(z)
    return x,h+(top-h)*(1-(x/w)**2)+lift,z


for side in (-1,1):
    rows = []
    for z in zs:
        w,sill,h,_ = profile(z)
        base = lower(z,sill)
        # Pull the lower section inward, with a crisp high shoulder.
        rows.append([(side*(w-.27),base,z),(side*(w-.095),base+.18*(h-base),z),
                     (side*w,base+.76*(h-base),z),(side*w,h,z)])
    grid("Sculpted quarter and door skin", rows, smooth=True)
    for c in wheel_z:
        shape_rows = []
        for i in range(15):
            a = i*math.pi/14
            z = c+1.245*math.cos(a)
            w,sill,_,_ = profile(z)
            y = wheel_y+1.245*math.sin(a)
            shape_rows.append([(side*(w-.27),y,z),(side*(w-.48),y-.07,z)])
        grid("Wheel house return",shape_rows,"22282C","trim")
    # Door gaps trace the skin, while the handle sits below the beltline.
    for points in (((-2.6,.02),(-2.4,-.54),(-2.12,-1.48)),
                   ((2.27,.02),(2.16,-.55),(1.83,-1.44))):
        seam = []
        for z,dy in points:
            w,_,h,_ = profile(z)
            x = w + .012 - max(0, abs(dy)-.32)*.16
            seam.append([(side*x,h+dy,z-.018),(side*x,h+dy,z+.018)])
        grid("Recessed door shut line",seam,"233940","trim")
    w,_,h,_ = profile(1.16)
    panel("Flush door handle",[(side*(w+.016),h-.19, .83),(side*(w+.031),h-.18,1.45),
                               (side*(w+.029),h-.29,1.40),(side*(w+.016),h-.29,.86)],DARK)
    grid("Rocker accent", [[(side*(profile(z)[0]-.20),1.25,z),
                            (side*(profile(z)[0]-.16),1.39,z)] for z in (-3.57,-2.5,0,2.6,3.43)], LOW,"paint")
    grid("Hood shut line", [[deck(side*(x+dx),z) for dx in (-.022,.022)]
                           for x,z in ((2.035,-7.4),(2.25,-6.9),(2.37,-6.10),(2.44,-4.95),
                                       (2.42,-3.76),(2.34,-2.80))],"243E46","trim")
    grid("Integrated front lamp edge", [
        [(side*(profile(z)[0]+.021),y,z),(side*(profile(z)[0]+.024),y+.085,z)]
        for z,y in ((-7.51,2.46),(-7.24,2.50),(-6.94,2.59),(-6.72,2.65))
    ],"60767B","glass")
    grid("Rear wraparound lens", [
        [(side*(profile(z)[0]+.023),y,z),(side*(profile(z)[0]+.025),y+.080,z)]
        for z,y in ((6.96,2.84),(7.17,2.77),(7.34,2.71),(7.56,2.59))
    ],"903B40","lens")
    # Small aerodynamic mirror with a separate reflective face.
    px = side
    grid("Mirror shell", [[(px*(2.73+k),3.52+d,z) for k,d in ((0,0),(.33,-.13),(.66,-.06),(.69,.13),(.40,.20),(0,0))]
                         for z in (-1.91,-1.52,-1.38)], PAINT, "paint")
    panel("Mirror glass", [(px*2.99,3.47,-1.376),(px*3.36,3.47,-1.376),
                          (px*3.37,3.64,-1.376),(px*3.00,3.67,-1.376)],"72838B","glass")

# Roof and glass use distinct pillar panels and raked front and rear screens.
cabin = [
    (-2.83,2.43,3.26,2.31,3.27),(-2.54,2.46,3.26,2.13,3.67),
    (-1.07,2.49,3.25,1.76,4.79),(-.62,2.49,3.24,1.75,4.98),
    (.53,2.51,3.24,1.76,5.05),(1.48,2.54,3.24,1.78,4.97),
    (2.62,2.56,3.23,1.86,4.68),(3.52,2.54,3.25,1.98,4.16),
    (4.49,2.49,3.30,2.07,3.61),(4.91,2.43,3.31,2.22,3.33),
]
for side in (-1,1):
    for i,(a,b) in enumerate(zip(cabin,cabin[1:])):
        def frame(row):
            z,w,y,u,t = row
            return [(side*w,y,z),(side*u,t,z)]
        glass_tints = {2:"28353D",3:"28353D",4:"28353D",5:"293941",6:"293941"}
        grid("Side glazing" if i in glass_tints else "Structural pillar", [frame(a),frame(b)],
             glass_tints.get(i,PAINT), "glass" if i in glass_tints else "paint")
    # Narrow divider overlays the side window without deleting its area.
    grid("B-pillar trim", [[(side*2.525,3.24,.74),(side*1.775,5.035,.57)],
                           [(side*2.541,3.24,.91),(side*1.786,5.02,.73)]],DARK,"trim")
for name, interval, tint, style in (("Raked windscreen",slice(0,4),GLASS,"glass"),
                                   ("Crowned roof",slice(3,7),PAINT,"paint"),
                                   ("Fastback rear glass",slice(6,None),"293840","glass")):
    grid(name, [[(k*u,t+.14*(1-k*k)*max(0,min(1,(t-3.27)/.45)),z) for k in (-1,-.72,-.36,0,.36,.72,1)]
                for z,_,_,u,t in cabin[interval]], tint, style,smooth=True)
for x in (-1.32,-.87):
    panel("Wiper arm",[(x,3.54,-2.642),(x+.035,3.54,-2.642),(x+.56,3.74,-2.417),
                       (x+.49,3.74,-2.417)],DARK)


def fascia(front):
    end = -7.68 if front else 7.58
    sign = -1 if front else 1
    width,sill,height,top = profile(end)
    for j in range(8):
        u,v = (j-4)/4,(j-3)/4
        grid("Capped bumper", [[(k*width,sill,end),(k*width,2.13,end+sign*.045),
                               (k*width,height+(top-height)*(1-k*k),end)] for k in (u,v)])
    for side in (-1,1):
        def side_lens(name,pairs,tint,offset,style):
            panel(name,[(side*x,y,end+sign*offset) for x,y in pairs],tint,style)
        if front:
            side_lens("Headlight smoked housing",[(1.36,2.19),(2.36,2.24),(2.51,2.46),(1.43,2.48)],DARK,.078,"glass")
            side_lens("Daytime running blade",[(1.43,2.35),(2.41,2.37),(2.45,2.43),(1.45,2.42)],"DEECEC",.083,"lens")
            for i in range(3):
                a=1.55+i*.26
                side_lens("Projector element",[(a,2.23),(a+.17,2.24),(a+.18,2.31),(a,2.30)],"9BABB1",.083,"glass")
            side_lens("Brake duct",[(1.66,1.49),(2.24,1.52),(2.40,1.91),(1.71,1.88)],DARK,.068,"trim")
        else:
            side_lens("Smoked rear lamp housing",[(.61,2.58),(2.61,2.60),(2.69,2.91),(.59,2.89)],"321C22",.061,"glass")
            for j in range(3):
                a=.68+j*.645
                side_lens("Red tail light optic",[(a,2.69),(a+.59,2.71),(a+.59,2.81),(a,2.79)],"D44648",.069,"lens")
            side_lens("Rear reflector",[(1.93,1.64),(2.54,1.66),(2.55,1.76),(1.96,1.75)],"883339",.068,"lens")
    def inset(name,coords,tint,offset,style="trim"):
        panel(name,[(x,y,end+sign*offset) for x,y in coords],tint,style)
    if front:
        inset("Lower radiator intake",[(-1.35,1.51),(1.35,1.51),(1.5,2.01),(-1.5,2.01)],DARK,.079)
        inset("Lower bumper lip",[(-2.43,1.43),(2.43,1.43),(2.47,1.54),(-2.47,1.54)],"26363B",.089)
        for i in range(5):
            y=1.55+i*.079
            inset("Radiator grille vane",[(-1.32,y),(1.32,y),(1.32,y+.024),(-1.32,y+.024)],"3B474B",.085,"metal")
    else:
        inset("Rear lower diffuser",[(-2.6,1.43),(2.6,1.43),(2.24,1.92),(-2.24,1.92)],DARK,.078)
        inset("License backing",[(-.67,2.09),(.67,2.09),(.67,2.57),(-.67,2.57)],"22282B",.055)
        inset("License panel",[(-.56,2.15),(.56,2.15),(.56,2.48),(-.56,2.48)],"BBBDB1",.073,"metal")


fascia(True)
fascia(False)
side_coords = (-2.9744, 2.9744)
for side,x in zip((-1,1),side_coords):
    for rear,z in enumerate(wheel_z):
        group = ("ServiceWheel" if side < 0 else "RightFront") if not rear else ("LeftRear" if side < 0 else "RightRear")
        drum("Performance tire",x,wheel_y,z,.65,1.061,RUBBER,"rubber")
        drum("Rounded shoulder",x+side*.329,wheel_y,z,.05,1.026,"25282A","rubber")
        drum("Satin alloy outer lip",x+side*.369,wheel_y,z,.047,.790,"89969A")
        drum("Recessed barrel",x+side*.396,wheel_y,z,.048,.738,"293137")
        drum("Ventilated brake disc",x+side*.425,wheel_y,z,.017,.607,"5D6568")
        drum("Disc centre",x+side*.438,wheel_y,z,.019,.355,"3A4346")
        drum("Hub cap",x+side*.481,wheel_y,z,.039,.179,"485457")
        for i in range(10):
            angle=i*math.tau/10
            def spoke(radius, a, face):
                return x+side*face,wheel_y+radius*math.cos(a),z+radius*math.sin(a)
            panel("Forged swept spoke",[spoke(.17,angle-.19,.455),spoke(.73,angle+.19,.445),
                                       spoke(.75,angle+.034,.446),spoke(.19,angle-.43,.460)],METAL,"metal")
            for shift in (-.12,.10):
                a=angle+shift
                p=[spoke(r,a+k,.438) for r,k in ((.50,-.027),(.55,-.025),(.55,.025),(.50,.027))]
                panel("Brake rotor perforation",p,"303436")
        for a in (.69,2.45,3.83,5.59):
            if group != "ServiceWheel":
                drum("Wheel fastener",x+side*.463,wheel_y+.31*math.cos(a),z+.31*math.sin(a),.05,.068,METAL)

group = "Preview only"
shape("Studio floor",[(-26, .765,-26),(26,.765,-26),(26,.765,26),(-26,.765,26)],
      [(0,1,2,3)],"3D4244","trim",export=False)


def aim(obj,pos,target):
    obj.location=point(pos)
    obj.rotation_euler=(point(target)-obj.location).to_track_quat("-Z","Y").to_euler()


for pos,target,power,width,col in (
    ((-9,13,-8),(0,2,0),1150,7,(.82,.91,1)),
    ((10,9,0),(0,2,0),830,5,(1,.89,.76)),
    ((0,10,11),(0,2,0),1200,6,(.71,.87,1)),
):
    data=bpy.data.lights.new("Softbox","AREA")
    data.energy,data.shape,data.size,data.color=power,"DISK",width,col
    lamp=bpy.data.objects.new("Softbox",data)
    bpy.context.collection.objects.link(lamp)
    aim(lamp,pos,target)
data=bpy.data.cameras.new("Front three-quarter")
camera=bpy.data.objects.new(data.name,data)
bpy.context.collection.objects.link(camera)
aim(camera,(-17,8.4,-16),(0,2.46,.15))
data.lens=44
scene.camera=camera
scene.render.engine="CYCLES"
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.resolution_x=1200
scene.render.resolution_y=720
scene.render.filepath="//MotorBayGTPreview.png"
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            area.spaces.active.region_3d.view_perspective="CAMERA"
            area.spaces.active.shading.color_type="MATERIAL"
bpy.ops.wm.save_as_mainfile(filepath=str(out/"MotorBayGT.blend"),compress=True)
(out/"vehicle.json").write_text(json.dumps(dict(surfaces=surfaces,cylinders=cylinders)),encoding="utf8")
bpy.ops.render.render(write_still=True)
