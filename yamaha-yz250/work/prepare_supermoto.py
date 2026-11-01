import ast,pathlib
src=ast.parse(pathlib.Path('work/high_detail.py').read_text(encoding='utf-8'))
names={'material','obj','revolve','ring','cylinders_mesh','box','curve','hide','text_on_plane','oriented_ring','socket_bolt'}
helpers='\n\n'.join(ast.unparse(n) for n in src.body if isinstance(n,ast.FunctionDef) and n.name in names)
head=r'''import bpy,math,pathlib,json,hashlib,bmesh
from mathutils import Vector,Matrix
OUT=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_SUPERMOTO_06');OUT.mkdir(exist_ok=True)
SOURCE=pathlib.Path(bpy.data.filepath);sourcehash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
collection=bpy.data.collections.new('YZ250_SUPERMOTO_06');bpy.context.scene.collection.children.link(collection)
'''
pathlib.Path('work/build_supermoto.py').write_text(head+helpers+'\n',encoding='utf-8')
