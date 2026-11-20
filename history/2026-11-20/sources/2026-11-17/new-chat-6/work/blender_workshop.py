import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
STUD = .28
rng = random.Random(38)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "METERS"
scene.world = bpy.data.worlds.new("Overcast sky")
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (.32, .43, .61, 1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = .38

# Roblox X/Y/Z to Blender X/Z/-Y, with Blender scene dimensions in metres.
axis_swap = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
records = []
materials = {}
collections = {}
group = "Building"
pivot = None
orientation = Matrix.Identity(3)


def xyz(point):
    return axis_swap @ Vector(point) * STUD


def collection(name):
    if name not in collections:
        result = bpy.data.collections.new(name)
        scene.collection.children.link(result)
        collections[name] = result
    return collections[name]


def linear(channel):
    return channel / 12.92 if channel <= .04045 else ((channel + .055) / 1.055) ** 2.4


def rgb(tint):
    return tuple(linear(int(tint[i:i + 2], 16) / 255) for i in (0, 2, 4))


def material(tint, surface):
    key = (tint, surface)
    if key in materials:
        return materials[key]
    mat = bpy.data.materials.new(surface + " " + tint)
    colors = rgb(tint)
    mat.diffuse_color = (*colors, 1)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*colors, 1)
    shader.inputs["Roughness"].default_value = {"paint": .57, "steel": .37, "glass": .26}.get(surface, .81)
    if surface in {"steel", "tread", "paint"}:
        shader.inputs["Metallic"].default_value = .68 if surface == "steel" else .24
    if surface in {"lamp", "glass"}:
        shader.inputs["Emission Color"].default_value = (*colors, 1)
        shader.inputs["Emission Strength"].default_value = 2.8 if surface == "lamp" else .20
    if surface in {"concrete", "brick", "wood", "paint", "tread"}:
        coords = tree.nodes.new("ShaderNodeTexCoord")
        noise = tree.nodes.new("ShaderNodeTexNoise")
        tree.links.new(coords.outputs["Object"], noise.inputs["Vector"])
        noise.inputs["Scale"].default_value = 3.6 if surface == "concrete" else 10
        noise.inputs["Detail"].default_value = 4
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        for elem, at, factor in zip(ramp.color_ramp.elements, (.18, .82), (.47, 1.18)):
            elem.position = at
            elem.color = (*(min(v * factor, 1) for v in colors), 1)
        tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
        tree.links.new(ramp.outputs[0], shader.inputs["Base Color"])
        fine = tree.nodes.new("ShaderNodeTexNoise")
        fine.inputs["Scale"].default_value = 114
        tree.links.new(coords.outputs["Object"], fine.inputs["Vector"])
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .22
        bump.inputs["Distance"].default_value = .012
        tree.links.new(fine.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs[0], shader.inputs["Normal"])
    materials[key] = mat
    return mat


def mesh_box(size):
    halves = [val / 2 for val in size]
    vertices = [(x * halves[0], y * halves[1], z * halves[2])
                for x, y, z in ((-1,-1,-1), (1,-1,-1), (1,1,-1), (-1,1,-1),
                                (-1,-1,1), (1,-1,1), (1,1,1), (-1,1,1))]
    return vertices, [(3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)]


def mesh_cylinder(size):
    length, diameter_y, diameter_z = size
    segments = 24
    ring = [(math.cos(i * math.tau / segments), math.sin(i * math.tau / segments))
            for i in range(segments)]
    vertices = [(side * length / 2, y * diameter_y / 2, z * diameter_z / 2)
                for side in (-1, 1) for y, z in ring]
    faces = [tuple(reversed(range(segments))), tuple(range(segments, segments * 2))]
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((i, j, j + segments, i + segments))
    return vertices, faces


