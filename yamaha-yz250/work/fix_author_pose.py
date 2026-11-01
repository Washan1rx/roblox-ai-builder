from pathlib import Path
p=Path('work/assemble_author_base.py');s=p.read_text(encoding='utf-8-sig').replace("for o in bpy.data.objects:o.matrix_world=transform@o.matrix_world", "for o in bpy.data.objects:\n    basis=Matrix.LocRotScale(o.location.copy(),o.rotation_euler.to_quaternion(),o.scale.copy())\n    o.matrix_world=transform@basis\nbpy.context.view_layer.update()")
p.write_text(s,encoding='utf-8')
