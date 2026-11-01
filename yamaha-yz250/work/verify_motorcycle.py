import bpy,json,pathlib,hashlib,math
out=pathlib.Path(bpy.data.filepath)
assert len(bpy.data.collections['YZ250_STAGE13_3D_WHEELS'].objects)==22
assert len(bpy.data.collections['YZ250_STAGE14_FRONT_ASSEMBLY'].objects)==18
for kind,axle in [('FRONT','FRONT_AXLE'),('REAR','REAR_AXLE')]:
    o=bpy.data.objects['S13_'+kind+'_TIRE'];a=bpy.data.objects[axle].matrix_world.translation
    center=sum((o.matrix_world@v.co for v in o.data.vertices),__import__('mathutils').Vector())/len(o.data.vertices)
    assert (center-a).length<.00001,(center,a)
    spokes=bpy.data.objects['S13_'+kind+'_36_SPOKES'];assert len(spokes.data.vertices)==36*16
assert bpy.data.objects['TEST_CUBE'].hide_get()
assert bpy.data.objects['00_SIDE_PHOTO__DO_NOT_EXPORT'].hide_get()
src=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_AI_WORK\run_ub5mgupd\working_001.blend')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='97fd763f27fe0ab91481bfd16b302050b5974580ed27cacee3ab424a8f4e1bb4'
original=pathlib.Path.home()/'Downloads'/'Yamahayz250.blend'
assert hashlib.sha256(original.read_bytes()).hexdigest()=='0e9fc872d362746e401c70a11ac29ee495527fdc1282fc35ed9e09701c0b7cb9'
result={'blend':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'stage':'3D wheels, fork and handlebar','checked':'reopened file, 40 new objects, axle alignment, 36 spokes per wheel, both source SHA256 values unchanged'}
(out.parent/'VERIFIED.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
control=out.parent.parent/'YZ250_CHAT_CONTROL'
(control/'latest_result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
for p in control.glob('proposal_*/plan.json'):
    d=json.loads(p.read_text(encoding='utf-8'))
    if d.get('status')=='pending':d['status']='superseded';p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
print('PASS: reopened final model; 40 new objects; wheel alignment; 36 spokes each; source and original unchanged')
