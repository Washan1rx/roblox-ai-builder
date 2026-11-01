import json,pathlib
j=json.loads(pathlib.Path('work/eu_product.json').read_text(encoding='utf-8'))
def walk(x,path=''):
 if isinstance(x,dict):
  for k,v in x.items():
   if k.lower() in ('url','uri','src') and isinstance(v,str) and ('360' in v or 'Studio' in v or 'studio' in v):print(v)
   if k in ('name','value') and isinstance(v,str) and any(t in v.lower() for t in ('wheelbase','seat height','overall length','width','height','liquid','cool','360','1485','1,485','975','48 mm')):print(path,k,v)
   walk(v,path+'/'+k)
 elif isinstance(x,list):
  for i,v in enumerate(x):walk(v,path+'/'+str(i))
walk(j)
