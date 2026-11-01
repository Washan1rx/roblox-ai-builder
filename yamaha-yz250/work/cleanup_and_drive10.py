import bpy,bmesh,math,pathlib,json,hashlib,ast,shutil
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
ROOT=pathlib.Path.cwd();SOURCE=pathlib.Path(bpy.data.filepath);digest=hashlib.sha256(SOURCE.read_bytes()).hexdigest();OUT=ROOT/'outputs/YZ250_CLEAN_DRIVE_10';OUT.mkdir(exist_ok=True)
collection=bpy.data.collections.new('CLEANUP_AND_DRIVE_10');bpy.context.scene.collection.children.link(collection)
tree=ast.parse((ROOT/'work/high_detail.py').read_text(encoding='utf-8-sig'));names={'material','obj','cylinders_mesh','box','curve','solid_profile','oriented_ring','revolve'};exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),'helpers','exec'))
alloy=material('C10_Sprocket_alloy',(.39,.41,.43),.88,.32);steel=material('C10_Hardware',(.28,.30,.32),.9,.29);rubber=material('C10_Black_vinyl',(.004,.005,.006),0,.55);foam=material('C10_Grey_foam',(.32,.34,.33),0,.88)
removed=[]
for o in list(bpy.data.objects):
 if o.name.startswith(('R09_CHAIN_GUIDE','R09_Chain_guide','R09_GRIP_LOCKWIRE','R09_RADIATOR_FIN_ROWS','R09_RADIATOR_CHANNELS','R09_Radiator_top')):
  removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
# Preserve UVs and custom corner normals while removing only isolated source components.
def prune(name,predicate):
 o=bpy.data.objects[name];me=o.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);seen=set();positions=set();counts=[]
 for v in bm.verts:
  if v in seen:continue
  stack=[v];seen.add(v);arr=[]
  while stack:
   a=stack.pop();arr.append(a)
   for e in a.link_edges:
    b=e.other_vert(a)
    if b not in seen:seen.add(b);stack.append(b)
  pts=[o.matrix_world@v.co for v in arr];lo=Vector(tuple(min(p[k] for p in pts) for k in range(3)));hi=Vector(tuple(max(p[k] for p in pts) for k in range(3)))
  if predicate(len(arr),lo,hi):positions.update(tuple(round(c,5) for c in v.co) for v in arr);counts.append(len(arr))
 bm.free()
 if not positions:return []
 oldnorm=[n.vector.copy() for n in me.corner_normals];keep=[p for p in me.polygons if not all(tuple(round(c,5) for c in me.vertices[i].co) in positions for i in p.vertices)]
 new=bpy.data.meshes.new(name+'_C10_cleaned');new.from_pydata([tuple(v.co) for v in me.vertices],[],[list(p.vertices) for p in keep]);new.update()
 for m in me.materials:new.materials.append(m)
 for p,q in zip(new.polygons,keep):p.material_index=q.material_index;p.use_smooth=q.use_smooth
 loops=[li for p in keep for li in p.loop_indices]
 for old in me.uv_layers:
  uv=new.uv_layers.new(name=old.name)
  for p,i in zip(uv.data,loops):p.uv=old.data[i].uv
 new.normals_split_custom_set([oldnorm[i] for i in loops]);o.data=new
 return counts
# Detached protective wedges and the old angular rear hose; retain the axle, chain and original brake caliper.
pruned=prune('Swingarm',lambda n,lo,hi: n==16 and lo.z<.22 and hi.z<.33 or n==24 and lo.x>.11 and hi.x<.53)
# Retuck the two unfinished engine-bay cables below the tank instead of leaving their ends visible above it.
for name in ('B08_Throttle_cable','B08_Frame_wiring_loom'):
 o=bpy.data.objects.get(name)
 if o:
  spline=o.data.splines[0]
  for p in spline.bezier_points:
   if p.co.x>1.0:p.co.z=min(p.co.z,.909);p.co.y=.018
  spline.bezier_points[-1].co=(1.047,.018,.902)
  for p in spline.bezier_points:p.handle_left_type='AUTO';p.handle_right_type='AUTO'
