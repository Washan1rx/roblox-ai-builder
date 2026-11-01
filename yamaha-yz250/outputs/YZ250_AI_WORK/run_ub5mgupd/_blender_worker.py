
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
def camera():
    # Side view along Y, X horizontal, Z vertical
    bpy.ops.object.camera_add(location=(.75,-4.5,.75))
    cam=bpy.context.object;cam.name='YZ250_AI_RENDER_CAMERA';direction=Vector((.75,0,.7))-cam.location;cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.6;bpy.context.scene.camera=cam
try:
    if mode=='inspect':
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
