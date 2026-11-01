from pathlib import Path
p=Path('work/repair_perforated_parts.py');s=p.read_text(encoding='utf-8-sig');s=s.replace("bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));errors=", """bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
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
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));errors=""")
p.write_text(s,encoding='utf-8')
