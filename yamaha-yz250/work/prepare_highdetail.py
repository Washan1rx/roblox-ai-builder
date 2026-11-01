import ast,pathlib
source=ast.parse(pathlib.Path('work/rebuild_realism.py').read_text(encoding='utf-8'))
names={'material','obj','revolve','ring','cylinders_mesh','box','curve','hide','shell','solid_profile'}
helpers='\n\n'.join(ast.unparse(n) for n in source.body if isinstance(n,ast.FunctionDef) and n.name in names)
head=r'''import bpy,math,pathlib,json,hashlib,bmesh
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
OUT=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_DETAIL_05');OUT.mkdir(exist_ok=True)
SOURCE=pathlib.Path(bpy.data.filepath);sourcehash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
collection=bpy.data.collections.new('YZ250_DETAIL_05');bpy.context.scene.collection.children.link(collection)
'''
pathlib.Path('work/high_detail.py').write_text(head+helpers+'\n',encoding='utf-8')
