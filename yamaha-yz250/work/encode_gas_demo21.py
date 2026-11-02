from pathlib import Path
code=Path('work/encode_demo21.py').read_text(encoding='utf-8')
code=code.replace('DEMO_RAW.mp4','GAS_RAW.mp4').replace('23.4','0')
code=code.replace('DEMO_SHIFT_21.mp4','DEMO_GAS_CONTROL_21.mp4').replace('VIDEO_VERIFIED.json','VIDEO_GAS_VERIFIED.json')
code=code.replace("(out/'VIDEO_GAS_VERIFIED.json').write_text", "meta['contents']=['Continuous Shift hold','Repeated W throttle pulses and releases','No brake input during wheelie','Final Shift release']\n(out/'VIDEO_GAS_VERIFIED.json').write_text")
exec(compile(code,'encode_gas_demo21','exec'))
