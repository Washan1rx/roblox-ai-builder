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
PAINT, LOW, GLASS = "2259AC", "152A57", "789498"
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
        shader.inputs["Metallic"].default_value = {"paint":.21,"metal":.78,"glass":.02}.get(style,.03)
        shader.inputs["Coat Weight"].default_value = {"paint":.32,"glass":.05,"lens":.34}.get(style,0)
        shader.inputs["Roughness"].default_value = {"paint":.38,"glass":.29,"metal":.32,"lens":.24,"rubber":.86}.get(style,.68)
        if style == "glass":
            shader.inputs["Alpha"].default_value = .43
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
    obj["Assembly"] = group
    obj["Finish"] = style
    obj["Tint"] = tint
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
    (-7.66,2.01,1.38,2.41,2.51),(-7.48,2.55,1.24,2.57,2.67),
    (-7.16,2.85,1.20,2.71,2.82),(-6.55,3.11,1.22,2.89,2.98),
    (-5.57,3.30,1.27,3.12,3.11),(-4.95,3.40,1.28,3.22,3.15),
    (-3.97,3.29,1.24,3.24,3.24),(-3.10,3.17,1.20,3.24,3.30),
    (-2.07,3.10,1.19,3.22,3.29),(-.72,3.08,1.19,3.17,3.24),
    (.73,3.11,1.21,3.16,3.25),(2.17,3.22,1.21,3.18,3.27),
    (3.30,3.33,1.24,3.23,3.31),(4.77,3.44,1.28,3.29,3.35),
    (5.72,3.40,1.30,3.26,3.31),(6.65,3.22,1.33,3.17,3.22),
    (7.31,2.89,1.34,3.01,3.12),(7.60,2.46,1.39,2.93,3.03),
]


def profile(z):
    for a,b in zip(profiles,profiles[1:]):
        if a[0]-1e-5 <= z <= b[0]+1e-5:
            t = max(0,min(1,(z-a[0])/(b[0]-a[0])))
            i=profiles.index(a)
            p0=profiles[max(0,i-1)]
            p3=profiles[min(len(profiles)-1,i+2)]
            t2,t3=t*t,t*t*t
            dt=b[0]-a[0]
            return [(2*t3-3*t2+1)*a[k]+(t3-2*t2+t)*dt*(b[k]-p0[k])/(b[0]-p0[0])
                    +(-2*t3+3*t2)*b[k]+(t3-t2)*dt*(p3[k]-a[k])/(p3[0]-a[0])
                    for k in range(1,5)]
    raise ValueError(z)


def lower(z, sill):
    rad = 1.245
    for c in wheel_z:
        if abs(z-c) <= rad:
            # Wheel well is open from the sill and follows the tire clearance.
            return max(sill,wheel_y+math.sqrt(rad*rad-(z-c)**2))
    return sill


arch_points = [c + sign*1.245 for c in wheel_z for sign in (-1,1)]
longitudinal = [a[0]+(b[0]-a[0])*i/5 for a,b in zip(profiles,profiles[1:]) for i in range(5)] + [profiles[-1][0]]
zs = sorted(set(longitudinal + arch_points +
                [c+sign*1.26 for c in wheel_z for sign in (-1,1)] +
                [c + 1.245*math.cos(i*math.pi/14) for c in wheel_z for i in range(1,14)]))
def upper_rows(samples):
    return [[(u*(w-.11), h+(top-h+.05)*(1-u*u), z)
            for u in [i/12 for i in range(-12,13)]]
            for z in samples for w,_,h,top in [profile(z)]]

for group, start, stop in (("Hood",-7.66,-2.825),("Cowl",-2.795,4.65),("Decklid",4.68,7.60)):
    grid(group,upper_rows([start]+[z for z in longitudinal if start<z<stop]+[stop]),smooth=True)
group = "Body"



def deck(x,z,lift=.012):
    w,_,h,top=profile(z)
    return x,h+(top-h+.05)*(1-(x/(w-.11))**2)+lift,z


