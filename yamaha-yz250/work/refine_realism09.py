import bpy,bmesh,math,pathlib,json,hashlib,ast,shutil
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
ROOT=pathlib.Path.cwd();SOURCE=pathlib.Path(bpy.data.filepath);source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest();OUT=ROOT/'outputs/YZ250_REALISM_09';OUT.mkdir(exist_ok=True)
collection=bpy.data.collections.new('REALISM_CORRECTIONS_09');bpy.context.scene.collection.children.link(collection)
tree=ast.parse((ROOT/'work/high_detail.py').read_text(encoding='utf-8-sig'));names={'material','obj','cylinders_mesh','box','curve','solid_profile','oriented_ring','revolve'}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),'helpers','exec'))
steel=material('R09_Zinc_steel',(.34,.36,.38),.86,.32);alloy=material('R09_Cast_alloy',(.23,.24,.25),.78,.43);black=material('R09_Caliper_finish',(.045,.048,.052),.65,.41);rubber=material('R09_Real_rubber',(.009,.011,.013),0,.72);plastic=material('R09_Nylon_guides',(.015,.017,.019),0,.64);gold=material('R09_Adjuster_brass',(.36,.25,.10),.8,.34)
def cyl(n,a,b,r,m,s=32):return cylinders_mesh('R09_'+n,[(a,b)],r,m,s)
def bolt(n,p,axis=(0,1,0),r=.005):
 p=Vector(p);a=Vector(axis).normalized();cyl(n+'_washer',p-a*.001,p+a*.001,r*1.35,steel);cyl(n+'_head',p+a*.001,p+a*.0045,r,steel,6)
def normals(o):
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
# Front disc belongs on the left, rear disc on the right. Reflect only the misplaced front brake parts.
for o in bpy.data.collections['SUPERMOTO_WHEELS'].objects:
 if 'FRONT' in o.name and ('ROTOR' in o.name or 'DISC_BOLT' in o.name):
  world=o.matrix_world.copy();inv=world.inverted()
  for v in o.data.vertices:p=world@v.co;p.y=-p.y;v.co=inv@p
  normals(o)
# Rebuild the damaged boolean-cut road tires as a closed continuous surface with shallow moulded channels.
for kind,c,width in [('FRONT',Vector((1.513,0,.290)),.11),('REAR',Vector((.046882,0,.287463)),.14)]:
 old=bpy.data.objects['SM06_'+kind+'_ROAD_TIRE'];old.hide_render=True;old.hide_set(True)
 outer=c.z-.00035;shoulder=outer-.045;half=width*.5;profile=[]
 for j in range(81):
  t=-math.pi/2+math.pi*j/80;profile.append((shoulder+.045*math.cos(t),half*math.sin(t),True))
 profile.extend([(.225,half*.93,False),(.214,half*.73,False),(.211,half*.63,False),(.211,-half*.63,False),(.214,-half*.73,False),(.225,-half*.93,False)])
 vs=[];fs=[];n=1024;k=len(profile)
 for i in range(n):
  a=math.tau*i/n
  for r,y,tread in profile:
   rr=r;t=y/half
   if tread and .10<abs(t)<.94:
    pitch=math.tau/32;offset=.095*abs(t)+.055*t*t+(0 if t>0 else pitch*.5);rem=(a-offset)%pitch;dist=min(rem,pitch-rem)*r
    if dist<.0022:rr-=.0018*(.5+.5*math.cos(math.pi*dist/.0022))*min(1,(abs(t)-.10)/.08,(.94-abs(t))/.08)
   vs.append(tuple(c+Vector((rr*math.cos(a),y,rr*math.sin(a)))))
 for i in range(n):
  for j in range(k):fs.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k))
 tire=obj('R09_'+kind+'_ROAD_TIRE',vs,fs,rubber);normals(tire)
 for side in (-1,1):oriented_ring('R09_'+kind+'_BEAD_LINE_'+str(side),c+Vector((0,side*half*.82,0)),(0,1,0),.225,.00065,rubber,n=160,k=6)
