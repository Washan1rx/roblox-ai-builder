import ast,pathlib
src=ast.parse(pathlib.Path('work/high_detail.py').read_text(encoding='utf-8'))
names={'material','obj','curve','hide','box','oriented_ring','socket_bolt','shell'}
helpers='\n\n'.join(ast.unparse(n) for n in src.body if isinstance(n,ast.FunctionDef) and n.name in names)
head=r'''import bpy,math,pathlib,json,hashlib,bmesh
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
OUT=pathlib.Path(bpy.data.filepath).parent
collection=bpy.data.collections.new('D05_MOLDED_PLASTIC_AND_JOINTS');bpy.context.scene.collection.children.link(collection)
'''
pathlib.Path('work/refine_detail_plastic.py').write_text(head+helpers+'\n',encoding='utf-8')
