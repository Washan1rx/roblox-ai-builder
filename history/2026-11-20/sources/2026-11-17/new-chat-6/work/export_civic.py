import bpy,json,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
out=root/"outputs/civic"
bpy.ops.wm.open_mainfile(filepath=str(out/"CivicPrepared.blend"))
objects=[o for o in bpy.context.scene.objects if o.type=="MESH"]
# Source length 17.52 arbitrary units. Retain its proportions at 4.56 m.
factor=4.56/17.5184703
groups={}
for ob in objects:
    world=[ob.matrix_world@v.co for v in ob.data.vertices]
    lo=Vector(tuple(min(v[k] for v in world) for k in range(3)))
    hi=Vector(tuple(max(v[k] for v in world) for k in range(3)))
    c=(lo+hi)/2; size=hi-lo
    mat=ob.data.materials[0]
    for v,co in zip(ob.data.vertices,world): v.co=Vector((co.x+12.50032,co.y+4.617265,co.z))*factor
    ob.matrix_world.identity()
    x,y,z=c.x+12.50032,c.y+4.617265,c.z
    name=mat.name.lower()
    if abs(x)>2.5 and z<2.5 and size.y<3.1 and size.z<3.2:
        group=("WheelFL" if x<0 else "WheelFR") if y>0 else ("WheelRL" if x<0 else "WheelRR")
    elif "glassglass" in name: group="Windows"
    elif "bonnet" in name: group="Hood"
    elif ob.name=="Source_150": group="BodyShell"
    elif z>4.7 and y<-1.5: group="SpoilerAndRoof"
    elif y>6.2 and z<3.0: group="FrontBumper"
    elif y<-6.4 and z<3.2: group="RearBumper"
    elif "puncheff" in name: group="OpticsAndTrim"
    elif abs(x)<2.6 and z<4.5 and abs(y)<4.4: group="Interior"
    else: group="BodyTrim"
    ob["Component"]=group
    groups.setdefault((group,mat.name),[]).append(ob)
for mat in bpy.data.materials:
    if not mat.use_nodes: continue
    shader=mat.node_tree.nodes.get("Principled BSDF")
    if not shader: continue
    name=mat.name.lower()
    shader.inputs["Base Color"].default_value=(.45,.45,.45,1)
    shader.inputs["Alpha"].default_value=1
    if name.startswith("glass"):
        shader.inputs["Base Color"].default_value=(.03,.06,.085,1)
        shader.inputs["Alpha"].default_value=.38
    for channel,value in (("Roughness",.27 if "bodyref" in name else .61),("Metallic",.23 if "bodyref" in name else .04)):
        im=bpy.data.images.new(mat.name+"_"+channel,width=16,height=16)
        im.colorspace_settings.name="Non-Color"
        im.generated_color=(value,value,value,1)
        im.filepath_raw=str(out/(im.name+".png")); im.file_format="PNG"; im.save();im.pack()
        tex=mat.node_tree.nodes.new("ShaderNodeTexImage");tex.image=im
        mat.node_tree.links.new(tex.outputs["Color"],shader.inputs[channel])
    im=bpy.data.images.new(mat.name+"_Normal",width=16,height=16)
    im.colorspace_settings.name="Non-Color";im.generated_color=(.5,.5,1,1)
    im.filepath_raw=str(out/(im.name+".png")); im.file_format="PNG";im.save();im.pack()
    tex=mat.node_tree.nodes.new("ShaderNodeTexImage");tex.image=im
    normal=mat.node_tree.nodes.new("ShaderNodeNormalMap")
    mat.node_tree.links.new(tex.outputs["Color"],normal.inputs["Color"])
    mat.node_tree.links.new(normal.outputs["Normal"],shader.inputs["Normal"])
joined=[]
for (group,material),items in groups.items():
    bpy.ops.object.select_all(action="DESELECT")
    for ob in items:ob.select_set(True)
    bpy.context.view_layer.objects.active=items[0]
    if len(items)>1:bpy.ops.object.join()
    ob=bpy.context.view_layer.objects.active
    ob.name=group+"_"+str(len(joined)).zfill(2)
    joined.append(ob)
report=[]
for ob in joined:
    ob.data.calc_loop_triangles()
    report.append(dict(name=ob.name,triangles=len(ob.data.loop_triangles),material=ob.data.materials[0].name))
assert max(o["triangles"] for o in report)<20000
(out/"components.json").write_text(json.dumps(report,indent=2))
bpy.ops.object.select_all(action="DESELECT")
for ob in joined:ob.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"HondaCivicPrepared.blend"),compress=True)
bpy.ops.export_scene.fbx(filepath=str(out/"HondaCivic.fbx"),use_selection=True,object_types={"MESH"},
    axis_forward="-Z",axis_up="Y",path_mode="COPY",embed_textures=True,add_leaf_bones=False)
bpy.ops.export_scene.gltf(filepath=str(out/"HondaCivic.glb"),export_format="GLB",use_selection=True,export_normals=True)
scene=bpy.context.scene
center=Vector((0,0,.75))
for ob in scene.objects:
    if ob.type=="LIGHT":
        ob.location=(ob.location-Vector((-12.50032,-4.617265,2.7)))*factor
        ob.data.energy*=factor**2;ob.data.size*=factor
camera=scene.camera;camera.location=(-4.8,6.8,3.2)
camera.rotation_euler=(center-camera.location).to_track_quat("-Z","Y").to_euler()
scene.render.filepath=str(out/"PreparedPreview.png")
bpy.ops.render.render(write_still=True)
print("Exported",len(joined),"mesh parts",sum(o["triangles"] for o in report),"triangles")
