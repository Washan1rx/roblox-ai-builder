import urllib.request,re,pathlib,json
urls=['https://www.yamaha-motor.eu/is/en/motorcycles/competition/pdp/yz250-2026/','https://yamahamotorsports.com/models/26-yz250/gallery','https://www.yamaha-motor.co.jp/mc/lineup/yz250/gallery.html']
for i,url in enumerate(urls):
    html=urllib.request.urlopen(url,timeout=40).read().decode('utf-8','replace');pathlib.Path('work/ref_page_'+str(i)+'.html').write_text(html,encoding='utf-8')
    links=re.findall(r'(?:src|href|data-src)=[\"\x27]([^\"\x27]+)',html)
    print(url);print('\n'.join(x for x in links if any(t in x.lower() for t in ('360','jpg','png','json','gallery','yz250')))[-16000:])