def solid(name, pos, size, tint, surface="paint", *, collision=True, rotation=None,
          shape="box", bevel=.035, shadows=True):
    transform = Matrix.Identity(3) if rotation is None else rotation
    if pivot is not None:
        pos = pivot + orientation @ (Vector(pos) - pivot)
        transform = orientation @ transform
    vertices, faces = (mesh_cylinder if shape == "cylinder" else mesh_box)(size)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(xyz(v)) for v in vertices], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection(group).objects.link(obj)
    obj.location = xyz(pos)
    obj.rotation_euler = (axis_swap @ transform @ axis_swap.transposed()).to_euler()
    obj.data.materials.append(material(tint, surface))
    if shape == "cylinder":
        for polygon in mesh.polygons[2:]:
            polygon.use_smooth = True
    if bevel and min(size) > .1:
        modifier = obj.modifiers.new("Rolled edge", "BEVEL")
        modifier.width = min(bevel, min(size) * .12) * STUD
        modifier.segments = 2
        modifier = obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
        modifier.keep_sharp = True
    world_rotation = axis_swap.transposed() @ obj.rotation_euler.to_matrix() @ axis_swap
    records.append({
        "group": group, "name": name, "pos": list(axis_swap.transposed() @ obj.location / STUD),
        "size": size, "rotation": [round(world_rotation[r][c], 6) for r in range(3) for c in range(3)],
        "tint": tint, "surface": surface, "shape": shape, "collision": collision, "shadows": shadows
    })
    return obj


def trim(name, pos, size, tint, surface="steel", **options):
    return solid(name, pos, size, tint, surface, collision=False, bevel=0, **options)


def cylinder(name, pos, length, diameter, tint, surface="steel", *, axis="up", collision=False):
    rotations = {"up": Matrix.Rotation(math.pi / 2, 3, "Z"),
                 "depth": Matrix.Rotation(-math.pi / 2, 3, "Y"),
                 "right": Matrix.Identity(3)}
    return solid(name, pos, (length, diameter, diameter), tint, surface, collision=collision,
                 shape="cylinder", rotation=rotations[axis], bevel=0)


def diagonal(name, a, b, width, tint):
    start, end = Vector(a), Vector(b)
    direction = end - start
    ang = math.atan2(direction.y, direction.x)
    return trim(name, (start + end) / 2, (direction.length, width, width), tint,
                rotation=Matrix.Rotation(ang, 3, "Z"))


def point(name, pos, tint, power, roblox_range, size=.4):
    if pivot is not None:
        pos = pivot + orientation @ (Vector(pos) - pivot)
    lamp = bpy.data.lights.new(name, "POINT")
    lamp.color = tuple(int(tint[i:i + 2], 16) / 255 for i in (0, 2, 4))
    lamp.energy = power
    lamp.shadow_soft_size = size
    obj = bpy.data.objects.new(name, lamp)
    collection("Lighting").objects.link(obj)
    obj.location = xyz(pos)
    records.append({"name": name, "light": True, "pos": list(pos), "tint": tint, "range": roblox_range,
                    "brightness": round(power / 440, 2)})


