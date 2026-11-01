import importlib.util,pathlib,tempfile,copy
p=pathlib.Path('outputs/YZ250_CHAT_CONTROL.py');compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
sp=importlib.util.spec_from_file_location('control',p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
f=pathlib.Path(tempfile.mkdtemp(prefix='gate_test_',dir='work')).resolve();m.CONTROL=f
source=f/'source.blend';source.write_bytes(b'gate validation fixture')
folder=f/'proposal';folder.mkdir();snapshot=folder/'input.blend';snapshot.write_bytes(source.read_bytes())
payload={'source':str(source),'snapshot':str(snapshot),'source_sha256':m.agent.hash_file(source),'task':'test','focus':'test','proposal':{'summary':'test','operations':[]}}
plan={'payload':payload,'approval_id':m.digest(payload),'status':'pending'};file=folder/'plan.json';m.dump(file,plan)
m.check_plan(file,plan['approval_id'])
def rejected(action):
    try:action()
    except ValueError:return
    raise AssertionError('Expected rejection')
rejected(lambda:m.check_plan(file,'incorrect'))
changed=copy.deepcopy(plan);changed['payload']['task']='changed after review';m.dump(file,changed)
rejected(lambda:m.check_plan(file,plan['approval_id']))
m.dump(file,plan);snapshot.write_bytes(b'changed snapshot');rejected(lambda:m.check_plan(file,plan['approval_id']))
snapshot.write_bytes(source.read_bytes());source.write_bytes(b'changed source');rejected(lambda:m.check_plan(file,plan['approval_id']))
source.write_bytes(snapshot.read_bytes());plan['status']='applied';m.dump(file,plan);rejected(lambda:m.check_plan(file,plan['approval_id']))
print('PASS syntax; exact plan accepted; wrong approval, altered plan, altered snapshot/source, replay rejected')
try:
    print('Local Ollama models:',m.agent.model_names())
except Exception as error:
    print('Local Ollama connection unavailable:',error)
