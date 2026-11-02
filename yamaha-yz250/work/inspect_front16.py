import bpy,json
for name in ('Frame','ForkUpper_Fat','ForkLower'):
 o=bpy.data.objects[name];m=o.data;adj=[[] for _ in m.vertices]
 for e in m.edges:
  a,b=e.vertices;adj[a].append(b);adj[b].append(a)
 unseen=set(range(len(m.vertices)));parts=[]
 while unseen:
  seed=unseen.pop();group=[seed];stack=[seed]
  while stack:
   for i in adj[stack.pop()]:
    if i in unseen:unseen.remove(i);group.append(i);stack.append(i)
  pts=[o.matrix_world@m.vertices[i].co for i in group]
  lo=[min(p[k] for p in pts) for k in range(3)];hi=[max(p[k] for p in pts) for k in range(3)]
  if len(group)>30:parts.append({'verts':len(group),'lo':[round(x,3) for x in lo],'hi':[round(x,3) for x in hi]})
 print(name,json.dumps(parts))
