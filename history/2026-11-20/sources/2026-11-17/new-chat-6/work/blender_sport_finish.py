"""Add service components and build packed PBR assets for the sport coupe."""
import numpy as np


def tube(name, path, radius, tint, style="metal", rings=12):
    rows = []
    for i,(x,y,z) in enumerate(path):
        prev, nxt = Vector(path[max(i-1,0)]),Vector(path[min(i+1,len(path)-1)])
        forward=(nxt-prev).normalized()
        fallback=Vector((0,1,0)) if abs(forward.y)<.92 else Vector((1,0,0))
        side=forward.cross(fallback).normalized()
        up=side.cross(forward)
        rows.append([tuple(Vector((x,y,z))+radius*(side*math.cos(j*math.tau/rings)+
                         up*math.sin(j*math.tau/rings))) for j in range(rings+1)])
    grid(name,rows,tint,style,True)


def housing(name, positions, tint, style="trim"):
    rows=[]
    for z,x,y,width,height in positions:
        rows.append([(x+width*math.copysign(abs(math.cos(a))**.35,math.cos(a)),
                      y+height*math.copysign(abs(math.sin(a))**.35,math.sin(a)),z)
                     for a in [j*math.tau/16 for j in range(17)]])
    grid(name,rows,tint,style,True)
    for edge in (rows[0],rows[-1]):
        panel(name+" end cap",edge[:-1],tint,style)


group="EngineBlock"
housing("Inline-six cast block",[(-5.94,0,1.75,.65,.34),(-5.83,0,1.84,.85,.45),
        (-3.27,0,1.84,.85,.45),(-3.16,0,1.79,.65,.34)],"63676D","metal")
housing("Cam cover",[(-5.89,0,2.32,.64,.11),(-5.7,0,2.37,.78,.19),(-3.40,0,2.37,.78,.19),
                     (-3.24,0,2.32,.64,.12)],"45474C")
for x in (-.50,.50):
    for j in range(6):
        z=-5.55+j*.38
        tube("Coil rail and fasteners",[(x,2.48,z),(x,2.64,z)],.074,"919393")
group="Cooling"
housing("Radiator core",[(-6.92,0,2.06,1.43,.62),(-6.68,0,2.06,1.44,.62)],"313C43","metal")
for j in range(13):
    y=1.56+j*.079
    tube("Radiator fin",[(-1.38,y,-6.933),(1.38,y,-6.933)],.017,"81898D",rings=6)
tube("Upper coolant hose",[(1.18,2.55,-6.62),(1.18,2.61,-6.17),(.92,2.64,-5.92),(.68,2.58,-5.71)],.12,"272C2E","rubber")
group="Battery"
housing("Battery housing",[(-6.33,-1.69,2.12,.46,.29),(-6.25,-1.69,2.12,.51,.32),
                           (-5.46,-1.69,2.12,.51,.32)],"323540")
for x,tint in ((-1.45,"913D35"),(-1.94,"999B96")):
    tube("Terminal posts",[(x,2.4,-6.02),(x,2.58,-6.02)],.085,tint)
group="Intake"
housing("Ribbed airbox",[(-6.24,1.72,2.27,.49,.25),(-5.58,1.72,2.27,.50,.25)],"303436")
for i in range(6):
    tube("Airbox ribs",[(1.31,2.53,-6.18+i*.104),(2.12,2.53,-6.18+i*.104)],.024,"45494D","trim")
tube("Metered intake hose",[(1.62,2.49,-5.57),(1.61,2.58,-5.24),(1.28,2.61,-5.05),(.84,2.56,-4.94)],.16,"363D40","rubber")
group="Exhaust"
for i in range(6):
    z=-5.65+i*.35
    tube("Exhaust header runners",[(-.72,2.1,z),(-1.00,2.04,z),(-1.17,1.63,z+.28),
                                  (-1.05,1.38,-3.30)],.086,"8F7466")
