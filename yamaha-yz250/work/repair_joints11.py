import bpy,bmesh,math,pathlib,json,hashlib,ast,shutil,numpy as np
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
ROOT=pathlib.Path.cwd();SOURCE=pathlib.Path(bpy.data.filepath);source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest();OUT=ROOT/'outputs/YZ250_JOINT_REPAIR_11';OUT.mkdir(exist_ok=True)
collection=bpy.data.collections.new('JOINT_REPAIR_11');bpy.context.scene.collection.children.link(collection)
tree=ast.parse((ROOT/'work/high_detail.py').read_text(encoding='utf-8-sig'));names={'material','obj','cylinders_mesh','box','curve','solid_profile','oriented_ring','revolve'};exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),'helpers','exec'))
alloy=material('J11_Head_stay_alloy',(.25,.27,.28),.78,.38);steel=material('J11_Zinc_hardware',(.38,.4,.42),.88,.29);dark=material('J11_Exhaust_inner',(.004,.005,.006),.15,.83);capmat=material('J11_Silencer_end_alloy',(.29,.31,.32),.82,.43)
def cyl(n,a,b,r,m,s=48):return cylinders_mesh('J11_'+n,[(tuple(a),tuple(b))],r,m,s)
# The two sharp seat slivers are the top corners of our added under-tank moulding, not part of the seat.
tank=bpy.data.objects['B08_Tank_underside'];tank_changes=0
for v in tank.data.vertices:
 if v.co.x<.86:
  v.co.y*=.52
  if v.co.z>.87:v.co.z=.87
  tank_changes+=1
for p in bpy.data.objects['B08_Tank_mould_seam'].data.splines[0].bezier_points:
 if p.co.x<.86:p.co.y*=.52;p.co.z=min(p.co.z,.868)
# Replace pointed, offset head stays and their mismatched bolt centres with rounded eyes and aligned hardware.
removed=[]
for o in list(bpy.data.objects):
 if o.name.startswith(('B08_Head_stay_','B08_Stay_frame_','B08_Stay_head_','R09_Silencer_recess','R09_SILENCER_OUTLET_LIP','C10_Silencer_recess','C10_SILENCER_OUTLET_LIP')):
  removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
top=Vector((.804,0,.756));bottom=Vector((.847,0,.626));r=.010
def capsule_outline(a,b,r):
 direction=Vector((b.x-a.x,b.z-a.z)).normalized();ang=math.atan2(direction.y,direction.x);pts=[]
 for center,start in ((a,ang+math.pi/2),(b,ang-math.pi/2)):
  for i in range(13):t=start+i*math.pi/12;pts.append((center.x+r*math.cos(t),center.z+r*math.sin(t)))
 return pts
for side in (-1,1):
 y=side*.060
 plate=solid_profile('J11_HEAD_STAY_'+str(side),capsule_outline(top,bottom,r),y-.002,y+.002,alloy,.001)
 for label,c in [('TOP',top),('BOTTOM',bottom)]:
  p=c+Vector((0,y+side*.0026,0));oriented_ring('J11_STAY_WASHER_'+label+'_'+str(side),p,(0,1,0),.0062,.0008,steel,n=40,k=8)
  cyl('STAY_HEX_'+label+'_'+str(side),p,p+Vector((0,side*.004,0)),.0052,steel,6)
 # Upper collars connect the stay eye to the inner frame faces.
 cyl('UPPER_SPACER_'+str(side),top+Vector((0,side*.061,0)),top+Vector((0,side*.099,0)),.007,alloy)
# The lower head lug intersects the existing head cover; its bolt shares the exact plate eye centre.
cyl('HEAD_CAST_LUG',bottom+Vector((0,-.057,0)),bottom+Vector((0,.057,0)),.012,alloy)
cyl('LOWER_THROUGH_BOLT',bottom+Vector((0,-.066,0)),bottom+Vector((0,.066,0)),.0038,steel)
cyl('UPPER_THROUGH_BOLT',top+Vector((0,-.102,0)),top+Vector((0,.102,0)),.0038,steel)
# Rebuild the original silencer outlet from its actual rim vertices. Remove both the coarse inner hole and the misplaced add-on tube.
ex=bpy.data.objects['250_Stock'];me=ex.data;world=[ex.matrix_world@v.co for v in me.vertices]
rim_ids=[899,900,901,902,908,909,910,911];center=sum((world[i] for i in rim_ids),Vector())/8;inner=world[959]
_,_,vh=np.linalg.svd(np.array([list(world[i]-center) for i in rim_ids]));axis=Vector(vh[-1]).normalized()
if axis.x>0:axis=-axis
outer_ids=[931,933,934,935,936,937,938,932];outer=[world[i] for i in outer_ids]
remove_faces=set(range(787,795))|set(range(811,835));keep=[p for p in me.polygons if p.index not in remove_faces];norms=[n.vector.copy() for n in me.corner_normals]
new=bpy.data.meshes.new('J11_Stock_exhaust_preserved');new.from_pydata([tuple(v.co) for v in me.vertices],[],[list(p.vertices) for p in keep]);new.update()
for m in me.materials:new.materials.append(m)
for p,q in zip(new.polygons,keep):p.material_index=q.material_index;p.use_smooth=q.use_smooth
loopids=[li for p in keep for li in p.loop_indices]
for old in me.uv_layers:
 uv=new.uv_layers.new(name=old.name)
 for p,i in zip(uv.data,loopids):p.uv=old.data[i].uv