# Calipers straddle their disc planes; mounting ears meet the fork lug / swingarm carrier.
solid_profile('R09_FRONT_CALIPER_OUTER',[(1.374,.304),(1.396,.299),(1.441,.365),(1.431,.391),(1.409,.394),(1.369,.336)],.052,.078,black,.004)
solid_profile('R09_FRONT_CALIPER_INNER',[(1.38,.315),(1.398,.309),(1.435,.367),(1.424,.383),(1.409,.38)],.023,.037,alloy,.003)
for i,(x,z) in enumerate(((1.39,.332),(1.416,.369))):
 cyl('Front_piston_housing_'+str(i),(x,.075,z),(x,.083,z),.014,black)
 bolt('Front_bridge_'+str(i),(x,.083,z),(0,1,0),.0045)
box('R09_FRONT_CALIPER_BRIDGE',(1.399,.046,.349),(.025,.030,.018),black,.003)
solid_profile('R09_FRONT_CALIPER_CARRIER',[(1.40,.329),(1.452,.313),(1.47,.324),(1.452,.346),(1.449,.386),(1.423,.381)],.077,.087,alloy,.002)
for i,p in enumerate(((1.453,.087,.329),(1.439,.087,.379))):bolt('Front_mount_'+str(i),p)
cyl('Front_banjo',(1.411,.081,.391),(1.411,.09,.391),.006,steel,6)
cyl('Front_bleed',(1.39,.073,.379),(1.386,.073,.392),.0035,steel,6);cyl('Front_bleed_cap',(1.386,.073,.39),(1.384,.073,.398),.004,rubber)
solid_profile('R09_REAR_CALIPER_OUTER',[(.094,.349),(.139,.348),(.149,.366),(.129,.393),(.108,.391),(.091,.368)],-.087,-.068,alloy,.004)
box('R09_REAR_CALIPER_INNER',(.119,-.045,.369),(.036,.014,.031),alloy,.003)
box('R09_REAR_CALIPER_BRIDGE',(.119,-.06,.384),(.025,.04,.012),alloy,.002)
cyl('Rear_piston',(.12,-.087,.369),(.12,-.092,.369),.012,black);bolt('Rear_bridge',(.12,-.092,.37),(0,-1,0))
solid_profile('R09_REAR_CALIPER_CARRIER',[(.071,.292),(.102,.29),(.154,.35),(.139,.371),(.109,.349)],-.094,-.087,alloy,.002)
cyl('Rear_banjo',(.137,-.08,.389),(.137,-.09,.389),.005,steel,6)
# Hydraulic hose runs outside the moving tire and is held against the left fork guard.
curve('R09_FRONT_BRAKE_HOSE',[(1.411,.087,.394),(1.414,.111,.42),(1.403,.124,.51),(1.337,.127,.65),(1.224,.12,.89),(1.15,.12,1.05),(1.14,.055,1.15),(1.044,-.16,1.195),(1.004,-.245,1.209)],.0034,rubber)
for i,p in enumerate(((1.403,.123,.51),(1.320,.125,.686))):box('R09_FORK_HOSE_GUIDE_'+str(i),p,(.014,.015,.018),plastic,.002)
curve('R09_REAR_BRAKE_HOSE',[(.137,-.087,.389),(.21,-.091,.377),(.34,-.091,.392),(.48,-.089,.419),(.567,-.084,.448)],.0029,rubber)
for i,x in enumerate((.25,.40)):box('R09_SWINGARM_HOSE_CLIP_'+str(i),(x,-.091,.382+(x-.25)*.17),(.013,.006,.011),plastic,.001)
# Remove the two isolated ten-vertex stock footpeg wedges, retaining UVs on every other face.
frame=bpy.data.objects['Frame'];bm=bmesh.new();bm.from_mesh(frame.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);seen=set();remove=[]
original_mesh=frame.data;original_normals=[n.vector.copy() for n in original_mesh.corner_normals]
for v in bm.verts:
 if v in seen:continue
 stack=[v];seen.add(v);arr=[]
 while stack:
  a=stack.pop();arr.append(a)
  for e in a.link_edges:
   b=e.other_vert(a)
   if b not in seen:seen.add(b);stack.append(b)
 if len(arr)==10:
  pts=[frame.matrix_world@v.co for v in arr];c=sum(pts,Vector())/len(pts)
  if .57<c.x<.63 and .10<abs(c.y)<.2 and .35<c.z<.41:remove.extend(arr)
