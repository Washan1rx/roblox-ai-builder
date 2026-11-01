from pathlib import Path
p=Path('outputs/YZ250_AUTO_AGENT_FIXED.py');s=p.read_text(encoding='utf-8')
s=s.replace("'YZ250_AI_WORK'", "'YZ250_AI_WORK'",1)
insert=r'''
def geometry_report():
    from pathlib import Path
    focus=job.get('focus','S12_EXPANSION_CHAMBER_COMPACT')
    targets=[o for o in bpy.data.objects if o.name==focus]
    if not targets:raise ValueError('Focus object not found: '+focus)
    context=[o for o in bpy.data.objects if o.type in {'MESH','CURVE'} and not o.hide_get() and not o.hide_viewport and any(t in o.name.lower() for t in ('exhaust','silencer','expansion','cylinder','engine','joint'))]
    selected=list(dict.fromkeys(targets+context))
    deps=bpy.context.evaluated_depsgraph_get()
    full={};summaries=[];samples={}
    def xyz(v):return [round(float(x),6) for x in v]
    for o in selected:
        ev=o.evaluated_get(deps);mesh=ev.to_mesh()
        try:
            if not mesh or not mesh.vertices:continue
            coords=[xyz(ev.matrix_world@v.co) for v in mesh.vertices]
            faces=[list(f.vertices) for f in mesh.polygons]
            edges=[list(e.vertices) for e in mesh.edges]
            uses={tuple(sorted(e)):0 for e in edges}
            for f in faces:
                for a,b in zip(f,f[1:]+f[:1]):
                    key=tuple(sorted((a,b)));uses[key]=uses.get(key,0)+1
            adjacency=[[] for _ in coords]
            for a,b in edges:adjacency[a].append(b);adjacency[b].append(a)
            seen=set();components=0
            for seed in range(len(coords)):
                if seed in seen:continue
                components+=1;stack=[seed];seen.add(seed)
                while stack:
                    for other in adjacency[stack.pop()]:
                        if other not in seen:seen.add(other);stack.append(other)
            lo=[min(v[k] for v in coords) for k in range(3)];hi=[max(v[k] for v in coords) for k in range(3)]
            # Deterministic, capped samples; distances are estimates, not collision tests.
            stride=max(1,math.ceil(len(coords)/400))
            sample=coords[::stride];samples[o.name]=sample
            summary={'name':o.name,'vertices':len(coords),'faces':len(faces),'components':components,'boundary_edges':sum(v==1 for v in uses.values()),'nonmanifold_edges':sum(v!=2 for v in uses.values()),'bounds_world_m':[lo,hi],'surface_area_m2':round(sum((ev.matrix_world.to_3x3()@(mesh.vertices[t.vertices[1]].co-mesh.vertices[t.vertices[0]].co)).cross(ev.matrix_world.to_3x3()@(mesh.vertices[t.vertices[2]].co-mesh.vertices[t.vertices[0]].co)).length*.5 for t in []) ,6)}
            summary.pop('surface_area_m2')
            summaries.append(summary)
            full[o.name]={'vertices_world_m':coords,'edges':edges,'faces':faces}
        finally:ev.to_mesh_clear()
    export=Path(reportpath).with_name(Path(reportpath).stem+'_meshes.json')
    export.write_text(json.dumps(full,ensure_ascii=False),encoding='utf-8')
    distances=[]
    base=samples.get(focus,[])
    for name,pts in samples.items():
        if name==focus or not base or not pts:continue
        dist=math.sqrt(min(sum((a[k]-b[k])**2 for k in range(3)) for a in base for b in pts))
        distances.append({'other':name,'sampled_surface_distance_m':round(dist,5)})
    views=[]
    target=next((x for x in summaries if x['name']==focus),None)
    if target:
        lo,hi=target['bounds_world_m'];center=Vector([(a+b)*.5 for a,b in zip(lo,hi)])
        span=max(max(b-a for a,b in zip(lo,hi)),.1)*1.8
        # Temporary display changes only. No .blend is saved in geometry mode.
        for o in bpy.data.objects:
            if o.type in {'MESH','CURVE','EMPTY','FONT','SURFACE','META','VOLUME','POINTCLOUD'}:
                o.hide_render=o not in selected
        for o in selected:
            o.hide_set(False);o.hide_viewport=False;o.hide_render=False
            o.color=(1,.35,.06,1) if o.name==focus else (.38,.42,.47,1)
        sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH'
        sc.display.shading.light='STUDIO';sc.display.shading.color_type='OBJECT'
        sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True
        sc.display.shading.background_type='WORLD';sc.world=bpy.data.worlds.new('AI_Audit_World');sc.world.color=(.16,.16,.16)
        sc.render.resolution_x=900;sc.render.resolution_y=900;sc.render.resolution_percentage=100
        sc.render.image_settings.file_format='PNG';sc.render.use_compositing=False;sc.render.use_sequencer=False
        bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=span
        for label,direction in [('side',(0,-1,0)),('front',(1,0,0)),('top',(0,0,1)),('perspective',(1,-1,.65))]:
            cam.location=center+Vector(direction).normalized()*max(span*4,3)
            cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
            path=Path(reportpath).with_name(Path(reportpath).stem+'_'+label+'.png')
            sc.render.filepath=str(path);bpy.ops.render.render(write_still=True);views.append(str(path))
    return {'focus':focus,'geometry':summaries,'sampled_distances':distances,'mesh_export':str(export),'views':views,'limitations':'Evaluated world-space mesh. Distances use at most 400 sampled vertices per object: upper estimates of vertex distance, NOT proof of attachment or lack of intersections. Bounds overlap is not a collision test. No reference-photo accuracy claim.'}
'''
s=s.replace('def camera():',insert+'\ndef camera():')
s=s.replace("    if mode=='inspect':\n        result={'objects':report(),'version':bpy.app.version_string}","    if mode=='geometry':\n        result=geometry_report()\n    elif mode=='inspect':\n        result={'objects':report(),'version':bpy.app.version_string}")
s=s.replace("    parser.add_argument('--smoke-test'", "    parser.add_argument('--geometry-only',action='store_true',help='Export evaluated geometry and four views without Ollama or scene edits')\n    parser.add_argument('--focus',default='S12_EXPANSION_CHAMBER_COMPACT',help='Exact mesh or curve name for geometry audit')\n    parser.add_argument('--smoke-test'")
s=s.replace("    try:names=[config['planner_model']] if args.smoke_test else model_names()", """    if args.geometry_only:
        blend=blend.resolve();before=hash_file(blend)
        current=ROOT/'working_000.blend';shutil.copy2(blend,current)
        try:
            audit=run_blender(exe,current,'geometry',{'focus':args.focus},'geometry')
            write_audit(audit,ROOT/'GEOMETRY_REPORT_RU.md')
            print('Geometry report:',ROOT/'GEOMETRY_REPORT_RU.md')
            print('Mesh export:',audit['mesh_export'])
            print('Views:',*audit['views'],sep='\\n')
        finally:
            if hash_file(blend)!=before:raise RuntimeError('Source hash changed externally')
            print('Source SHA256 unchanged:',before)
        return
    try:names=[config['planner_model']] if args.smoke_test else model_names()""")
