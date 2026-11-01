import ast, pathlib, types, math
p=pathlib.Path('outputs/YZ250_AUTO_AGENT_FIXED.py');text=p.read_text(encoding='utf-8');tree=ast.parse(text);compile(text,str(p),'exec')
worker=next(n.value.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='BLENDER_WORKER' for x in n.targets));compile(worker,'worker','exec')
v=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='validate');scope={'math':math};exec(compile(ast.Module(body=[v],type_ignores=[]),'validate','exec'),scope);validate=scope['validate']
validate([{'type':'add_cube','name':'TEST','location':[.7,0,1.2],'size':.15}],set())
for ops in ([{'type':'delete'}],[{'type':'add_cube','location':[0,0,0],'size':float('nan')}],[{'type':'move','name':'PHOTO','delta':[0,0,1]}]):
    try:validate(ops,{'PHOTO'})
    except ValueError:pass
    else:raise AssertionError(ops)
print('PASS: host/worker syntax; valid cube; rejected unknown command, NaN size, protected reference')