removed_positions={tuple(round(c,5) for c in v.co) for v in remove};bm.free()
keep=[p for p in original_mesh.polygons if not all(tuple(round(c,5) for c in original_mesh.vertices[i].co) in removed_positions for i in p.vertices)]
newmesh=bpy.data.meshes.new('R09_Frame_preserved_UV_normals');newmesh.from_pydata([tuple(v.co) for v in original_mesh.vertices],[],[list(p.vertices) for p in keep]);newmesh.update()
for mat in original_mesh.materials:newmesh.materials.append(mat)
for dst,src in zip(newmesh.polygons,keep):dst.material_index=src.material_index;dst.use_smooth=src.use_smooth
loopids=[li for p in keep for li in p.loop_indices]
for olduv in original_mesh.uv_layers:
 uv=newmesh.uv_layers.new(name=olduv.name)
 for dst,li in zip(uv.data,loopids):dst.uv=olduv.data[li].uv
newmesh.normals_split_custom_set([original_normals[i] for i in loopids]);frame.data=newmesh
for side in (-1,1):
 ya,yb=side*.113,side*.199;z=.387
 # Open forged cage with a central brace, raised teeth and a hinge pin.
 segments=[((x,ya,z),(x,yb,z)) for x in (.572,.625)]+[((.572,y,z),(.625,y,z)) for y in (ya,yb,side*.155)]
 cylinders_mesh('R09_FOOTPEG_CAGE_'+str(side),segments,.004,alloy,12)
 for i in range(7):
  y=side*(.12+i*.012)
  for x in (.572,.625):
   solid_profile('R09_FOOTPEG_TOOTH_'+str(side)+'_'+str(i)+'_'+str(x),[(x-.003,z+.001),(x+.003,z+.001),(x+.002,z+.010),(x-.001,z+.012)],y-.002,y+.002,steel,.0005)
 cyl('Footpeg_hinge_'+str(side),(.585,side*.108,.371),(.615,side*.108,.371),.006,steel)
 oriented_ring('R09_PEG_RETURN_SPRING_'+str(side),(.598,side*.108,.371),(1,0,0),.008,.0011,steel,n=32,k=8)
# Chain guide and its visible fixing bolts; leave the original correctly aligned chain and rear sprocket in place.
for side in (1,):
 box('R09_CHAIN_GUIDE_OUTER',(.224,.114,.239),(.105,.008,.033),plastic,.004)
 box('R09_CHAIN_GUIDE_INNER',(.224,.083,.239),(.105,.007,.033),plastic,.004)
 box('R09_CHAIN_GUIDE_BOTTOM',(.224,.098,.224),(.10,.032,.008),plastic,.002)
 for i,x in enumerate((.19,.257)):bolt('Chain_guide_'+str(i),(x,.12,.25))
# Separate the optical behaviour of rubber and plastics from the metallic chassis atlas.
atlas=next(i for i in bpy.data.images if i.name.startswith("YZ's Hybrid Mod Diffuse"));pixels=list(atlas.pixels);w,h=atlas.size
blue=material('R09_Blue_injection_plastic',(.012,.035,.48),0,.29);white=material('R09_White_injection_plastic',(.82,.84,.86),0,.34)
for mat in (blue,white):
 bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Coat Weight'].default_value=.18;bs.inputs['Coat Roughness'].default_value=.25
def uv_rgb(mesh,p):
 if not mesh.uv_layers.active:return None
 rgb=[]
 for li in p.loop_indices:
  uv=mesh.uv_layers.active.data[li].uv;x=int(uv.x%1*(w-1));y=int(uv.y%1*(h-1));i=(y*w+x)*4;rgb.append(pixels[i:i+3])
 return [sum(c[k] for c in rgb)/len(rgb) for k in range(3)]
