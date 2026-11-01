import bpy,math,pathlib,json,hashlib,bmesh
root=pathlib.Path(bpy.data.filepath).parent
required=['R04_WATER_JACKET','R04_CYLINDER_HEAD','R04_RADIATOR_CORE_-1','R04_RADIATOR_CORE_1','R04_FRAME_SPAR_-1','R04_FRAME_SPAR_1','R04_TAPERED_EXPANSION_CHAMBER','R04_CHAIN_SIDE_PLATES','R04_CHAIN_ROLLERS','R04_FRONT_270mm_ROTOR','R04_REAR_240mm_ROTOR']
for name in required:assert bpy.data.objects.get(name),name
for o in bpy.data.collections['YZ250_REFERENCE_REBUILD_04'].objects:
 if o.type!='MESH':continue
 assert all(math.isfinite(x) for v in o.data.vertices for x in v.co),o.name
 assert all(0<=i<len(o.data.vertices) for f in o.data.polygons for i in f.vertices),o.name
for name in ['R04_TAPERED_EXPANSION_CHAMBER','R04_WATER_JACKET','R04_FRAME_SPAR_-1','R04_FRAME_SPAR_1']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),name;bm.free()
for o in bpy.data.objects:
 if o.name.startswith('S6_cylinder cooling fin'):assert o.hide_get() and o.hide_render
sourceinfo=json.loads((root/'changes.json').read_text(encoding='utf-8'))
assert hashlib.sha256(pathlib.Path(sourceinfo['source']).read_bytes()).hexdigest()==sourceinfo['source_sha256']
original=pathlib.Path.home()/'Downloads'/'Yamahayz250.blend'
assert hashlib.sha256(original.read_bytes()).hexdigest()=='0e9fc872d362746e401c70a11ac29ee495527fdc1282fc35ed9e09701c0b7cb9'
report={'blend':bpy.data.filepath,'sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'stage':'04 major geometry rebuild','validation':'Reopened; required assemblies; finite coordinates and valid face indices; manifold exhaust, water jacket and frame spars; incorrect cooling fins hidden; original and prior version hashes unchanged','limitations':'Reference-based approximation. Full silhouette matching, factory dimensions, UV and complete materials/detail pass remain incomplete.'}
(root/'VERIFIED.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
(root.parent/'YZ250_CHAT_CONTROL'/'latest_result.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('PASS: reopened model; assemblies and mesh integrity checked; original and previous version preserved')
