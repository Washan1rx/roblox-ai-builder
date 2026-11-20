from itertools import count
from math import cos, radians, sin, sqrt
from pathlib import Path
import json
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT.parent / "outputs" / "MotorBay.rbxlx"
doc = ET.Element("roblox", {"version": "4"})
ids = count(1)
CAR_SCALE = (1.43, 1.49, 1.98)


def item(parent, cls, name):
    node = ET.SubElement(parent, "Item", {"class": cls, "referent": f"RBX{next(ids):06}"})
    ET.SubElement(node, "Properties")
    prop(node, "string", "Name", name)
    return node


def prop(node, kind, name, value=None):
    entry = ET.SubElement(node.find("Properties"), kind, {"name": name})
    if isinstance(value, dict):
        for key, number in value.items():
            ET.SubElement(entry, key).text = str(number)
    elif value is not None:
        entry.text = str(value)


def vec(values):
    return dict(zip("XYZ", values))


def color(hexcode):
    return 0xFF000000 | int(hexcode, 16)


def part(parent, name, size, position, tint, *, material=272, shape=1,
         collision=True, transparency=0, tilt=0, upright=False, cls="Part"):
    node = item(parent, cls, name)
    angle = radians(tilt)
    rotation = (0, -1, 0, 1, 0, 0, 0, 0, 1) if upright else (
        1, 0, 0, 0, cos(angle), -sin(angle), 0, sin(angle), cos(angle)
    )
    matrix = {f"R{row}{col}": rotation[row*3+col] for row in range(3) for col in range(3)}
    prop(node, "CoordinateFrame", "CFrame", {**vec(position), **matrix})
    prop(node, "Vector3", "size", vec(size))
    prop(node, "Color3uint8", "Color3uint8", color(tint))
    prop(node, "token", "Material", material)
    prop(node, "token", "shape", shape)
    for key in ("TopSurface", "BottomSurface", "LeftSurface", "RightSurface", "FrontSurface", "BackSurface"):
        prop(node, "token", key, 0)
    prop(node, "bool", "Anchored", "true")
    prop(node, "bool", "CanCollide", str(collision).lower())
    prop(node, "bool", "CanTouch", str(collision).lower())
    prop(node, "float", "Transparency", transparency)
    return node


def marker(parent, name, position):
    return part(parent, name, (.35, .35, .35), position, "6DE8D0", collision=False, transparency=1)


def subtract(a, b):
    return tuple(x-y for x,y in zip(a,b))


