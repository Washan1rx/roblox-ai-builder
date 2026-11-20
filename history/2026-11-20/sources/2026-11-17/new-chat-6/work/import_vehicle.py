"""Replace the visuals in the existing repair assembly from Blender geometry."""
import json
import math
import sys
import xml.etree.ElementTree as ET
from itertools import count
from pathlib import Path

import import_workshop as studio
from import_workshop import make, named, part, setprop


identity = (1, 0, 0, 0, 1, 0, 0, 0, 1)
material = {"paint":"paint", "metal":"steel", "trim":"paint", "glass":"paint",
            "lens":"paint", "rubber":"rubber"}
studio.ids = count(20000)


def delta(a,b):
    return tuple(x-y for x,y in zip(a,b))


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def normalize(vector):
    length = math.sqrt(dot(vector,vector))
    return tuple(a/length for a in vector)


def triangle(parent, name, vertices, tint, finish):
    if name in {"Bumper moulding","Headlamp swept bezel","Headlight fluted lens","Pressed glass rib","Amber bumper indicator","Registration plate"}:
        offset = .16 if name=="Registration plate" else .135
        vertices = [(x,y,z-offset) for x,y,z in vertices]
    a,b,c = vertices
    ab,ac,bc = delta(b,a),delta(c,a),delta(c,b)
    if dot(ab,ab)>dot(bc,bc):
        a,c=c,a
    ab,ac,bc = delta(b,a),delta(c,a),delta(c,b)
    if dot(ac,ac)>dot(bc,bc):
        a,b=b,a
    ab,ac,bc = delta(b,a),delta(c,a),delta(c,b)
    normal = cross(ac,ab)
    if dot(normal,normal)<1e-10:
        return
    right = normalize(normal)
    up = normalize(cross(bc,right))
    back = normalize(bc)
    height = abs(dot(ab,up))
    for endpoint,sign,leg in ((b,1,ab),(c,-1,ac)):
        length = abs(dot(leg,back))
        if min(height,length)<.004:
            continue
        mid = tuple((x+y)/2 for x,y in zip(a,endpoint))
        rot = tuple(axis for i in range(3) for axis in (right[i]*sign,up[i],back[i]*sign))
        wedge = part(parent,name,mid,(.006,height,length),rot,tint,material[finish],"box",False,False)
        wedge.set("class","WedgePart")
        props = wedge.find("Properties")
        props.remove(props.find("token[@name='shape']"))
        if finish in {"paint","glass"}:
            setprop(wedge,"Reflectance","float",.045)
        if finish=="glass":
            setprop(wedge,"Transparency","float",.48)


def install(base, vitals, output):
    tree = ET.parse(base)
    bay = named(named(tree.getroot(),"Workspace"),"MotorBay")
    lift = named(bay,"LiftAssembly")
    car = named(lift,"Kestrel GT")
    for child in car.findall("Item"):
        if child.findtext("Properties/string[@name='Name']") not in {"Body safety shell","Underbody"}:
            car.remove(child)
    setprop(car,"Name","string","Kestrel Classic")
    groups = {"Body":car}
    for key in ("ServiceWheel","RightFront","LeftRear","RightRear"):
        wheel = named(lift,key)
        for child in wheel.findall("Item"):
            wheel.remove(child)
        groups[key] = wheel
    for data in vitals["surfaces"]:
        parent = groups[data["group"]]
        for vertices in data["triangles"]:
            triangle(parent,data["name"],vertices,data["tint"],data["style"])
    for data in vitals["cylinders"]:
        part(groups[data["group"]],data["name"],data["pos"],data["size"],identity,
             data["tint"],material[data["style"]],"cylinder",False,True)
    rotor = named(lift,"Rotor")
    setprop(rotor,"Color3uint8","Color3uint8",0xFF777D7D)
    setprop(rotor,"Material","token",1088)
    for bolt in named(lift,"Bolts").findall("Item"):
        props=bolt.find("Properties")
        props.find("CoordinateFrame[@name='CFrame']/X").text="-3.465"
        props.find("Vector3[@name='size']/X").text=".070"
    ET.indent(tree.getroot())
    tree.write(output,encoding="utf-8",xml_declaration=True)


if __name__=="__main__":
    base,records,out=map(Path,sys.argv[1:4])
    install(base,json.loads(records.read_text(encoding="utf-8")),out)