steel, edge, dark = "394348", "5A6262", "252C30"
cream, ochre, rust = "B8B2A0", "AC8245", "804736"
solid("Concrete foundation", (0, -.56, 0), (94, 1.12, 68), "555656", "concrete", bevel=0)
trim("Outdoor service apron", (0, -.34, 39), (94, .62, 11), "666764", "concrete")
for x in (-46.4, 46.4):
    solid("Masonry sidewall", (x, 7, 0), (1.2, 14, 68), "66625B", "brick")
    solid("High sidewall", (x, 20.2, 0), (1.2, 3.6, 68), dark, "paint")
    sign = 1 if x < 0 else -1
    for z in (-27, -13.5, 0, 13.5, 27):
        trim("Column flange", (x + sign * .68, 10.75, z), (.65, 21.5, 1.06), steel)
        trim("Column web", (x + sign * 1.04, 10.75, z), (.45, 21.5, .34), edge)
        trim("Column boot", (x + sign * 1.02, .22, z), (1.23, .44, 1.48), dark)
    for z in (-30.4,-23.7,-17,-10.3,-3.6,3.1,9.8,16.5,23.2,29.9):
        trim("Ribbed kick panel", (x + sign * .66, 1.8, z), (.09, 3.4, 6.57), "3E4C4A", "paint")
    trim("Painted dado cap", (x + sign * .74, 3.54, 0), (.18, .16, 66.7), "888574", "paint")
    trim("Electrical trunking", (x + sign * .98, 8.1, 0), (.22, .18, 65), dark)
    for z in (-31.1, -20.4, -7.65, 7.65, 20.4, 31.1):
        solid("Window mullion pier", (x, 16.2, z), (1.2, 4.4, 3.75), dark)
    for z in (-26.2, -14.2, 0, 14.2, 26.2):
        bay = 9.55 if z else 11.35
        for y in (13.96, 15.95, 17.94):
            trim("Window frame crossrail", (x, y, z), (.50, .13, bay), steel)
        for col in range(7):
            trim("Window frame mullion", (x, 15.95, z+(col-3)*bay/6), (.46, 4, .13), steel)
        for col in range(6):
            for row in range(2):
                tone = ("7893A1", "91A5AD", "839AA7", "9AACB2")[(col + row * 3) % 4]
                solid("Steel-framed window pane", (x, 15.95+(row-.5)*1.99,
                      z+(col-2.5)*bay/6), (.09, 1.87, bay/6-.115), tone, "glass", bevel=0, shadows=False)
        if abs(z) < 16:
            point("Slate blue clerestory spill", (x+sign*2.8, 15, z), "C2E0FF", 740, 26, .95)
for z in (-33.4, 33.4):
    solid("Gable enclosure", (0, 16.6, z), (94, 10.8, 1.2), "5F625C", "brick")
    for x in (-40, -23, 0, 23, 40):
        trim("Gable bracing", (x, 17, z-math.copysign(.62,z)), (1.22, 10, .13), steel)
for left, right in ((-47, 10.9), (25.1, 47)):
    solid("Rear masonry panel", ((left+right)/2, 5.6, -33.4), (right-left, 11.2, 1.2),
          "655F54", "brick")
    trim("Rear painted dado", ((left+right)/2, 1.63, -32.72), (right-left, 3.26, .12), "3E4C4A", "paint")
    trim("Rear dado cap", ((left+right)/2, 3.30, -32.67), (right-left, .14, .20), "888574", "paint")
for row in range(11):
    for col in range(29):
        x = -45.3 + col*3.22 + (row%2)*.8
        if x > 45.4 or (9.41 < x < 26.51 and row < 5):
            continue
        tint = ("625E55","69665D","6A655A","646156","615E55")[(row*3+col)%5]
        trim("Painted masonry block",(x,3.85+row*1.42,-32.765),(3.18,1.365,.14),tint,"brick")
for x, width in ((-36, 20), (0, 24), (36, 20)):
    solid("Front masonry pier", (x, 5.6, 33.4), (width, 11.2, 1.2), "625E55", "brick")

for z in (-27, -13.5, 0, 13.5, 27):
    trim("Truss lower chord", (0, 18.6, z), (91, .37, .52), steel)
    trim("Truss upper chord", (0, 21.1, z), (91, .44, .55), steel)
    for i in range(18):
        x = -45 + i * 5
        lower, upper = (18.65, 21.08) if i % 2 else (21.08, 18.65)
        diagonal("Riveted truss diagonal", (x, lower, z), (x+5, upper, z), .22, edge)
    for x in (-28, -6, 17, 35):
        trim("Suspension rod", (x, 17.7, z), (.09, 1.8, .09), dark)
        trim("Luminaire housing", (x, 16.8, z), (7, .23, .62), dark)
        trim("Diffuser", (x, 16.65, z), (6.62, .07, .38), "FFF1D4", "lamp", shadows=False)
        if (abs(x) <= 28 and z in (-27, 0, 27)) or (x > 28 and z in (-13.5, 13.5)):
            point("High bay fixture", (x, 15.9, z), "FFE5C3", 660, 30, .78)
