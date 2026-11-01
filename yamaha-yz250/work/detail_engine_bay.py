import bpy,math,pathlib,json,hashlib,ast,shutil
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
ROOT=pathlib.Path.cwd();source=pathlib.Path(bpy.data.filepath);source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
out=ROOT/'outputs/YZ250_ENGINE_BAY_08';out.mkdir(exist_ok=True)
collection=bpy.data.collections.new('ENGINE_BAY_DETAIL_08');bpy.context.scene.collection.children.link(collection)
tree=ast.parse((ROOT/'work/high_detail.py').read_text(encoding='utf-8-sig'))
names={'material','obj','cylinders_mesh','box','curve','solid_profile','oriented_ring'}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),'helpers','exec'))
alu=material('B08_Cast_alloy',(.24,.255,.265),.72,.43)
steel=material('B08_Zinc_fasteners',(.43,.45,.47),.85,.28)
rubber=material('B08_Moulded_rubber',(.012,.014,.016),0,.77)
tank=material('B08_Black_polyethylene',(.022,.024,.026),0,.53)
brass=material('B08_Fuel_fittings',(.30,.22,.105),.72,.4)
hose=material('B08_Fuel_vent_tube',(.12,.065,.052),0,.49)
def cyl(n,a,b,r,m,s=32):return cylinders_mesh('B08_'+n,[(a,b)],r,m,s)
def bolt(n,p,axis=(0,0,1),r=.006):
 p=Vector(p);axis=Vector(axis).normalized();cyl(n+'_washer',p-axis*.001,p+axis*.001,r*1.3,steel,32);cyl(n+'_hex',p+axis*.001,p+axis*.006,r,steel,6)
def band(n,c,axis,r):
 oriented_ring('B08_'+n,c,axis,r,.0014,steel,48,8)
 c=Vector(c);box('B08_'+n+'_screw_housing',c+Vector((0,-r,0)),(.009,.005,.005),steel,.001)
# Lower tank moulding follows the space under the existing plastics. Upper edge is buried inside the original tank/seat silhouette.
solid_profile('B08_Tank_underside',[(.625,.913),(.955,.925),(1.005,.875),(.972,.812),(.895,.804),(.805,.819),(.705,.806),(.638,.839)],-.062,.062,tank,.009)
curve('B08_Tank_mould_seam',[(.64,-.062,.844),(.71,-.064,.815),(.81,-.064,.827),(.9,-.064,.812),(.973,-.062,.819)],.0012,rubber)
# Detail the existing cylinder head rather than adding another cylinder.
cyl('Head_gasket_reveal',(.926,0,.648),(.926,0,.651),.058,rubber,64)
cyl('Head_cast_cover',(.926,0,.651),(.926,0,.664),.057,alu,64)
cyl('Cylinder_upper_casting',(.926,0,.573),(.926,0,.651),.0525,alu,64)
cyl('Plug_boss',(.939,0,.659),(.945,0,.682),.0145,alu,32)
for i,a in enumerate((25,85,145,205,265,325)):
 ang=math.radians(a);bolt('Head_stud_'+str(i),(.926+.046*math.cos(ang),.046*math.sin(ang),.665),r=.005)
# Twin head stays join the head rear lug to the frame; open centre remains visible.
for side in (-1,1):
 y=side*.041
 solid_profile('B08_Head_stay_'+str(side),[(.786,.767),(.811,.779),(.895,.683),(.878,.666),(.854,.69)],y-.003,y+.003,alu,.002)
 bolt('Stay_frame_'+str(side),(.801,y,.764),(0,side,0),.006)
 bolt('Stay_head_'+str(side),(.879,y,.684),(0,side,0),.006)
# Spark cap and high-tension lead into a coil tucked below the tank.
curve('B08_Plug_cap',[(.944,0,.674),(.95,0,.702),(.966,0,.718)],.010,rubber)
box('B08_Ignition_coil',(.844,.016,.804),(.048,.039,.027),rubber,.007)
curve('B08_Ignition_lead',[(.966,0,.714),(.985,-.006,.749),(.958,-.024,.783),(.901,-.025,.789),(.851,-.001,.803)],.0038,rubber)
bolt('Coil_mount',(.833,-.014,.805),(0,-1,0),.004)
# Existing carb is behind the cylinder. Dress its upper cap, adjuster, cable and inlet boot.
cyl('Carb_cap',(.735,0,.593),(.735,0,.634),.020,alu,40)
cyl('Throttle_adjuster',(.735,0,.633),(.737,0,.650),.0045,steel,16)
cyl('Throttle_dust_boot',(.737,0,.647),(.74,0,.662),.0057,rubber,24)
curve('B08_Throttle_cable',[(.74,0,.659),(.76,.014,.719),(.807,.02,.781),(.905,.025,.801),(1.035,.03,.895),(1.10,.03,1.01)],.0027,rubber)
curve('B08_Intake_boot',[(.706,0,.579),(.677,0,.593),(.638,0,.607),(.606,0,.620)],.025,rubber)
for i,(x,z) in enumerate(((.7,.583),(.622,.614))):band('Intake_clamp_'+str(i),(x,0,z),(1,0,-.4),.0255)
# Fuel tap beneath tank, hose into the carb side fitting.
box('B08_Fuel_tap_body',(.711,-.047,.809),(.024,.022,.025),alu,.003)
cyl('Fuel_tap_spigot',(.712,-.05,.801),(.71,-.05,.785),.0035,brass,20)
box('B08_Fuel_tap_lever',(.704,-.062,.80),(.019,.004,.006),steel,.001)
cyl('Carb_fuel_inlet',(.726,-.031,.604),(.726,-.044,.604),.003,brass,16)
curve('B08_Fuel_hose',[(.71,-.05,.786),(.684,-.052,.754),(.687,-.051,.685),(.707,-.05,.628),(.726,-.044,.604)],.004,hose)
for i,p in enumerate(((.71,-.05,.785),(.726,-.044,.606))):band('Fuel_clip_'+str(i),p,(0,0,1),.0042)
# Breathers drain down behind the engine, clear of the hot chamber.
for i,side in enumerate((-1,1)):
 curve('B08_Carb_vent_'+str(i),[(.728,side*.026,.603),(.712,side*.049,.591),(.676,side*.052,.535),(.645,side*.043,.463),(.605,side*.04,.376)],.0022,hose)
