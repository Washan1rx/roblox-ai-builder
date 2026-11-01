import importlib.util,json,pathlib
p=pathlib.Path('outputs/YZ250_AUTO_AGENT_FIXED.py').resolve();spec=importlib.util.spec_from_file_location('fixed',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
r=p.parent/'YZ250_AI_WORK'/'run_zgdprens';m.ROOT=r;m.worker=r/'_blender_worker.py'
report=m.run_blender(m.locate_blender(),r/'working_001.blend','inspect',{},'reopen_verify')
c=next(o for o in report['objects'] if o['name']=='OLLAMA_TEST_CUBE');assert c['dimensions']==[.15,.15,.15] and c['location']==[.7,0,1.2],c
print('PASS reopened saved blend:',c)
print('Original SHA256:',m.hash_file(pathlib.Path(m.config['blend_file'])))
readme=p.parent/'ЗАПУСК_И_ИСПРАВЛЕНИЯ.md';s=readme.read_text(encoding='utf-8').replace('В планировщик передаются первые 180 объектов.','В планировщик передаётся часть списка объектов в пределах 5500 символов.')
s+='\nПроверки выполнены: синтаксис основного файла и встроенного обработчика Blender; валидация куба и отклонение неизвестной команды, NaN и защищённого PHOTO; тест без модели; полный запуск через qwen3:8b с operations: 1. Сохранённый working_001.blend повторно открыт в Blender: OLLAMA_TEST_CUBE находится в [0.7,0,1.2], размеры [0.15,0.15,0.15]. SHA256 исходника до/после совпадает: 0e9fc872d362746e401c70a11ac29ee495527fdc1282fc35ed9e09701c0b7cb9.\n'
readme.write_text(s,encoding='utf-8')
