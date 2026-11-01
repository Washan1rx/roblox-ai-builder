import pathlib,subprocess
archive=pathlib.Path('work/source_asset/YZ_premixers_author_source.7z').resolve();root=archive.parent/'extracted';root.mkdir(exist_ok=True)
names=subprocess.check_output(['tar','-tf',str(archive)],text=True).splitlines()
for name in names:
 p=pathlib.PurePosixPath(name.replace('\\','/'))
 if p.is_absolute() or '..' in p.parts or ':' in name:raise RuntimeError('Unsafe archive path')
 selected=[n for n in names if n.lower().endswith(('.blend','.psd','.png','.txt'))]
subprocess.run(['tar','-xf',str(archive),'-C',str(root),*selected],check=True)
print('\n'.join(str(p) for p in root.rglob('*') if p.is_file()))
