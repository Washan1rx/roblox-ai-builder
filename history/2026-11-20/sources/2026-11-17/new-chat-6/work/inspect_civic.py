import bpy, json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=str(root/"inputs/civic/model/2019 Honda Civic Type R.obj"))
report=[]
for ob in bpy.context.scene.objects:
    if ob.type=="MESH":
        ob.data.calc_loop_triangles()
        report.append(dict(name=ob.name,verts=len(ob.data.vertices),tris=len(ob.data.loop_triangles),
                           dimensions=list(ob.dimensions),location=list(ob.location),
                           materials=[m.name for m in ob.data.materials],uv=len(ob.data.uv_layers)))
out=root/"outputs/civic"
out.mkdir(parents=True,exist_ok=True)
(out/"source-inspection.json").write_text(json.dumps(report,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/"CivicSource.blend"),compress=True)
print(json.dumps(report))
