"""Chat-controlled plan/review/apply wrapper. Uses sibling geometry agent."""
import argparse, hashlib, importlib.util, json, pathlib, shutil, sys, tempfile
BASE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('yz_geometry',BASE/'YZ250_AUTO_AGENT_GEOMETRY.py')
agent=importlib.util.module_from_spec(spec);spec.loader.exec_module(agent)
CONTROL=BASE/'YZ250_CHAT_CONTROL';CONTROL.mkdir(exist_ok=True)

def dump(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')

def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,allow_nan=False).encode('utf-8')).hexdigest()

def setup(folder):
    agent.ROOT=folder;agent.worker=folder/'_blender_worker.py'
    agent.worker.write_text(agent.BLENDER_WORKER,encoding='utf-8')

def prepare(source,task,focus):
    source=source.resolve(strict=True)
    if source.suffix.lower()!='.blend':raise ValueError('Expected .blend file')
    before=agent.hash_file(source)
    folder=pathlib.Path(tempfile.mkdtemp(prefix='proposal_',dir=CONTROL))
    setup(folder)
    snapshot=folder/'input.blend';shutil.copy2(source,snapshot)
    if agent.hash_file(snapshot)!=before:raise RuntimeError('Source changed while copying')
    exe=agent.locate_blender()
    if not exe:raise RuntimeError('Blender not found')
    scene=agent.run_blender(exe,snapshot,'inspect',{},'inspect')
    measured=agent.run_blender(exe,snapshot,'geometry',{'focus':focus},'before')
    agent.write_audit(measured,folder/'BEFORE_RU.md')
    names={o['name'] for o in scene['objects']}
    relevant=[o for o in scene['objects'] if o['name']==focus or o['name'] in task or any(w in o['name'].lower() for w in ('exhaust','silencer','expansion','joint'))]
    relevant.sort(key=lambda o:(o['name'] not in task,o['name']!=focus,o['name']))
    compact=[{k:o[k] for k in ('name','location','dimensions','hidden')} for o in relevant][:12]
    prompt=agent.SCHEMA+'\nPartial scene inventory: '+json.dumps(compact,ensure_ascii=False,separators=(',',':'))+'\nMeasured focused geometry: '+json.dumps([o for o in measured['geometry'] if o['name']==focus],separators=(',',':'))+'\nTASK: '+task
    model=agent.choose(agent.config['planner_model'],agent.model_names())
    if not model:raise RuntimeError('Configured Ollama model not installed')
    proposal=agent.generate(prompt,model)
    if not isinstance(proposal.get('operations'),list):raise ValueError('Missing operations list')
    agent.validate(proposal['operations'],names)
    payload={'source':str(source),'snapshot':str(snapshot),'source_sha256':before,'task':task,'focus':focus,'proposal':proposal}
    plan={'payload':payload,'approval_id':digest(payload),'status':'pending'}
    dump(folder/'plan.json',plan)
    if agent.hash_file(source)!=before:raise RuntimeError('Source changed during planning; do not approve')
    print(json.dumps(plan,ensure_ascii=False,indent=2))
    print('PLAN ONLY. No scene edits executed. Review:',folder/'plan.json')
    return folder/'plan.json'

def check_plan(path,approval):
    path=path.resolve(strict=True)
    if not path.is_relative_to(CONTROL.resolve()):raise ValueError('Plan must be in YZ250_CHAT_CONTROL')
    plan=json.loads(path.read_text(encoding='utf-8'))
    payload=plan['payload']
    if plan['status']!='pending':raise ValueError('Plan is not pending; replay refused')
    actual=digest(payload)
    if approval!=actual or plan['approval_id']!=actual:raise ValueError('Approval does not match exact saved plan')
    snapshot=pathlib.Path(payload['snapshot']).resolve(strict=True)
    if snapshot.parent!=path.parent or snapshot.name!='input.blend':raise ValueError('Invalid snapshot path')
    if agent.hash_file(snapshot)!=payload['source_sha256']:raise ValueError('Snapshot changed; prepare a new plan')
    if agent.hash_file(pathlib.Path(payload['source']))!=payload['source_sha256']:raise ValueError('Source changed since review; prepare a new plan')
    return plan,snapshot

def apply_saved(path,approval):
    path=path.resolve();plan,snapshot=check_plan(path,approval)
    setup(path.parent);payload=plan['payload'];exe=agent.locate_blender()
    scene=agent.run_blender(exe,snapshot,'inspect',{},'preapply')
    operations=payload['proposal']['operations'];agent.validate(operations,{o['name'] for o in scene['objects']})
    if not operations:raise ValueError('Analysis-only plan: no changes to apply')
    output=path.parent/'approved_result.blend'
    if output.exists():raise ValueError('Output already exists; overwrite refused')
    plan['status']='applying';dump(path,plan)
    try:
        result=agent.run_blender(exe,snapshot,'edit',{'operations':operations,'output_blend':str(output),'render_path':str(path.parent/'result.png')},'apply')
        if not output.exists():raise RuntimeError('No saved result')
        if any(not r.get('ok',False) for r in result.get('results',[]) if 'render_error' not in r):raise RuntimeError('Operation failure')
        reopened=agent.run_blender(exe,output,'inspect',{},'reopen')
        audit=agent.run_blender(exe,output,'geometry',{'focus':payload['focus']},'after')
        agent.write_audit(audit,path.parent/'AFTER_RU.md')
        plan['status']='applied';plan['result']=str(output);plan['result_sha256']=agent.hash_file(output)
        dump(path,plan)
        dump(CONTROL/'latest_result.json',{'blend':str(output),'sha256':plan['result_sha256'],'plan':str(path)})
        print('Saved and reopened:',output)
    except Exception:
        plan['status']='failed';dump(path,plan);raise
    finally:
        if agent.hash_file(pathlib.Path(payload['source']))!=payload['source_sha256']:raise RuntimeError('Source hash changed externally')

def main():
    parser=argparse.ArgumentParser(description='Prepare a reviewable Ollama plan, then apply the exact approved plan')
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--plan',help='Task to send to Ollama; does not edit the scene')
    group.add_argument('--apply',type=pathlib.Path,help='Previously reviewed plan.json')
    parser.add_argument('--source',type=pathlib.Path)
    parser.add_argument('--focus',default='S12_EXPANSION_CHAMBER_COMPACT')
    parser.add_argument('--confirm',help='Exact approval_id; supplied only after user confirms in chat')
    args=parser.parse_args()
    if args.plan:
        if not args.source:parser.error('--plan requires --source')
        prepare(args.source,args.plan,args.focus)
    else:
        if not args.confirm:parser.error('--apply requires --confirm')
        apply_saved(args.apply,args.confirm)
if __name__=='__main__':
    try:main()
    except (Exception,KeyboardInterrupt) as error:
        print('ERROR:',error,file=sys.stderr);sys.exit(1)
