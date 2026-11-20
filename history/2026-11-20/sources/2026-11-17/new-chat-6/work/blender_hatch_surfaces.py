"""Exterior Class-A surfaces, five-door greenhouse, optics and wheel assemblies."""


def fascia_z(x,y):
    return -7.76+.075*x*x+.041*(y-1.76)**2


def skin(xsign,z,t,clearance=0):
    w,sill,h,_=profile(z)
    base=lower(z,sill)
    flare=.15*math.sin(math.pi*t)+.038*math.exp(-((t-.76)/.10)**2)
    x=xsign*(w-.11-(1-t)**3*.17+flare+clearance)
    y=base+t*(h-base)
    if z<-6.45:
        z=max(z,fascia_z(x,y)+.06)
    return x,y,z


for side in (-1,1):
    suffix="Left" if side<0 else "Right"
    for label,lo,hi in (("FrontWing",-7.69,-2.83),("FrontDoor",-2.808,.30),
                        ("RearDoor",.324,3.15),("RearQuarter",3.178,7.60)):
        group=label+suffix
        sequence=[lo]+[z for z in zs if lo<z<hi]+[hi]
        rows=[]
        for z in sequence:
            row=[]
            for i in range(16):
                t=i/15
                bent=z+(.26*(1-t) if label in {"FrontDoor","RearDoor"} else 0)
                if label in {"FrontWing","RearQuarter"}:
                    weight=max(0,1-abs(z-(hi if label=="FrontWing" else lo))/.58)
                    bent=z+weight*.26*(1-t)
                row.append(skin(side,bent,t))
            rows.append(row)
        grid(group+" formed steel",rows,PAINT,"paint",True)
        if "Door" in label:
            grid("Flush body-colour pull",[[skin(side,z,t,.014) for t in (.781,.829)]
                 for z in (hi-.53,hi-.45,hi-.20,hi-.13)],LOW,"paint",True)
    group="Sills"
    grid("Sculpted side skirt",[
        [(side*(profile(z)[0]-d),y,z) for d,y in ((.28,1.17),(.16,1.09),(.075,1.01),(.13,.94),(.30,.96))]
        for z in (-3.62,-3.41,-2.60,-1.10,1.20,2.64,3.35,3.59)],LOW,"paint",True)
    group="WheelLiners"
    for center in wheel_z:
        rows=[]
        for i in range(31):
            a=i*math.pi/30
            z=center+1.245*math.cos(a)
            w,_,_,_=profile(z)
            y=wheel_y+1.245*math.sin(a)
            rows.append([(side*(w-.27),y,z),(side*(w-.34),y-.052,z),(side*(w-.47),y-.087,z)])
        grid("Rolled wheel arch liner",rows,"232A30","trim",True)

# Pillars and glazing share an interpolated silhouette. The rear screen meets the hatch.
windows=[
    (-2.85,2.48,3.54,2.38,3.57),(-2.35,2.54,3.53,2.27,4.16),
    (-1.65,2.60,3.54,2.04,4.98),(-.94,2.60,3.57,1.94,5.42),
    (-.44,2.63,3.57,1.98,5.61),(.34,2.66,3.57,2.01,5.67),
    (1.31,2.72,3.58,2.03,5.67),(2.42,2.76,3.61,2.02,5.60),
    (3.67,2.79,3.62,1.97,5.46),(4.73,2.78,3.64,1.87,5.25),
    (5.44,2.72,3.66,1.67,4.83),(6.29,2.57,3.58,1.43,3.99),
    (6.56,2.42,3.54,1.48,3.67)]


