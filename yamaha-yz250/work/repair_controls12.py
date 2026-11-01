import bpy,bmesh,math,pathlib,json,hashlib,ast,shutil
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
ROOT=pathlib.Path.cwd();SOURCE=pathlib.Path(bpy.data.filepath);digest=hashlib.sha256(SOURCE.read_bytes()).hexdigest();OUT=ROOT/'outputs/YZ250_CONTROLS_REPAIR_12';OUT.mkdir(exist_ok=True)
collection=bpy.data.collections.new('CONTROLS_REPAIR_12');bpy.context.scene.collection.children.link(collection)
tree=ast.parse((ROOT/'work/high_detail.py').read_text(encoding='utf-8-sig'));names={'material','obj','cylinders_mesh','box','curve','solid_profile','oriented_ring'};exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),'helpers','exec'))
prunetree=ast.parse((ROOT/'work/cleanup_and_drive10.py').read_text(encoding='utf-8-sig'));exec(compile(ast.Module(body=[n for n in prunetree.body if isinstance(n,ast.FunctionDef) and n.name=='prune'],type_ignores=[]),'prune_helper','exec'))
rubber=material('H12_Grip_rubber',(.006,.008,.009),0,.79);steel=material('H12_Seated_screws',(.29,.31,.33),.86,.33);alloy=material('H12_Triple_clamp_alloy',(.24,.26,.28),.82,.37)
bpy.context.view_layer.update()
removed_components=prune('ForkUpper_Fat',lambda n,lo,hi:n==80 and lo.z>1.15 and max(abs(lo.y),abs(hi.y))>.38 or n==88 and .85<lo.z<.88 and hi.z<.94)
removed=[]
for o in list(bpy.data.objects):
 if o.name.startswith(('R09_Bar_end_','R09_Reservoir_lid_','R09_Lever_pivot_')):
  removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
def cyl(n,a,b,r,m,s=48):return cylinders_mesh('H12_'+n,[(tuple(a),tuple(b))],r,m,s)
# Closed, circular handgrips with moulded flanges. End plugs are flush with the grip end, never separate spheres.
grip_specs=[]
for side in (-1,1):
 start=Vector((1.003,side*.282,1.1834));axis=Vector((-.187,side*.982,-.009)).normalized();u=axis.cross(Vector((0,0,1))).normalized();v=axis.cross(u).normalized();n=128
 profile=[(-.003,.0114),(-.001,.0114),(0,.022),( .001,.024),(.003,.024),(.0045,.022),(.006,.0153),(.009,.0148)]
 for j in range(81):profile.append((.010+j*.0012,.0146))
 profile +=[(.108,.0148),(.110,.0146),(.111,.0135),(.1115,.0125)]
 verts=[];faces=[];k=len(profile)
 for t,r in profile:
  for i in range(n):
   a=math.tau*i/n;rr=r
   if .012<t<.104:
    # Fine diagonal moulded grip texture; kept shallow enough for a clean silhouette.
    p=(t/.0045+a/math.tau*12)%1;q=(t/.0045-a/math.tau*12)%1;line=min(p,1-p,q,1-q)
    if line<.12:rr-=.00024*(1-line/.12)
   verts.append(tuple(start+axis*t+(u*math.cos(a)+v*math.sin(a))*rr))
 for j in range(k-1):
  for i in range(n):a=j*n+i;b=j*n+(i+1)%n;faces.append((a,b,b+n,a+n))
 faces.extend([tuple(reversed(range(n))),tuple((k-1)*n+i for i in range(n))]);grip=obj('H12_ROUND_GRIP_'+str(side),verts,faces,rubber)
 layer=grip.data.uv_layers.new(name='GripUV')
 for loop in grip.data.loops:j,i=divmod(loop.vertex_index,n);layer.data[loop.index].uv=(i/n,j/(k-1))
 # Two shallow moulded grooves near the end are part of the surface, not oversized end weights.
 for j,t in enumerate((.104,.108)):oriented_ring('H12_GRIP_END_SEAM_'+str(side)+'_'+str(j),start+axis*t,axis,.01465,.00018,rubber,n=128,k=6)
 grip_specs.append({'side':side,'start':list(start),'axis':list(axis),'length_m':.1115,'body_radius_m':.0146,'flange_radius_m':.024})
