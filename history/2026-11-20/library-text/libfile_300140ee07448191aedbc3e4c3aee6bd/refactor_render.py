from pathlib import Path

path = Path("work/shorts_pipeline/render.py")
code = path.read_text(encoding="utf-8")
start = code.index("road_mat = ")
functions = code.index("def cube")
geometry = code.index('cube("Road"')
image = code.index('if data.get("image"):')
render = code.index('scene.render.engine =')
materials = code[start:functions]
geometry_code = code[geometry:image]
city = "def build_city():\n" + "".join(
    "    " + line if line.strip() else line
    for line in (materials + geometry_code).splitlines(keepends=True)
)
art = code[image:render]
start_delete = art.index("    bpy.ops.object.select_all")
end_delete = art.index("    bpy.ops.object.camera_add")
art = "def build_illustration():\n" + art[art.index("    # The illustration"):start_delete] + art[end_delete:]
code = (
    code[:start] + code[functions:geometry] + city + "\n" + art
    + 'if data.get("image"):\n    build_illustration()\nelse:\n    build_city()\n\n'
    + code[render:]
)
path.write_text(code, encoding="utf-8")
