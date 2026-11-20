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
PAINT, LOW, GLASS = "265BBE", "142548", "586C7C"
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
    (-7.69,2.38,1.01,2.40,2.53),(-7.46,2.78,1.02,2.60,2.74),
    (-7.03,3.11,1.02,2.79,2.94),(-6.50,3.27,1.07,3.05,3.15),
    (-5.75,3.40,1.16,3.25,3.29),(-4.95,3.51,1.20,3.36,3.36),
    (-3.98,3.43,1.17,3.44,3.46),(-3.18,3.29,1.12,3.49,3.54),
    (-2.39,3.25,1.10,3.51,3.58),(-1.2,3.22,1.11,3.53,3.58),
    (.45,3.22,1.08,3.52,3.57),(1.89,3.30,1.10,3.55,3.60),
    (3.37,3.42,1.16,3.61,3.64),(4.77,3.54,1.20,3.68,3.71),
    (5.64,3.51,1.19,3.61,3.65),(6.39,3.35,1.16,3.48,3.55),
    (7.02,3.15,1.18,3.31,3.41),(7.60,2.78,1.21,3.16,3.27),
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
    return [[(u*(w-.11), h+(top-h+.05)*(1-u*u), z+(.060*(u*(w-.11))**2)*max(0,1-(z+7.69)/1.85))
            for u in [i/12 for i in range(-12,13)]]
            for z in samples for w,_,h,top in [profile(z)]]

for group, start, stop in (("Hood",-7.69,-2.825),("Cowl",-2.798,6.30),("TailPanel",6.325,7.60)):
    grid(group,upper_rows([start]+[z for z in longitudinal if start<z<stop]+[stop]),smooth=True)
group = "Body"

def deck(x,z,lift=.012):
    w,_,h,top=profile(z)
    return x,h+(top-h+.05)*(1-(x/(w-.11))**2)+lift,z


exec(compile(Path(__file__).with_name("blender_hatch_surfaces.py").read_text(encoding="utf8"), "blender_hatch_surfaces.py", "exec"))

build_hatch_wheels()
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
aim(camera,(-15,7.1,-17),(0,2.9,.15))
data.lens=44
scene.camera=camera
scene.render.engine="CYCLES"
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.resolution_x=1200
scene.render.resolution_y=720
scene.render.filepath="//MotorBayHatchPreview.png"
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            area.spaces.active.region_3d.view_perspective="CAMERA"
            area.spaces.active.shading.color_type="MATERIAL"
hatch_variant=True
exec(compile(Path(__file__).with_name("blender_sport_finish.py").read_text(encoding="utf8"), "blender_sport_finish.py", "exec"))