s=s.replace("        current=output;feedback=", """        audit=run_blender(exe,output,'geometry',{'focus':args.focus},f'geometry_{i:02d}') if any(o['name']==args.focus for o in result.get('objects',[])) else None
        if audit:write_audit(audit,ROOT/f'GEOMETRY_{i:02d}_RU.md')
        current=output;feedback=""")
# Optional focused read before planning; strict budget, no raw mesh in LLM context.
s=s.replace("    parser.add_argument('--geometry-only'", "    parser.add_argument('--with-geometry',action='store_true',help='Include focused geometry measurements in planner context')\n    parser.add_argument('--geometry-only'")
s=s.replace("        compact=[]", """        geometry_context=''
        if args.with_geometry:
            audit=run_blender(exe,current,'geometry',{'focus':args.focus},f'before_{i:02d}')
            write_audit(audit,ROOT/f'BEFORE_{i:02d}_RU.md')
            geometry_context='\\nMEASURED GEOMETRY (not a collision or accuracy test): '+json.dumps({'focus':audit['focus'],'geometry':audit['geometry'][:4],'sampled_distances':audit['sampled_distances'][:4]},ensure_ascii=False,separators=(',',':'))
        compact=[]""")
s=s.replace("if len(json.dumps(compact+[candidate],ensure_ascii=False))>5500", "if len(json.dumps(compact+[candidate],ensure_ascii=False))>(2800 if args.with_geometry else 5500)")
s=s.replace("prompt=SCHEMA+'\\nSCENE DATA", "prompt=SCHEMA+geometry_context+'\\nSCENE DATA")
s=s.replace("def hash_file(path):",'''def write_audit(audit,path):
    lines=['# Проверка геометрии выхлопа', '', 'Главный объект: '+audit['focus'], '', 'Координаты и размеры ниже — в мировом пространстве Blender (метры при масштабе проекта 1 BU = 1 м).', '', '| Объект | Вершины | Грани | Компоненты | Открытые рёбра | Немногообразные рёбра |', '|---|---:|---:|---:|---:|---:|']
    for o in audit['geometry']:
        lines.append('| '+o['name']+' | '+' | '.join(str(o[k]) for k in ('vertices','faces','components','boundary_edges','nonmanifold_edges'))+' |')
        lines.extend(['',o['name']+' — границы XYZ: '+json.dumps(o['bounds_world_m']), ''])
    lines+=['', '## Приближённые расстояния от главного объекта', '', 'Это расстояния между выборками вершин (до 400 на объект), а не проверка пересечений или герметичности соединений. Нулевое расстояние не доказывает правильность стыка; положительное не доказывает зазор поверхностей.', '']
    for d in audit['sampled_distances']:lines.append('- '+d['other']+': '+str(d['sampled_surface_distance_m'])+' м')
    lines+=['', '## Ракурсы', '', 'Оранжевый — главный объект, серый — видимые детали двигателя и выхлопа. Фотоплоскости и прочие объекты исключены только из этих снимков. Файл проекта не изменён.', '']
    for view in audit['views']:lines.append('!['+pathlib.Path(view).stem+']('+pathlib.Path(view).name+')')
    lines+=['', 'Полная вычисленная сетка (после модификаторов): '+audit['mesh_export'], '', 'Много компонентов или открытые рёбра сами по себе не доказывают дефект: объект может содержать отдельные детали или открытые концы трубы. Соответствие реальному Yamaha по этим данным не установлено.']
    path.write_text('\\n'.join(lines),encoding='utf-8')

def hash_file(path):''')
# Remove an unused temporary expression before publishing.
s=s.replace(",'surface_area_m2':round(sum((ev.matrix_world.to_3x3()@(mesh.vertices[t.vertices[1]].co-mesh.vertices[t.vertices[0]].co)).cross(ev.matrix_world.to_3x3()@(mesh.vertices[t.vertices[2]].co-mesh.vertices[t.vertices[0]].co)).length*.5 for t in []) ,6)", "")
s=s.replace("            summary.pop('surface_area_m2')\n",'')
Path('outputs/YZ250_AUTO_AGENT_GEOMETRY.py').write_text(s,encoding='utf-8')
import ast
asttree=ast.parse(s);w=next(n.value.value for n in asttree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BLENDER_WORKER' for t in n.targets));compile(w,'worker','exec');print('Host and worker syntax OK')
