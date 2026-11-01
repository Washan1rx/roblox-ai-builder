from pathlib import Path
s=Path('work/build_reference_stage.py').read_text(encoding='utf-8-sig')
helpers=s[s.index('def material('):s.index("blue=material('S15_")]
Path('work/rebuild_helpers.txt').write_text(helpers,encoding='utf-8')
