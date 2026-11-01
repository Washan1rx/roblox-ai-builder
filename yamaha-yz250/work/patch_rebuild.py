from pathlib import Path
p=Path('work/rebuild_realism.py');s=p.read_text(encoding='utf-8-sig').replace("next(i for i,p in enumerate(pts) if (p-v).length<1e-6)","(v if isinstance(v,int) else next(i for i,p in enumerate(pts) if (p-v).length<1e-6))").replace("next(i for i,p in enumerate(pts) if (p-vv).length<1e-6)","(vv if isinstance(vv,int) else next(i for i,p in enumerate(pts) if (p-vv).length<1e-6))")
p.write_text(s,encoding='utf-8')