tube("Exhaust main pipe",[(-1.05,1.38,-3.31),(-.81,1.04,-2.25),(-.67,1.04,3.53),
                        (-1.02,1.11,5.55),(-1.53,1.23,7.57)],.115,"777D81")
housing("Resonator and muffler",[(4.65,-.77,1.11,.32,.13),(4.87,-.77,1.11,.51,.20),
                                 (5.91,-.77,1.11,.51,.20),(6.14,-.77,1.11,.31,.12)],"84898A","metal")
group="Transmission"
housing("Bellhousing and gearbox",[(-3.36,0,1.49,.73,.46),(-2.92,0,1.42,.68,.40),
                             (-2.44,0,1.32,.42,.31),(-.82,0,1.24,.32,.23)],"858A8A","metal")
tube("Prop shaft",[(0,1.20,-.82),(0,1.21,4.62)],.11,"515A60")
group="Underbody"
housing("Floor and transmission tunnel",[(-3.4,0,1.15,1.85,.10),(-3.10,0,1.18,2.58,.14),
                (3.22,0,1.18,2.54,.14),(3.54,0,1.16,2.2,.12)],"31363A")
for z in wheel_z:
    tube("Subframe crossmember",[(-2.3,1.34,z),(0,1.20,z), (2.3,1.34,z)],.16,"3C4348")
group="Steering"
tube("Steering rack", [(-2.66,1.57,-4.82),(-1.30,1.57,-4.55),(1.30,1.57,-4.55),(2.66,1.57,-4.82)],.105,"7C8384")
for side in (-1,1):
    for rear,z in enumerate(wheel_z):
        group=("Rear" if rear else "Front")+("Left" if side<0 else "Right")+"Suspension"
        x=side*2.60
        tube("Control arm",[ (side*1.20,1.32,z-.51),(x,1.50,z),(side*1.28,1.34,z+.45)],.104,"63676A")
        if rear or side>0:
            tube("Damper body",[(x,1.63,z),(x*.88,2.96,z)],.105,"686E73")
        if rear or side>0:
            spring=[(x*(1-.12*t)+.176*math.cos(t*math.tau*7),1.98+.90*t,z+.176*math.sin(t*math.tau*7))
                    for t in [j/112 for j in range(113)]]
            tube("Coil spring",spring,.034,"363B42",rings=8)
group="Interior"
housing("Centre console",[(-1.80,0,3.52,.42,.24),(-1.05,0,3.43,.37,.19),
                           (.90,0,3.38,.42,.15)],"39343B")
tube("Gear lever",[(0,3.53,-.62),(.03,3.87,-.55)],.048,"A7A6AB")
tube("Leather shift knob",[(.03,3.81,-.55),(.03,3.92,-.55)],.092,"34303A","trim")
for side in (-1,1):
    x=side*2.34
    tube("Door pull",[(x,3.37,-.82),(x*.94,3.47,-.72),(x*.94,3.47,-.12),(x,3.37,-.02)],.049,"6A625B","trim")
    tube("Seat belt webbing",[(side*2.05,4.45,.60),(side*1.56,4.05,.57),(side*.78,3.46,.19)],.031,"24252A","rubber")
for x in (-1.28,-1.02,-.81):
    tube("Pedal arms",[(x,3.41,-1.62),(x,3.18,-1.42)],.029,"5E6166")
    housing("Patterned pedal pads",[(-1.45,x,3.17,.080,.055),(-1.38,x,3.18,.082,.053)],"3F4142","rubber")
for i in range(5):
    x=(i-2)*.11
    tube("Climate knobs",[(x,3.59,-1.20),(x,3.59,-1.13)],.039,"595C62","trim")
tube("Rearview mirror stem",[(0,4.40,-1.60),(0,4.30,-1.44)],.036,"33343A","trim")
housing("Rearview mirror",[(-1.46,0,4.30,.23,.07),(-1.39,0,4.30,.22,.07)],"767F85","metal")

