from pathlib import Path
s=Path('work/build_wheels.py').read_text(encoding='utf-8')
helpers=s[s.index('def material('):s.index('specs=[]')]
script='''import bpy, math, json, pathlib, hashlib
from mathutils import Vector,Matrix
OUT=pathlib.Path(r'C:\\Users\\vladr\\Documents\\Codex\\2026-11-01\\referenced-chatgpt-conversation-this-is-an\\outputs\\YZ250_MOTORCYCLE_STAGE01')
collection=bpy.data.collections.new('YZ250_STAGE14_FRONT_ASSEMBLY');bpy.context.scene.collection.children.link(collection)
'''+helpers+'''
gold=material('S14_ForkGold',(.55,.37,.12),.75,.28)
chrome=material('S14_ForkChrome',(.57,.60,.64),.9,.2)
dark=material('S14_ForkCasts',(.12,.13,.15),.65,.38)
grip=material('S14_GripRubber',(.018,.019,.021),0,.9)
front=bpy.data.objects['FRONT_AXLE'].matrix_world.translation.copy()
head=bpy.data.objects['STEERING_HEAD_APPROX'].matrix_world.translation.copy()
# Direction from the project steering-head marker to front axle.
# Width and tube sizes are a modeling approximation, not OEM dimensions.
upper=Vector((head.x+.028,0,head.z+.05))
lower=Vector((front.x,0,front.z))
axis=(upper-lower).normalized()
for side in (-1,1):
    bottom=lower+Vector((0,side*.073,0));top=upper+Vector((0,side*.073,0))
    join=bottom+axis*.315
    cylinders_mesh('S14_FORK_UPPER_'+str(side),[(join,top)],.023,gold,48)
    cylinders_mesh('S14_FORK_SLIDER_'+str(side),[(bottom+axis*.035,join+axis*.06)],.014,chrome,40)
    cylinders_mesh('S14_FORK_AXLE_LUG_'+str(side),[(bottom-axis*.009,bottom+axis*.065)],.024,dark,32)
    seal=join+axis*.006
    cylinders_mesh('S14_FORK_SEAL_'+str(side),[(seal-axis*.006,seal+axis*.006)],.025,grip,32)
    # Front brake caliper near lower fork leg, same side as rotor.
    if side==-1:
        caliper=bottom+Vector((-.069,-.01,.061))
        cylinders_mesh('S14_FRONT_CALIPER',[(caliper+Vector((0,-.013,0)),caliper+Vector((0,.013,0)))],.031,dark,8)
for label,offset in [('UPPER',.025),('LOWER',.14)]:
    c=upper-axis*offset
    cylinders_mesh('S14_TRIPLE_CLAMP_'+label,[(c+Vector((0,-.10,0)),c+Vector((0,.10,0)))],.018,hubmat,12)
cylinders_mesh('S14_FRONT_AXLE',[(lower+Vector((0,-.10,0)),lower+Vector((0,.10,0)))],.010,chrome,32)
cylinders_mesh('S14_STEERING_STEM',[(upper-axis*.18,upper+axis*.02)],.018,dark,32)
# Swept continuous handlebar, not generated model code.
barcenter=upper+Vector((-.045,0,.047))
points=[barcenter+Vector((-.04,-.33,.005)),barcenter+Vector((-.035,-.22,.008)),barcenter+Vector((0,-.10,0)),barcenter,barcenter+Vector((0,.10,0)),barcenter+Vector((-.035,.22,.008)),barcenter+Vector((-.04,.33,.005))]
cylinders_mesh('S14_HANDLEBAR',list(zip(points,points[1:])),.011,chrome,24)
for side in (-1,1):
    a=barcenter+Vector((-.04,side*.23,.006));b=barcenter+Vector((-.04,side*.335,.006))
    cylinders_mesh('S14_GRIP_'+str(side),[(a,b)],.017,grip,32)
    cylinders_mesh('S14_BAR_RISER_'+str(side),[(upper+Vector((0,side*.035,0)),barcenter+Vector((0,side*.035,0)))],.013,dark,24)
# All parts attached as a modeling assembly, no joins to original objects.
bpy.context.view_layer.update()
assert len(collection.objects)==22,len(collection.objects)
for o in collection.objects:assert all(math.isfinite(v) for vertex in o.data.vertices for v in vertex.co)
output=OUT/'YZ250_STAGE02_ROLLING_CHASSIS.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(output))
'''
# Reuse only the validated preview section, no new wheel construction.
render=s[s.index('# Diagnostic renders in memory only:'):s.index("assert sha(SOURCE)")]
script+=render.replace("label+'.png'","'CHASSIS_'+label+'.png'")
script+="\nprint('FORK AND HANDLEBAR SAVED:',output)\n"
Path('work/build_front_assembly.py').write_text(script,encoding='utf-8')
compile(script,'fork','exec')
