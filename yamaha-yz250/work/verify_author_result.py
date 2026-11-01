import bpy,pathlib,json,hashlib,math
from mathutils import Vector
root=pathlib.Path(bpy.data.filepath).parent
required=['Frame','250_Stock','ForkLower','ForkUpper_Fat','Seat_Regular','Swingarm','SM06_FRONT_ROAD_TIRE','SM06_REAR_ROAD_TIRE','RENT_HAL_COVER']
for n in required:assert bpy.data.objects.get(n),n
for n in ['Frame','250_Stock','ForkLower','ForkUpper_Fat','Seat_Regular','Swingarm']:assert bpy.data.objects[n].data.uv_layers.active,n
images=[i for i in bpy.data.images if i.name.startswith("YZ's Hybrid Mod")]
assert len(images)>=3 and all(i.packed_file and i.size[0]==2048 for i in images)
bpy.context.view_layer.update();pts=[]
for o in bpy.context.scene.objects:
 if o.type=='MESH' and not o.hide_render and o.name!='STUDIO_GROUND':
  assert all(math.isfinite(x) for v in o.data.vertices for x in v.co),o.name
  pts.extend(o.matrix_world@Vector(v) for v in o.bound_box)
lo=[min(p[k] for p in pts) for k in range(3)];hi=[max(p[k] for p in pts) for k in range(3)];span=[b-a for a,b in zip(lo,hi)]
assert 1.8<span[0]<2.5 and .65<span[1]<1.05 and .9<span[2]<1.5,span
original=pathlib.Path.home()/'Downloads'/'Yamahayz250.blend';assert hashlib.sha256(original.read_bytes()).hexdigest()=='0e9fc872d362746e401c70a11ac29ee495527fdc1282fc35ed9e09701c0b7cb9'
source=json.loads((root/'source_report.json').read_text(encoding='utf-8'));assert hashlib.sha256(pathlib.Path(source['source']).read_bytes()).hexdigest()==source['source_sha256']
report={'blend':bpy.data.filepath,'sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'bounds_m':[lo,hi],'span_m':span,'uvs':'present on all six author assemblies','maps':'three 2048px images packed','original_preserved':True,'author_source_preserved':True,'provenance':'https://forum.mxsimulator.com/viewtopic.php?t=19679','quality':'Adaptation of an older community game model, not an exact 2026 factory model.'}
(root/'VERIFIED.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
(root.parent/'YZ250_CHAT_CONTROL'/'latest_result.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('PASS: reopened, UVs/maps, finite geometry, scale bounds',span,'source and original preserved')
