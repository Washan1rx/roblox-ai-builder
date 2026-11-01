from pathlib import Path
p=Path('outputs/YZ250_CHAT_CONTROL.py');s=p.read_text(encoding='utf-8-sig');s=s.replace("relevant=[o for o in scene['objects'] if o['name']==focus or any(w in o['name'].lower() for w in ('exhaust','silencer','expansion','joint'))]", "relevant=[o for o in scene['objects'] if o['name']==focus or o['name'] in task or any(w in o['name'].lower() for w in ('exhaust','silencer','expansion','joint'))]\n    relevant.sort(key=lambda o:(o['name'] not in task,o['name']!=focus,o['name']))")
p.write_text(s,encoding='utf-8');compile(s,str(p),'exec')
