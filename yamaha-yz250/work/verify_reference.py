import bpy,pathlib,json,hashlib
p=pathlib.Path(bpy.data.filepath)
assert bpy.data.images['PRIMARY_REFERENCE_USER'].packed_file
for name in ('S15_BLUE_FORK_GUARD_-1','S15_BLUE_FORK_GUARD_1','S15_FRONT_BRAKE_HOSE'):assert bpy.data.objects.get(name)
assert len(bpy.data.collections['YZ250_STAGE13_3D_WHEELS'].objects)==22
old=p.parent.parent/'YZ250_MOTORCYCLE_STAGE01'/'YZ250_STAGE02_ROLLING_CHASSIS.blend'
expected=json.loads((p.parent/'changes.json').read_text(encoding='utf-8'))['source_sha256']
assert hashlib.sha256(old.read_bytes()).hexdigest()==expected
original=pathlib.Path.home()/'Downloads'/'Yamahayz250.blend'
assert hashlib.sha256(original.read_bytes()).hexdigest()=='0e9fc872d362746e401c70a11ac29ee495527fdc1282fc35ed9e09701c0b7cb9'
result={'blend':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'stage':'03: primary user photo reference','verified':'Reopened, packed reference present, guards and brake hose present, preceding model and original unchanged'}
(p.parent/'VERIFIED.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(p.parent.parent/'YZ250_CHAT_CONTROL'/'latest_result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('PASS: reopened reference-based version; packed reference; fork guards and hose; source files unchanged')