# Coolant connection: cylinder head outlet to radiator inner lower outlet.
cyl('Coolant_neck',(.957,.025,.651),(.98,.028,.67),.012,alu)
curve('B08_Upper_coolant_hose',[(.976,.028,.665),(.997,.03,.70),(1.019,.035,.754),(1.034,.055,.773)],.012,rubber)
band('Coolant_head_band',(.984,.029,.684),(.5,0,1),.0128)
band('Coolant_radiator_band',(1.032,.052,.77),(1,1,0),.0128)
# Small loom follows the inside frame rail, terminating under the front tank shroud.
curve('B08_Frame_wiring_loom',[(.842,.025,.804),(.838,.038,.827),(.91,.042,.85),(1.005,.036,.898),(1.077,.025,.988)],.0033,rubber)
for i,p in enumerate(((.902,.043,.848),(1.005,.037,.897))):box('B08_Loom_clip_'+str(i),p,(.006,.011,.008),rubber,.001)
# Fit the new head to the inclined original casting, not the forward power-valve cover.
offset=Vector((-.045,0,-.05))
for o in collection.objects:
 if o.name.startswith(('B08_Head_gasket','B08_Head_cast','B08_Cylinder_upper','B08_Plug_boss','B08_Head_stud','B08_Stay_head')):o.location+=offset
 elif o.name.startswith('B08_Head_stay_'):
  for v in o.data.vertices:
   weight=max(0,min(1,(.77-v.co.z)/.08));v.co+=offset*weight
 elif o.name=='B08_Plug_cap':
  for p in o.data.splines[0].bezier_points:p.co+=offset
 elif o.name=='B08_Ignition_lead':
  for i,p in enumerate(o.data.splines[0].bezier_points):p.co+=offset*max(0,1-i/3)
 elif o.name=='B08_Coolant_neck':o.location+=offset
 elif o.name=='B08_Upper_coolant_hose':
  for i,p in enumerate(o.data.splines[0].bezier_points):p.co+=offset*(1-i/3)
 elif o.name.startswith('B08_Coolant_head_band'):o.location+=offset*2/3
for o in collection.objects:
 o['detail_reference']='Yamaha YZ250 engine photo / OEM carb and intake layout; fitted artistically to the existing hybrid base'
bpy.context.view_layer.update()
# Preserve source credit and pack every used external image.
shutil.copyfile(source.parent/'CREDITS_AND_SOURCE.txt',out/'CREDITS_AND_SOURCE.txt')
refs={'official_gallery':'https://yamahamotorsports.com/models/26-yz250/gallery','engine_closeup':'https://yamahamotorsports.com/media/images_products/2026-26-yz250/1200px/11-2026-YZ250TL-DPBSE-US-10-YY-00504.JPG.webp','carburetor':'https://www.revzilla.com/oem/yamaha/2010-yamaha-yz250/carburetor','intake':'https://www.motorcyclespareparts.eu/en/yamaha-parts/2010-yz250-off-road/intake'}
(out/'REFERENCES.json').write_text(json.dumps(refs,indent=2),encoding='utf-8')
notes='Доработана зона под баком: нижняя форма бака, головка и её крепления, впускной патрубок с хомутами, крышка карбюратора, трос газа, топливный кран и шланг, вентиляционные трубки, провод зажигания, охлаждение и проводка.\nРазмещение адаптировано к исходной гибридной игровой модели; это художественная реконструкция по фотографиям, не заводская CAD-копия.\nИсходная модель 07 и оригинал Downloads не перезаписаны.\n'
(out/'ПРОЧТИ.txt').write_text(notes,encoding='utf-8');t=bpy.data.texts.new('ENGINE_BAY_08_README');t.write(notes+'\n'+json.dumps(refs,indent=2))
for img in list(bpy.data.images):
 if not img.packed_file and img.size[0]==0 and not pathlib.Path(bpy.path.abspath(img.filepath)).is_file():bpy.data.images.remove(img)
bpy.ops.file.pack_all()
sc=bpy.context.scene;cam=sc.camera;sc.render.resolution_x=1600;sc.render.resolution_y=1200
c=Vector((.77,0,.66));cam.data.type='PERSP';cam.location=c+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=str(out/'PREVIEW.png');dest=out/'YZ250_SUPERMOTO_ENGINE_DETAIL.blend';bpy.ops.wm.save_as_mainfile(filepath=str(dest))
assert hashlib.sha256(source.read_bytes()).hexdigest()==source_hash
(out/'BUILD.json').write_text(json.dumps({'source':str(source),'source_sha256':source_hash,'detail_objects':len(collection.objects),'file':str(dest)},indent=2),encoding='utf-8')
for name,c,d,scale in [('ENGINE_RIGHT',Vector((.8,0,.683)),Vector((.12,-1.4,.23)),.64),('ENGINE_LEFT',Vector((.8,0,.683)),Vector((-.10,1.4,.23)),.64)]:
 cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=c+d;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
cam.data.type='PERSP';c=Vector((.77,0,.66));cam.location=c+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(out/'PREVIEW.png');bpy.ops.render.render(write_still=True)
print('ENGINE_BAY_08_READY',len(collection.objects))
