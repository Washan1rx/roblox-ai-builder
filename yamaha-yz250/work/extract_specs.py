import pathlib,json
j=json.loads(pathlib.Path('work/eu_product.json').read_text(encoding='utf-8'))
a=next(a['value'] for a in j['variants'][0]['attributes'] if a['name']=='techSpecifications')
def walk(x):
 if isinstance(x,dict):
  if 'en-GB' in x:print(x['en-GB'])
  else:
   for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
walk(a)
