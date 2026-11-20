import copy
import json
import sys
import xml.etree.ElementTree as ET
from itertools import count
from pathlib import Path


ids = count(1)
materials = {
    "concrete": 816, "brick": 848, "steel": 1088, "tread": 1056,
    "rubber": 2311, "paint": 272, "wood": 512, "glass": 1568, "lamp": 288,
}


def setprop(node, key, kind, value):
    props = node.find("Properties")
    entry = props.find(f"*[@name='{key}']")
    if entry is None:
        entry = ET.SubElement(props, kind, {"name": key})
    if isinstance(value, dict):
        entry[:] = []
        for name, component in value.items():
            ET.SubElement(entry, name).text = f"{component:.6g}"
    elif isinstance(value, bool):
        entry.text = str(value).lower()
    else:
        entry.text = str(value)


def make(parent, classname, name):
    obj = ET.SubElement(parent, "Item", {"class": classname, "referent": f"Workshop{next(ids):05}"})
    ET.SubElement(obj, "Properties")
    setprop(obj, "Name", "string", name)
    return obj


def named(parent, name):
    return next(el for el in parent.findall("Item")
                if el.findtext("Properties/string[@name='Name']") == name)


def tint_channels(hexcode):
    return {channel: int(hexcode[i:i + 2], 16) / 255 for channel, i in zip("RGB", (0, 2, 4))}


def part(parent, name, pos, size, rotation, tint, surface, shape, collide, shadows):
    obj = make(parent, "Part", name)
    cframe = dict(zip("XYZ", pos))
    cframe.update({f"R{row}{col}": rotation[3 * row + col] for row in range(3) for col in range(3)})
    setprop(obj, "CFrame", "CoordinateFrame", cframe)
    setprop(obj, "size", "Vector3", dict(zip("XYZ", size)))
    setprop(obj, "Color3uint8", "Color3uint8", 0xFF000000 | int(tint, 16))
    setprop(obj, "Material", "token", materials[surface])
    setprop(obj, "shape", "token", 2 if shape == "cylinder" else 1)
    setprop(obj, "Anchored", "bool", True)
    setprop(obj, "CanCollide", "bool", collide)
    setprop(obj, "CanQuery", "bool", collide)
    setprop(obj, "CanTouch", "bool", False)
    setprop(obj, "CastShadow", "bool", shadows)
    for side in ("Top", "Bottom", "Left", "Right", "Front", "Back"):
        setprop(obj, side + "Surface", "token", 0)
    return obj


if __name__ == "__main__":
    source, scene, output = map(Path, sys.argv[1:4])
    document = ET.parse(source)
    root = document.getroot()
    workspace = named(root, "Workspace")
    garage = named(workspace, "MotorBay")
    old = named(garage, "WorkshopShell")
    new = make(garage, "Model", "WorkshopShell")
    controls = make(new, "Model", "Service controls")
    for name in ("Diagnostics Cart", "Diagnostics Screen", "Controls Cart", "Controls Screen"):
        controls.append(copy.deepcopy(named(old, name)))
    garage.remove(old)

    groups = {}
    light_group = make(new, "Model", "Lighting fixtures")
    identity = (1, 0, 0, 0, 1, 0, 0, 0, 1)
    records = json.loads(scene.read_text(encoding="utf-8"))
    for record in records:
        if record.get("light"):
            mount = part(light_group, record["name"], record["pos"], (.12, .12, .12),
                         identity, record["tint"], "paint", "box", False, False)
            setprop(mount, "Transparency", "float", 1)
            point = make(mount, "PointLight", record["name"])
            setprop(point, "Color", "Color3", tint_channels(record["tint"]))
            setprop(point, "Brightness", "float", record["brightness"])
            setprop(point, "Range", "float", record["range"])
            setprop(point, "Shadows", "bool", True)
            continue
        group = record["group"]
        if group not in groups:
            groups[group] = make(new, "Model", group)
        part(groups[group], record["name"], record["pos"], record["size"], record["rotation"],
             record["tint"], record["surface"], record["shape"], record["collision"], record["shadows"])

    signs = named(garage, "Signs")
    brand = named(signs, "Brand")
    brand.find("Properties/CoordinateFrame[@name='CFrame']/Z").text = "32.55"
    brand.find("Properties/CoordinateFrame[@name='CFrame']/Y").text = "12.7"
    setprop(brand, "Color3uint8", "Color3uint8", 0xFF343E3E)
    for name in ("Reception", "Supply"):
        panel = named(signs, name)
        setprop(panel, "CanCollide", "bool", False)
        setprop(panel, "Color3uint8", "Color3uint8", 0xFF343E3E)

    spawn = named(workspace, "Arrival")
    setprop(spawn, "Transparency", "float", 1)
    light = named(root, "Lighting")
    setprop(light, "Brightness", "float", 1.43)
    setprop(light, "TimeOfDay", "string", "16:05:00")
    setprop(light, "Ambient", "Color3", {"R": .38, "G": .37, "B": .35})
    setprop(light, "OutdoorAmbient", "Color3", {"R": .47, "G": .49, "B": .50})
    setprop(light, "EnvironmentDiffuseScale", "float", .27)
    setprop(light, "EnvironmentSpecularScale", "float", .38)
    setprop(light, "GlobalShadows", "bool", True)
    grade = named(light, "Workshop color grade")
    setprop(grade, "Contrast", "float", .09)
    setprop(grade, "Saturation", "float", -.10)
    setprop(grade, "TintColor", "Color3", {"R": 1, "G": .984, "B": .948})

    ET.indent(root)
    output.parent.mkdir(exist_ok=True, parents=True)
    document.write(output, encoding="utf-8", xml_declaration=True)
    assert len({node.get("referent") for node in root.iter("Item")}) == len(list(root.iter("Item")))
    print(f"{len(records)} Blender elements imported to {output}")
