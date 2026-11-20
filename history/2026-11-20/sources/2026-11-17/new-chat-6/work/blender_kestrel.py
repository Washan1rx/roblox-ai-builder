"""Build the original Kestrel RS coupe and bake geometry for the place generator."""
import json
from math import sqrt
from pathlib import Path

import bpy

OUT = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)


def make(name, vertices, faces, tint):
    mesh = bpy.data.meshes.new(name)
    # Authoring units are x across, y upwards, z nose-to-tail.
    mesh.from_pydata([(x, z, y) for x, y, z in vertices], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mat = bpy.data.materials.new(name + " finish")
    mat.diffuse_color = (*[int(tint[i:i+2], 16) / 255 for i in (0, 2, 4)], 1)
    mesh.materials.append(mat)
    obj["finish"] = tint
    return obj


def loft(name, sections, profile, tint):
    vertices = [(u*w, low+v*h, z) for z, w, low, h in sections for u, v in profile]
    n = len(profile)
    faces = [(i*n+j, i*n+(j+1)%n, (i+1)*n+(j+1)%n, (i+1)*n+j)
             for i in range(len(sections)-1) for j in range(n)]
    faces += [tuple(reversed(range(n))), tuple(range(len(vertices)-n, len(vertices)))]
    make(name, vertices, faces, tint)


body = [
    (-3.90, 1.74, .96, .76), (-3.73, 1.97, .90, .99), (-3.30, 2.12, .94, 1.07),
    (-2.48, 2.16, .97, 1.10), (-1.72, 2.10, .97, 1.16), (-.95, 2.04, .91, 1.24),
    (.15, 2.05, .88, 1.22), (1.45, 2.11, .89, 1.20), (2.41, 2.21, .93, 1.16),
    (3.07, 2.17, .92, 1.14), (3.65, 2.08, .89, 1.13), (3.86, 1.88, .98, .95),
]
# Upper belt is continuous. Lower quarters are separate strips with wheel openings.
loft("Ivory upper body", [(z, w, low+.73*h, .27*h) for z,w,low,h in body],
     [(-.99,0),(-1,.32),(-.93,.78),(-.77,.96),(-.4,1),(.4,1),
      (.77,.96),(.93,.78),(1,.32),(.99,0)], "ddd9cc")
for side in (-1, 1):
    zs = sorted(set([-3.85, -3.34, -1.64, 1.57, 3.25, 3.84]
                    + [round(c + (.83 * j / 6), 5) for c in (-2.5, 2.41) for j in range(-6, 7)]))
    vertices = []
    for z in zs:
        after = next(i for i in range(1,len(body)) if body[i][0] >= z)
        a,b = body[after-1],body[after]
        f = (z-a[0])/(b[0]-a[0])
        _, width, low, high = [x+(y-x)*f for x,y in zip(a,b)]
        base = low
        for center in (-2.5,2.41):
            offset = abs(z-center)
            if offset < .83:
                base = max(base, 1.24+sqrt(max(0,.83**2-offset**2)))
        top = low+.81*high
        top = max(top,base+.025)
        vertices.extend([(side*(width-.13),base,z),(side*width,(base+top)/2,z),
                         (side*(width-.025),top,z)])
    faces = [(i*3+j,(i+1)*3+j,(i+1)*3+j+1,i*3+j+1)
             for i in range(len(zs)-1) for j in range(2)]
    make("Flared quarter panel", vertices, faces, "d2cec0")

cabin = [(-1.77,1.64,2.06,.03),(-1.33,1.64,2.08,.46),(-.84,1.55,2.09,.91),
         (-.39,1.54,2.08,1.02),(.47,1.53,2.07,1.01),(1.10,1.54,2.08,.89),
         (1.66,1.63,2.08,.56),(2.32,1.72,2.07,.04)]
loft("Tinted glazing",cabin,[(-1,0),(-.86,.81),(-.72,1),(.72,1),(.86,.81),(1,0)],"283b42")
loft("Roof crown",[(z,w*.78,low+h-.055,.09) for z,w,low,h in cabin[2:6]],
     [(-1,0),(-.94,.6),(-.75,.93),(.75,.93),(.94,.6),(1,0)],"e5e0d1")
for side in (-1,1):
    for name,z0,z1,x0,x1,y0,y1 in (
        ("Windscreen surround",-1.75,-.81,1.65,1.17,2.10,3.00),
        ("B pillar",.44,.62,1.51,1.18,2.07,3.07),
        ("C pillar",1.08,2.17,1.18,1.70,2.99,2.10),
    ):
        width = .13 if name!="C pillar" else .25
        make(name,[(side*x0,y0,z0-width),(side*x0,y0,z0+width),
                   (side*x1,y1,z1+width),(side*x1,y1,z1-width)],[(0,1,2,3)],"d9d5c9")

result = []
for obj in bpy.context.collection.objects:
    mesh = obj.data
    mesh.calc_loop_triangles()
    result.append({"name": obj.name, "tint": obj["finish"],
                   "triangles": [[(round(mesh.vertices[i].co.x,5),round(mesh.vertices[i].co.z,5),
                                   round(mesh.vertices[i].co.y,5)) for i in tri.vertices]
                                  for tri in mesh.loop_triangles]})
(OUT/"kestrel_mesh.json").write_text(json.dumps(result), encoding="utf-8")
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"KestrelRS.blend"))