# Replace the wire-like stock fuel vent with a soft rubber hose attached to the steering head.
vent_removed=prune('Frame',lambda n,lo,hi:n==32 and lo.x>.9 and lo.z>1.01 and hi.z<1.12)
curve('C10_FUEL_CAP_VENT',[(.926,0,1.023),(.925,0,1.064),(.963,0,1.085),(1.018,0,1.091),(1.067,0,1.079)],.0031,rubber)
# A real toothed rear sprocket sits in the chain plane, centred on the existing rear wheel axle.
center=Vector((.046882,.079,.287463));teeth=44;pitch=.015875;pitch_r=pitch/(2*math.sin(math.pi/teeth));root_r=.105;tip_r=.1145;inner_r=.085;thick=.0045
profile=[]
for i in range(teeth):
 for phase,r in ((0,root_r),(.12,root_r),(.23,.107),(.34,.1115),(.42,tip_r),(.54,tip_r),(.63,.1115),(.74,.107),(.86,root_r)):
  a=math.tau*(i+phase)/teeth;profile.append((a,r))
vs=[];faces=[];N=len(profile)
for y in (-thick/2,thick/2):
 for a,r in profile:
  for radius in (inner_r,r):vs.append(tuple(center+Vector((radius*math.cos(a),y,radius*math.sin(a)))))
for i in range(N):
 j=(i+1)%N;a=i*2;b=j*2;c=2*N
 faces.extend([(a,b,b+1,a+1),(c+a+1,c+b+1,c+b,c+a),(a,c+a,c+b,b),(a+1,b+1,c+b+1,c+a+1)])
sprocket=obj('C10_REAR_44T_SPROCKET',vs,faces,alloy,False)
bevel=sprocket.modifiers.new('Small machined edge breaks','BEVEL');bevel.width=.00025;bevel.segments=2
# Open six-arm spider, with an actual centre bore and 6 mounting bolts.
hub=revolve('C10_SPROCKET_HUB',center,[(.023,-.00225),(.048,-.00225),(.048,.00225),(.023,.00225)],alloy,96)
for i in range(6):
 a=i*math.tau/6;verts=[]
 for y in (-thick/2,thick/2):
  for r,ang in ((.041,a-.19),(.088,a-.095),(.088,a+.12),(.041,a+.27)):verts.append(tuple(center+Vector((r*math.cos(ang),y,r*math.sin(ang)))))
 arm=obj('C10_SPROCKET_ARM_'+str(i),verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],alloy,False)
 p=center+Vector((.0405*math.cos(a),0,.0405*math.sin(a)))
 cylinders_mesh('C10_SPROCKET_SPACER_'+str(i),[(tuple(p+Vector((0,-.034,0))),tuple(p))],.007,alloy,24)
 cylinders_mesh('C10_SPROCKET_BOLT_'+str(i),[(tuple(p+Vector((0,.0023,0))),tuple(p+Vector((0,.008,0))))],.0057,steel,6)
 oriented_ring('C10_SPROCKET_WASHER_'+str(i),p+Vector((0,.0025,0)),(0,1,0),.0067,.00075,steel,n=32,k=6)
# Replace the generic pad and all old floating lettering.
padcol=bpy.data.collections['USER_RENTHAL_PAD']
for o in list(padcol.objects):bpy.data.objects.remove(o,do_unlink=True)
pad_center=Vector((1.04,0,1.165));points=[]
for cx,cz,start in [(.023,.023,0),(-.023,.023,90),(-.023,-.023,180),(.023,-.023,270)]:
 for j in range(9):a=math.radians(start+j*90/8);points.append((cx+.012*math.cos(a),cz+.012*math.sin(a)))
verts=[];faces=[];n=len(points)
for y,scale in [(-.126,.91),(-.122,1),(.122,1),(.126,.91)]:
 for x,z in points:verts.append(tuple(pad_center+Vector((x*scale,y,z*scale))))
for row in range(3):
 for j in range(n):faces.append((row*n+j,row*n+(j+1)%n,(row+1)*n+(j+1)%n,(row+1)*n+j))
faces.extend([tuple(reversed(range(n))),tuple(3*n+j for j in range(n))]);cover=obj('C10_RENTHAL_P275_COVER',verts,faces,rubber)
for y in (-.1262,.1262):
 end=obj('C10_PAD_FOAM_END_'+str(y),[tuple(pad_center+Vector((x*.85,y,z*.85))) for x,z in points],[tuple(range(n))],foam,False)
