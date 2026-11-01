import json,pathlib
j=json.loads(pathlib.Path('work/eu_reference_model.json').read_text(encoding='utf-8'))
def walk(x,path=''):
 if isinstance(x,dict):
  for k,v in x.items():
   if any(t in k.lower() for t in ('api','url','product','endpoint','model','sku')): print(path+'/'+k,str(v)[:1200])
   if k not in ('translations','labels'):walk(v,path+'/'+k)
 elif isinstance(x,list):
  for i,v in enumerate(x):walk(v,path+'/'+str(i))
walk(j)