def between(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def span(left,right):
    rows=windows[left:right+1]
    return [between(a,b,j/6) for a,b in zip(rows,rows[1:]) for j in range(6)]+[rows[-1]]


def screen(row,t):
    z,w,y,u,h=row
    return t*u,h+.12*(1-t*t),z


def sideglass(row, side,t,offset=0):
    z,w,y,u,h=row
    return side*(w+(u-w)*t+.07*math.sin(math.pi*t)+offset),y+(h-y)*t,z


for name,interval,finish,tint in (
    ("Windshield",(0,4),"glass",GLASS),("Roof",(4,9),"paint",PAINT),("HatchGlass",(9,12),"glass",GLASS)):
    group=name
    grid(name,[[screen(row,i/14) for i in range(-14,15)] for row in span(*interval)],tint,finish,True)
for side in (-1,1):
    label="Left" if side<0 else "Right"
    group="SideWindows"+label
    grid("Front and rear door glass",[[sideglass(row,side,t,-.009) for t in (.035,.27,.55,.80,.968)]
                                    for row in span(1,10)],GLASS,"glass",True)
    group="Pillars"+label
    for name,i,j in (("Raked A pillar",0,2),("Rear hatch side frame",9,12)):
        grid(name,[[sideglass(row,side,t,.016) for t in (0,.25,.5,.75,1)]
                   for row in span(i,j)],PAINT,"paint",True)
    for a,b in ((.10,.29),(3.22,3.36)):
        def at(z):
            return next(between(u,v,(z-u[0])/(v[0]-u[0])) for u,v in zip(windows,windows[1:]) if u[0]<=z<=v[0])
        grid("Black window divider",[[sideglass(at(z),side,t,.021) for t in (.018,.3,.65,.97)]
                                     for z in (a,(a+b)/2,b)],DARK,"trim",True)
    for name,t,d in (("Beltline rubber seal",.0,.035),("Roof window seal",.965,.029)):
        grid(name,[[sideglass(row,side,q,.016) for q in (t,t+d)] for row in span(1,11)],DARK,"trim",True)
    group="Mirrors"+label
    profile_mirror=((0,0),(.16,-.106),(.54,-.097),(.70,-.036),(.73,.07),(.60,.17),(.27,.18),(.06,.11),(0,0))
    grid("Aerodynamic mirror shell",[
          [(side*(2.52+k*factor),3.83+d*factor,z) for k,d in profile_mirror]
          for z,factor in ((-1.82,.39),(-1.72,.72),(-1.60,1),(-1.43,1),(-1.37,.90))],PAINT,"paint",True)
    panel("Mirror reflector",[(side*(2.52+k*.90),3.83+d*.90,-1.365) for k,d in profile_mirror[:-1]],"8D9EAC","metal")
group="HatchShell"
grid("Pressed hatch surround",[
    [(side*w,y,z),(side*u,h+.002,z)] for row in span(9,12) for z,w,y,u,h in [row]
    for side in [1]
],PAINT,"paint",True)
grid("Mirrored hatch surround",[
    [(-w,y,z),(-u,h+.002,z)] for row in span(9,12) for z,w,y,u,h in [row]
],PAINT,"paint",True)
group="RearAero"
grid("Roof mounted aerofoil",[
    [(x,y+.06*(1-(x/2.68)**2),z) for y,z in (
        (5.37,5.54),(5.52,5.59),(5.54,5.87),(5.47,6.46),(5.39,6.60),(5.34,6.33),(5.37,5.54))]
    for x in (-2.68,-2.55,-1.92,-1.10,0,1.10,1.92,2.55,2.68)],PAINT,"paint",True)
for side in (-1,1):
    grid("Hatch wing endplate and mount",[
        [(side*x,y,z) for x,y in ((2.01,4.81),(2.25,5.15),(2.64,5.43),(2.54,5.49))]
        for z in (5.46,5.62,5.99,6.28)],LOW,"paint",True)


def mask(name,outline,depth,tint,style="trim"):
    from mathutils.geometry import tessellate_polygon
    for a,b,c in tessellate_polygon([[Vector((x,y,0)) for x,y in outline]]):
        av,bv,cv=(Vector((*outline[q],0)) if isinstance(q,int) else q for q in (a,b,c))
        n=max(1,math.ceil(max((av-bv).length,(bv-cv).length,(cv-av).length)/.24))
        vertices, faces=[], []
        for i in range(n+1):
            for j in range(n-i+1):
                x,y,_=av+(bv-av)*(i/n)+(cv-av)*(j/n)
                vertices.append((x,y,fascia_z(x,y)-depth))
        for i in range(n):
            a0=i*(n+1)-i*(i-1)//2
            b0=a0+n-i+1
            for j in range(n-i):
                faces.append((a0+j,b0+j,a0+j+1))
                if j<n-i-1:
                    faces.append((a0+j+1,b0+j,b0+j+1))
        shape(name,vertices,faces,tint,style,smooth=True)


group="FrontBumper"
x_stations=[i*.125 for i in range(-24,25)]
grid("Continuously moulded front fascia",[
    [(x, y+abs(x)*s, fascia_z(x,y+abs(x)*s)+d)
     for y,s,d in ((1.02,.025,.025),(1.12,.022,-.014),(1.39,.012,-.039),(1.73,.009,-.025),
                   (2.06,.065,-.016),(2.30,.103,.002),(2.47,.144,.044))]
    for x in x_stations],PAINT,"paint",True)
group="Splitter"
grid("Continuous stepped front splitter",[
     [(x,y+.018*abs(x),fascia_z(x,y)+delta)
      for y,delta in ((.94,.13),(.89,-.18),(.93,-.25),(1.01,-.26),(1.06,-.11),(1.03,.13))]
     for x in x_stations],DARK,"trim",True)
group="FrontGrille"
centre=[(-1.68,1.23),(-1.93,1.81),(-1.66,2.02),(1.66,2.02),(1.93,1.81),(1.68,1.23)]
mask("Deep lower grille",centre,.073,"13161C")
def ribs(cx,y,half,step=.112):
    for i in range(-int(half/step),int(half/step)+1):
        x=cx+i*step
        d=.052
        outline=[(x+d*math.cos(t),y+.046*math.sin(t)) for t in [k*math.tau/6 for k in range(7)]]
        grid("Hex grille honeycomb rim",[
             [(xx,y+(yy-y)*r,fascia_z(xx,y+(yy-y)*r)-.090)
              for xx,yy in [(x+(u-x)*r,v) for u,v in outline]] for r in (1,.68)],"47515E","trim")
for j in range(6):
    ribs((j%2)*.053,1.34+j*.112,1.65)
mask("Upper gloss black cross-grille",[(-1.59,2.36),(-1.88,2.59),(0,2.56),(1.88,2.59),
     (1.59,2.36),(0,2.27)],.061,"151B23")
for j in range(3):
    mask("Upper grille blade",[(-1.56,2.35+j*.070),(1.56,2.35+j*.070),
                              (1.50,2.38+j*.070),(-1.50,2.38+j*.070)],.083,"333D49")
for side in (-1,1):
    group="FrontIntakes"
    outer=[(side*x,y) for x,y in ((1.99,1.24),(2.76,1.29),(2.91,1.43),(2.77,1.85),(2.54,1.97),(1.96,1.79))]
    mask("Side cooling duct cavity",outer,.10,"182029")
    grid("Side intake trim with rolled lip",[
        [(side*(2.41+(side*x-2.41)*r),1.60+(y-1.60)*r,
         fascia_z(side*(2.41+(side*x-2.41)*r),1.60+(y-1.60)*r)-d)
         for x,y in outer+outer[:1]] for r,d in ((1.065,.091),(1.01,.164),(.92,.177))],"303B4E","trim",True)
    for j in range(4):
        mask("Angled brake duct louvre",[(side*2.20,1.41+j*.11),(side*2.68,1.44+j*.11),
             (side*2.69,1.47+j*.11),(side*2.20,1.44+j*.11)],.129,"3B424C")

    group="FrontLighting"
    outline=[(1.43,2.40),(1.55,2.59),(2.20,2.68),(2.72,2.88),(3.00,2.93),
             (2.89,2.71),(2.64,2.52),(2.15,2.44),(1.70,2.40)]
    def lenses(t,depth):
        return [(side*(2.25+(x-2.25)*t),2.58+(y-2.58)*t,
            fascia_z(side*(2.25+(x-2.25)*t),2.58+(y-2.58)*t)-depth) for x,y in outline+outline[:1]]
    grid("Bevelled headlamp perimeter",[lenses(1,.067),lenses(.965,.118),lenses(.88,.13)],"252B31","trim",True)
    mask("Recessed dark headlamp liner",[(x,y) for x,y,_ in lenses(.88,.135)[:-1]],.135,"192530")
    for k,x in enumerate((1.82,2.13,2.45)):
        y=2.52+.093*k
        ring=[(side*(x+.095*math.cos(a)),y+.065*math.sin(a)) for a in [j*math.tau/22 for j in range(23)]]
        inner=[(side*(x+.068*math.cos(a)),y+.048*math.sin(a)) for a in [j*math.tau/22 for j in range(23)]]
        grid("Projector machined bezel",[[(xx,yy,fascia_z(xx,yy)-depth) for xx,yy in row]
             for row,depth in ((ring,.166),(inner,.160))],"A7B9C8","metal",True)
        mask("Projector lens element",inner[:-1],.159,"586F81","lens")
    grid("Swept LED daylight guide",[
        [(side*x,y+d,fascia_z(side*x,y+d)-.177) for d in (0,.036)]
        for x,y in ((1.55,2.56),(1.83,2.593),(2.14,2.635),(2.42,2.715),(2.73,2.819),(2.91,2.881))],
        "BDCDE2","lens",True)

group="Hood"
for name,a,b,tint in (("Hood intake surround",-5.64,-4.58,LOW),("Blacked intake slot",-5.59,-4.68,DARK)):
    grid(name,[[deck(w,z,.015 if name.startswith("Blacked") else .009) for w in widths]
         for z,widths in ((a,(-.69,.69)),((a+b)*.5,(-.85,.85)),(b,(-.72,.72)))],tint,"trim",True)
for j in range(5):
    z=-5.49+j*.138
    grid("Hood vent slats",[[deck(x,z+dz,.027) for x in (-.71,-.42,0,.42,.71)]
                            for dz in (0,.028)],"3B424B","trim")


def build_hatch_wheels():
    global group
    for side in (-1,1):
        x=side*2.9744
        for rear,z in enumerate(wheel_z):
            group = ("ServiceWheel" if side<0 else "RightFront") if not rear else ("LeftRear" if side<0 else "RightRear")
            def point_on(a,r,d):
                return x+side*d,wheel_y+r*math.cos(a),z+r*math.sin(a)
            ring_angles=[j*math.tau/72 for j in range(73)]
            def barrel(name,profile,tint,style):
                grid(name,[[point_on(a,r,d) for a in ring_angles] for d,r in profile],tint,style,True)
            barrel("Low profile tread and rounded sidewall",[
                (-.35,.87),(-.37,.96),(-.32,1.03),(-.23,1.059),(.17,1.061),(.26,1.044),
                (.32,1.003),(.35,.94),(.34,.855),(.29,.826)],"25292E","rubber")
            barrel("Flow-formed alloy barrel and lip",[
                (-.25,.74),(-.20,.793),(.15,.81),(.284,.858),(.337,.865),(.353,.838),
                (.350,.804),(.304,.798),(.265,.764),(.12,.751)],"9DAAB8","metal")
            for radius in (1.046,1.058):
                barrel("Circumferential tread grooves",[(-.105,radius),(-.070,radius),
                        (-.058,radius+.002)],"202328","rubber")
            drum("Geometric centre hub",x+side*.292,wheel_y,z,.09,.244,"79848D")
            for j in range(10):
                a=j*math.tau/10
                for k in (-1,1):
                    grid("Split forged spoke with bevel",[
                        [point_on(a+k*(offset+turn),r,d+depth) for turn,depth in
                         ((-.064,-.028),(-.039,0),(.039,0),(.064,-.028))]
                        for r,offset,d in ((.207,.058,.343),(.31,.059,.324),(.51,.098,.276),
                                           (.705,.114,.267),(.806,.108,.288))],"9AA7B4","metal",True)
            if group!="ServiceWheel":
                for j in range(4):
                    a=j*math.pi/2+.71
                    _,hy,hz=point_on(a,.27,.35)
                    drum("Machined lug",x+side*.366,hy,hz,.035,.052,"A3ADB7")
            group=("ServiceBrake" if group=="ServiceWheel" else group+"Brake")
            barrel("Ventilated two-piece rotor",[(.036,.31),(.06,.652),(.088,.655),(.102,.628),(.101,.31)],
                   "7E8995","metal")
            for j in range(24):
                a=j*math.tau/24
                grid("Cross-drilled rotor pores",[[point_on(a+k,r,.107) for k in (-.015,.015)]
                     for r in (.505,.531)],"424B55","trim")
            def caliper(rad):
                return [point_on(a,rad,d) for a,d in ((-.48,.025),(-.44,.18),(-.34,.234),
                                                        (.24,.234),(.31,.18),(.33,.025))]
            grid("Cast red fixed brake caliper",[caliper(r) for r in (.544,.616,.703,.741)],"B74B40","paint",True)
