
import bpy,sys,json,math,traceback
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
mode,jobpath,reportpath=args[:3]
job=json.load(open(jobpath,encoding='utf-8'))
def report():
    arr=[]
    for o in bpy.data.objects:
        if o.type not in {'MESH','CURVE','EMPTY'}:continue
        arr.append({'name':o.name,'type':o.type,'location':[round(float(v),4) for v in o.matrix_world.translation],'dimensions':[round(float(v),4) for v in o.dimensions],'hidden':bool(o.hide_viewport or o.hide_get()),'collections':[c.name for c in o.users_collection]})
    return arr[:500]
def coll():
    c=bpy.data.collections.get('YZ250_AI_GENERATED')
    if not c:
        c=bpy.data.collections.new('YZ250_AI_GENERATED');bpy.context.scene.collection.children.link(c)
    return c
def vec(p):
    if not isinstance(p,list) or len(p)!=3 or any(type(x) not in (int,float) or not math.isfinite(x) or abs(x)>10 for x in p):raise ValueError('bad point')
    return Vector(p)
def apply(op):
    typ=op['type']; name=op.get('name','')
    if typ in ('hide','move','scale'):
        o=bpy.data.objects.get(name)
        if not o:raise ValueError('object not found: '+name)
        if typ=='hide':o.hide_set(bool(op.get('value',True)));o.hide_render=bool(op.get('value',True))
        elif typ=='move':o.location+=vec(op['delta'])
        elif typ=='scale':
            s=op['factor'];assert isinstance(s,(int,float)) and 0.5<=s<=2;o.scale*=s
    elif typ=='add_cube':
        bpy.ops.mesh.primitive_cube_add(size=op['size'],location=vec(op['location']))
        o=bpy.context.object;o.name=name or 'AI_Cube'
        for c in list(o.users_collection):c.objects.unlink(o)
        coll().objects.link(o)
        m=bpy.data.materials.new(o.name+'_Material');m.diffuse_color=tuple(op.get('color',[1,0,0,1]));o.data.materials.append(m)
    elif typ=='tube':
        pts=op['points'];radii=op['radii']
        if not 3<=len(pts)<=40 or len(pts)!=len(radii):raise ValueError('bad tube size')
        if any(not isinstance(r,(int,float)) or not 0.003<=r<=0.16 for r in radii):raise ValueError('bad radius')
        c=bpy.data.curves.new(name or 'AI_Tube','CURVE');c.dimensions='3D';c.resolution_u=16
        s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
        for b,p,r in zip(s.bezier_points,pts,radii):b.co=vec(p);b.handle_left_type='AUTO';b.handle_right_type='AUTO';b.radius=r/0.01
        c.bevel_depth=.01;c.bevel_resolution=4
        o=bpy.data.objects.new(name or 'AI_Tube',c);coll().objects.link(o)
    elif typ=='mesh':
        verts=op['vertices'];faces=op['faces']
        if not 3<=len(verts)<=1000 or not 1<=len(faces)<=1500:raise ValueError('bad mesh size')
        vs=[list(vec(v)) for v in verts]
        for f in faces:
            if not 3<=len(f)<=12 or any(not isinstance(i,int) or i<0 or i>=len(vs) for i in f):raise ValueError('bad face')
        m=bpy.data.meshes.new(name or 'AI_Mesh');m.from_pydata(vs,[],faces);m.update()
        o=bpy.data.objects.new(name or 'AI_Mesh',m);coll().objects.link(o)
    else:raise ValueError('not allowed: '+str(typ))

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
            summary={'name':o.name,'vertices':len(coords),'faces':len(faces),'components':components,'boundary_edges':sum(v==1 for v in uses.values()),'nonmanifold_edges':sum(v!=2 for v in uses.values()),'bounds_world_m':[lo,hi]}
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

def camera():
    # Side view along Y, X horizontal, Z vertical
    bpy.ops.object.camera_add(location=(.75,-4.5,.75))
    cam=bpy.context.object;cam.name='YZ250_AI_RENDER_CAMERA';direction=Vector((.75,0,.7))-cam.location;cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.6;bpy.context.scene.camera=cam
try:
    if mode=='geometry':
        result=geometry_report()
    elif mode=='inspect':
        result={'objects':report(),'version':bpy.app.version_string}
    else:
        results=[]
        for op in job['operations']:
            try:apply(op);results.append({'name':op.get('name'),'ok':True})
            except Exception as e:raise RuntimeError('Operation failed: '+str(op)+': '+str(e))
        bpy.ops.wm.save_as_mainfile(filepath=job['output_blend'])
        result={'results':results,'objects':report()}
        camera();sc=bpy.context.scene;sc.render.engine=next(e for e in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE','BLENDER_WORKBENCH') if e in {v.identifier for v in sc.render.bl_rna.properties['engine'].enum_items});sc.render.resolution_x=1000;sc.render.resolution_y=650;sc.render.resolution_percentage=100
        sc.render.image_settings.file_format='PNG';sc.render.filepath=job['render_path'];sc.world.color=(.14,.14,.14)
        try:bpy.ops.render.render(write_still=True)
        except Exception as e:results.append({'render_error':str(e)})
        result={'results':results,'objects':report()}
    with open(reportpath,'w',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False)
except Exception:
    with open(reportpath,'w',encoding='utf-8') as f:json.dump({'fatal':traceback.format_exc()},f)
    raise
