from pathlib import Path
p=Path('work/rebuild_realism.py');s=p.read_text(encoding='utf-8');marker='# Correct mesh normals on all new closed parts.';s=s.replace(marker,Path('work/detail_insert.txt').read_text(encoding='utf-8-sig')+'\n'+marker);p.write_text(s,encoding='utf-8');compile(s,str(p),'exec')
