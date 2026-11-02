from pathlib import Path
code=Path('work/encode_gas_demo21.py').read_text(encoding='utf-8')
code=code.replace('GAS_RAW.mp4','LOW_RAW.mp4').replace('DEMO_GAS_CONTROL_21.mp4','DEMO_LOWER_ANGLE_21.mp4').replace('VIDEO_GAS_VERIFIED.json','VIDEO_LOW_VERIFIED.json')
exec(compile(code,'encode_low_demo21','exec'))