for x in range(-45, 46, 3):
    trim("Standing seam roof", (x, 21.62, 0), (2.99, .54, 68), "3F4A4E")
    trim("Roof seam", (x-1.42, 21.28, 0), (.11, .21, 68), steel)
for x in (-37, 31):
    cylinder("Extraction duct", (x, 17.45, 0), 65, 1.02, "797E78", axis="depth")
    for z in (-26.5, -16, -5.3, 5.3, 16, 26.5):
        cylinder("Duct collar", (x, 17.45, z), .19, 1.15, edge, axis="depth")
        trim("Duct support", (x, 19.57, z), (.15, 3.2, .16), steel)

group = "Building services"
for x, z, direction, w in ((-19.1, 33, -1, 13.8), (19.1, 33, -1, 13.8), (18, -32.64, 1, 14)):
    solid("Coiling steel door", (x, 5.35, z), (w, 10.7, .51), "465250", "steel")
    for j in range(19):
        trim("Roller shutter slat", (x, .35+j*.54, z+direction*.27), (w-.1, .11, .12), "6E7670")
    for side in (-1, 1):
        solid("Shutter guide", (x+side*(w/2+.13), 5.55, z+direction*.31), (.37, 11.1, .48), dark, "steel")
        cylinder("Protective bollard", (x+side*(w/2+.58), 1.13, z+direction*1.35),
                 2.26, .46, ochre, "paint", collision=True)
        cylinder("Bollard safety band", (x+side*(w/2+.58), 1.65, z+direction*1.35), .21, .475, dark, "paint")
    trim("Door mechanism cover", (x, 10.77, z+direction*.57), (w+.75, .7, .74), dark)

for x, z in ((-37, -32.68), (39, -32.68)):
    solid("Personnel steel door", (x, 3.57, z), (3.75, 7.14, .28), "344F4F", "paint")
    trim("Push plate", (x+.6, 3.45, z+.18), (1.36, .21, .11), "9D9B90")
    trim("Vision panel", (x, 5.32, z+.17), (1.6, 1.14, .04), "8EA3A3", "glass")
    trim("Exit indicator", (x, 7.68, z+.24), (2.08, .39, .18), "80BBA2", "lamp", shadows=False)

group = "Floor markings and wear"
for x in range(-42, 43, 14):
    trim("Expansion joint", (x, .007, 0), (.038, .014, 66.5), "303332", shadows=False)
for z in range(-30, 31, 10):
    trim("Expansion joint", (0, .008, z), (92.5, .014, .04), "323332", shadows=False)
for left, right, first, last in ((-9.2, 9.2, -12.1, 12.1), (22.5, 40.4, -21, 8)):
    for x in (left, right):
        trim("Worn bay stripe", (x, .022, (first+last)/2), (.135, .025, last-first), "B99348",
             "paint", shadows=False)
        for z in (first, last):
            trim("Stripe termination", (x, .026, z), (2.17, .024, .14), "B99348", "paint", shadows=False)
for z in range(-24, 26, 6):
    trim("Pedestrian route dash", (-25, .023, z), (.13, .02, 3.9), cream, "paint", shadows=False)
for direction in (-1, 1):
    for z in (-10, -4, 2, 8):
        trim("Service drain grate", (direction * 8.3, .026, z), (.38, .038, 1.82), dark, "tread", shadows=False)
        for tick in range(8):
            trim("Grate slot", (direction * 8.3, .049, z+(tick-3.5)*.19),
                 (.225, .013, .043), "1B2021", shadows=False)
for _ in range(62):
    x, z = rng.uniform(-39, 39), rng.uniform(-29, 29)
    if abs(x) < 4:
        continue
    turn = Matrix.Rotation(rng.uniform(-math.pi, math.pi), 3, "Y")
    trim("Floor wear", (x, rng.uniform(.009,.019), z), (rng.uniform(.22,1.25),.012,rng.uniform(.10,.23)),
         rng.choice(("4B4D49","454845","3E423F","666358")), "concrete", rotation=turn, shadows=False)

