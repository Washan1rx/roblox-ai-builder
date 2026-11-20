import bpy, math, json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
out=root/"outputs/civic"
bpy.ops.wm.open_mainfile(filepath=str(out/"CivicSource.blend"))
ob=bpy.context.scene.objects[0]
bpy.context.view_layer.objects.active=ob
ob.select_set(True)
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# OBJ authored with Y vertical, Z longitudinal. Rotate into Blender Z-up.

bpy.context.view_layer.objects.active=ob
ob.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.separate(type="MATERIAL")
bpy.ops.object.mode_set(mode="OBJECT")
for obj in list(bpy.context.selected_objects):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=.00001)
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
print("Loose islands",len(meshes))
report=[]
for i,o in enumerate(meshes):
    vs=[o.matrix_world@v.co for v in o.data.vertices]
    low=Vector(tuple(min(v[k] for v in vs) for k in range(3)))
    high=Vector(tuple(max(v[k] for v in vs) for k in range(3)))
    center=(low+high)/2
    o.name="Source_%03d"%i
    o["SourceMaterial"]=o.data.materials[0].name
    report.append(dict(name=o.name,mat=o["SourceMaterial"],center=list(center),size=list(high-low),faces=len(o.data.polygons)))
(out/"islands.json").write_text(json.dumps(report,indent=2))
# Preserve source normals. Imported OBJ supplies split normals and UVs.
for mat in bpy.data.materials:
    if not mat.use_nodes: mat.use_nodes=True
    shader=mat.node_tree.nodes.get("Principled BSDF")
    if not shader: continue
    name=mat.name.lower()
    shader.inputs["Roughness"].default_value=.29 if "bodyref" in name else .63
    shader.inputs["Metallic"].default_value=.28 if "bodyref" in name else .03
    shader.inputs["Alpha"].default_value=1
    for link in list(mat.node_tree.links):
        if link.to_socket==shader.inputs["Alpha"]: mat.node_tree.links.remove(link)
    if name.startswith("glass"):
        shader.inputs["Base Color"].default_value=(.032,.052,.070,1)
        shader.inputs["Alpha"].default_value=.42
        shader.inputs["Roughness"].default_value=.19
    if "puncheff" in name: shader.inputs["Roughness"].default_value=.40
for img in bpy.data.images:
    if img.source=="FILE":
        f=root/"inputs/civic/model"/Path(img.filepath.replace("\\","/")).name
        if f.exists(): img.filepath=str(f); img.reload(); img.pack()
scene=bpy.context.scene
scene.world=bpy.data.worlds.new("Studio world")
scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.18,.20,.24,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=.5
points=[o.matrix_world@v.co for o in meshes for v in o.data.vertices]
low=Vector(tuple(min(v[k] for v in points) for k in range(3)))
high=Vector(tuple(max(v[k] for v in points) for k in range(3)))
center=(low+high)/2
print("Bounds",list(low),list(high))
def aim(o,pos):
    o.location=pos
    o.rotation_euler=(center-o.location).to_track_quat("-Z","Y").to_euler()
for loc,power,size in (((-10,-5,14),2400,9),((9,4,11),1800,7),((0,12,15),2200,8)):
    d=bpy.data.lights.new("Inspection softbox","AREA")
    d.energy=power; d.shape="DISK";d.size=size
    lamp=bpy.data.objects.new(d.name,d);scene.collection.objects.link(lamp);aim(lamp,Vector(loc)+center)
d=bpy.data.cameras.new("Source inspection")
c=bpy.data.objects.new(d.name,d);scene.collection.objects.link(c)
aim(c,center+Vector((-20,-25,13)))
d.lens=52;scene.camera=c
scene.render.engine="CYCLES";scene.cycles.samples=20;scene.cycles.use_denoising=True
scene.render.resolution_x=1200;scene.render.resolution_y=750
scene.render.filepath=str(out/"SourcePreview.png")
bpy.ops.wm.save_as_mainfile(filepath=str(out/"CivicPrepared.blend"),compress=True)
bpy.ops.render.render(write_still=True)
