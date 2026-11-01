import bpy,pathlib,json
images=[i for i in bpy.data.images if i.name.startswith('OFFICIAL_')]
assert len(images)==36
assert all(i.packed_file for i in images)
assert len(bpy.data.collections['OFFICIAL_360_REFERENCE_IMAGES'].objects)==36
assert bpy.data.scenes.get('MODEL_BLOCKOUT_NEEDS_REBUILD')
assert bpy.data.scenes.get('OFFICIAL_YZ250_2026_36_VIEWS')
print('PASS: reopened; 36 packed official images and gallery objects; original model scene preserved')
