import json,pathlib,urllib.request,concurrent.futures
j=json.loads(pathlib.Path('work/eu_reference_model.json').read_text(encoding='utf-8'))
data=urllib.request.urlopen(j['hyperdriveEndpoint'],timeout=40).read().decode('utf-8');pathlib.Path('work/eu_product.json').write_text(data,encoding='utf-8');print('Official product data fetched:',len(data))
refs=[x for x in json.loads(pathlib.Path('work/us_reference_urls.json').read_text()) if '/2026-26-yz250/' in x and 'RGB' in x]
root=pathlib.Path('outputs/YZ250_REFERENCE_LIBRARY');root.mkdir(exist_ok=True)
def fetch(url):
    p=root/url.rsplit('/',1)[-1];p.write_bytes(urllib.request.urlopen(url,timeout=40).read());return {'url':url,'file':str(p),'source':'https://yamahamotorsports.com/models/26-yz250/gallery'}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:entries=list(pool.map(fetch,refs))
(root/'sources.json').write_text(json.dumps(entries,indent=2),encoding='utf-8');print('Studio references saved:',len(entries))