group="RearAero"
for side in (() if globals().get("hatch_variant") else (-1,1)):
    x=side*1.95
    housing("Spoiler stanchions",[(5.91,x,3.39,.115,.09),(6.13,x,3.72,.105,.34),
                                 (6.34,x,3.77,.085,.29)],LOW,"paint")
if not globals().get("hatch_variant"):
    grid("Spoiler aerofoil", [
        [(x,4.00+.09*(1-(x/2.62)**2),5.90),(x,4.07+.07*(1-(x/2.62)**2),6.16),
         (x,4.05+.05*(1-(x/2.62)**2),6.51),(x,3.99,6.68)]
        for x in (-2.62,-2.34,-1.66,0,1.66,2.34,2.62)],PAINT,"paint",True)
group="Hood"
for side in (() if globals().get("hatch_variant") else (-1,1)):
    for i in range(5):
        z=-4.85+i*.17
        grid("Hood extraction louvers", [[deck(side*x,z+dz,.023) for x in (1.1,1.35,1.68)]
                                        for dz in (0,.074)],"23282D","trim")

group="Interior"
for x,radius in ((-1.54,.151),(-1.18,.205),(-.78,.181)):
    for scale,tint,depth in ((1.13,"6A7076",-.006),(1,"292C34",.003)):
        rows=[[(x+radius*scale*math.cos(i*math.tau/24),3.675+radius*.67*scale*math.sin(i*math.tau/24),
                 -1.23+depth) for i in range(25)]]
        panel("Recessed instrument gauge",rows[0][:-1],tint)
    for t in range(9):
        a=.42+t*math.pi/9
        tube("Raised instrument tick",[(x+.81*radius*math.cos(a),3.675+.54*radius*math.sin(a),-1.22),
              (x+.92*radius*math.cos(a),3.675+.62*radius*math.sin(a),-1.22)],.007,"A7A9A5",rings=5)
    tube("Instrument needle",[(x,3.675,-1.217),(x+.67*radius,3.72,-1.217)],.010,"A44840",rings=6)

group="ServiceDamper"
tube("Front left damper shell",[(-2.79,1.57,-4.95),(-2.70,2.27,-4.95)],.114,"686E73")
tube("Front left damper rod",[(-2.70,2.15,-4.95),(-2.57,2.93,-4.95)],.055,"A1A6A9")
tube("Removable coil spring",[
    (-2.73+.16*t+.165*math.cos(t*math.tau*7),1.99+.79*t,-4.95+.165*math.sin(t*math.tau*7))
    for t in [i/112 for i in range(113)]],.034,"914A35",rings=8)

exec(compile(Path(__file__).with_name("blender_sport_detail.py").read_text(encoding="utf8"), "blender_sport_detail.py", "exec"))
replace_cabin_and_rear()
if globals().get("hatch_variant"):
    for obj in tuple(scene.objects):
        if obj.type!="MESH":
            continue
        assembly=obj.get("Assembly")
        if assembly=="RearLighting":
            bpy.data.objects.remove(obj,do_unlink=True)
        elif assembly=="RearBumper":
            for v in obj.data.vertices:
                y=v.co.z/.28
                v.co.z+=.28*(.19*max(0,y-1.38)/1.76-.065)
    group="RearLighting"
    for side in (-1,1):
        outline=[(1.05,2.71),(1.32,2.96),(2.06,3.10),(2.63,3.28),(2.87,3.23),(2.69,2.96),
                 (2.41,2.82),(1.68,2.71)]
        def rear_track(points,scale,depth):
            return [(side*(1.97+(x-1.97)*scale),2.92+(y-2.92)*scale,
                 7.56-.063*(1.97+(x-1.97)*scale)**2+depth) for x,y in points]
        grid("Wraparound rear lamp bezel",[rear_track(outline+outline[:1],r,d)
             for r,d in ((1,.065),(.96,.099),(.85,.119))],"202630","trim",True)
        panel("Dark red lamp housing",rear_track(outline,.85,.125),"542B35","lens")
        for count in range(2):
            grid("Sculpted red light bar",[
                [(side*x,y+off+count*.081,7.56-.063*x*x+.130) for off in (0,.030)]
                for x,y in ((1.16,2.75),(1.52,2.761),(1.90,2.817),(2.26,2.925),(2.56,3.002),(2.73,3.086))
            ],"D7424D","lens",True)
