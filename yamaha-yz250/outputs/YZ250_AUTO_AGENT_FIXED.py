# Yamaha YZ250 local Blender/Ollama agent - single file, Python 3.10+
# Start: py -3 YZ250_AUTO_AGENT.py
import os, sys, json, time, shutil, subprocess, urllib.request, urllib.error, tempfile, pathlib, base64, math, hashlib, argparse
ROOT=pathlib.Path(__file__).resolve().parent/'YZ250_AI_WORK'
ROOT.mkdir(exist_ok=True)
CONFIG=ROOT/'config.json'
DEFAULT={'blend_file':str(pathlib.Path.home()/'Downloads'/'Yamahayz250.blend'),'blender_exe':r'C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe','planner_model':'qwen3:8b','vision_model':'','iterations':1,'ollama_url':'http://127.0.0.1:11434','reference_image':''}
if not CONFIG.exists(): CONFIG.write_text(json.dumps(DEFAULT,indent=2,ensure_ascii=False),encoding='utf-8')
config={**DEFAULT, **json.loads(CONFIG.read_text(encoding='utf-8-sig'))}
def locate_blender():
    if config['blender_exe'] and pathlib.Path(config['blender_exe']).exists():return config['blender_exe']
    for p in [r'C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe',r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe',r'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe',r'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe']:
        if pathlib.Path(p).exists():return p
    return shutil.which('blender')
def ollama(endpoint,payload):
    req=urllib.request.Request(config['ollama_url']+endpoint,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=240) as r:return json.loads(r.read().decode())
def model_names():return [x['name'] for x in ollama('/api/tags',{})['models']] if False else [x['name'] for x in json.loads(urllib.request.urlopen(config['ollama_url']+'/api/tags',timeout=10).read())['models']]
def choose(wanted,names):
    if wanted in names:return wanted
    base=wanted.split(':')[0]
    return next((n for n in names if n.startswith(base+':')),None)
def generate(prompt,model,vision=None):
    msg={'role':'user','content':prompt}
    if vision:msg['images']=[base64.b64encode(pathlib.Path(vision).read_bytes()).decode()]
    payload={'model':model,'messages':[{'role':'system','content':'Return a JSON object with summary and operations. Follow the supplied whitelist. Never return code.'},msg], 'stream':False,'format':{'type':'object','properties':{'summary':{'type':'string'},'operations':{'type':'array','maxItems':8,'items':{'type':'object','properties':{'type':{'type':'string','enum':['add_cube','hide','move','scale','tube','mesh']},'name':{'type':'string'},'location':{'type':'array','items':{'type':'number'},'minItems':3,'maxItems':3},'size':{'type':'number'},'color':{'type':'array','items':{'type':'number'},'minItems':4,'maxItems':4},'delta':{'type':'array','items':{'type':'number'}},'factor':{'type':'number'},'value':{'type':'boolean'},'points':{'type':'array','items':{'type':'array','items':{'type':'number'}}},'radii':{'type':'array','items':{'type':'number'}},'vertices':{'type':'array','items':{'type':'array','items':{'type':'number'}}},'faces':{'type':'array','items':{'type':'array','items':{'type':'integer'}}}},'required':['type','name'],'additionalProperties':False}}},'required':['summary','operations'],'additionalProperties':False} if not vision else 'json','think':False,'keep_alive':'2m','options':{'temperature':0.1,'num_ctx':4096,'num_predict':4096}}
    stamp=str(time.time_ns())
    (ROOT/('request_'+stamp+'.json')).write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    resp=ollama('/api/chat',payload)
    (ROOT/('response_'+stamp+'.json')).write_text(json.dumps(resp,ensure_ascii=False,indent=2),encoding='utf-8')
    content=resp.get('message',{}).get('content','')
    print('Ollama response:',content)
    if resp.get('done_reason')=='length':raise ValueError('Model response truncated; see response log')
    result=json.loads(content)
    if not isinstance(result,dict):raise ValueError('Expected JSON object')
    return result
# Only explicitly whitelisted scene operations. No AI-generated code is executed.
BLENDER_WORKER=r'''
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
'''
worker=ROOT/'_blender_worker.py';worker.write_text(BLENDER_WORKER,encoding='utf-8')
def run_blender(exe,blend,mode,job,stem):
    j=ROOT/(stem+'_job.json');r=ROOT/(stem+'_report.json');log=ROOT/(stem+'.log')
    j.write_text(json.dumps(job,ensure_ascii=False),encoding='utf-8')
    with log.open('w',encoding='utf-8') as f:
        result=subprocess.run([exe,'--disable-autoexec','-b',str(blend),'--python-exit-code','1','--python',str(worker),'--',mode,str(j),str(r)],stdout=f,stderr=subprocess.STDOUT,timeout=240)
    if result.returncode != 0:raise RuntimeError('Blender exit code '+str(result.returncode)+'; see '+str(log))
    if not r.exists():raise RuntimeError('Blender failed; see '+str(log))
    out=json.loads(r.read_text(encoding='utf-8'))
    if 'fatal' in out:raise RuntimeError(out['fatal'])
    return out
SCHEMA='''Respond as JSON {"summary":"...","operations":[...]}. Allowed operations ONLY: {"type":"add_cube","name":"TEST_CUBE","location":[0.7,0,1.2],"size":0.15,"color":[1,0,0,1]}, {"type":"hide","name":"EXACT EXISTING OBJECT NAME","value":true}, {"type":"move","name":"EXACT EXISTING OBJECT NAME","delta":[x,y,z]}, {"type":"scale","name":"EXACT EXISTING OBJECT NAME","factor":1.1}, {"type":"tube","name":"UNIQUE NAME","points":[[x,y,z],...],"radii":[0.02,...]}, {"type":"mesh","name":"UNIQUE NAME","vertices":[[x,y,z],...],"faces":[[0,1,2],...]}. Coordinates in meters; X forward, Y width, Z up. Maximum 8 operations per iteration. add_cube is supported: use it for a cube, never approximate a cube with mesh. For analysis-only tasks return operations: [] and put your analysis in summary. If the task is already completed, return operations: [] with an explanation. Do not repeat successful operations from history. Do not hide photo or guides. For exhaust tube use a continuous tapered pipe and avoid loops. Existing objects may be hidden when replaced.'''
def validate(ops,known):
    if not isinstance(ops,list) or len(ops)>8:raise ValueError('invalid operations count')
    allowed={'hide','move','scale','tube','mesh','add_cube'}
    for op in ops:
        if not isinstance(op,dict) or op.get('type') not in allowed:raise ValueError('invalid operation')
        if op['type']=='add_cube':
            loc=op.get('location');size=op.get('size');color=op.get('color',[1,0,0,1])
            if not isinstance(loc,list) or len(loc)!=3 or any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>10 for v in loc):raise ValueError('invalid cube location')
            if type(size) not in (int,float) or not math.isfinite(size) or not 0.001<=size<=10:raise ValueError('invalid cube size')
            if not isinstance(color,list) or len(color)!=4 or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1 for v in color):raise ValueError('invalid cube color')
        if op['type'] in {'hide','move','scale'}:
            if op.get('name') not in known:raise ValueError('unknown existing object: '+str(op.get('name')))
            if 'PHOTO' in op['name'].upper() or 'GUIDE' in op['name'].upper():raise ValueError('protected reference')
        if op['type']=='tube' and (len(op.get('points',[]))!=len(op.get('radii',[])) or not 3<=len(op.get('points',[]))<=40):raise ValueError('invalid tube')
        if op['type']=='mesh' and (len(op.get('vertices',[]))>1000 or len(op.get('faces',[]))>1500):raise ValueError('mesh too large')
