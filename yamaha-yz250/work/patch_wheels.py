from pathlib import Path
p=Path('work/build_wheels.py');s=p.read_text(encoding='utf-8-sig').replace("bs=m.node_tree.nodes.get('Principled BSDF');", "bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) or m.node_tree.nodes.new('ShaderNodeBsdfPrincipled');")
s=s.replace('assert len(collection.objects)==22','assert len(collection.objects)==22')
p.write_text(s,encoding='utf-8')
