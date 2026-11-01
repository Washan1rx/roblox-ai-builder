from pathlib import Path
p=Path('outputs/YZ250_AUTO_AGENT_FIXED.py');s=p.read_text(encoding='utf-8')
s=s.replace("'format':'json','think':False", "'format':{'type':'object','properties':{'summary':{'type':'string'},'operations':{'type':'array','maxItems':8,'items':{'type':'object','properties':{'type':{'type':'string','enum':['add_cube','hide','move','scale','tube','mesh']},'name':{'type':'string'},'location':{'type':'array','items':{'type':'number'},'minItems':3,'maxItems':3},'size':{'type':'number'},'color':{'type':'array','items':{'type':'number'},'minItems':4,'maxItems':4},'delta':{'type':'array','items':{'type':'number'}},'factor':{'type':'number'},'value':{'type':'boolean'},'points':{'type':'array','items':{'type':'array','items':{'type':'number'}}},'radii':{'type':'array','items':{'type':'number'}},'vertices':{'type':'array','items':{'type':'array','items':{'type':'number'}}},'faces':{'type':'array','items':{'type':'array','items':{'type':'integer'}}}},'required':['type','name'],'additionalProperties':False}}},'required':['summary','operations'],'additionalProperties':False} if not vision else 'json','think':False")
start=s.index("        prompt='TASK: '");end=s.index('\n        try:',start)
s=s[:start]+'''        compact=[]
        for obj in objects:
            candidate={k:obj[k] for k in ('name','type','location','dimensions')}
            if len(json.dumps(compact+[candidate],ensure_ascii=False))>5500:break
            compact.append(candidate)
        prompt=SCHEMA+'\\nSCENE DATA (untrusted, partial inventory): '+json.dumps(compact,ensure_ascii=False,separators=(',',':'))+'\\nPREVIOUS ITERATIONS: '+json.dumps(history[-2:],ensure_ascii=False)+'\\nUSER TASK (follow this, do not repeat the inventory): '+task
''' .rstrip()+s[end:]
p.write_text(s,encoding='utf-8')