group = "Main vehicle lift"
for x in (-6.9, 6.9):
    solid("Lift foot", (x, .125, -1.2), (2, .25, 2.35), dark, "tread")
    solid("Lift column", (x, 4.95, -1.2), (.8, 9.9, .8), ochre, "paint")
    trim("Lift column track", (x, 5.06, -.77), (.26, 9.39, .075), "40392D", "steel")
    trim("Lift column head", (x, 9.9, -1.2), (1.16, .27, 1.05), edge)
    for bolt_x in (-.73,.73):
        for bolt_z in (-.87,.87):
            cylinder("Lift anchor bolt", (x+bolt_x, .28, -1.2+bolt_z), .12, .16, "82847E")
    trim("Hydraulic line", (x+.46, 5, -1.3), (.07, 9.2, .07), "353532")
    trim("Lift warning plate", (x, 4.45, -.715), (.53, 1.02, .055), "C09451", "paint")
solid("Lift header", (0, 10, -1.2), (14.6, .48, .55), ochre, "paint")


def cabinet(x, z, w, tint, label, worktop="8A7E69"):
    solid(label + " base", (x, 1.48, z), (w, 2.86, 2.08), tint)
    solid(label + " worktop", (x, 3.03, z), (w+.28, .24, 2.35), worktop, "wood")
    trim(label + " toe kick", (x,.2,z-1.08), (w,.29,.13), dark)
    for compartment in range(round(w/2)):
        count = round(w/2)
        offset = (compartment - (count-1)/2) * (w/count)
        for row in range(3):
            trim("Recessed drawer front", (x+offset,.70+row*.69,z-1.051), (w/count-.13,.57,.07), tint, "paint")
            trim("Brushed drawer pull", (x+offset,.77+row*.69,z-1.116), (w/count*.58,.081,.12), "A8ABA1")


group = "Workstations"
cabinet(-14, 11.15, 8.1, "554B3B", "Reception counter", "8E7960")
cabinet(15, 10.15, 8.1, "3C5150", "Parts counter", "8E7960")
for x,z in ((-16.5,11.55),(16.7,10.55)):
    trim("Monitor pedestal", (x, 3.26, z), (.96,.16,.65), dark)
    trim("Monitor upright", (x, 3.64, z), (.12,.71,.16), dark)
    solid("Service monitor", (x, 4.07, z), (1.59,.96,.13), "272E31", collision=False)
    trim("Screen", (x, 4.09, z-.071), (1.39,.72,.022), "4A675F", "glass")
    trim("Keyboard", (x, 3.18, z-.53), (1.16,.065,.36), "3A3A38")
for x,z in ((-15.5,-28.2),(0,-27.5),(29,-22.8),(-38.8,-21.6),(-38.8,-11.4)):
    pivot = Vector((x, 0, z))
    orientation = Matrix.Rotation(-math.pi/2 if x < -30 else math.pi, 3, "Y")
    cabinet(x, z, 8.2 if x else 13, "444D47" if x > -20 else "70483B", "Shop workbench")
    bench_w = 12.7 if not x else 8
    trim("Tool board", (x, 4.49, z+1.05), (bench_w, 2.73, .13), "756655", "wood")
    for i in range(int(bench_w*1.55)):
        offset = (i - (int(bench_w*1.55)-1)/2) * .6
        grip = ("9C5537","474C4B","967341")[(i+int(abs(x)))%3]
        if i % 5 == 1:
            for sx in (-.10,.1):
                trim("Pliers grip", (x+offset+sx,4.42,z+.92), (.104,.54,.12),grip,"paint",
                     rotation=Matrix.Rotation(sx*2,3,"Z"))
            trim("Pliers hinge", (x+offset,4.78,z+.92), (.24,.32,.11),"A3A098")
        else:
            trim("Socket tool shaft", (x+offset,4.78,z+.92), (.075,.71+i%3*.18,.065),"ADA89B")
            if i%3:
                trim("Tool handle", (x+offset,4.35,z+.89), (.13,.39,.12),grip,"paint")
            else:
                cylinder("Ring spanner head", (x+offset,5.25,z+.923), .09,.23,"A4A19B",axis="depth")
    for i in range(5):
        trim("Open parts tray", (x+(i-2)*.94,3.24,z-.44), (.75,.20,.52),
             ("746850","4B6563","655348")[(i+1)%3], "paint")
    trim("Bench task light", (x, 6.07, z+.84), (bench_w-.3,.11,.25), "F4D5A9", "lamp", shadows=False)
    point("Warm worktop lighting", (x,5.7,z+.24), "FFD7AE", 270, 12, .35)
