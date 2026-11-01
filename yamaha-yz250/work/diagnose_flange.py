import bpy,bmesh,collections
bm=bmesh.new();bm.from_mesh(bpy.data.objects['D05_FRONT_18_HOLE_FLANGE_-1'].data)
print(collections.Counter(len(e.link_faces) for e in bm.edges))
print(collections.Counter(tuple(sorted(len(e.link_faces) for e in f.edges)) for f in bm.faces))
