from pathlib import Path
code=Path('work/encode_gas_demo21.py').read_text(encoding='utf-8')
code=code.replace('GAS_RAW.mp4','DROP_RAW.mp4').replace('DEMO_GAS_CONTROL_21.mp4','DEMO_THROTTLE_CATCH_21.mp4').replace('VIDEO_GAS_VERIFIED.json','VIDEO_CATCH_VERIFIED.json')
code=code.replace('Final Shift release','Two 2.6-second throttle releases followed by throttle catches; ends in wheelie')
exec(compile(code,'encode_drop_demo21','exec'))