for name in ('Frame','ForkUpper_Fat','ForkLower','Seat_Regular'):
 o=bpy.data.objects[name];mesh=o.data
 for m in (blue,white,rubber):mesh.materials.append(m)
 bi,wi,ri=len(mesh.materials)-3,len(mesh.materials)-2,len(mesh.materials)-1
 for p in mesh.polygons:
  c=o.matrix_world@p.center;rgb=uv_rgb(mesh,p)
  if name=='ForkUpper_Fat' and abs(c.y)>.282 and c.x<1.025 and c.z>1.154:p.material_index=ri
  elif name=='Seat_Regular':
   # Retain the seat's original atlas and texture, adjust its material below instead.
   pass
  # Preserve the author's complete UV-painted plastic surfaces and custom normals.
 if name=='Seat_Regular':
  for i,m in enumerate(list(mesh.materials)[:-3]):
   copy=m.copy();copy.name='R09_Seat_fabric_'+str(i);bs=next(n for n in copy.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Metallic'].default_value=0;bs.inputs['Roughness'].default_value=.85;mesh.materials[i]=copy
# Proper round banjo bolts and caps in the cockpit.
for side in (-1,1):
 bolt('Lever_pivot_'+str(side),(1.035,side*.251,1.199),(0,0,1),.004)
 for x in (.985,1.012):bolt('Reservoir_lid_'+str(x),(x,-.253,1.227),(0,0,1),.0028)
 cyl('Bar_end_'+str(side),(.990,side*.389,1.183),(.990,side*.396,1.183),.009,plastic)
# Source exhaust is retained; add end-lip and recessed black bore aligned to its tail outlet.
# Keep the author's caliper castings, replacing their coarse angular hose with one smooth run.
discard=('R09_FRONT_CALIPER','R09_REAR_CALIPER','R09_Front_piston','R09_Front_bridge','R09_Front_mount','R09_Rear_piston','R09_Rear_bridge')
for o in list(collection.objects):
 if o.name.startswith(discard):bpy.data.objects.remove(o,do_unlink=True)
for name,count in [('ForkLower',32),('ForkUpper_Fat',52)]:
 ob=bpy.data.objects[name];me=ob.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);seen=set();delete=[]
 for v in bm.verts:
  if v in seen:continue
  stack=[v];seen.add(v);arr=[]
  while stack:
   a=stack.pop();arr.append(a)
   for e in a.link_edges:
    b=e.other_vert(a)
    if b not in seen:seen.add(b);stack.append(b)
  pts=[ob.matrix_world@v.co for v in arr]
  if len(arr)==count and min(p.z for p in pts)<.65 and max(p.z for p in pts)>.62 and min(p.x for p in pts)>1.04:delete.extend(arr)
 bmesh.ops.delete(bm,geom=delete,context='VERTS');bm.to_mesh(me);bm.free()
frontline=bpy.data.objects['R09_FRONT_BRAKE_HOSE'];frontline.data.splines[0].bezier_points[0].co=(1.408,.082,.343)
for n in ('R09_Front_banjo','R09_Front_bleed','R09_Front_bleed_cap'):
 o=bpy.data.objects.get(n)
 if o:o.location.z-=.045
exhaust=bpy.data.objects['250_Stock'];pts=[exhaust.matrix_world@v.co for v in exhaust.data.vertices];tail=[p for p in pts if p.x<.14 and p.z>.79]
if tail:
 center=sum(tail,Vector())/len(tail);center.x=min(p.x for p in tail)-.001
 cyl('Silencer_recess',center+Vector((.006,0,0)),center,.010,rubber)
 oriented_ring('R09_SILENCER_OUTLET_LIP',center,(-1,0,.1),.0105,.0011,steel,n=48,k=8)
# Actual radiator face structure, aligned to the original sloped cores behind the shrouds.
finmat=material('R09_Radiator_fins',(.115,.125,.13),.78,.53)
for side in (-1,1):
 fins=[]
 for i in range(53):
  z=.634+i*.00415;x=1.075-.35*(z-.616)-.004
  fins.append(((x,side*.057,z),(x,side*.128,z)))
 cylinders_mesh('R09_RADIATOR_FIN_ROWS_'+str(side),fins,.00065,finmat,6)
 tubes=[]
 for y in (.063,.084,.105,.125):tubes.append(((1.068,side*y,.637),(.992,side*y,.85)))
 cylinders_mesh('R09_RADIATOR_CHANNELS_'+str(side),tubes,.0013,alloy,8)
 for i,y in enumerate((.061,.144)):bolt('Radiator_top_'+str(side)+'_'+str(i),(1.001,side*y,.865),(1,0,.3),.003)
 cyl('Axle_adjuster_'+str(side),(.089,side*.079,.2875),(.132,side*.079,.2875),.0032,steel,16)
 cyl('Axle_adjuster_locknut_'+str(side),(.112,side*.079,.2875),(.117,side*.079,.2875),.0053,steel,6)
 for i,y in enumerate((.305,.366)):
  oriented_ring('R09_GRIP_LOCKWIRE_'+str(side)+'_'+str(i),(.991,side*y,1.183),(0,1,0),.0155,.00035,steel,n=64,k=6)