objects=[ob for ob in scene.objects if ob.type=="MESH" and ob.get("Assembly")!="Preview only"]
for ob in objects:
    if ob.name.startswith(("Rolled front valance","Bumper moulding","Amber bumper","Registration plate")):
        ob["Assembly"]="FrontBumper"
    elif ob.name.startswith(("Curved rear valance","Rear bumper bands")):
        ob["Assembly"]="RearBumper"
    elif ob.name.startswith(("Projector","Headlamp","Smoked polycarbonate")):
        ob["Assembly"]="FrontLighting"
    elif ob.name.startswith("Tail lamp"):
        ob["Assembly"]="RearLighting"
    elif ob.name.startswith(("Leather seat","Leather backrest","Integrated headrest","Padded dashboard","Steering wheel","Three-spoke")):
        ob["Assembly"]="Interior"

# UV atlas with padding in each material cell. Only the glass uses a second material.
keys=sorted({(ob["Tint"],ob["Finish"]) for ob in objects if ob["Finish"]!="glass"})
cells=16
assert len(keys)<=cells*cells, len(keys)
resolution=1024
dim=resolution//cells
rng=np.random.default_rng(48)
tiles={name:np.ones((resolution,resolution,4),dtype=np.float32)
       for name in ("ColorMap","NormalMap","RoughnessMap","MetalnessMap")}
tiles["NormalMap"][:,:,:2]=.5
tiles["MetalnessMap"][:,:,:3]=0
for idx,(tint,finish) in enumerate(keys):
    row,col=divmod(idx,cells)
    sy,sx=slice(row*dim,(row+1)*dim),slice(col*dim,(col+1)*dim)
    grain=rng.standard_normal((dim,dim)).astype(np.float32)
    yy,xx=np.mgrid[0:dim,0:dim]
    orange=np.sin(xx*.31)*np.cos(yy*.34)*.006 + grain*.003
    if finish=="rubber":
        orange+=.032*np.sin((xx+.47*yy)*.57)
    color=np.array([int(tint[j:j+2],16)/255 for j in (0,2,4)])
    tiles["ColorMap"][sy,sx,:3]=np.clip(color[None,None,:]+orange[:,:,None],0,1)
    rough={"paint":.27,"metal":.26,"trim":.61,"rubber":.82,"lens":.30}.get(finish,.55)
    tiles["RoughnessMap"][sy,sx,:3]=np.clip(rough+orange[:,:,None]*.85,0,1)
    tiles["MetalnessMap"][sy,sx,:3]={"paint":.10,"metal":.88,"lens":.19}.get(finish,0)
    dy,dx=np.gradient(orange)
    strength=1.75 if finish=="rubber" else .6
    tiles["NormalMap"][sy,sx,0]=.5-dx*strength
    tiles["NormalMap"][sy,sx,1]=.5-dy*strength

