import pathlib,urllib.request,re,hashlib,json
root=pathlib.Path('work/source_asset');root.mkdir(exist_ok=True)
url='https://www.mediafire.com/file/rwo2bys2yywicos/neun_neun_neun_neun.7z/file'
html=urllib.request.urlopen(url,timeout=40).read().decode('utf-8','replace')
root.joinpath('download_page.html').write_text(html,encoding='utf-8')
links=re.findall(r'href=["\x27](https://download[^"\x27]+neun_neun_neun_neun\.7z)["\x27]',html)
if not links:raise RuntimeError('Public archive download link missing')
file=root/'YZ_premixers_author_source.7z'
with urllib.request.urlopen(links[0],timeout=90) as response,file.open('wb') as f:
 while True:
  block=response.read(1024*1024)
  if not block:break
  f.write(block)
print('Downloaded bytes:',file.stat().st_size,'SHA256:',hashlib.sha256(file.read_bytes()).hexdigest())
root.joinpath('provenance.json').write_text(json.dumps({'author_post':'https://forum.mxsimulator.com/viewtopic.php?t=19679','download_page':url,'author':'yzmxer608','original_credits':['DJ/Wilson','HAMMERDOWN','DJ & p2sta','JvDL','other contributors listed in original post'],'permission_excerpt':'Feel free to use whatever you want however you want, just give proper credit.','archive_sha256':hashlib.sha256(file.read_bytes()).hexdigest()},indent=2),encoding='utf-8')
