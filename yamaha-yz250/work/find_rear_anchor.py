import bpy,numpy as np,random,math
from mathutils import Vector
bpy.context.view_layer.update();o=bpy.data.objects['Swingarm'];points=np.array([[p.x,p.z] for p in [o.matrix_world@v.co for v in o.data.vertices] if p.x<.22])
points=np.unique(np.round(points,5),axis=0);best=None;random.seed(42)
for _ in range(3000):
 p=points[random.sample(range(len(points)),3)];A=2*(p[1:]-p[0]);rhs=(p[1:]**2).sum(axis=1)-(p[0]**2).sum()
 try:c=np.linalg.solve(A,rhs)
 except np.linalg.LinAlgError:continue
 r=np.linalg.norm(p[0]-c)
 if not (-.03<c[0]<.18 and .24<c[1]<.36 and .08<r<.18):continue
 errors=np.abs(np.linalg.norm(points-c,axis=1)-r);score=(errors<.0015).sum()
 if best is None or score>best[0]:best=(int(score),c.tolist(),float(r))
print('Rear circle fit',best)
