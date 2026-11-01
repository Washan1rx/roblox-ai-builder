import bpy,bmesh,math,pathlib,json
from mathutils import Vector,Matrix
root=pathlib.Path(bpy.data.filepath).parent;o=bpy.data.objects['ForkUpper_Fat'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);seen=set();removed=0
for v in list(bm.verts):
 if not v.is_valid or v in seen:continue
 stack=[v];seen.add(v);component=[]
 while stack:
  n=stack.pop();component.append(n)
  for e in n.link_edges:
   other=e.other_vert(n)
   if other not in seen:seen.add(other);stack.append(other)
 pts=[o.matrix_world@v.co for v in component];c=sum(pts,Vector())/len(pts)
 if 18<=len(component)<=30 and 1.02<c.x<1.08 and abs(c.y)<.02 and 1.11<c.z<1.16:
  removed+=1;bmesh.ops.delete(bm,geom=component,context='VERTS')
bm.to_mesh(o.data);bm.free();print('Replaced old pad components:',removed)
col=bpy.data.collections.new('USER_RENTHAL_PAD');bpy.context.scene.collection.children.link(col)
mat=bpy.data.materials.new('PadBlackVinyl');mat.diffuse_color=(.003,.004,.005,1);mat.use_nodes=True
bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.003,.004,.005,1);bs.inputs['Roughness'].default_value=.63
if 'Specular IOR Level' in bs.inputs:bs.inputs['Specular IOR Level'].default_value=.18
# Rounded rectangular cover with a dark foam end, no oversized gray cap.
center=Vector((1.04,0,1.165));points=[]
for cx,cz,start in [(.026,.026,0),(-.026,.026,90),(-.026,-.026,180),(.026,-.026,270)]:
 for j in range(8):
  a=math.radians(start+j*90/7);points.append((cx+.013*math.cos(a),cz+.013*math.sin(a)))
v=[];f=[];n=len(points)
for y,scale in [(-.13,.88),(-.126,.98),(-.12,1),(.12,1),(.126,.98),(.13,.88)]:
 for x,z in points:v.append(tuple(center+Vector((x*scale,y,z*scale))))
for row in range(5):
 for j in range(n):f.append((row*n+j,row*n+(j+1)%n,(row+1)*n+(j+1)%n,(row+1)*n+j))
f += [tuple(reversed(range(n))),tuple(5*n+j for j in range(n))]
mesh=bpy.data.meshes.new('RoundedPadMesh');mesh.from_pydata(v,[],f);mesh.update();pad=bpy.data.objects.new('RENT_HAL_COVER',mesh);col.objects.link(pad);pad.data.materials.append(mat)
for p in pad.data.polygons:p.use_smooth=True
# Name uses the author's existing brand artwork, correctly oriented from both sides.
image=next(i for i in bpy.data.images if i.name.startswith("YZ's Hybrid Mod Diffuse"))
labelmat=bpy.data.materials.new('PadOriginalRenthalArtwork');labelmat.use_nodes=True;nodes=labelmat.node_tree.nodes;nodes.clear();out=nodes.new('ShaderNodeOutputMaterial');bs=nodes.new('ShaderNodeBsdfPrincipled');tex=nodes.new('ShaderNodeTexImage');tex.image=image;labelmat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.6;labelmat.node_tree.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
white=bpy.data.materials['UserGraphicWhite'];fontfile=pathlib.Path(r'C:\Windows\Fonts\arialbi.ttf')
for side in (-1,1):
 x=center.x+side*.0395;vs=[(x,-.108,center.z-.023),(x,.108,center.z-.023),(x,.108,center.z+.002),(x,-.108,center.z+.002)]
 m=bpy.data.meshes.new('RenthalLabel');m.from_pydata(vs,[],[(0,1,2,3)]);m.uv_layers.new()
 # Texture row is upside down in the atlas; rotate artwork 180 degrees.
 uvs=[(.994,.650),(.638,.650),(.638,.624),(.994,.624)]
 if side==1:uvs=[(.638,.650),(.994,.650),(.994,.624),(.638,.624)]
 for l,uv in zip(m.uv_layers.active.data,uvs):l.uv=uv
 decal=bpy.data.objects.new('RENT_HAL_NAME_'+str(side),m);col.objects.link(decal);decal.data.materials.append(labelmat)
 text=bpy.data.curves.new('PadMarkR','FONT');text.body='R';text.size=.033;text.align_x='CENTER'
 if fontfile.exists():text.font=bpy.data.fonts.load(str(fontfile))
 mark=bpy.data.objects.new('PAD_R_MARK_'+str(side),text);col.objects.link(mark);mark.location=(x,0,center.z+.006);right=Vector((0,side,0));up=Vector((0,0,1));mark.rotation_mode='QUATERNION';mark.rotation_quaternion=Matrix((right,up,right.cross(up))).transposed().to_quaternion();text.materials.append(white)
# Useful studio color range for the final comparison.
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.2;sc.render.film_transparent=False
worldbg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND');worldbg.inputs['Strength'].default_value=.13
cam=sc.camera;target=Vector((.77,0,.66));cam.location=target+Vector((1.1,-2,.65)).normalized()*5.3;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(root/'FINAL_PREVIEW.png')
bpy.ops.wm.save_as_mainfile(filepath=str(root/'YZ250_SUPERMOTO_AUTHOR_BASE.blend'))
for label,c,d,distance in [('FINAL_PREVIEW',target,Vector((1.1,-2,.65)),5.3),('FINAL_COCKPIT',Vector((1.04,0,1.10)),Vector((-.65,0,.8)),1.05)]:
 cam.location=c+d.normalized()*distance;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(root/(label+'.png'));bpy.ops.render.render(write_still=True)
print('PAD AND FINAL PREVIEWS SAVED')
