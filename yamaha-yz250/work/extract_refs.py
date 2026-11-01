import re,pathlib,json,urllib.request
s=pathlib.Path('work/ref_page_1.html').read_text(encoding='utf-8')
links=list(dict.fromkeys(re.findall(r'https://[^"\x27<>\s]+/1200px/[^"\x27<>\s]+',s)))
pathlib.Path('work/us_reference_urls.json').write_text(json.dumps(links),encoding='utf-8')
print('\n'.join(links))
url='https://www.yamaha-motor.eu/is/en/motorcycles/competition/pdp/yz250-2026.model.json'
try:
    data=urllib.request.urlopen(url,timeout=40).read().decode('utf-8');pathlib.Path('work/eu_reference_model.json').write_text(data,encoding='utf-8');print('EU model bytes:',len(data))
except Exception as e:print('EU model:',e)