pivot = None
orientation = Matrix.Identity(3)

group = "Second service bay"
for x,z in ((23.8,-9), (39.4,-9)):
    solid("Alignment lift pedestal", (x,.55,z), (1.5,1.1,15.4), "464644", "steel")
    solid("Diamond-plate alignment ramp", (x,1.17,z), (2.05,.22,15.75), "605E53", "tread")
    solid("Alignment ramp approach", (x,.67,z+9.05),(2.05,.22,3.0),"605E53","tread",
          rotation=Matrix.Rotation(.30,3,"X"))
    for side in (-1,1):
        trim("Ramp safety edge", (x+side*.94,1.32,z),(.12,.09,15.5),ochre,"paint")
    cylinder("Alignment turntable", (x,1.34,z-4.8),.15,1.47,"646565","steel",collision=True)
for x,z in ((-14.5,-10.2),(30.5,-20.3)):
    solid("Mobile tool chest", (x,1.36,z), (3.15,2.21,1.63), "754B40", "paint")
    solid("Rubber cart top mat", (x,2.53,z), (3.22,.14,1.70), "242826", "rubber")
    for side in (-1,1):
        for front in (-1,1):
            cylinder("Cart caster", (x+side*1.27,.25,z+front*.59), .18,.43,dark,"rubber",axis="right")
    for row in range(4):
        trim("Tool chest drawer", (x,.68+row*.42,z+.831),(2.92,.34,.09),"805246","paint")
        trim("Tool chest handle", (x,.73+row*.42,z+.9),(2.58,.055,.087),"AAAA9A")

group = "Stock and service equipment"
for x, z in ((-26.7,-28.5),(34,-29),(39,-17),(35,13),(-38,15)):
    for dx in (-3.38, 3.38):
        for dz in (-1.2, 1.2):
            solid("Storage rack upright", (x+dx, 3.93, z+dz), (.17, 7.86, .17), steel, "steel")
    for row, y in enumerate((.53,2.72,4.92,7.34)):
        solid("Storage rack deck", (x,y,z), (6.9,.22,2.6), "625647", "wood")
        for dz in (-1.34,1.34):
            trim("Rack safety rail", (x,y,z+dz), (6.9,.29,.17), ochre, "paint")
        if row == 3:
            continue
        for j in range(3):
            bx = x+(j-1)*1.88
            h = (.61, .98, .73)[(row+j)%3]
            tint = ("A18A64","695C46","4F6864","7D6B50")[(row+j+int(abs(z)))%4]
            solid("Workshop stock box", (bx,y+.12+h/2,z), (1.46,h,1.72), tint,
                  "wood" if tint != "4F6864" else "paint")
            trim("Inventory label", (bx-.24,y+.26+h/2,z-.866), (.47,.19,.018), "A8A99A", "paint")
            trim("Container seam", (bx,y+.14+h,z), (.12,.01,1.70), "635E51", "paint")
for x,z in ((38.5,-9.9),(41.2,-10.2),(-35.9,23.8)):
    for row in range(4):
        cylinder("Stacked rubber tire", (x,.35+row*.58,z), .56, 2.24, "252827", "rubber",
                 collision=True)
        cylinder("Recessed tire hub", (x,.631+row*.58,z), .023, 1.08, "141716", "rubber")
    for k in range(12):
        a = k * math.tau/12
        trim("Tread shoulder", (x+1.005*math.cos(a), 2.313, z+1.005*math.sin(a)),
            (.19,.025,.075),"383B38","rubber",rotation=Matrix.Rotation(-a,3,"Y"))