# Microtexture differentiates rubber from painted metal without masking the original body atlas.
bs=next(n for n in rubber.node_tree.nodes if n.type=='BSDF_PRINCIPLED');noise=rubber.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=800;noise.inputs['Detail'].default_value=2
bump=rubber.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.00015;rubber.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);rubber.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
disc=material('R09_Brake_contact_steel',(.27,.29,.31),.92,.36)
bs=next(n for n in disc.node_tree.nodes if n.type=='BSDF_PRINCIPLED');noise=disc.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1450;noise.inputs['Detail'].default_value=1;bump=disc.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.1;bump.inputs['Distance'].default_value=.000025;disc.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);disc.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
for name in ('R04_FRONT_270mm_ROTOR','R04_REAR_240mm_ROTOR'):
 o=bpy.data.objects[name];o.data.materials.clear();o.data.materials.append(disc)
for name in ('R04_FRONT_ROTOR_CARRIER','R04_REAR_ROTOR_CARRIER'):
 o=bpy.data.objects[name];o.data.materials.clear();o.data.materials.append(black)
# Save provenance and a reviewable record of the corrections.
for n in ('CREDITS_AND_SOURCE.txt','REFERENCES.json'):shutil.copyfile(SOURCE.parent/n,OUT/n)
changes=['Corrected front disc and bolts to the left side','Rebuilt both road tires as closed continuous meshes with shallow drainage channels','Retained original caliper castings; refined banjos, bleeder and hydraulic hoses, replacing the angular stock front hose','Replaced isolated wedge footpegs with open cages, teeth and hinge hardware; retained body UVs and custom normals','Added chain guide, hose clips, axle adjusters and cockpit fasteners','Added radiator fin rows and channels aligned to the original cores','Refined rubber microtexture, seat roughness, disc contact steel and dark carriers','Retained original chassis generation, user-approved supermoto styling and packed maps']
(OUT/'CHANGES.json').write_text(json.dumps(changes,indent=2),encoding='utf-8');(OUT/'BUILD.json').write_text(json.dumps({'source':str(SOURCE),'source_sha256':source_hash,'new_objects':len(collection.objects),'removed_footpeg_vertices':len(remove)},indent=2),encoding='utf-8')
note='Версия 09: сверка с фото Yamaha и реальных supermoto. Доработаны тормоза, шины, подножки, шланги, крепёж и материалы.\nТекущая модель сохраняет более раннюю гибридную основу. Детали подогнаны по фото; точность заводской CAD-модели не заявляется.\nИсточники и авторство сохранены рядом и внутри файла.\n'
(OUT/'ПРОЧТИ.txt').write_text(note,encoding='utf-8');bpy.data.texts.new('REALISM_09_NOTES').write(note+'\n'+'\n'.join(changes))
bpy.context.view_layer.update();bpy.ops.file.pack_all();sc=bpy.context.scene;cam=sc.camera;c=Vector((.77,0,.65));cam.data.type='PERSP';cam.location=c+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'PREVIEW.png')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_SUPERMOTO_REALISM_09.blend'));assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==source_hash
for label,c,d,scale in [('RIGHT',(.77,0,.65),(.2,-2,.3),2.3),('LEFT',(.77,0,.65),(-.12,2,.25),2.3),('FRONT_BRAKE',(1.43,.05,.36),(-.25,1,.20),.48),('REAR_DETAIL',(.29,0,.34),(-.3,-1,.3),.76),('COCKPIT',(1.05,0,1.12),(-.7,0,.8),.84)]:
 c=Vector(c);cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=c+Vector(d);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
cam.data.type='PERSP';c=Vector((.77,0,.65));cam.location=c+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'PREVIEW.png');bpy.ops.render.render(write_still=True)
print('REALISM09_READY',len(collection.objects),len(remove))
