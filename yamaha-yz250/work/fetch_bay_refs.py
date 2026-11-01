import json,pathlib,urllib.request,concurrent.futures
out=pathlib.Path('work/bay_refs');out.mkdir(exist_ok=True)
urls=[u for u in json.loads(pathlib.Path('work/us_reference_urls.json').read_text()) if '-10-YY-' in u]
urls.append('https://s1.cdn.autoevolution.com/images/moto_gallery/YAMAHAYZ250-2972_5.jpg')
def get(u):
 p=out/u.rsplit('/',1)[1];urllib.request.urlretrieve(u,p);return str(p)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
 for p in ex.map(get,urls):print(p)
