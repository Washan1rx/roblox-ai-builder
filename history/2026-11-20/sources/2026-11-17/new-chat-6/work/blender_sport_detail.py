"""Cabin and rear assemblies, sculpted as closed volumes."""


def rounded_sections(name, sections, tint, style="trim"):
    rows=[]
    for centre, a, b in sections:
        c=Vector(centre)
        rows.append([tuple(c+Vector(a)*math.copysign(abs(math.cos(t))**.52,math.cos(t))+
                            Vector(b)*math.copysign(abs(math.sin(t))**.52,math.sin(t)))
                     for t in [i*math.tau/32 for i in range(33)]])
    grid(name,rows,tint,style,True)
    for end in (rows[0],rows[-1]):
        panel(name+" seam cap",end[:-1],tint,style)


def replace_cabin_and_rear():
    global group
    for obj in tuple(scene.objects):
        if obj.type=="MESH" and (
            obj.get("Assembly")=="Interior" or obj.name.startswith((
                "Leather seat","Leather backrest","Integrated headrest","Padded dashboard",
                "Steering wheel","Three-spoke","Tail lamp","Curved rear valance","Rear bumper bands"))):
            bpy.data.objects.remove(obj,do_unlink=True)

    group="Interior"
    leather, bolster, stitch="32373F","3B424C","877663"
    for sx in (-1,1):
        x=sx*1.10
        housing("Seat rail base",[(-.78,x,3.26,.45,.081),(.36,x,3.28,.45,.081)],"3E4348","metal")
        rounded_sections("Sculpted bucket seat cushion",[
            ((x,3.47,z),(w,0,0),(0,h,0)) for z,w,h in (
                (-.90,.44,.07),(-.81,.58,.13),(-.55,.64,.16),(-.20,.65,.17),
                (.14,.60,.15),(.36,.51,.12),(.43,.42,.07))],leather)
        rounded_sections("Reclined lumbar support and shoulder shell",[
            ((x,y,z),(w,0,0),(0,0,d)) for y,z,w,d in (
                (3.45,.25,.46,.11),(3.59,.30,.57,.16),(3.81,.36,.62,.18),
                (4.12,.45,.60,.16),(4.37,.53,.53,.15),(4.48,.58,.39,.11),
                (4.51,.60,.23,.075))],leather)
        for side in (-1,1):
            bx=x+side*.44
            tube("Raised cushion bolster",[(bx,3.56,-.77),(bx+side*.075,3.63,-.55),
                    (bx+side*.10,3.66,-.24),(bx+side*.058,3.63,.09),(bx,3.56,.29)],
                 .13,bolster,"trim",16)
            tube("Padded backrest bolster",[(bx,3.63,.17),(bx+side*.073,3.83,.205),
                    (bx+side*.049,4.13,.31),(bx-side*.024,4.35,.40)],.117,bolster,"trim",16)
            tube("Seat double-stitched piping",[(bx-side*.087,3.65,.072),(bx-side*.060,3.87,.092),
                    (bx-side*.083,4.12,.20),(bx-side*.13,4.30,.284)],.012,stitch,"trim",8)
        for dx in (-.16,.16):
            tube("Head restraint chrome rods",[(x+dx,4.43,.55),(x+dx,4.67,.61)],.031,"9AA2AA")
        housing("Padded separate head restraint",[(.50,x,4.67,.19,.108),(.55,x,4.68,.28,.143),
                    (.71,x,4.69,.275,.135),(.78,x,4.69,.20,.095)],bolster)
        rail=sx*2.15
        tube("Seat belt webbing",[(rail,4.45,.71),(sx*2.02,4.21,.52),(sx*1.58,3.82,.03),
                                     (sx*1.03,3.50,-.22),(sx*.66,3.43,.27)],.028,"25282F","rubber",8)
        housing("Seat belt buckle",[(.23,sx*.56,3.55,.080,.099),(.37,sx*.56,3.55,.079,.094)],"31343B")
        housing("Red seat belt release",[(.227,sx*.56,3.59,.050,.042),(.247,sx*.56,3.59,.050,.04)],"AF3430")
        x=sx*2.40
        housing("Moulded door card",[(-1.53,x,3.20,.085,.22),(-1.28,x,3.21,.115,.27),
                   (.35,x,3.21,.11,.27),(.83,x,3.21,.08,.20)],"3D444B")
        x=sx*2.29
        housing("Soft-touch door armrest",[(-.92,x,3.38,.06,.042),(-.69,x,3.40,.105,.066),
                    (.18,x,3.39,.104,.057),(.46,x,3.37,.062,.046)],"51555C")
        tube("Door lever and handle",[(sx*2.285,3.44,-.94),(sx*2.20,3.48,-.89),
             (sx*2.20,3.48,-.53),(sx*2.30,3.45,-.45)],.041,"A0A3A4")
    housing("Rear bench cushions",[(1.35,0,3.29,1.78,.11),(1.49,0,3.36,1.91,.15),
              (2.48,0,3.36,1.87,.17),(2.68,0,3.39,1.65,.12)],leather)
    rounded_sections("Rear split backrest",[
        ((0,y,z),(w,0,0),(0,0,d)) for y,z,w,d in (
            (3.31,2.63,1.59,.11),(3.56,2.73,1.79,.16),(3.85,2.83,1.69,.14),
            (4.03,2.88,1.55,.10))],bolster)
    housing("Dashboard padded upper",[
        (-2.18,0,3.43,1.91,.10),(-2.00,0,3.52,2.10,.17),
        (-1.69,0,3.52,2.20,.20),(-1.35,0,3.47,2.15,.16)],"30343D")
    housing("Centre stack", [(-1.48,0,3.47,.43,.33),(-1.25,0,3.45,.43,.29),
                (-1.12,0,3.41,.39,.22)],"3A3E44")
    housing("Transmission console",[(-1.27,0,3.29,.33,.13),(-.65,0,3.37,.32,.16),
               (.29,0,3.40,.35,.18),(.99,0,3.42,.34,.16)],"34383F")
    housing("Leather console lid",[(.29,0,3.57,.25,.07),(.43,0,3.59,.31,.076),
                   (.92,0,3.58,.31,.075),(1.02,0,3.56,.25,.061)],"4B4E57")
    for x in (-.87,.87):
        housing("Recessed dash vent bezel",[(-1.324,x,3.55,.28,.084),(-1.292,x,3.55,.27,.08)],"23282E")
        for j in range(5):
            y=3.492+j*.026
            tube("Vent adjustable louvre",[(x-.22,y,-1.286),(x+.22,y,-1.286)],.009,"666E75",rings=6)
    for i in range(4):
        x=(i-1.5)*.15
        tube("HVAC knurled dial",[(x,3.41,-1.194),(x,3.41,-1.112)],.049,"797C81")
        tube("Black HVAC dial face",[(x,3.41,-1.11),(x,3.41,-1.103)],.036,"252A31")
    tube("Gear stalk",[(0,3.44,-.62),(.025,3.68,-.55)],.037,"92969C")
    housing("Gaiter leather folds",[(-.78,0,3.48,.18,.025),(-.65,0,3.53,.15,.075),
           (-.54,0,3.53,.12,.072),(-.43,0,3.47,.15,.027)],"2B2D36")
    rounded_sections("Leather gear knob",[
        ((.02,y,-.55),(w,0,0),(0,0,d)) for y,w,d in (
            (3.63,.052,.056),(3.68,.081,.074),(3.77,.087,.088),(3.80,.057,.053))],"454953")
    x,y,z=-1.09,3.81,-1.075
    steering=[(x+.342*math.cos(t),y+.342*math.sin(t),z+.23*.342*math.sin(t))
              for t in [i*math.tau/48 for i in range(49)]]
    tube("Wrapped steering wheel rim",steering,.047,"262A33","trim",12)
    tube("Steering wheel hub",[(x,y,z-.14),(x,y,z+.027)],.130,"4B5159")
    for i in range(3):
        a=i*math.tau/3+.48
        tube("Sculpted steering wheel spoke",[(x+.09*math.cos(a),y+.09*math.sin(a),z+.01),
                 (x+.23*math.cos(a),y+.23*math.sin(a),z+.014),
                 (x+.33*math.cos(a),y+.33*math.sin(a),z+.23*.33*math.sin(a))],.038,"565D66")
    for x in (-1.31,-1.08,-.85):
        tube("Pedal shank",[(x,3.38,-1.59),(x,3.16,-1.39)],.027,"69717B")
        housing("Ribbed pedal pad",[(-1.439,x,3.17,.071,.065),(-1.388,x,3.17,.071,.068)],"43494F","rubber")
    for dx in (-.25,.25):
        gx=-1.10+dx
        tube("Instrument bezel",[(gx,3.765,-1.347),(gx,3.765,-1.321)],.119,"89939B")
        tube("Instrument dial",[(gx,3.765,-1.319),(gx,3.765,-1.312)],.103,"222730")
        tube("Instrument needle",[(gx,3.765,-1.307),(gx+.061,3.796,-1.307)],.008,"DA624B")
    tube("Rearview mirror stem",[(0,4.40,-1.60),(0,4.30,-1.44)],.032,"393D45","trim")
    housing("Framed rear view mirror",[(-1.46,0,4.30,.24,.076),(-1.39,0,4.30,.22,.066)],"667582","metal")

    group="RearBumper"
    stations=(-2.65,-2.46,-2.17,-1.72,-1.19,-.62,0,.62,1.19,1.72,2.17,2.46,2.65)
    grid("Continuous rear bumper shell",[
        [(x,y,7.56-.063*x*x+dz) for y,dz in (
            (1.39,.001),(1.49,.13),(1.71,.205),(1.98,.20),
            (2.20,.135),(2.38,.071),(2.62,.039),(2.85,.022),(2.94,.006))]
        for x in stations],PAINT,"paint",True)
    grid("Recessed lower diffuser",[
        [(x,1.40,7.65-.056*x*x),(x,1.53,7.71-.056*x*x),(x,1.68,7.76-.056*x*x)]
        for x in (-2.25,-1.92,-1.39,-.68,0,.68,1.39,1.92,2.25)],"292E36","trim",True)
    housing("Number plate recess",[(7.734,0,2.07,.59,.225),(7.753,0,2.07,.58,.219)],"282D36")
    housing("Inset registration plate",[(7.754,0,2.07,.48,.149),(7.768,0,2.07,.48,.149)],"CFCDC0","metal")
    for x in (-1.69,1.69):
        tube("Brushed exhaust tip",[(x,1.37,7.28),(x,1.39,7.66)],.142,"A0A4A8",rings=24)
        tube("Exhaust outlet",[(x,1.39,7.663),(x,1.39,7.669)],.113,"26272A",rings=24)
    group="RearLighting"
    for sx in (-1,1):
        def contour(rx,ry,depth):
            return [(sx*(1.65+rx*math.copysign(abs(math.cos(t))**.45,math.cos(t))),
                  2.58+ry*math.copysign(abs(math.sin(t))**.62,math.sin(t)),
                  7.56-.063*(1.65+rx*math.copysign(abs(math.cos(t))**.45,math.cos(t)))**2+depth)
                  for t in [i*math.tau/32 for i in range(33)]]
        grid("Gasket and injection-moulded housing",
             [contour(.91,.245,.055),contour(.87,.221,.103),contour(.82,.182,.136)],
             "21252D","trim",True)
        panel("Smoked rear lens face",contour(.82,.181,.136)[:-1],"422326","lens")
        for xc,r,tint in ((1.16,.137,"BD272E"),(1.57,.148,"963239"),(1.99,.131,"B05E32")):
            z=7.56-.063*xc*xc+.151
            ring=[(sx*xc+r*math.cos(t),2.581+r*math.sin(t),z)
                  for t in [i*math.tau/36 for i in range(37)]]
            tube("Raised concentric lamp optic",ring,.018,tint,"lens",8)
            for j in range(-3,4):
                dx=j*.032
                h=.097*math.sqrt(max(0,1-(dx/r)**2))
                tube("Moulded lens prism",[(sx*xc+dx,2.58-h,z+.005),(sx*xc+dx,2.58+h,z+.005)],
                     .008,tint,"lens",6)

    # Close the decklid/bumper joint while retaining the bumper lower attachment line.
    for obj in scene.objects:
        if obj.type=="MESH" and obj.get("Assembly")=="RearBumper":
            for vertex in obj.data.vertices:
                vertex.co.z=.28*1.38+(vertex.co.z-.28*1.38)*1.11
            obj.data.update()