# Rounded lower triple clamp, around the actual tilted fork axes. No triangular wings protrude beneath the number plate.
fork_axis=Vector((-.488,0,.873)).normalized();cross=Vector((0,1,0));other=fork_axis.cross(cross).normalized();clamp_centers=[]
for side in (-1,1):
 c=Vector((1.1633,side*.090,.900));clamp_centers.append(c);n=96;verts=[];faces=[]
 for t,r in ((-.012,.0275),(-.012,.034),(.012,.034),(.012,.0275)):
  for i in range(n):a=math.tau*i/n;verts.append(tuple(c+fork_axis*t+(cross*math.cos(a)+other*math.sin(a))*r))
 for row in range(4):
  for i in range(n):j=(i+1)%n;faces.append((row*n+i,row*n+j,((row+1)%4)*n+j,((row+1)%4)*n+i))
 clamp=obj('H12_LOWER_FORK_CLAMP_'+str(side),verts,faces,alloy)
 # Pinch fastener sits on a lug at the rear/outside of the clamp and away from the plate silhouette.
 p=c+Vector((-.024,side*.016,0));box('H12_CLAMP_PINCH_LUG_'+str(side),p,(.018,.021,.018),alloy,.003)
 cyl('CLAMP_PINCH_BOLT_'+str(side),p+Vector((-.009,0,0)),p+Vector((-.014,0,0)),.0044,steel,6)
box('H12_LOWER_CLAMP_BRIDGE',(1.141,0,.896),(.029,.167,.022),alloy,.007)
# Seat small screw heads on the true native control surfaces, using native mesh ray hits.
native=bpy.data.objects['ForkUpper_Fat'];verts=[native.matrix_world@v.co for v in native.data.vertices];tree=BVHTree.FromPolygons(verts,[list(p.vertices) for p in native.data.polygons]);seats=[]
for name,x,y,r in [('CAP_REAR',.988,-.256,.0025),('CAP_FRONT',1.014,-.256,.0025),('RIGHT_LEVER',1.04,-.251,.0033),('LEFT_LEVER',1.041,.251,.0033)]:
 hit,normal,idx,dist=tree.ray_cast(Vector((x,y,1.28)),Vector((0,0,-1)),.18)
 if hit is None:raise RuntimeError('No native support for control screw: '+name)
 if normal.z<0:normal=-normal
 p=hit+normal*.00015
 cyl(name+'_WASHER',p-normal*.0003,p+normal*.0005,r*1.18,steel,40)
 cyl(name+'_HEAD',p+normal*.0004,p+normal*.0018,r,steel,6)
 # Fine socket recess drawn as a dark inset, centred on the seated head.
 cyl(name+'_SOCKET',p+normal*.00181,p+normal*.0019,r*.42,rubber,6)
 seats.append({'name':name,'surface':list(hit),'normal':list(normal),'face':idx,'base_offset_m':.00015})
# Recalculate only the newly generated round parts; retain authored UVs and custom normals on the native assemblies.
for o in collection.objects:
 if o.type=='MESH':
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
for n in ('CREDITS_AND_SOURCE.txt','REFERENCES.json'):shutil.copy2(SOURCE.parent/n,OUT/n)
report={'source':str(SOURCE),'source_sha256':digest,'native_components_replaced':removed_components,'removed_addons':removed,'grips':grip_specs,'lower_clamp_centers':[list(c) for c in clamp_centers],'fork_axis':list(fork_axis),'control_screws':seats}
(OUT/'BUILD.json').write_text(json.dumps(report,indent=2),encoding='utf-8');bpy.data.texts.new('H12_CONTROL_REPAIRS').write(json.dumps(report,indent=2));bpy.context.view_layer.update();bpy.ops.file.pack_all()
sc=bpy.context.scene;cam=sc.camera;c=Vector((.77,0,.65));cam.data.type='PERSP';cam.location=c+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'PREVIEW.png');bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_SUPERMOTO_CONTROLS_REPAIR_12.blend'));assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==digest
for name,c,d,scale in [('RIGHT_GRIP',(.999,-.31,1.184),(-.45,-1,.4),.27),('LEFT_GRIP',(.999,.31,1.184),(-.45,1,.4),.27),('FRONT_PLATE',(1.14,0,1.01),(1,0,.1),.40),('COCKPIT',(1.04,0,1.12),(-.7,0,.8),.84)]:
 c=Vector(c);cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=c+Vector(d);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True)
cam.data.type='PERSP';c=Vector((.77,0,.65));cam.location=c+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'PREVIEW.png');bpy.ops.render.render(write_still=True);print('CONTROLS12_READY')