new.normals_split_custom_set([norms[i] for i in loopids]);ex.data=new
# Build a circular bore inside the exact eight-sided outer cap boundary; the pipe axis follows the old inner sleeve.
u=(outer[0]-center);u=(u-axis*u.dot(axis)).normalized();v=axis.cross(u).normalized()
angles=[math.atan2((p-center).dot(v),(p-center).dot(u))%math.tau for p in outer];order=sorted(range(8),key=lambda i:angles[i]);outer=[outer[i] for i in order];angles=sorted(angles)
N=96;start=angles[0];ring=[center+axis*.0006+(u*math.cos(start+math.tau*i/N)+v*math.sin(start+math.tau*i/N))*.012 for i in range(N)]
verts=[tuple(p) for p in outer+ring];faces=[]
for i in range(8):
 a0=angles[i];a1=angles[(i+1)%8]+(math.tau if i==7 else 0);j0=round((a0-start)/math.tau*N)%N;j1=round((a1-start)/math.tau*N)
 ids=[j%N for j in range(j0,j1+1)]
 for a,b in zip(ids,ids[1:]):faces.append((i,8+a,8+b))
 faces.append((i,8+ids[-1],(i+1)%8))
cap=obj('J11_ENDCAP_TRANSITION',verts,faces,capmat,True)
# Hollow sleeve: smooth 96-segment interior, dark back plate recessed 40 mm from the outlet.
verts=[];faces=[]
for depth,radius in ((.0012,.012),(-.002,.0108),(-.041,.0108)):
 for i in range(N):a=start+math.tau*i/N;verts.append(tuple(center+axis*depth+(u*math.cos(a)+v*math.sin(a))*radius))
for row in range(2):
 for i in range(N):j=(i+1)%N;faces.append((row*N+i,row*N+j,(row+1)*N+j,(row+1)*N+i))
sleeve=obj('J11_HOLLOW_OUTLET_SLEEVE',verts,faces,dark)
oriented_ring('J11_OUTLET_ROLLED_LIP',center+axis*.001,axis,.0117,.0008,steel,n=96,k=12)
back=obj('J11_RECESSED_DARK_BORE',verts[-N:],[tuple(range(N))],dark,False)
for o in collection.objects:
 if o.type=='MESH':
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
# Smooth the shallow formed end cone analytically, so its triangulation does not create visible spokes.
custom=[]
for loop in cap.data.loops:
 p=cap.data.vertices[loop.vertex_index].co-center;radial=p-axis*p.dot(axis)
 custom.append((axis+radial.normalized()*.34).normalized())
cap.data.normals_split_custom_set(custom)
for n in ('CREDITS_AND_SOURCE.txt','REFERENCES.json'):shutil.copy2(SOURCE.parent/n,OUT/n)
report={'source':str(SOURCE),'source_sha256':source_hash,'tank_vertices_recessed':tank_changes,'removed_objects':removed,'head_stay_top':list(top),'head_stay_bottom':list(bottom),'stay_planes_y':[-.060,.060],'outlet_center':list(center),'outlet_axis':list(axis),'original_exhaust_faces_replaced':len(remove_faces),'bore_radius_m':.0108,'bore_depth_m':.041}
(OUT/'BUILD.json').write_text(json.dumps(report,indent=2),encoding='utf-8');bpy.data.texts.new('J11_REPAIRS').write(json.dumps(report,indent=2));bpy.ops.file.pack_all();bpy.context.view_layer.update()
sc=bpy.context.scene;cam=sc.camera;c=Vector((.77,0,.65));cam.data.type='PERSP';cam.location=c+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'PREVIEW.png');bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_SUPERMOTO_JOINT_REPAIR_11.blend'));assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==source_hash
for label,c,d,scale in [('SEAT_RIGHT',(.68,0,.94),(.1,-1,.4),.58),('SEAT_LEFT',(.68,0,.94),(.1,1,.4),.58),('HEAD_STAYS',(.85,0,.7),(.1,-1,.3),.35),('SILENCER',tuple(center),tuple(axis),.135)]:
 c=Vector(c);cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=c+Vector(d);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
cam.data.type='PERSP';c=Vector((.77,0,.65));cam.location=c+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'PREVIEW.png');bpy.ops.render.render(write_still=True);print('REPAIR11_READY')