atlas=bpy.data.materials.new("Motor Bay vehicle PBR")
atlas.use_nodes=True
tree=atlas.node_tree
shader=tree.nodes["Principled BSDF"]
for name,pixels in tiles.items():
    img=bpy.data.images.new(name,width=resolution,height=resolution,alpha=False)
    img.colorspace_settings.name="sRGB" if name=="ColorMap" else "Non-Color"
    img.pixels.foreach_set(pixels.flatten())
    # Blender image pixels are linear for sRGB images; populate an encoded PNG explicitly.
    if name=="ColorMap":
        rgba=pixels.copy()
        rgb=rgba[:,:,:3]
        rgba[:,:,:3]=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        img.pixels.foreach_set(rgba.flatten())
    img.filepath_raw=str(out/(name+".png"))
    img.file_format="PNG"
    img.save()
    img.pack()
    tex=tree.nodes.new("ShaderNodeTexImage")
    tex.image=img
    if name=="NormalMap":
        normal=tree.nodes.new("ShaderNodeNormalMap")
        normal.inputs["Strength"].default_value=.18
        tree.links.new(tex.outputs["Color"],normal.inputs["Color"])
        tree.links.new(normal.outputs["Normal"],shader.inputs["Normal"])
    else:
        tree.links.new(tex.outputs["Color"],shader.inputs[
            {"ColorMap":"Base Color","MetalnessMap":"Metallic","RoughnessMap":"Roughness"}[name]])

key_index={key:i for i,key in enumerate(keys)}
glass=material(GLASS,"glass")
for ob in objects:
    mesh=ob.data
    is_glass=ob["Finish"]=="glass"
    uv=mesh.uv_layers.new(name="AtlasUV")
    low=Vector(tuple(min(v.co[k] for v in mesh.vertices) for k in range(3)))
    high=Vector(tuple(max(v.co[k] for v in mesh.vertices) for k in range(3)))
    bounds=high-low
    row,col=divmod(key_index.get((ob["Tint"],ob["Finish"]),0),cells)
    for poly in mesh.polygons:
        # Keep an entire continuous shell on one projection so material maps don't jump at quads.
        if ob.name.startswith("Sculpted quarter"):
            ax,ay=1,2
        elif ob.name.startswith(("Hood","Crowned")):
            ax,ay=0,1
        else:
            ax,ay=sorted(sorted(range(3),key=lambda j:bounds[j],reverse=True)[:2])
        for loop in poly.loop_indices:
            co=mesh.vertices[mesh.loops[loop].vertex_index].co
            u=(co[ax]-low[ax])/max(.00001,bounds[ax])
            v=(co[ay]-low[ay])/max(.00001,bounds[ay])
            uv.data[loop].uv=((col+.07+.86*u)/cells,(row+.07+.86*v)/cells)
    mesh.materials.clear()
    mesh.materials.append(glass if is_glass else atlas)

asset_name="MotorBayHatch" if globals().get("hatch_variant") else "MotorBaySport"
bpy.ops.wm.save_as_mainfile(filepath=str(out/(asset_name+".blend")),compress=True)
# Split meshes by service group and glazing. The editable source retains individual objects.
groups={}
for ob in objects:
    group=ob["Assembly"]
    if ob["Finish"]=="glass":
        group+="Glazing"
    groups.setdefault(group,[]).append(ob)
bpy.ops.object.select_all(action="DESELECT")
joined=[]
for name, items in groups.items():
    for ob in items:
        ob.select_set(True)
    bpy.context.view_layer.objects.active=items[0]
    if len(items)>1:
        bpy.ops.object.join()
    current=bpy.context.view_layer.objects.active
    current.name=name
    joined.append(current)
    current.select_set(False)
for ob in joined:
    ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/(asset_name+".glb")),export_format="GLB",
                          use_selection=True,export_materials="EXPORT",export_normals=True)
if not globals().get("hatch_variant"):
    for ob in joined:
        ob.select_set(ob.name in {"Interior","RearBumper","RearLighting"})
    bpy.ops.export_scene.gltf(filepath=str(out/"SportDetail.glb"),export_format="GLB",
                              use_selection=True,export_materials="EXPORT",export_normals=True)
print("Mesh groups:",[(ob.name,len(ob.data.polygons)) for ob in joined])
bpy.ops.render.render(write_still=True)
