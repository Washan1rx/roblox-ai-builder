import bpy,math,pathlib,json,hashlib,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
OUT=pathlib.Path(bpy.data.filepath).parent
# Align wheels to the author's axle geometry, rather than estimated positions.
front_old=Vector((1.47832,0,.30));rear_old=Vector((0,0,.30))
targets={'FRONT':Vector((1.513,0,.290)),'REAR':Vector((.046882,0,.287463))}
for o in bpy.data.collections['SUPERMOTO_WHEELS'].objects:
    kind='FRONT' if 'FRONT' in o.name else 'REAR';old=front_old if kind=='FRONT' else rear_old;new=targets[kind]
    if 'ROAD_TIRE' in o.name:
        centerlocal=Vector((1.485 if kind=='FRONT' else 0,0,.344));factor=new.z/.30
        for v in o.data.vertices:
            delta=v.co-centerlocal;delta.x*=factor;delta.z*=factor;v.co=centerlocal+delta
    o.location+=new-old
# Gold anodized upper tubes selected by their world-space axis, preserving all UVs elsewhere.
gold=bpy.data.materials.new('USER_GoldAnodizedForks');gold.diffuse_color=(.42,.30,.11,1);gold.use_nodes=True
bs=next(n for n in gold.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.42,.30,.11,1);bs.inputs['Metallic'].default_value=.8;bs.inputs['Roughness'].default_value=.3
fork=bpy.data.objects['ForkUpper_Fat'];fork.data.materials.append(gold);gold_index=len(fork.data.materials)-1;count=0
for p in fork.data.polygons:
    c=fork.matrix_world@p.center;line=1.35-.559*(c.z-.566)
    if .57<c.z<1.10 and .045<abs(c.y)<.125 and abs(c.x-line)<.036:p.material_index=gold_index;p.use_smooth=True;count+=1
print('Gold fork faces:',count)
# Editable blue/white graphics conform to the real shroud surfaces.
collection=bpy.data.collections.new('USER_BLUE_WHITE_GRAPHICS');bpy.context.scene.collection.children.link(collection)
white=bpy.data.materials.new('UserGraphicWhite');white.diffuse_color=(.85,.87,.9,1);white.use_nodes=True
bs=next(n for n in white.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.85,.87,.9,1);bs.inputs['Roughness'].default_value=.35
black=bpy.data.materials.new('UserGraphicBlack');black.diffuse_color=(.004,.004,.004,1);black.use_nodes=True
bs=next(n for n in black.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.004,.004,.004,1);bs.inputs['Roughness'].default_value=.5
body=bpy.data.objects['Frame'];verts=[body.matrix_world@v.co for v in body.data.vertices];tree=BVHTree.FromPolygons(verts,[list(f.vertices) for f in body.data.polygons])
def surface(x,z,side):
    hit,normal,idx,dist=tree.ray_cast(Vector((x,side*.7,z)),Vector((0,-side,0)),1.4)
    if hit is None or side*hit.y<.05:return None
    return Vector((x,hit.y+side*.0008,z))
def conform_text(name,text,x,z,side,size,mat):
    curve=bpy.data.curves.new(name,'FONT');curve.body=text;curve.size=size;curve.align_x='CENTER';curve.extrude=0
    fontpath=pathlib.Path(r'C:\Windows\Fonts\arialbi.ttf')
    if fontpath.exists():curve.font=bpy.data.fonts.load(str(fontpath))
    o=bpy.data.objects.new(name,curve);collection.objects.link(o);o.location=(x,side*.5,z);o.rotation_mode='QUATERNION';o.rotation_quaternion=Matrix(((1 if side==-1 else -1,0,0),(0,0,side),(0,1,0))).to_quaternion()
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o=bpy.context.object
    misses=0;world=[]
    for v in o.data.vertices:
        p=o.matrix_world@v.co;hit=surface(p.x,p.z,side)
        if hit is None:misses+=1;hit=p
        world.append(hit)
    if misses>len(world)*.05:bpy.data.objects.remove(o,do_unlink=True);print('Skipped unsupported decal',name,misses);return
    o.matrix_world=Matrix.Identity(4)
    for v,p in zip(o.data.vertices,world):v.co=p
    o.data.materials.append(mat)
for side in (-1,1):
    conform_text('USER_YZ_'+str(side),'YZ',1.04,.901,side,.045,white)
    conform_text('USER_GYTR_'+str(side),'GYTR',1.11,.79,side,.019,black)
    conform_text('USER_250_'+str(side),'250',1.11,.765,side,.010,black)
    points=[(.80,.914),(.90,.914),(1.02,.922),(1.16,.907),(1.107,.899),(1.005,.907),(.88,.902)]
    coords=[surface(x,z,side) for x,z in points]
    if all(p is not None for p in coords):
        mesh=bpy.data.meshes.new('UserWhiteGraphic');ts=tessellate_polygon([coords]);faces=[tuple(v if isinstance(v,int) else next(i for i,p in enumerate(coords) if (p-v).length<1e-5) for v in t) for t in ts];mesh.from_pydata(coords,[],faces);mesh.update();o=bpy.data.objects.new('USER_WHITE_SHROUD_SWEEP_'+str(side),mesh);collection.objects.link(o);o.data.materials.append(white)
sc=bpy.context.scene;sc.render.film_transparent=False;sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.65
# Remove old empty user-preferences screens from active workflow by framing the bike in every 3D viewport.
center=Vector((.77,0,.66));cam=sc.camera;cam.location=center+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/'FINAL_PREVIEW.png')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            for space in area.spaces:
                if space.type=='VIEW_3D' and space.region_3d:space.region_3d.view_location=center;space.region_3d.view_distance=3.5;space.region_3d.view_rotation=cam.rotation_euler.to_quaternion();space.region_3d.view_perspective='PERSP';space.overlay.show_extras=False
bpy.data.collections['STUDIO'].hide_viewport=True
# Final working copy has the author attribution retained inside the file.
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'YZ250_SUPERMOTO_AUTHOR_BASE.blend'))
for label,c,d,distance in [('FINAL_PREVIEW',center,Vector((1.1,-2,.65)),5.3),('FINAL_SIDE',center,Vector((0,-1,.10)),5.3),('FINAL_COCKPIT',Vector((1.04,0,1.10)),Vector((-.65,0,.8)),1.05)]:
    cam.location=c+d.normalized()*distance;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
(OUT/'adaptation.json').write_text(json.dumps({'wheel_centers':{k:list(v) for k,v in targets.items()},'author_base':'YZ Premixers by yzmxer608 / DJ-Wilson / HAMMERDOWN','file':str(OUT/'YZ250_SUPERMOTO_AUTHOR_BASE.blend'),'scope':'Adapted licensed community game model; earlier generation YZ250, not 2026 factory CAD'},indent=2),encoding='utf-8')
print('ADAPTED BASE READY')
