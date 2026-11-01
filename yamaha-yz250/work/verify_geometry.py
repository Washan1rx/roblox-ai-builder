from pathlib import Path
p=Path('outputs/YZ250_AUTO_AGENT_GEOMETRY.py');s=p.read_text(encoding='utf-8')
s=s.replace("        lines.extend(['',o['name']+' — границы XYZ: '+json.dumps(o['bounds_world_m']), ''])", "    lines+=['', '## Границы объектов в мировых координатах', '']\n    for o in audit['geometry']:lines.append('- '+o['name']+': '+json.dumps(o['bounds_world_m']))")
s=s.replace("MEASURED GEOMETRY (not a collision or accuracy test)","MEASURED GEOMETRY (partial list; not a collision or accuracy test)")
p.write_text(s,encoding='utf-8')
import ast
tr=ast.parse(s);compile(s,str(p),'exec');w=next(n.value.value for n in tr.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BLENDER_WORKER' for t in n.targets));compile(w,'worker','exec')
import importlib.util,json
sp=importlib.util.spec_from_file_location('geo',p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
r=p.parent/'YZ250_AI_WORK'/'run_jfx0k480';audit=json.loads((r/'geometry_report.json').read_text(encoding='utf-8'));m.write_audit(audit,r/'GEOMETRY_REPORT_RU.md')
meshes=json.loads(Path(audit['mesh_export']).read_text(encoding='utf-8'))
for item in audit['geometry']:
    mesh=meshes[item['name']];assert item['vertices']==len(mesh['vertices_world_m']);assert item['faces']==len(mesh['faces'])
    assert all(0<=i<len(mesh['vertices_world_m']) for f in mesh['faces'] for i in f)
assert len(audit['views'])==4 and all(Path(v).stat().st_size>1000 for v in audit['views'])
print('PASS: syntax, exported mesh counts/indices, four rendered views, report')
