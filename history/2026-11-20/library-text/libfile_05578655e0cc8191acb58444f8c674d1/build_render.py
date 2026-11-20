from pathlib import Path

root = Path(r"C:\Users\vladr\AI-Cartoon-Studio")
source = (root / "ai_blender_25d.py").read_text(encoding="utf-8-sig")
source = source.replace("import math\n", "").replace("import random\n", "import random\nimport sys\n")
start = source.index("ROOT = ")
end = source.index("def material")
source = source[:start] + '''# Based on the project's ai_blender_25d.py city prototype.
job = Path(sys.argv[sys.argv.index("--") + 1])
data = json.loads(job.read_text(encoding="utf-8"))
random.seed(data["seed"])

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = data["frames"]
scene.render.fps = data["fps"]
blackout_frame = max(2, round(scene.frame_end * 0.45))

''' + source[end:]
source = source.replace('bsdf = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")', 'bsdf = m.node_tree.nodes.get("Principled BSDF")')
source = source.replace('window_off = material("Dark windows", (0.015, 0.025, 0.05))\n', '')
source = source.replace('    front = 1.1\n', '').replace('            win = cube(', '            cube(')
start = source.index('emission_input =')
end = source.index('lamp_count =')
source = source[:start] + '''if data["visual"] == "blackout":
    bsdf = window_on.node_tree.nodes.get("Principled BSDF")
    for name, value in [
        ("Emission Strength", 0.0),
        ("Base Color", (0.015, 0.025, 0.05, 1.0)),
    ]:
        socket = bsdf.inputs[name]
        socket.keyframe_insert(data_path="default_value", frame=1)
        socket.keyframe_insert(data_path="default_value", frame=blackout_frame - 1)
        socket.default_value = value
        socket.keyframe_insert(data_path="default_value", frame=blackout_frame)

''' + source[end:]
source = source.replace('    bulb = cube(', '    cube(')
start = source.index('    light.keyframe_insert')
end = source.index('# Simple character')
source = source[:start] + '''    if data["visual"] == "blackout":
        light.keyframe_insert(data_path="energy", frame=1)
        light.keyframe_insert(data_path="energy", frame=blackout_frame - 1)
        light.energy = 0
        light.keyframe_insert(data_path="energy", frame=blackout_frame)

''' + source[end:]
source = source.replace('    bpy.context.object.data.materials.append(skin)\n', '''    head = bpy.context.object
    head.data.materials.append(skin)
    head.keyframe_insert(data_path="location", frame=1)
    head.location.z += 0.09
    head.keyframe_insert(data_path="location", frame=max(2, scene.frame_end // 2))
    head.location.z -= 0.09
    head.keyframe_insert(data_path="location", frame=scene.frame_end)
''')
start = source.index('# Camera')
source = source[:start] + '''# Portrait framing uses a different camera angle for each shot.
angle = 1 if data["seed"] % 2 else -1
bpy.ops.object.camera_add(location=(angle * 6, -18, 8))
cam = bpy.context.object
cam.data.type = "ORTHO"
cam.data.ortho_scale = 11 if data["visual"] != "street" else 8
scene.camera = cam
target = Vector((0, 1.4, 2.6))
for frame, scale in [(1, cam.data.ortho_scale), (scene.frame_end, cam.data.ortho_scale * 0.92)]:
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert(data_path="location", frame=frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=frame)
    cam.data.ortho_scale = scale
    cam.data.keyframe_insert(data_path="ortho_scale", frame=frame)
    cam.location.x += angle * 1.8

bpy.ops.object.light_add(type="AREA", location=(0, -5, 12))
light = bpy.context.object.data
light.energy = 1050
light.shape = "DISK"
light.size = 14
scene.world.color = (0.015, 0.025, 0.07)

if data.get("image"):
    # The illustration fills the camera view and receives a slow push-in.
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.object.camera_add(location=(0, 0, 5))
    cam = bpy.context.object
    cam.rotation_euler = (0, 0, 0)
    cam.data.type = "ORTHO"
    scene.camera = cam
    image = bpy.data.images.load(data["image"], check_existing=True)
    ratio = image.size[0] / image.size[1]
    bpy.ops.mesh.primitive_plane_add(size=2)
    plane = bpy.context.object
    plane.scale.x = ratio
    mat = bpy.data.materials.new("Illustration")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = image
    emission = nodes.new("ShaderNodeEmission")
    mat.node_tree.links.new(tex.outputs["Color"], emission.inputs["Color"])
    mat.node_tree.links.new(emission.outputs[0], nodes.get("Material Output").inputs["Surface"])
    plane.data.materials.append(mat)
    scene.view_settings.view_transform = "Standard"
    scale = min(2, 2 * ratio * data["height"] / data["width"])
    for frame, zoom in [(1, 0.98), (scene.frame_end, 0.88)]:
        cam.data.ortho_scale = scale * zoom
        cam.data.keyframe_insert(data_path="ortho_scale", frame=frame)

scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 8 if data["width"] < 540 else 16
scene.render.resolution_x = data["width"]
scene.render.resolution_y = data["height"]
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = str(job.parent / "frame_")
bpy.ops.render.render(animation=True)
'''
Path("work/shorts_pipeline/render.py").write_text(source, encoding="utf-8")
