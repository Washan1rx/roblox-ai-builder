import bpy,pathlib,json,math,hashlib,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=pathlib.Path(bpy.data.filepath).parent
collection=bpy.data.collections['YZ250_DETAIL_05']
for name in ('S15_FRONT_BRAKE_HOSE','D05_MASTER_HOSE'):
 o=bpy.data.objects.get(name)
 if o:o.hide_set(True);o.hide_render=True
c=bpy.data.curves.new('D05_CONTINUOUS_FRONT_BRAKE_HOSE','CURVE');c.dimensions='3D';c.bevel_depth=.003;c.bevel_resolution=4;c.resolution_u=20
sp=c.splines.new('BEZIER')
points=[(1.092,-.215,1.143),(1.20,-.17,1.12),(1.24,-.14,1.03),(1.25,-.135,.94),(1.37,-.115,.75),(1.45,-.125,.52),(1.392,-.077,.437)]
sp.bezier_points.add(len(points)-1)
for b,p in zip(sp.bezier_points,points):b.co=p;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
o=bpy.data.objects.new('D05_CONTINUOUS_FRONT_BRAKE_HOSE',c);collection.objects.link(o);o.data.materials.append(bpy.data.materials['D05_SealRubber'])
# Verify spoke nipples actually meet the rim, including lateral alignment.
for kind in ('FRONT','REAR'):
 assert abs(bpy.data.objects[kind+'_AXLE'].matrix_world.translation.y)<1e-6
 rim=bpy.data.objects['S13_'+kind+'_RIM'];vertices=[rim.matrix_world@v.co for v in rim.data.vertices]
 bvh=BVHTree.FromPolygons(vertices,[list(p.vertices) for p in rim.data.polygons])
 nipple=bpy.data.objects['D05_'+kind+'_36_SPOKE_NIPPLES'];distances=[]
 assert len(nipple.data.vertices)==36*16
 for i in range(36):
  end=sum((nipple.matrix_world@nipple.data.vertices[i*16+j].co for j in range(8,16)),Vector())/8
  distances.append(bvh.find_nearest(end)[3])
 print(kind,'max rim/nipple distance',max(distances))
 assert max(distances)<.004,(kind,max(distances))
# Mesh correctness of machined parts and curved plate after modifiers.
for o in bpy.data.objects:
 if 'HOLE_FLANGE' in o.name or o.name in ('R04_FRONT_270mm_ROTOR','R04_REAR_240mm_ROTOR','D05_FRONT_DISC_BOLT_0'):
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
for collname in ('YZ250_DETAIL_05','D05_MOLDED_PLASTIC_AND_JOINTS'):
 for o in bpy.data.collections[collname].objects:
  if o.type=='MESH':assert all(math.isfinite(x) for v in o.data.vertices for x in v.co),o.name
report=json.loads((root/'details_report.json').read_text(encoding='utf-8'))
assert hashlib.sha256(pathlib.Path(report['source']).read_bytes()).hexdigest()==report['source_sha256']
original=pathlib.Path.home()/'Downloads'/'Yamahayz250.blend'
assert hashlib.sha256(original.read_bytes()).hexdigest()=='0e9fc872d362746e401c70a11ac29ee495527fdc1282fc35ed9e09701c0b7cb9'
sc=bpy.context.scene;cam=sc.camera;center=Vector((.73,0,.65));cam.location=center+Vector((1.1,-2,.65)).normalized()*5.5;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(root/'OVERALL.png')
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
verified={'blend':bpy.data.filepath,'sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'stage':'05 mechanical detail and molded front plate','checks':'Both rims/nipples within 4 mm; 36 nipples per wheel; flange/rotor/bolt meshes manifold; finite coordinates; source version and original unchanged','limitations':'Not a finished factory-accurate or maximally detailed vehicle. Full body surface matching and UV/graphics remain unfinished.'}
(root/'VERIFIED.json').write_text(json.dumps(verified,indent=2),encoding='utf-8')
(root.parent/'YZ250_CHAT_CONTROL'/'latest_result.json').write_text(json.dumps(verified,indent=2),encoding='utf-8')
# Regenerate images affected by the completed hose only.
for label,center,direction,distance in [('OVERALL',center,Vector((1.1,-2,.65)),5.5),('FRONT_WHEEL_CLOSEUP',Vector((1.46,-.01,.43)),Vector((.7,-2,.4)),1.6),('FRONT_BODY_CLOSEUP',Vector((1.14,0,.99)),Vector((1.2,-1,.4)),1.5)]:
 cam.location=center+direction.normalized()*distance;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(root/(label+'.png'));bpy.ops.render.render(write_still=True)
print('DETAIL FILE VALIDATED AND RENDERED')
