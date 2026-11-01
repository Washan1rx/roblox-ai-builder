from pathlib import Path
p=Path('outputs/YZ250_AUTO_AGENT_FIXED.py');s=p.read_text(encoding='utf-8')
s=s.replace("sc.render.engine='CYCLES' if False else 'BLENDER_EEVEE_NEXT'", "sc.render.engine=next(e for e in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE','BLENDER_WORKBENCH') if e in {v.identifier for v in sc.render.bl_rna.properties['engine'].enum_items})")
s=s.replace("except Exception as e:print('Planning/validation failed:',e);break", "except Exception as e:raise RuntimeError('Planning/validation failed: '+str(e)) from e")
s=s.replace("except Exception as e:print('Blender failed:',e);break", "except Exception as e:raise RuntimeError('Blender failed: '+str(e)) from e")
s=s.replace("if not output.exists():print('No output blend; stopping.');break", "if not output.exists():raise RuntimeError('No output blend')")
p.write_text(s,encoding='utf-8')
