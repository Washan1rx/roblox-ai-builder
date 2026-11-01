import bpy,pathlib,json,hashlib,math
from mathutils import Quaternion,Vector
root=pathlib.Path(r'C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_REFERENCE_LIBRARY')
source=pathlib.Path(bpy.data.filepath);before=hashlib.sha256(source.read_bytes()).hexdigest()
modelscene=bpy.context.scene;modelscene.name='MODEL_BLOCKOUT_NEEDS_REBUILD'
gallery=bpy.data.scenes.new('OFFICIAL_YZ250_2026_36_VIEWS')
refs=bpy.data.collections.new('OFFICIAL_360_REFERENCE_IMAGES');gallery.collection.children.link(refs)
files=sorted(root.glob('*360-Degrees-*.jpg'));assert len(files)==36
for index,path in enumerate(files):
    image=bpy.data.images.load(str(path),check_existing=True);image.use_fake_user=True;image.pack()
    number=index+1
    label={1:'front_right',5:'right_side_near',10:'rear_right',14:'rear_near',19:'rear_left',23:'left_side_near',28:'front_left',32:'front_near'}.get(number,'turntable')
    image.name=f'OFFICIAL_{number:02d}_{label}'
    o=bpy.data.objects.new(f'VIEW_{number:02d}_{label}',None);o.empty_display_type='IMAGE';o.data=image;o.empty_display_size=3.5
    o.location=((index%6)*3.8,-(index//6)*2.4,0);o.hide_render=True;refs.objects.link(o)
# A few explicitly named key references in their own collection for image-editor selection.
notes=bpy.data.texts.new('READ_FIRST_REALISM_RU')
notes.write('''YAMAHA YZ250 2026: OFFICIAL MULTIVIEW REFERENCE WORKSPACE

Это проект подготовки к переработке, а не готовая реалистичная модель.
Основная сцена MODEL_BLOCKOUT_NEEDS_REBUILD содержит прежнюю заготовку без изменений формы.
Переключитесь на OFFICIAL_YZ250_2026_36_VIEWS для просмотра 36 официальных ракурсов.
В Image Editor можно выбрать любое изображение OFFICIAL_01...OFFICIAL_36.
Все 36 изображений упакованы в .blend: внешние файлы не обязательны.

Ракурсы: 01 передний справа; 05 почти правый бок; 10 задний справа;
14 почти сзади; 19 задний слева; 23 почти левый бок; 28 передний слева; 32 почти спереди.
Это перспективные фотографии поворотной серии, не ортографические чертежи.

ИСТОЧНИКИ:
https://www.yamaha-motor.eu/is/en/motorcycles/competition/pdp/yz250-2026/
https://yamahamotorsports.com/models/26-yz250/gallery
https://yamahamotorsports.com/models/26-yz250/specs

КРИТИЧЕСКИЕ РАСХОЖДЕНИЯ ЗАГОТОВКИ:
1. Двигатель: YZ250 жидкостного охлаждения; убрать условные крупные охлаждающие ребра, построить водяную рубашку/головку, пару радиаторов и шланги.
2. Рама: заменить условные круглые стержни и грубые узлы профилем алюминиевой рамы, сверить левую/правую стороны.
3. Выхлоп: форма оболочки и траектория отличаются; восстановить объём по боковому и переднему ракурсам, соединение с глушителем.
4. Пластик: нужны пространственные поверхности с характерными гранями и отверстиями, а не плоские накладки.
5. Шины и колёса: сверить профиль, перекрест спиц, ступицы, перфорированные диски; текущие детали условные.
6. Сиденье, крепления, подножки, органы управления, цепь: отдельная проработка.
7. Материалы, UV, заводская графика и освещение — после исправления формы.

Подтвержденные размеры US-спецификации: передний тормоз 270 мм, задний 240 мм; передняя шина 80/100-21, задняя 110/90-19; база 58.5 дюйма (1485.9 мм), седло 38.4 дюйма (975.36 мм), наклон 27.7 градуса. Дюймовые цифры округлены производителем и не являются точными размерами каждой детали.

Один снимок не задаёт невидимые поверхности. Поворотная серия помогает восстановить форму, но не заменяет заводской CAD/обмеры. Автоматическое подтверждение отсутствия дефектов сетки не подтверждает реализм.
''')
output=root/'YZ250_MULTIVIEW_WORKSPACE.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(output))
assert hashlib.sha256(source.read_bytes()).hexdigest()==before
(root/'workspace_report.json').write_text(json.dumps({'source':str(source),'source_sha256':before,'workspace':str(output),'packed_turntable_images':36,'model_geometry_changed':False},indent=2),encoding='utf-8')
print('OFFICIAL MULTIVIEW WORKSPACE SAVED:',output)