for side in (-1,1):
    rows = []
    for z in zs:
        w,sill,h,_ = profile(z)
        base = lower(z,sill)
        # Pull the lower section inward, with a crisp high shoulder.
        rows.append([(side*(w-.11-(1-t)**3*.17+.14*math.sin(math.pi*t)),base+t*(h-base),z)
                     for t in [j/10 for j in range(11)]])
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
                               (side*(w+.029),h-.29,1.40),(side*(w+.016),h-.29,.86)],"C5BCAB","metal")
    grid("Rocker accent", [[(side*(profile(z)[0]-.20),1.25,z),
                            (side*(profile(z)[0]-.16),1.39,z)] for z in (-3.57,-2.5,0,2.6,3.43)], LOW,"paint")
    grid("Hood shut line", [[deck(side*(x+dx),z) for dx in (-.022,.022)]
                           for x,z in ((2.035,-7.4),(2.25,-6.9),(2.37,-6.10),(2.44,-4.95),
                                       (2.42,-3.76),(2.34,-2.80))],"6B5135","trim")
    grid("Chrome sill and black rub strip", [[(side*(profile(z)[0]-.005),2.06,z),(side*(profile(z)[0]-.009),2.105,z)] for z in (-3.70,-3.10,-2.07,-.72,.73,2.17,3.31)],"B5AA94","metal")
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
    (-2.80,2.40,3.26,2.34,3.30),(-2.42,2.42,3.25,2.29,3.46),
    (-1.87,2.44,3.25,2.00,4.18),(-1.34,2.45,3.23,1.83,4.81),
    (-.95,2.47,3.21,1.77,5.05),(.52,2.51,3.19,1.78,5.12),
    (1.62,2.53,3.20,1.85,5.03),(2.23,2.56,3.22,1.91,4.80),
    (2.87,2.58,3.25,2.02,4.39),(3.73,2.59,3.30,2.16,3.86),
    (4.62,2.53,3.35,2.27,3.40),
]
for side in (-1,1):
    for i,(a,b) in enumerate(zip(cabin,cabin[1:])):
        def frame(row):
            z,w,y,u,t = row
            return [(side*w,y,z),(side*u,t,z)]
        glass_tints = {3:GLASS,4:GLASS,5:GLASS,6:GLASS,7:GLASS}
        grid("Side glazing" if i in glass_tints else "Structural pillar", [frame(a),frame(b)],
             glass_tints.get(i,PAINT), "glass" if i in glass_tints else "paint")
    grid("Chrome window surround", [[(side*(w+.005),y,z),(side*(w+.003),y+.041,z)] for z,w,y,_,_ in cabin],"B9B8A7","metal")
    grid("Roof drip moulding", [[(side*(u+.010),t-.038,z),(side*(u+.014),t+.007,z)] for z,_,_,u,t in cabin[2:9]],"B9B8A7","metal")
    # Narrow divider overlays the side window without deleting its area.
    grid("B-pillar trim", [[(side*2.525,3.24,.74),(side*1.775,5.035,.57)],
                           [(side*2.541,3.24,.91),(side*1.786,5.02,.73)]],DARK,"trim")
for name, interval, tint, style in (("Raked windscreen",slice(0,5),GLASS,"glass"),
                                   ("Crowned roof",slice(4,8),PAINT,"paint"),
                                   ("Fastback rear glass",slice(7,None),GLASS,"glass")):
    grid(name, [[(k*u,t+.14*(1-k*k)*max(0,min(1,(t-3.27)/.45)),z) for k in (-1,-.72,-.36,0,.36,.72,1)]
                for z,_,_,u,t in cabin[interval]], tint, style,smooth=True)
for x in (-1.32,-.87):
    panel("Wiper arm",[(x,3.54,-2.642),(x+.035,3.54,-2.642),(x+.56,3.74,-2.417),
                       (x+.49,3.74,-2.417)],DARK)


def nose_z(x):
    return -7.72 + .065*x*x


def front_strip(name, coords, tint, style="trim", depth=.015):
    panel(name, [(x,y,nose_z(x)-depth) for x,y in coords], tint, style)


for side in (-1,1):
    for left,right in zip((0,.65,1.3,1.95,2.38,2.65),(.65,1.3,1.95,2.38,2.65,2.86)):
        grid("Rolled front valance", [
            [(side*x,1.27+.070*x,nose_z(x)+.021),(side*x,1.82,nose_z(x)-.048),
             (side*x,2.53+.16*x,nose_z(x)+.002)] for x in (left,right)
        ], PAINT, "paint",smooth=True)
        for y,thick,tint,finish,offset in ((1.77,.30,"28272A","trim",.105),
                                            (2.00,.084,"BBBCB2","metal",.11),
                                            (1.58,.06,"92948D","metal",.105)):
            front_strip("Bumper moulding",[(side*left,y),(side*right,y),(side*right,y+thick),(side*left,y+thick)],tint,finish,offset)
    # Two laminated oval covers, each seated inside a curved chrome bezel.
    x0,y0=1.99,2.40
    def ovals(rx,ry,depth):
        return [(side*(x0+rx*math.cos(t*math.tau/24)),y0+ry*math.sin(t*math.tau/24),
                 nose_z(x0+rx*math.cos(t*math.tau/24))-depth) for t in range(25)]
    grid("Headlamp swept bezel",[ovals(.79,.225,.177),ovals(.735,.186,.209)],"C1BCAF","metal",True)
    panel("Smoked polycarbonate lens",ovals(.735,.186,.228)[:-1],"41545D","glass")
    for k in (-.37,.17,.48):
        xc=x0+k
        r=.135 if k!=.48 else .102
        def optic(rad,depth):
            return [(side*(xc+rad*math.cos(i*math.tau/28)),y0+rad*math.sin(i*math.tau/28),
                     nose_z(xc+rad*math.cos(i*math.tau/28))-depth) for i in range(29)]
        grid("Projector optical reflector",[optic(r,.219),optic(r*.69,.19)],"B2C2C8","metal",True)
        panel("Projector inner lens",optic(r*.69,.222)[:-1],"66777E","lens")
    for x1,x2 in ((.09,.58),(.58,1.17)):
        for y in (2.19,2.27,2.35,2.43):
            front_strip("Inset grille ribs",[(side*x1,y),(side*x2,y),(side*x2,y+.021),(side*x1,y+.021)],
                        "97968E","metal",.100)
    front_strip("Dark grille inset",[(side*.08,2.13),(side*1.24,2.13),
                (side*1.24,2.51),(side*.08,2.51)],"242728","trim",.044)
    front_strip("Amber bumper indicator",[(side*1.47,1.81),(side*2.13,1.81),
                (side*2.13,1.96),(side*1.47,1.96)],"AE6538","lens",.115)
    z=7.60
    grid("Curved rear valance",[[(side*x,y,z-.052*x*x) for y in (1.40,1.98,2.40,2.91)]
                                 for x in (0,.8,1.55,2.15,2.53)],PAINT,"paint",True)
    for i in range(2):
        lo,hi = .96+i*.62,1.53+i*.62
        panel("Tail lamp segment",[(side*x,y,z-.052*x*x+.026) for x,y in
                                   ((lo,2.39),(hi,2.36),(hi,2.63),(lo,2.69))],
              ("8E3330","A76333")[i],"lens")
    for y,h,tint,style in ((1.79,.32,"242526","trim"),(2.04,.068,"B6B7AE","metal")):
        grid("Rear bumper bands",[[(side*x,y,z-.052*x*x+.090),(side*x,y+h,z-.052*x*x+.090)]
                                  for x in (0,.8,1.55,2.15,2.52)],tint,style)
