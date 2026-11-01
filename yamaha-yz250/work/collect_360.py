import json,pathlib,urllib.request,concurrent.futures,re
j=json.loads(pathlib.Path('work/eu_product.json').read_text(encoding='utf-8'));urls=[]
def walk(x):
 if isinstance(x,dict):
  for k,v in x.items():
   if k=='url' and isinstance(v,str) and ('360-Degrees' in v or '-Studio-' in v):urls.append(v)
   walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
walk(j);urls=list(dict.fromkeys(urls));root=pathlib.Path('outputs/YZ250_REFERENCE_LIBRARY')
def fetch(url):
 p=root/url.rsplit('/',1)[-1]
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=40).read())
 return {'url':url,'file':str(p),'source':'https://www.yamaha-motor.eu/is/en/motorcycles/competition/pdp/yz250-2026/'}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:entries=list(pool.map(fetch,urls))
old=json.loads((root/'sources.json').read_text(encoding='utf-8'));(root/'sources.json').write_text(json.dumps(old+entries,indent=2),encoding='utf-8')
print('Saved EU official views:',len(entries),'including 360:',sum('360-Degrees' in x['url'] for x in entries))