# Official product photograph supplies the exact typography. UVs rectify its front printed panel; no guessed font/logo.
texdir=OUT/'textures';texdir.mkdir(exist_ok=True);shutil.copy2(ROOT/'work/renthal_p275_reference.jpg',texdir/'RENTHAL_P275_OFFICIAL_REFERENCE.jpg')
image=bpy.data.images.load(str(texdir/'RENTHAL_P275_OFFICIAL_REFERENCE.jpg'),check_existing=True);image.pack()
mat=material('C10_P275_Official_print',(.004,.004,.004),0,.57);bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image;mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
corners=[Vector((430/1520,1-1105/1520)),Vector((1262/1520,1-831/1520)),Vector((1262/1520,1-615/1520)),Vector((430/1520,1-861/1520))]
def print_panel(side,top=False):
 v=[];uvs=[];f=[];cols,rows=32,12
 for j in range(rows+1):
  t=j/rows
  for i in range(cols+1):
   s=i/cols;y=(s-.5)*.226*side
   if top:p=pad_center+Vector(((t-.5)*.047,y,.0352))
   else:p=pad_center+Vector((side*.0352,y,(t-.5)*.046))
   u,vv=(1-s,t) if top else (s,t)
   v.append(tuple(p));uvs.append(tuple(corners[0]*(1-u)*(1-vv)+corners[1]*u*(1-vv)+corners[2]*u*vv+corners[3]*(1-u)*vv))
 for j in range(rows):
  for i in range(cols):a=j*(cols+1)+i;f.append((a,a+1,a+cols+2,a+cols+1))
 o=obj('C10_RENTHAL_PRINT_'+('TOP' if top else str(side)),v,f,mat);layer=o.data.uv_layers.new()
 for loop in o.data.loops:layer.data[loop.index].uv=uvs[loop.vertex_index]
 return o
print_panel(-1);print_panel(1);print_panel(1,True)
# Cover edge piping is attached to the cover rather than floating outside it.
for y in (-.1225,.1225):curve('C10_PAD_EDGE_PIPING_'+str(y),[tuple(pad_center+Vector((x,y,z))) for x,z in points+[points[0]]],.00065,foam)
for name in ('CREDITS_AND_SOURCE.txt','REFERENCES.json'):shutil.copy2(SOURCE.parent/name,OUT/name)
refs=json.loads((OUT/'REFERENCES.json').read_text());refs['renthal_pad']='https://renthal.com/collections/moto-accessories/products/p275-team-issue-fatbar-pad-black-white-silver';refs['renthal_product_photo']='https://renthal.com/cdn/shop/files/DSC_6097.jpg?v=1779418880&width=1520';refs['rear_drive_reference']='https://www.richsyamaha.com/Parts/Parts-Diagrams/yamaha/motorcycles/2018/yz250-yz250j2/rear-wheel/8f6c53d9-0b86-446c-939d-3b4297e54529';(OUT/'REFERENCES.json').write_text(json.dumps(refs,indent=2),encoding='utf-8')
report={'source':str(SOURCE),'source_sha256':digest,'removed_objects':removed,'pruned_swingarm_components_vertices':pruned,'removed_old_vent_components':vent_removed,'sprocket':{'teeth':teeth,'center':list(center),'pitch_radius_m':pitch_r,'tip_radius_m':tip_r,'thickness_m':thick,'note':'44T visual supermoto fit to existing chain contour, not claimed stock gearing'},'pad':'Renthal P275 official design rectified from source photo'}
(OUT/'BUILD.json').write_text(json.dumps(report,indent=2),encoding='utf-8');bpy.data.texts.new('C10_CHANGES_AND_REFERENCES').write(json.dumps(report,indent=2)+'\n'+json.dumps(refs,indent=2));bpy.ops.file.pack_all();bpy.context.view_layer.update()
sc=bpy.context.scene;cam=sc.camera;c=Vector((.77,0,.65));cam.data.type='PERSP';cam.location=c+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'PREVIEW.png');bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_SUPERMOTO_CLEAN_DRIVE_10.blend'));assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==digest
for name,c,d,scale in [('CHAIN_DRIVE',(.12,.08,.31),(-.14,1,.21),.49),('RENT_HAL_PAD',(1.04,0,1.16),(-.8,0,.25),.40),('TOP_CLEAN',(.93,0,1.01),(-.1,0,1),.56),('LEFT',(.77,0,.65),(0,1,.04),2.35)]:
 c=Vector(c);cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=c+Vector(d);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True)
cam.data.type='PERSP';c=Vector((.77,0,.65));cam.location=c+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'PREVIEW.png');bpy.ops.render.render(write_still=True);print('C10_READY')