front_strip("Registration plate",[(-.50,1.66),(.50,1.66),(.50,1.98),(-.50,1.98)],"D2CEB9","trim",.126)

for side in (-1,1):
    for x,w,z0,z1,y0,y1,name in (
        (1.08,1.21,-.75,.24,3.31,3.57,"Leather seat cushion"),
        (1.08,1.25,.30,.72,3.51,4.30,"Leather backrest"),
        (1.08,.59,.53,.77,4.25,4.59,"Integrated headrest"),
    ):
        x *= side
        grid(name,[[(x-w/2,y0,z0),(x-w*.44,y1,z0+.13),(x+w*.44,y1,z0+.13),(x+w/2,y0,z0)],
                   [(x-w/2,y0,z1),(x-w*.44,y1-.03,z1),(x+w*.44,y1-.03,z1),(x+w/2,y0,z1)]],
             "493C31","trim",True)
grid("Padded dashboard",[
    [(-2.25,3.39,-1.92),(-2.04,3.67,-1.81),(2.04,3.67,-1.81),(2.25,3.39,-1.92)],
    [(-2.25,3.38,-1.29),(-2.04,3.51,-1.22),(2.04,3.51,-1.22),(2.25,3.38,-1.29)]
],DARK,"trim")
def wheel_ring(rad):
    return [(-1.1+rad*math.cos(a*math.tau/24),3.80+rad*math.sin(a*math.tau/24),
             -1.10+.26*rad*math.sin(a*math.tau/24)) for a in range(25)]
grid("Three-spoke steering wheel",[wheel_ring(.27),wheel_ring(.34)],"29292A","trim",True)
for i in range(3):
    t=i*math.tau/3
    panel("Steering wheel spoke",[(-1.1+r*math.cos(t+off),3.8+r*math.sin(t+off),-1.097)
                                  for r,off in ((.05,-.45),(.28,-.14),(.28,.14),(.05,.45))],"595651","metal")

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
        for i in range(8):
            angle=i*math.tau/8
            def spoke(radius, a, face):
                return x+side*face,wheel_y+radius*math.cos(a),z+radius*math.sin(a)
            panel("Forged swept spoke",[spoke(.21,angle-.24,.455),spoke(.73,angle-.08,.445),
                                       spoke(.75,angle+.09,.446),spoke(.21,angle+.24,.460)],METAL,"metal")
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
    ((-9,13,-8),(0,2,0),800,6,(.82,.91,1)),
    ((10,9,0),(0,2,0),540,5,(1,.89,.76)),
    ((0,10,11),(0,2,0),620,5,(.84,.89,1)),
):
    data=bpy.data.lights.new("Softbox","AREA")
    data.energy,data.shape,data.size,data.color=power,"DISK",width,col
    lamp=bpy.data.objects.new("Softbox",data)
    bpy.context.collection.objects.link(lamp)
    aim(lamp,pos,target)
data=bpy.data.cameras.new("Front three-quarter")
camera=bpy.data.objects.new(data.name,data)
bpy.context.collection.objects.link(camera)
aim(camera,(-16,7.4,-17),(0,2.55,.15))
data.lens=44
scene.camera=camera
scene.render.engine="CYCLES"
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.resolution_x=1200
scene.render.resolution_y=720
scene.render.filepath="//MotorBaySportPreview.png"
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            area.spaces.active.region_3d.view_perspective="CAMERA"
            area.spaces.active.shading.color_type="MATERIAL"
exec(compile(Path(__file__).with_name("blender_sport_finish.py").read_text(encoding="utf8"), "blender_sport_finish.py", "exec"))
