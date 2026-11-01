from pathlib import Path
p=Path('work/rebuild_realism.py');s=p.read_text(encoding='utf-8')
s=s.replace("'S6_lower gearbox']:hide(o)","'S6_lower gearbox','30_AIRBOX_SIDE','31_FUEL_TANK_CORE']:hide(o)")
s=s.replace("seat=bpy.data.objects['YZ250_S4_01_SEAT_PROFILE'];seat.data.materials.clear();seat.data.materials.append(seatmat)","seat=bpy.data.objects['YZ250_S4_01_SEAT_PROFILE'];hide(seat)")
s=s.replace("coords=[(x,side*(.105+.035*math.exp(-((x-.72)/.38)**2)+.012*math.sin((z-.65)*8)),z) for x,z in outline]", "coords=[(x,side*(.105+(.055 if 'SHROUD' in name else 0)+.035*math.exp(-((x-.72)/.38)**2)+.012*math.sin((z-.65)*8)),z) for x,z in outline]")
s=s.replace("(1.08,side*.06,.72)","(1.08,side*.06,.72),(1.13,side*.065,.925)")
s=s.replace("side*.154","side*.208").replace("side*.153","side*.204").replace("side*.155","side*.207").replace("side*.156","side*.208").replace("side*.157","side*.209")
marker='# Keep source and previous model safe'
extra=r'''
# Smooth closed seat cushion rather than the previous flat polygon strip.
sections=[(-.15,.955,.04),(-.10,.96,.085),(.05,.947,.09),(.28,.939,.091),(.52,.946,.087),(.75,.963,.08),(.86,.983,.05)]
v=[];f=[];count=24
for x,z,width in sections:
    for j in range(count):
        a=j*math.tau/count
        v.append((x,width*math.cos(a),z+.022*math.copysign(abs(math.sin(a))**.5,math.sin(a))))
for i in range(len(sections)-1):
    for j in range(count):a=i*count+j;b=i*count+(j+1)%count;f.append((a,b,b+count,a+count))
f+=[tuple(reversed(range(count))),tuple((len(sections)-1)*count+j for j in range(count))]
o=obj('R04_SEAT_CUSHION',v,f,seatmat);m=o.modifiers.new('Cushion rounding','SUBSURF');m.levels=2
# A compact tank mostly inside the shrouds, with cap visible at the seat front.
box('R04_FUEL_TANK',(.82,0,.889),(.28,.17,.13),black,.035)
cylinders_mesh('R04_FUEL_CAP',[((.90,0,.956),(.90,0,.977))],.026,black,48)
for side in (-1,1):
    cylinders_mesh('R04_COVER_FACE_'+str(side),[((.746,side*.125,.481),(.746,side*.128,.481))],.068,alu,64)
# Correct mesh normals on all new closed parts.
import bmesh
for o in collection.objects:
    if o.type!='MESH':continue
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
'''
s=s.replace(marker,extra+'\n'+marker)
p.write_text(s,encoding='utf-8')
