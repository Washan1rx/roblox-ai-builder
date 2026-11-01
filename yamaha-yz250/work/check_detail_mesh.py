import bpy,bmesh
for name in ['D05_FRONT_18_HOLE_FLANGE_-1','D05_REAR_18_HOLE_FLANGE_1','D05_FRONT_DISC_BOLT_0']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);print(name,'nonmanifold',sum(not e.is_manifold for e in bm.edges));bm.free()