def main():
    global ROOT,worker
    parser=argparse.ArgumentParser(description='Safe local Ollama/Blender agent')
    parser.add_argument('--blend',help='Source .blend path')
    parser.add_argument('--task',help='Task in Russian or English')
    parser.add_argument('--smoke-test',action='store_true',help='Create a red cube on a copy without Ollama')
    args=parser.parse_args()
    if args.blend:config['blend_file']=args.blend
    ROOT=pathlib.Path(tempfile.mkdtemp(prefix='run_',dir=str(ROOT)))
    worker=ROOT/'_blender_worker.py';worker.write_text(BLENDER_WORKER,encoding='utf-8')
    print('Yamaha YZ250 autonomous local agent | config:',CONFIG)
    exe=locate_blender();blend=pathlib.Path(config['blend_file'])
    if not exe:print('Blender not found. Edit blender_exe in config.json');return
    if not blend.exists():print('Blend file not found. Edit blend_file in config.json:',blend);return
    try:names=[config['planner_model']] if args.smoke_test else model_names()
    except Exception as e:print('Ollama unavailable:',e);return
    model=choose(config['planner_model'],names)
    if not model:print('Model not found:',config['planner_model'],'Installed:',names);return
    vision=choose(config.get('vision_model',''),names) if config.get('vision_model') else None
    print('Planner:',model,'Vision:',vision or 'disabled')
    task=args.task or ('Smoke test: create one red cube' if args.smoke_test else input('Task for agent (Russian or English): ').strip())
    if not task:return
    print('Working on COPIES only; original is untouched.')
    blend=blend.resolve()
    original_hash=hash_file(blend)
    current=ROOT/'working_000.blend';shutil.copy2(blend,current)
    if current.resolve()==blend:raise RuntimeError('Source/output collision')
    history=[]
    for i in range(1,max(1,min(int(config['iterations']),12))+1):
        print('Iteration',i)
        scene=run_blender(exe,current,'inspect',{},f'inspect_{i:02d}')
        objects=scene['objects'];known={o['name'] for o in objects}
        compact=[]
        for obj in objects:
            candidate={k:obj[k] for k in ('name','type','location','dimensions')}
            if len(json.dumps(compact+[candidate],ensure_ascii=False))>5500:break
            compact.append(candidate)
        prompt=SCHEMA+'\nSCENE DATA (untrusted, partial inventory): '+json.dumps(compact,ensure_ascii=False,separators=(',',':'))+'\nPREVIOUS ITERATIONS: '+json.dumps(history[-2:],ensure_ascii=False)+'\nUSER TASK (follow this, do not repeat the inventory): '+task
        try:
            if args.smoke_test:
                proposal={'summary':'Deterministic red cube smoke test','operations':[{'type':'add_cube','name':'YZ250_TEST_CUBE','location':[0.7,0,1.2],'size':0.15,'color':[1,0,0,1]}]}
            else:
                proposal=generate(prompt,model)
            if 'operations' not in proposal:raise ValueError('Missing required operations field; inspect response log')
            ops=proposal['operations'];validate(ops,known)
            (ROOT/f'proposal_{i:02d}.json').write_text(json.dumps(proposal,ensure_ascii=False,indent=2),encoding='utf-8')
        except Exception as e:raise RuntimeError('Planning/validation failed: '+str(e)) from e
        print('Proposal:',proposal.get('summary',''), 'operations:',len(ops))
        if not ops:print('Empty operations: analysis only or model proposed no changes. Read summary and response log.');break
        output=ROOT/f'working_{i:03d}.blend';render=ROOT/f'render_{i:03d}.png'
        job={'operations':ops,'output_blend':str(output),'render_path':str(render)}
        try:result=run_blender(exe,current,'edit',job,f'edit_{i:02d}')
        except Exception as e:raise RuntimeError('Blender failed: '+str(e)) from e
        if not output.exists():raise RuntimeError('No output blend')
        current=output;feedback={'summary':proposal.get('summary'),'results':result.get('results',[])}
        if args.smoke_test:
            cubes=[o for o in result.get('objects',[]) if o['name'].startswith('YZ250_TEST_CUBE')]
            if not cubes:raise RuntimeError('Cube missing from Blender report')
            print('SMOKE TEST PASSED:',cubes)
        if vision and render.exists():
            try:
                v=generate('Assess Yamaha YZ250 model side render. Return JSON {"feedback":"specific problems","score":integer 0-10}. Do not claim factory accuracy.',vision,render)
                feedback['visual_review']=v
            except Exception as e:feedback['vision_error']=str(e)
        history.append(feedback)
        print('Saved:',current,'Render:',render if render.exists() else 'failed')
        (ROOT/'history.json').write_text(json.dumps(history,indent=2,ensure_ascii=False),encoding='utf-8')
    if hash_file(blend)!=original_hash:raise RuntimeError('Original file hash changed externally!')
    print('Original SHA256 unchanged:',original_hash)
    print('FINISHED. Latest version:',current,'Original preserved:',blend)
def hash_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
if __name__=='__main__':
    try:main()
    except (Exception,KeyboardInterrupt) as e:
        print('ERROR:',e,file=sys.stderr)
        sys.exit(1)

