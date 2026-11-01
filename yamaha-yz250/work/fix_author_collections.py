from pathlib import Path
p=Path('work/assemble_author_base.py');s=p.read_text(encoding='utf-8');marker='# Standardize feet-based author coordinates'
s=s.replace(marker,"""authorcoll=bpy.data.collections.new('YZ250_AUTHOR_ASSEMBLIES');bpy.context.scene.collection.children.link(authorcoll)
for o in list(bpy.data.objects):
    for col in list(o.users_collection):col.objects.unlink(o)
    authorcoll.objects.link(o);o.hide_viewport=False;o.hide_render=False;o.hide_set(False)
bpy.context.view_layer.update()
"""+marker)
p.write_text(s,encoding='utf-8')
