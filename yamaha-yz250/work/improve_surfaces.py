from pathlib import Path
p=Path('work/rebuild_realism.py');s=p.read_text(encoding='utf-8')
a=s.index('def panel(');b=s.index('def solid_profile(',a)
s=s[:a]+'''def panel(name,outline,side,mat=blue):
    pts=[Vector((x,0,z)) for x,z in outline]
    tri=tessellate_polygon([pts]);vs=[];faces=[]
    def shape(p):
        x,z=p.x,p.z
        y=side*(.105+(.055 if 'SHROUD' in name else 0)+.035*math.exp(-((x-.72)/.38)**2)+.012*math.sin((z-.65)*8))
        return (x,y,z)
    for t in tri:
        corners=[pts[v] if isinstance(v,int) else v for v in t];grid={};n=6
        for i in range(n+1):
            for j in range(n+1-i):
                pt=corners[0]*(1-(i+j)/n)+corners[1]*(i/n)+corners[2]*(j/n)
                grid[i,j]=len(vs);vs.append(shape(pt))
        for i in range(n):
            for j in range(n-i):
                faces.append((grid[i,j],grid[i+1,j],grid[i,j+1]))
                if i+j<n-1:faces.append((grid[i+1,j],grid[i+1,j+1],grid[i,j+1]))
    o=obj(name,vs,faces,mat,True)
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bm.to_mesh(o.data);bm.free()
    m=o.modifiers.new('Molded plastic thickness','SOLIDIFY');m.thickness=.003
    m=o.modifiers.new('Thin rolled edge','BEVEL');m.width=.0018;m.segments=3
    return o
''' +s[b:]
s=s.replace("(.982,-.193,.42,.074),(.916,-.18,.392,.07),(.832,-.166,.408,.060)","(.982,-.173,.47,.055),(.916,-.16,.446,.055),(.832,-.15,.448,.048)")
s=s.replace("(.748,-.15,.453,.047)","(.748,-.14,.48,.038)")
p.write_text(s,encoding='utf-8')
