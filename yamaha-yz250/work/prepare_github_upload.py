import pathlib,shutil,hashlib,json,re
root=pathlib.Path.cwd();repo=root/'work/github-upload';target=repo/'yamaha-yz250';target.mkdir(exist_ok=True)
records=[];blocked=[]
patterns=[rb'ghp_[A-Za-z0-9]{30,}',rb'github_pat_[A-Za-z0-9_]{30,}',rb'sk-[A-Za-z0-9]{30,}',rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----']
for folder in ('outputs','work'):
 for src in sorted((root/folder).rglob('*')):
  if not src.is_file():continue
  rel=src.relative_to(root)
  if any(p in {'github-upload','__pycache__','.git','node_modules'} for p in rel.parts) or src.suffix in {'.pyc','.key','.pem'} or src.name.startswith('.env') or any(p.startswith('gate_test_') for p in rel.parts):continue
  data=src.read_bytes()
  if src.suffix.lower() in {'.py','.json','.md','.txt','.ps1','.mjs','.js','.html','.log'} and any(re.search(p,data) for p in patterns):blocked.append(str(rel));continue
  dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest)
  records.append({'path':rel.as_posix(),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
if blocked:raise RuntimeError('Potential secret patterns in: '+repr(blocked))
if (root/'AGENTS.md').exists():shutil.copy2(root/'AGENTS.md',target/'AGENTS.md')
(target/'FILE_MANIFEST.json').write_text(json.dumps({'files':records,'file_count':len(records),'total_bytes':sum(r['bytes'] for r in records),'excluded':'Git clone, Python bytecode caches and temporary gate-test directories'},ensure_ascii=False,indent=2),encoding='utf-8')
(target/'.gitattributes').write_text('''# Large binary source/design files are stored using Git LFS.
*.blend filter=lfs diff=lfs merge=lfs -text
*.blend1 filter=lfs diff=lfs merge=lfs -text
*.fbx filter=lfs diff=lfs merge=lfs -text
*.psd filter=lfs diff=lfs merge=lfs -text
*.7z filter=lfs diff=lfs merge=lfs -text
*.zip filter=lfs diff=lfs merge=lfs -text
*.png binary
*.jpg binary
*.webp binary
*.py text eol=lf
*.md text eol=lf
*.json text eol=lf
*.txt text eol=lf
''',encoding='utf-8')
if not (target/'CREDITS_AND_SOURCE.txt').exists():
 shutil.copy2(root/'outputs/YZ250_REALISM_09/CREDITS_AND_SOURCE.txt',target/'CREDITS_AND_SOURCE.txt')
(target/'README.md').write_text('''# Yamaha YZ250 Supermoto

Файлы проекта Blender: модели, текстуры, ракурсы, исходные материалы и скрипты.

## Текущая версия

- [Модель Blender — версия 09](outputs/YZ250_REALISM_09/YZ250_SUPERMOTO_REALISM_09.blend)
- [Экспорт FBX](outputs/YZ250_REALISM_09/YZ250_SUPERMOTO_REALISM_09.fbx)
- [Снимки со всех сторон](outputs/YZ250_REALISM_09/ALL_SIDES)
- [Архив снимков](outputs/YZ250_REALISM_09/YZ250_09_ALL_SIDES.zip)
- [Отчёт проверки](outputs/YZ250_REALISM_09/VERIFIED.json)

![Текущая модель](outputs/YZ250_REALISM_09/PREVIEW.png)

## Состав

`outputs/` — результаты всех этапов, включая предыдущие версии, текстуры, документацию и управление Ollama–Blender. `work/` — скрипты построения, проверки, исследования и исходные материалы. `FILE_MANIFEST.json` содержит размеры и SHA256 файлов до загрузки.

По просьбе пользователя новые завершённые этапы работы над этим проектом также сохраняются в эту папку GitHub. Правило записано в `AGENTS.md`. Фоновая синхронизация изменений вне работы ассистента не настроена.

Для скачивания больших файлов используйте Git с установленным Git LFS: после клонирования выполните `git lfs pull`. В веб-интерфейсе GitHub большие файлы также можно скачивать отдельно. ZIP репозитория может не содержать сами объекты LFS.

## Статус модели

Версия 09 проверена повторным открытием Blender и обратным импортом FBX. Это доработка игровой гибридной основы по фотографиям, а не точная заводская CAD-модель. Для Roblox Studio ещё нужна оптимизация: каждая подробная шина содержит около 178 тысяч треугольников. Физика езды, столкновения и управление в Roblox не настроены; импорт в Studio пока не проверен.

Скрипты сохраняют исторические локальные пути Windows; перед запуском на другом компьютере их нужно адаптировать. Файл Blender содержит упакованные основные текстуры. Предыдущие версии оставлены для восстановления и сравнения.

## Исходные материалы

Указание авторства и разрешения исходной модели сохранено в [CREDITS_AND_SOURCE.txt](CREDITS_AND_SOURCE.txt). Ссылки на фотографии и схемы находятся в `REFERENCES.json` соответствующих версий. Права на сторонние фотографии, модели и товарные знаки принадлежат их владельцам; наличие файлов в этом репозитории не создаёт новой общей лицензии на них.
''',encoding='utf-8')
latest_file=root/'outputs/YZ250_CHAT_CONTROL/latest_result.json'
if latest_file.exists():
 latest=json.loads(latest_file.read_text(encoding='utf-8'));current=pathlib.Path(latest['blend']);relative=current.relative_to(root).as_posix();version=latest.get('version',9)
 readme=(target/'README.md').read_text(encoding='utf-8')
 readme=readme.replace('outputs/YZ250_REALISM_09',current.parent.relative_to(root).as_posix()).replace('YZ250_SUPERMOTO_REALISM_09',current.stem).replace('YZ250_09_ALL_SIDES',f'YZ250_{version}_ALL_SIDES').replace('версия 09',f'версия {version}').replace('Версия 09',f'Версия {version}')
 (target/'README.md').write_text(readme,encoding='utf-8')
studio_fix=root/'outputs/YZ250_STUDIO_FIX_13/VERIFIED.json'
if studio_fix.exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 readme=readme.replace('импорт в Studio пока не проверен.', 'Импорт проверен в Place2; исправление 13 восстановило материалы и статичную сборку. Управление ездой не установлено.')
 section='''## Исправление Roblox Studio — версия 13

Шесть текстур загружены в аккаунт mkloher249 и применены в Place2. В Play проверены 263 детали одной сборки, 262 сварные связи и отсутствие смещения. Это статичная модель без управления ездой. Основной Blender/FBX остаётся версией 12; сложность геометрии не уменьшалась.

- [Инструкция и ограничения](outputs/YZ250_STUDIO_FIX_13/README_RU.md)
- [Скрипт восстановления](outputs/YZ250_STUDIO_FIX_13/APPLY_STUDIO_FIX.luau)
- [Проверка](outputs/YZ250_STUDIO_FIX_13/VERIFIED.json)
- [Текстуры и их Roblox ID](outputs/YZ250_STUDIO_FIX_13/ROBLOX_TEXTURE_IDS.json)

![Результат в Studio](outputs/YZ250_STUDIO_FIX_13/PREVIEW.png)

'''
 readme=readme.replace('## Текущая версия',section+'## Текущая версия Blender')
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_DRIVE_14/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Езда в Roblox Studio — версия 14

В Place2 установлено управление: E — сесть, W/S — газ и тормоз/задний ход, A/D — руль, Shift — тормоз, пробел — слезть. Подвеска по двум лучам, помощь равновесия и простые невидимые коллизии. Проверено одним игроком на ровной поверхности. Геометрия пока не сокращалась.

- [Инструкция, настройки и ограничения](outputs/YZ250_DRIVE_14/README_RU.md)
- [Установщик](outputs/YZ250_DRIVE_14/INSTALL_DRIVE_14.luau)
- [Проверка заезда](outputs/YZ250_DRIVE_14/VERIFIED.json)

'''
 readme=readme.replace('## Исправление Roblox Studio',section+'## Исправление Roblox Studio',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_RIDER_POSE_15/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Посадка водителя — версия 15

К езде 14 добавлены наклон корпуса вперёд и IK-цели для кистей на грипсах и ступней на подножках. Проверены заезд, выход и повторная посадка текущего R15-персонажа. R6 использует стандартную посадку. Размеры тела и одежда аватара сохранены.

- [Описание и установка](outputs/YZ250_RIDER_POSE_15/README_RU.md)
- [Установщик позы](outputs/YZ250_RIDER_POSE_15/INSTALL_POSE_15.luau)
- [Результаты проверки](outputs/YZ250_RIDER_POSE_15/VERIFIED.json)

![Посадка в Studio](outputs/YZ250_RIDER_POSE_15/PREVIEW.png)

'''
 readme=readme.replace('## Езда в Roblox Studio',section+'## Езда в Roblox Studio',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_STEERING_16/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Руль, вилка и колесо — версия 16

Весь передний узел поворачивается вокруг общей рулевой оси с наклоном 27,7°. Руль, траверсы, вилка, крыло, щиток и колесо соединены; руки следуют за грипсами. Проверены оба направления, возврат в нейтраль и заезд. Сохранена игровая помощь равновесия; полный симулятор контрруления не добавлялся.

- [Описание и установка](outputs/YZ250_STEERING_16/README_RU.md)
- [Установщик](outputs/YZ250_STEERING_16/INSTALL_STEERING_16.luau)
- [Проверка](outputs/YZ250_STEERING_16/VERIFIED.json)

![Поворот переднего узла](outputs/YZ250_STEERING_16/RIGHT.png)

'''
 readme=readme.replace('## Посадка водителя',section+'## Посадка водителя',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_WHEELIE_SUSPENSION_17/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Вилли и подвеска — версия 17

F + W поднимают переднее колесо примерно до 32°, A/D сохраняют управляемость, отпускание F и тормоз возвращают мотоцикл на два колеса. Это игровая физика с помощью равновесия. Пружины имеют постоянную жёсткость и демпфирование: текущий водитель добавил около 5,5 см просадки. Вилка, маятник и исходная пружина движутся согласованно. Деформация пружины в опубликованной игре требует доступа Mesh / Image APIs; в Studio проверена.

- [Управление, установка и ограничения](outputs/YZ250_WHEELIE_SUSPENSION_17/README_RU.md)
- [Установщик](outputs/YZ250_WHEELIE_SUSPENSION_17/INSTALL_WHEELIE_SUSPENSION_17.luau)
- [Проверка](outputs/YZ250_WHEELIE_SUSPENSION_17/VERIFIED.json)

![Вилли в Studio](outputs/YZ250_WHEELIE_SUSPENSION_17/PREVIEW.png)

'''
 readme=readme.replace('## Руль, вилка и колесо',section+'## Руль, вилка и колесо',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_WHEELIE_CONTROL_18/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Управление вилли и исправление вилки — версия 18

F переключает режим. Газ поднимает нос, тормоз опускает; фиксированное удержание 32° убрано. Проверен предел 180° и восстановление через R. На заднем колесе направление зависит от бокового наклона и опоры шины. Исправлен разрыв вилки при разжатии, подсказка посадки скрывается на занятом мотоцикле. Сохранена игровая помощь равновесия.

- [Описание и управление](outputs/YZ250_WHEELIE_CONTROL_18/README_RU.md)
- [Установщик](outputs/YZ250_WHEELIE_CONTROL_18/INSTALL_CONTROL_18.luau)
- [Проверка](outputs/YZ250_WHEELIE_CONTROL_18/VERIFIED.json)

![Управляемый угол вилли](outputs/YZ250_WHEELIE_CONTROL_18/PREVIEW.png)

'''
 readme=readme.replace('## Вилли и подвеска',section+'## Вилли и подвеска',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_RESPONSE_19/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Реакция газа и тормоза — версия 19

Подъём резче от интенсивности газа, опускание быстрее от тормоза и отпускания газа. Накат отделён от движения носа; торможение на дороге мягче, включение F больше не выбирает сниженный предел скорости. Проверены импульс газа, посадка переднего колеса, накат и торможение в обоих режимах.

- [Описание и настройки](outputs/YZ250_RESPONSE_19/README_RU.md)
- [Установщик](outputs/YZ250_RESPONSE_19/INSTALL_RESPONSE_19.luau)
- [Проверка](outputs/YZ250_RESPONSE_19/VERIFIED.json)

'''
 readme=readme.replace('## Управление вилли и исправление вилки',section+'## Управление вилли и исправление вилки',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_BIKELIFE_20/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Настройка по видео Project Bikelife — версия 20

Применена в yamaha1. Быстрый подъём дополнен мягкой зоной высокого баланса, точными импульсами газа/тормоза и боковыми перекладками до 24°. Проверены удержание около 68–70°, накат и опускание переднего колеса. Это настройка по видимому поведению ролика, а не исходный код Project Bikelife.

- [Управление и ограничения](outputs/YZ250_BIKELIFE_20/README_RU.md)
- [Разбор референса](outputs/YZ250_BIKELIFE_20/REFERENCE_ANALYSIS.md)
- [Установщик](outputs/YZ250_BIKELIFE_20/INSTALL_BIKELIFE_20.luau)
- [Проверка](outputs/YZ250_BIKELIFE_20/VERIFIED.json)

![Баланс и перекладка](outputs/YZ250_BIKELIFE_20/PREVIEW.png)

'''
 readme=readme.replace('## Реакция газа и тормоза',section+'## Реакция газа и тормоза',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_SHIFT_REFERENCE_21/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая физика Roblox — версия 21, Shift удерживается

Применена и проверена в yamaha1 по записи пользователя. Удерживайте Shift + газ для вилли; отпустите Shift для быстрого опускания. W — газ, S — тормоз, A/D — направление; F больше не переключает режим. В Play: 30→44 MPH за 1,52 с; опускание с примерно 84° до 5° за 0,84 с; торможение примерно 46→35 MPH за 0,50 с. Это самостоятельная настройка по наблюдаемому поведению видео. Точная копия всей физики другой игры не заявляется. Blender/FBX остаётся версией 12; предыдущие этапы ниже сохранены как история.

- [Управление и ограничения](outputs/YZ250_SHIFT_REFERENCE_21/README_RU.md)
- [Покадровый разбор скоростей](outputs/YZ250_SHIFT_REFERENCE_21/REFERENCE_ANALYSIS.md)
- [Установщик с резервной копией](outputs/YZ250_SHIFT_REFERENCE_21/INSTALL_SHIFT_REFERENCE_21.luau)
- [Результаты Play](outputs/YZ250_SHIFT_REFERENCE_21/VERIFIED.json)
- [Видео заезда — MP4](outputs/YZ250_SHIFT_REFERENCE_21/DEMO_SHIFT_21.mp4)

![Вилли по удержанию Shift](outputs/YZ250_SHIFT_REFERENCE_21/PREVIEW.png)

'''
 readme=readme.replace('## Настройка по видео Project Bikelife',section+'## Настройка по видео Project Bikelife',1)
 readme=readme.replace('Физика езды, столкновения и управление в Roblox не настроены; Импорт проверен в Place2; исправление 13 восстановило материалы и статичную сборку. Управление ездой не установлено.', 'Импорт и материалы восстановлены в Place2 (13); езда, поворот переднего узла, подвеска и вилли проверены в Studio до версии 21 в yamaha1. Текущая игровая физика использует упрощённые невидимые коллизии и помощь равновесия. Геометрия подробной модели ещё требует оптимизации.')
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_REFINEMENT_22/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая доработка Roblox — версия 22

В yamaha1 смягчено опускание после Shift (в проверке около 1,68 с с 76° до 5°), уменьшено избыточное разжатие вилки, добавлен поворот правой кисти на газе и скорректирована посадка с поднятыми локтями. Проверено в Play текущим R15-аватаром. Предыдущие версии ниже оставлены как история.

- [Описание, установка и ограничения](outputs/YZ250_REFINEMENT_22/README_RU.md)
- [Установщик](outputs/YZ250_REFINEMENT_22/INSTALL_REFINEMENT_22.luau)
- [Проверка](outputs/YZ250_REFINEMENT_22/VERIFIED.json)

'''
 readme=readme.replace('## Текущая физика Roblox',section+'## Предыдущая физика Roblox',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_WHEEL_DYNAMICS_23/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая механика Roblox — версия 23

Колёса вращаются независимо: переднее сохраняет обороты после отрыва, постепенно замедляется и синхронизируется при касании; газ приводит заднее. Убрано принудительное выдвижение передней вилки, газ анимирует только правую кисть, тяга меняет нагрузку задней пружины и положение маятника. Проверено в Play в yamaha1.

- [Описание и ограничения](outputs/YZ250_WHEEL_DYNAMICS_23/README_RU.md)
- [Установщик](outputs/YZ250_WHEEL_DYNAMICS_23/INSTALL_WHEEL_DYNAMICS_23.luau)
- [Проверка](outputs/YZ250_WHEEL_DYNAMICS_23/VERIFIED.json)

'''
 readme=readme.replace('## Текущая доработка Roblox',section+'## Предыдущая доработка Roblox',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_REAR_RESPONSE_24/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая настройка Roblox — версия 24

Усилена реакция задней подвески на газ при вилли: в контрольном заезде дополнительный ход от импульса вырос примерно с 0,02 до 0,085 stud. Максимум сжатия около 0,73 при пределе 0,80. Применено и проверено в yamaha1, остальные изменения версии 23 сохранены.

- [Описание и установка](outputs/YZ250_REAR_RESPONSE_24/README_RU.md)
- [Проверка](outputs/YZ250_REAR_RESPONSE_24/VERIFIED.json)

'''
 readme=readme.replace('## Текущая механика Roblox',section+'## Предыдущая механика Roblox',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_ORIGINAL_CHAIN_26/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая версия Roblox — 26: исходная цепь и исправленная ось

Анимируется рисунок звеньев исходной цепи на прежней геометрии Swingarm; дополнительная цепь и ведущая звезда промежуточного этапа 25 убраны. По указанию пользователя задняя звезда неподвижна относительно маятника. Исправлены перенос нагрузки и чрезмерное сжатие задней оси на вилли. Проверено в Play в yamaha1. Этап 25 сохранён как промежуточный; конечный клиентский вариант — 26.

- [Описание и ограничения](outputs/YZ250_ORIGINAL_CHAIN_26/README_RU.md)
- [Установщик](outputs/YZ250_ORIGINAL_CHAIN_26/INSTALL_ORIGINAL_CHAIN_26.luau)
- [Проверка](outputs/YZ250_ORIGINAL_CHAIN_26/VERIFIED.json)

'''
 readme=readme.replace('## Текущая настройка Roblox',section+'## Предыдущая настройка Roblox',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_CHAIN_DIRECTION_27/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая версия Roblox — 27: направление цепи и вращение звезды

Развёрнуто движение рисунка исходной цепи. Существующая задняя звезда вращается вместе с колесом и остаётся на оси; новая звезда не создавалась. Проверены движение вперёд, вилли и задний ход в yamaha1. Это заменяет неподвижную звезду версии 26 по уточнению пользователя.

- [Описание и установка](outputs/YZ250_CHAIN_DIRECTION_27/README_RU.md)
- [Проверка](outputs/YZ250_CHAIN_DIRECTION_27/VERIFIED.json)

'''
 readme=readme.replace('## Текущая версия Roblox — 26',section+'## Предыдущая версия Roblox — 26',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_STABLE_RIDE_28/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая версия Roblox — 28: стабильная камера и езда

Камера не повторяет вилли и мелкие движения подвески. Колёса вращаются плавно на клиенте, дорожное демпфирование усилено. В контрольном отрезке колебания корпуса по высоте уменьшились примерно на 43%. Проверены разгон, вилли, торможение и восстановление камеры после выхода в yamaha1. Исходная цепь и вращение существующей звезды версии 27 сохранены.

- [Описание и ограничения](outputs/YZ250_STABLE_RIDE_28/README_RU.md)
- [Установщик](outputs/YZ250_STABLE_RIDE_28/INSTALL_STABLE_RIDE_28.luau)
- [Проверка](outputs/YZ250_STABLE_RIDE_28/VERIFIED.json)

'''
 readme=readme.replace('## Текущая версия Roblox — 27',section+'## Предыдущая версия Roblox — 27',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_WHEELIE_SMOOTH_29/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая версия Roblox — 29: плавное вилли

Сглажена передача нагрузки на заднюю пружину, усилено демпфирование при опоре на одно колесо и согласован переход поддержки при подъёме. В повторяемом тесте пиковые вертикальные толчки корпуса уменьшились примерно на 83%. Управление подъёмом через газ/тормоз и Shift сохранено. Записан обычный клавиатурный заезд в yamaha1.

- [Описание и ограничения](outputs/YZ250_WHEELIE_SMOOTH_29/README_RU.md)
- [Установщик](outputs/YZ250_WHEELIE_SMOOTH_29/INSTALL_WHEELIE_SMOOTH_29.luau)
- [Проверка](outputs/YZ250_WHEELIE_SMOOTH_29/VERIFIED.json)
- [Видео проверки](outputs/YZ250_WHEELIE_SMOOTH_29/DEMO_WHEELIE_29.mp4)

'''
 readme=readme.replace('## Текущая версия Roblox — 28',section+'## Предыдущая версия Roblox — 28',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_STRONG_SUSPENSION_30/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая версия Roblox — 30: усиленная задняя подвеска

По просьбе пользователя задняя подвеска сильнее реагирует на газ: в одинаковом импульсном тесте ход вырос в 1.87 раза. Увеличен доступный ход, сохранены плавное сжатие и возврат версии 29. Проверены полный газ, торможение и приземление в yamaha1; пик сжатия 0.707 при пределе 0.78 stud.

- [Описание и ограничения](outputs/YZ250_STRONG_SUSPENSION_30/README_RU.md)
- [Установщик](outputs/YZ250_STRONG_SUSPENSION_30/INSTALL_STRONG_SUSPENSION_30.luau)
- [Проверка](outputs/YZ250_STRONG_SUSPENSION_30/VERIFIED.json)

'''
 readme=readme.replace('## Текущая версия Roblox — 29',section+'## Предыдущая версия Roblox — 29',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_SOFT_LANDING_31/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая версия Roblox — 31: приземление после вилли

Смягчено опускание переднего колеса при торможении и отпускании Shift. Вилка быстро поглощает удар и медленнее возвращается; добавлены ограниченный клевок корпуса и реакция водителя. Усиленная задняя подвеска версии 30 сохранена. Проверены оба способа приземления в yamaha1, записано видео.

- [Описание и ограничения](outputs/YZ250_SOFT_LANDING_31/README_RU.md)
- [Установщик](outputs/YZ250_SOFT_LANDING_31/INSTALL_SOFT_LANDING_31.luau)
- [Проверка](outputs/YZ250_SOFT_LANDING_31/VERIFIED.json)
- [Видео проверки](outputs/YZ250_SOFT_LANDING_31/DEMO_LANDING_31.mp4)

'''
 readme=readme.replace('## Текущая версия Roblox — 30',section+'## Предыдущая версия Roblox — 30',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_ENTRY_SPEED_32/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая версия Roblox — 32: начало вилли и скорость опускания

Устранён лишний отрыв задней оси при подъёме: согласованы физическая опора и отображение маятника. Опускание переда замедляется с ростом скорости, но коэффициент ограничен снизу 0.72. В клавиатурной проверке возврат до 5° занял 1.60 с при 49 stud/с и 1.87 с при 82 stud/с. Сохранены сильная задняя подвеска и мягкое приземление.

- [Описание и ограничения](outputs/YZ250_ENTRY_SPEED_32/README_RU.md)
- [Установщик](outputs/YZ250_ENTRY_SPEED_32/INSTALL_ENTRY_SPEED_32.luau)
- [Проверка](outputs/YZ250_ENTRY_SPEED_32/VERIFIED.json)
- [Видео проверки](outputs/YZ250_ENTRY_SPEED_32/DEMO_ENTRY_32.mp4)

'''
 readme=readme.replace('## Текущая версия Roblox — 31',section+'## Предыдущая версия Roblox — 31',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_RIDER_STABLE_33/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая версия Roblox — 33: плавная посадка при опускании

Убрано резкое переключение позы R15-персонажа и накопление поправок рук/ног. В сопоставимом тесте пиковая резкость наклона корпуса уменьшилась примерно на 87%. Проверены возврат обычной позы и камеры после выхода. Физика версии 32 сохранена. Видео результата не включено по указанию пользователя.

- [Описание и ограничения](outputs/YZ250_RIDER_STABLE_33/README_RU.md)
- [Установщик](outputs/YZ250_RIDER_STABLE_33/INSTALL_RIDER_STABLE_33.luau)
- [Проверка](outputs/YZ250_RIDER_STABLE_33/VERIFIED.json)

'''
 readme=readme.replace('## Текущая версия Roblox — 32',section+'## Предыдущая версия Roblox — 32',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
if (root/'outputs/YZ250_LIVERY_34/VERIFIED.json').exists():
 readme=(target/'README.md').read_text(encoding='utf-8')
 section='''## Текущая версия Roblox — 34: синяя графика YZ 250F

Оформление по скриншоту пользователя: синий пластик и обода, чёрная защита вилки, чёрно-бирюзовые YZ 250F и YAMAHA. Сохранены дорожные колёса и физика версии 33. Мелкие неразборчивые надписи не выдумывались.

- [Описание и ограничения](outputs/YZ250_LIVERY_34/README_RU.md)
- [Отдельная Blender-копия](outputs/YZ250_LIVERY_34/YZ250_LIVERY_34.blend)
- [Установщик оформления](outputs/YZ250_LIVERY_34/INSTALL_LIVERY_34.luau)
- [Проверка](outputs/YZ250_LIVERY_34/VERIFIED.json)

'''
 readme=readme.replace('## Текущая версия Roblox — 33',section+'## Предыдущая версия Roblox — 33',1)
 (target/'README.md').write_text(readme,encoding='utf-8')
print(json.dumps({'files':len(records),'bytes':sum(r['bytes'] for r in records),'target':str(target),'secrets_detected':False}))