def dot(a, b):
    return sum(x*y for x,y in zip(a,b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def unit(vector):
    magnitude = sqrt(dot(vector,vector))
    return tuple(v/magnitude for v in vector)


def bake_triangle(parent, triangle, tint):
    a,b,c = [tuple(v*scale for v,scale in zip(point,CAR_SCALE)) for point in triangle]
    if dot(subtract(a,b),subtract(a,b)) > dot(subtract(b,c),subtract(b,c)):
        a,c = c,a
    if dot(subtract(a,c),subtract(a,c)) > dot(subtract(b,c),subtract(b,c)):
        a,b = b,a
    ab, ac, bc = subtract(b,a),subtract(c,a),subtract(c,b)
    normal = cross(ac,ab)
    if dot(normal,normal) < .0000001:
        return
    right = unit(normal)
    up = unit(cross(bc,right))
    back = unit(bc)
    height = abs(dot(ab,up))
    for point, sign, leg in ((b,1,ab),(c,-1,ac)):
        depth = abs(dot(leg,back))
        if depth < .004 or height < .004:
            continue
        midpoint = tuple((x+y)*.5 for x,y in zip(a,point))
        wedge = part(parent,"Panel face",(.014,height,depth),midpoint,tint,
                     collision=False,cls="WedgePart")
        props = wedge.find("Properties")
        props.remove(props.find("token[@name='shape']"))
        cf = props.find("CoordinateFrame")
        for row in range(3):
            for col, direction in enumerate((right,up,back)):
                cf.find(f"R{row}{col}").text = str(direction[row]*(sign if col!=1 else 1))
        prop(wedge,"bool","CastShadow","false")


def scale_service_bay(root, wheel_centers):
    for obj in root.iter("Item"):
        if obj.get("class") == "WedgePart":
            continue
        props = obj.find("Properties")
        wheel_center = wheel_centers.get(obj.get("referent"))
        for name in ("size", "CFrame"):
            vector = props.find(f"*[@name='{name}']")
            if vector is not None:
                for axis, factor in zip("XYZ", CAR_SCALE):
                    value = vector.find(axis)
                    number = float(value.text)
                    if axis == "Z" and wheel_center is not None:
                        number *= CAR_SCALE[1]
                        if name == "CFrame":
                            number += wheel_center*(CAR_SCALE[2]-CAR_SCALE[1])
                    else:
                        number *= factor
                    value.text = str(number)


space = item(doc, "Workspace", "Workspace")
garage = item(space, "Model", "MotorBay")
room = item(garage, "Model", "WorkshopShell")
part(room, "Foundation", (58, 1, 47), (0, -.5, 0), "333E47", material=816)
part(room, "Apron", (44, .7, 11), (0, -.35, 28.5), "46525A", material=816)
part(room, "Safety boundary", (65, 1, 55), (0, -1.5, 4), "28323B")
for x in (-28.5, 28.5):
    part(room, "Side wall", (1, 14, 47), (x, 7, 0), "6F7D82", material=816)
    part(room, "Side panel", (.15, 4, 46), (x * .979, 2, 0), "263840")
part(room, "Rear wall", (57, 14, 1), (0, 7, -23), "6F7D82", material=816)
part(room, "Rear wainscot", (56, 4, .13), (0, 2, -22.41), "263840")
for x in (-23, 23):
    part(room, "Front flank", (11, 14, 1), (x, 7, 23), "485C62", material=816)
part(room, "Front header", (35, 4.5, 1), (0, 11.75, 23), "344751")
part(room, "Roof", (58, .5, 47), (0, 14, 0), "40505B")
for z in (-16, -4, 8, 19):
    part(room, "Ceiling truss", (56, .65, .65), (0, 13.4, z), "273742", material=1088)
    for x in (-15, 0, 15):
        strip = part(room, "Light strip", (9, .13, .38), (x, 12.99, z), "D8DDD1", material=272)
        light = item(strip, "PointLight", "Bay lighting")
        prop(light, "float", "Brightness", .7)
        prop(light, "float", "Range", 20)
for x in (-8.7, 8.7):
    part(room, "Bay border", (.15, .025, 22), (x, .02, 0), "EFB75D", collision=False)
    for z in (-10, 10):
        part(room, "End marking", (2, .025, .17), (x, .02, z), "EFB75D", collision=False)
for x in (-6.9, 6.9):
    part(room, "Lift post", (.8, 9.9, .8), (x, 4.95, -1.2), "DC9F46", material=1088)
    part(room, "Post cap", (1.2, .27, 1.15), (x, 9.9, -1.2), "FFF0C3")
    part(room, "Lift base", (2.0, .25, 2.4), (x, .125, -1.2), "32404A", material=1056)
part(room, "Lift crossbar", (14.6, .48, .55), (0, 10.0, -1.2), "A87639", material=1088)
for x in (-6.9,6.9):
    for row in range(17):
        y=.5+row*.53
        part(room,"Lift channel",(.25,.11,.045),(x,y,-.773),"63513B",collision=False)

moving = item(garage, "Model", "LiftAssembly")
for x in (-1.55, 1.55):
    part(moving, "Runway", (1.7, .23, 9.3), (x, .43, 0), "566875", material=1056)
for x in (-3.2, 3.2):
    part(moving, "Lift arm", (3.7, .2, .42), (x, .53, -1.2), "59616A", material=1088)
car = item(moving, "Model", "KestrelRS")
body = "D3CFC2"
part(car, "Underbody", (3.18, .46, 7.6), (0, 1.07, 0), "1E2C35", material=1088)
part(car, "Body safety shell", (3.0,.75,7.45), (0,1.49,0), body, transparency=1)
for group in json.loads((ROOT/"kestrel_mesh.json").read_text(encoding="utf-8")):
    panel = item(car,"Model",group["name"])
    for triangle in group["triangles"]:
        bake_triangle(panel,triangle,group["tint"])
part(car, "Front lower fascia", (4.05, .3, .23), (0, 1.17, -3.84), "26343F")
part(car, "Rear lower fascia", (4.05, .3, .23), (0, 1.17, 3.84), "26343F")
part(car, "Front grille", (1.55, .31, .11), (0, 1.58, -3.88), "182B35", material=1088)
for x in (-1.48, 1.48):
    part(car, "Headlamp surround", (.91, .29, .12), (x*.92, 1.65, -3.84), "1E2529")
    for dx in (-.235,.045,.245):
        part(car, "Headlamp lens", (.19, .17, .132), (x*.92+dx, 1.68, -3.87), "D9D3BC")
    part(car, "Tail lamp", (.82, .20, .12), (x*.92, 1.70, 3.83), "A53834")
    part(car, "Rear indicator", (.27,.075,.04), (x*.92,1.77,3.90), "D1A55E")
for x in (-2.15, 2.15):
    part(car, "Sill", (.13, .16, 3.16), (x*.92, 1.07, .02), "34343A")
    part(car, "Door handle", (.062, .08, .36), (x*.966, 1.85, .76), "535355")
    part(car, "Mirror", (.36, .16, .25), (x*.985, 2.28, -1.03), body)
part(car,"Rear badge",(.64,.11,.032),(0,1.85,3.91),"A6A5A2")
part(car,"Ducktail", (3.55,.15,.36),(0,2.06,3.71), "D8D3C5", tilt=12)
for x in (-1.999,1.999):
    part(car,"Door protection strip",(.032,.081,2.55),(x,1.53,.02),"52524D")
    part(car,"Door cap",(.036,.38,.025),(x,1.7,1.29),"89847A")
for x in (-.37,.37):
    part(car,"Rear reflector",(.13,.085,.072),(x,1.29,3.87),"9A2A24")


wheel_centers = {}


def wheel(parent, name, x, z):
    folder = item(parent, "Model", name)
    direction = -1 if x < 0 else 1
    part(folder, "Tire", (.58, 1.42, 1.42), (x, 1.24, z), "171E27", shape=2, collision=False)
    part(folder, "Alloy", (.08, 1.02, 1.02), (x + direction*.31, 1.24, z), "67717A",
         material=1088, shape=2, collision=False)
    part(folder, "Center cap", (.08, .45, .45), (x + direction*.37, 1.24, z), "3E535F",
         shape=2, collision=False)
    for i in range(10):
        a = i * 6.283185307 / 10
        part(folder, "Spoke", (.035, .28, .065), (x + direction*.37, 1.24 + .30*cos(a), z + .30*sin(a)),
             "C5C5C3", tilt=i*36, collision=False)
    for i in range(22):
        a = i * 6.283185307 / 22
        part(folder, "Tread", (.51,.025,.12), (x,1.24+.699*cos(a),z+.699*sin(a)),
             "202124",tilt=i*360/22,collision=False)
    for obj in folder.iter("Item"):
        wheel_centers[obj.get("referent")] = z


for x, z, name in ((-2.08, -2.5, "ServiceWheel"), (2.08, -2.5, "RightFront"),
                   (-2.08, 2.41, "LeftRear"), (2.08, 2.41, "RightRear")):
    wheel(moving, name, x, z)
part(moving, "Rotor", (.16, .91, .91), (-1.99, 1.24, -2.5), "536974", shape=2, collision=False)
part(moving, "Shock", (.24, .84, .24), (-2.03, 1.52, -2.5), "AE5735", material=1088, collision=False, tilt=12)
bolts = item(moving, "Folder", "Bolts")
for i, (dy, dz) in enumerate(((.22, -.19), (.22, .19), (-.22, -.19), (-.22, .19)), 1):
    part(bolts, f"Bolt{i}", (.12, .13, .13), (-2.52, 1.24+dy, -2.5+dz), "E0EDF1", material=1088, collision=False, shape=2)
marker(moving, "WheelPoint", (-2.67, 1.34, -2.5))
marker(moving, "ShockPoint", (-2.3, 1.94, -2.5))
for obj in moving.findall("Item"):
    name = obj.find("Properties/string[@name='Name']").text
    if name in {"Rotor","Shock","Bolts","WheelPoint","ShockPoint"}:
        for child in obj.iter("Item"):
            wheel_centers[child.get("referent")] = -2.5
scale_service_bay(moving,wheel_centers)

stations = item(garage, "Folder", "Stations")
signs = item(garage, "Folder", "Signs")
for caption, x, z, tint in (("Desk", -14, 11, "4F7478"), ("Parts", 15, 10, "68758A")):
    part(room, caption+" cabinetry", (8, 3.1, 2.15), (x, 1.55, z), tint)
    part(room, caption+" worktop", (8.35, .23, 2.47), (x, 3.21, z), "BBD0D4")
    marker(stations, caption, (x, 3.3, z-.95))
part(signs, "Brand", (21, 4.4, .2), (0, 10, 22.38), "192C36")
part(signs, "Reception", (8, 2.0, .12), (-14, 1.87, 9.87), "192C36")
part(signs, "Supply", (8, 2.0, .12), (15, 1.87, 8.87), "192C36")
for name, x, z, tint in (("Diagnostics", -10.2, 4.25, "64A28F"), ("Controls", -8.2, .2, "B19D65")):
    part(room, name+" Cart", (1.05, 2.43, .9), (x, 1.22, z), "374E58", material=1088)
    part(room, name+" Screen", (.8, .66, .12), (x, 2.55, z-.45), tint, material=288)
    marker(stations, name, (x, 2.45, z-.56))
for side in (-1, 1):
    for z in (-16, -10, -4, 2):
        x = side * 24
        part(room, "Cabinet base", (4.5, 2.7, 3.0), (x, 1.35, z), "455D68", material=1088)
        part(room, "Workbench", (4.66, .2, 3.18), (x, 2.8, z), "A6A9A6")
        for y in (.63, 1.38, 2.1):
            part(room, "Drawer pull", (2.81, .095, .13), (x, y, z-1.55), "A3BDC4")
        for dx in (-.72, .48):
            part(room, "Parts bin", (.82,.43,.69), (x+dx,3.14,z+.3), "357974" if dx < 0 else "C8894B")
for x in (-13, 13):
    for y in (1.15, 3.15, 5.15):
        part(room, "Parts shelf", (7.4,.25,2.25), (x,y,-19.5), "53717E", material=1088)
        for dx in (-2.2,0,2.2):
            part(room, "Storage crate", (1.4, .87, 1.3), (x+dx,y+.57,-19.45), "B49269" if dx else "588680")
    for dx in (-3.65, 3.65):
        part(room, "Rack upright", (.18, 6.8, 1.7), (x+dx,3.4,-19.5), "314953", material=1088)

# Transom windows, a service bench with loose tools and shop equipment.
for x in (-18, -6, 6, 18):
    part(room,"Window surround",(9.7,4.8,.16),(x,9.8,-22.34),"25282B",material=1088)
    for col in range(6):
        for row in range(3):
            w = ["4A5965","525F64","596668","5A696C"][(col+row)%4]
            part(room,"Window pane",(1.45,1.4,.037),(x+(col-2.5)*1.55,9.8+(row-1)*1.51,-22.23),w)
part(room,"Bench backing",(14.0,2.5,.16),(0,4.18,-20.96),"5B4B40")
part(room,"Bench slab",(14.2,.24,2.5),(0,2.78,-19.9),"726154")
for x in (-6.2,6.2):
    part(room,"Bench leg",(.3,2.7,.3),(x,1.35,-19.04),"292C2C",material=1088)
for i in range(11):
    x = -.7 + (i-5)*.69
    part(room,"Hanging tool",(.085,.76+(i%3)*.16,.095),(x,4.38,-20.84),"96928A",material=1088)
    part(room,"Grip",(.16,.24,.15),(x,4.10-(i%3)*.06,-20.81),"794837")
for x,z in ((20,-13),(-20,-13),(19.5,6)):
    part(room,"Oil drum",(2.4,1.45,1.45),(x,1.2,z),"514A39",material=1088,shape=2,upright=True)
    part(room,"Drum cap",(.11,.29,.29),(x+.19,2.43,z),"838073",shape=2,upright=True,collision=False)
for z in (-16,-9,-2,5,12):
    for x in (-24,-12,0,12,24):
        part(room,"Concrete seam",(10.97,.011,.034),(x,.009,z),"363A3A",collision=False)
for i in range(12):
    x = (-1 if i%2 else 1)*(3.8 + (i%4)*.71)
    z = -8.3 + (i*3.17)%17
    part(room,"Old grease",(.009,.48+(i%3)*.45,.37+(i%4)*.18),(x,.016,z),
         "292D2C",shape=2,upright=True,collision=False)

# Interior masonry and shallow trim replace expanses of empty wall.
for row in range(5):
    y = 4.52 + row*.67
    for col in range(26):
        x = -27.1 + col*2.12 + (row%2)*.24
        tint = ("656360","6C6B66","72706B","626461")[(row*3+col*7)%4]
        part(room,"Painted masonry",(2.08,.632,.105),(x,y,-22.39),tint,material=816,collision=False)
for x in (-27.86,27.86):
    for z in (-15,-4,7,18):
        part(room,"Wall column",(.27,12.1,.44),(x,6.05,z),"464B48",material=816)
    part(room,"Cable rail",(.21,.18,43),(x,8.0,0),"40403B",material=1088)
for x in (-21,-3,3,21):
    part(room,"Vent housing",(2.6,1.14,.21),(x,8.13,-22.18),"323837",material=1088)
    for row in range(5):
        part(room,"Vent slat",(2.31,.041,.038),(x,7.75+row*.19,-22.055),"646665",collision=False)

# Exterior shell: 66 by 48 studs. The lift stays in its own service coordinates.
for obj in room.findall("Item"):
    props = obj.find("Properties")
    name = props.find("string[@name='Name']").text
    if any(name.startswith(prefix) for prefix in ("Lift","Post","Bay","End","Light","Diagnostics","Controls")):
        continue
    for tag in ("size","CFrame"):
        point = props.find(f"*[@name='{tag}']")
        for axis, ratio in (("X",66/58),("Z",48/47)):
            value=point.find(axis)
            value.text=str(float(value.text)*ratio)

spawn = part(space, "Arrival", (6,.15,5), (-10,.09,17), "5DAB9E", transparency=.79, cls="SpawnLocation")
prop(spawn, "bool", "Neutral", "true")
prop(spawn, "int", "Duration", 0)
lighting = item(doc, "Lighting", "Lighting")
prop(lighting, "float", "Brightness", 1.55)
prop(lighting, "string", "TimeOfDay", "16:40:00")
prop(lighting, "Color3", "Ambient", {"R": .26, "G": .25, "B": .23})
prop(lighting, "Color3", "OutdoorAmbient", {"R": .39, "G": .39, "B": .38})
grade = item(lighting, "ColorCorrectionEffect", "Workshop color grade")
prop(grade,"float","Contrast",.13)
prop(grade,"float","Saturation",-.20)
prop(grade,"Color3","TintColor",{"R":1,"G":.97,"B":.92})
scripts = item(doc, "ServerScriptService", "ServerScriptService")
for cls, name, path in (("Script", "RepairGame", "garage.server.lua"), ("ModuleScript", "Orders", "garage-orders.lua")):
    script = item(scripts, cls, name)
    prop(script, "ProtectedString", "Source", (ROOT/path).read_text(encoding="utf-8"))
starter = item(doc,"StarterPlayer","StarterPlayer")
prop(starter,"token","CameraMode",1)
starter_scripts = item(starter,"StarterPlayerScripts","StarterPlayerScripts")
camera = item(starter_scripts,"LocalScript","InspectionCamera")
prop(camera,"ProtectedString","Source",(ROOT/"garage-camera.client.lua").read_text(encoding="utf-8"))
ET.indent(doc)
OUT.parent.mkdir(exist_ok=True, parents=True)
ET.ElementTree(doc).write(OUT, encoding="utf-8", xml_declaration=True)
assert len(list(ET.parse(OUT).iter("Item"))) > 200
print(OUT)
