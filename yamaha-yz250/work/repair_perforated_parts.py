import bpy,bmesh,pathlib,json
root=pathlib.Path(bpy.data.filepath).parent
names=[o.name for o in bpy.data.objects if ('HOLE_FLANGE' in o.name or o.name in ('R04_FRONT_270mm_ROTOR','R04_REAR_240mm_ROTOR'))]
for name in names:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001);bm.verts.index_update();groups={}
 for f in bm.faces:groups.setdefault(tuple(sorted(v.index for v in f.verts)),[]).append(f)
 duplicated=[f for fs in groups.values() if len(fs)>1 for f in fs]
 if duplicated:bmesh.ops.delete(bm,geom=duplicated,context='FACES_ONLY')
 loose=[e for e in bm.edges if not e.link_faces]
 if loose:bmesh.ops.delete(bm,geom=loose,context='EDGES')
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 from mathutils import Vector
 center=Vector((1.485 if 'FRONT' in name else 0,0,.344))
 internal=[]
 for face in bm.faces:
  radial=face.calc_center_median()-center;radial.y=0
  if radial.length>0:radial.normalize()
  if any(len(e.link_faces)>2 for e in face.edges) and abs(face.normal.y)<.02 and abs(face.normal.dot(radial))<.02:internal.append(face)
 if internal:bmesh.ops.delete(bm,geom=internal,context='FACES_ONLY')
 loose=[e for e in bm.edges if not e.link_faces]
 if loose:bmesh.ops.delete(bm,geom=loose,context='EDGES')
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));errors=sum(not e.is_manifold for e in bm.edges)
 print(name,'removed internal faces',len(duplicated),'nonmanifold',errors)
 assert errors==0,name
 bm.to_mesh(o.data);bm.free()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('PERFORATED PARTS CLEANED')