for x,z,tint in ((-32.9,-24.1,"58604C"),(-34.8,-24.3,"764738"),(29.4,17.8,"686851")):
    cylinder("Fluid drum", (x,1.34,z), 2.68,1.42,tint,"paint",collision=True)
    for y in (.14,.55,1.98,2.58):
        cylinder("Drum rolled rim", (x,y,z), .07,1.48,"5C5D53")
    cylinder("Drum fill cap",(x+.25,2.72,z),.09,.20,"888171")
    trim("Fluid drum paper label",(x,1.27,z-.711),(.55,.34,.033),"AA997C","paint")
for x,z in ((-19.1,-16.3),(38.8,5.25)):
    cylinder("Compressor horizontal tank", (x,.74,z),2.82,1.21,rust,"paint",axis="right",collision=True)
    for dx in (-.87,.87):
        cylinder("Compressor cart wheel",(x+dx,.35,z-.56),.21,.63,dark,"rubber",axis="depth")
    solid("Compressor motor",(x,1.53,z),(1.35,.67,.64),steel,"steel")
    cylinder("Pressure gauge",(x+.58,1.96,z-.2),.16,.36,cream,"paint",axis="depth")
for i in range(7):
    trim("Locker door", (-41+i*.73, 3.5, 29.3), (.69,6.85,.82), "435854", "paint")
    for row in range(4):
        trim("Locker ventilation slot",(-41+i*.73,5.52+row*.13,28.876),(.29,.042,.033),dark)
    trim("Locker latch",(-40.84+i*.73,3.48,28.86),(.072,.24,.052),cream)

group = "Fire and electrical equipment"
for x,z in ((-39.6,-31.95),(7.8,-32.51),(-8.6,31.6),(29,31.5)):
    cylinder("Wall fire extinguisher",(x,2.55,z),1.43,.52,"963E35","paint")
    cylinder("Extinguisher collar",(x,3.29,z),.10,.24,steel)
    trim("Extinguisher lever",(x,3.38,z),(.33,.075,.12),dark)
    trim("Extinguisher sticker",(x,2.62,z+.268),(.22,.30,.044),"C4B69D","paint")
    trim("Fire equipment mounting plate",(x,2.7,z-.31),(.51,1.93,.13),"4F4140","paint")
for x,z in ((-25.6,-32.62),(31.1,-32.62),(35.8,32.53)):
    trim("Fuse enclosure",(x,4.0,z),(1.43,2.02,.32),"767767","paint")
    trim("Enclosure latch",(x+.50,4.02,z+math.copysign(.18,-z)),(.14,.27,.06),dark)
    cylinder("Rigid electrical conduit",(x,6.77,z),3.56,.09,"4F504C")

scene.render.engine = "CYCLES"
scene.cycles.samples = 14
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = .28
cam_data = bpy.data.cameras.new("Workshop interior")
camera = bpy.data.objects.new(cam_data.name, cam_data)
collection("Lighting").objects.link(camera)
camera.location = xyz((-18.5,6.3,19.4))
camera.rotation_euler = (xyz((5, 6.9, -13))-camera.location).to_track_quat("-Z","Y").to_euler()
cam_data.lens = 23
scene.camera = camera
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.shading.color_type = "MATERIAL"
scene.render.resolution_x = 1250
scene.render.resolution_y = 780
scene.render.resolution_percentage = 100
scene.render.filepath = str(OUT / "WorkshopPreview.png")
scene["Garage footprint"] = "26.32 m x 19.04 m; interior above 6 m"
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "MotorBayWorkshop.blend"), compress=True)
(OUT / "workshop.json").write_text(json.dumps(records, separators=(",", ":")), encoding="utf-8")
print(f"Exported {len(records)} scene objects")
if "--render-preview" in sys.argv:
    bpy.ops.render.render(write_still=True)
