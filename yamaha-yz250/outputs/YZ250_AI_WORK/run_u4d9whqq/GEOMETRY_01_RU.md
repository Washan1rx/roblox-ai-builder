# Проверка геометрии выхлопа

Главный объект: S12_EXPANSION_CHAMBER_COMPACT

Координаты и размеры ниже — в мировом пространстве Blender (метры при масштабе проекта 1 BU = 1 м).

| Объект | Вершины | Грани | Компоненты | Открытые рёбра | Немногообразные рёбра |
|---|---:|---:|---:|---:|---:|
| S12_EXPANSION_CHAMBER_COMPACT | 2904 | 2882 | 1 | 0 | 0 |
| S12_EXHAUST_JOINT_0 | 114 | 128 | 1 | 0 | 0 |
| S12_EXHAUST_JOINT_1 | 114 | 128 | 1 | 0 | 0 |
| S6_cylinder barrel | 144 | 146 | 1 | 0 | 0 |
| S6_cylinder cooling fin 00 | 96 | 98 | 1 | 0 | 0 |
| S6_cylinder cooling fin 01 | 96 | 98 | 1 | 0 | 0 |
| S6_cylinder cooling fin 02 | 96 | 98 | 1 | 0 | 0 |
| S6_cylinder cooling fin 03 | 96 | 98 | 1 | 0 | 0 |
| S6_cylinder cooling fin 04 | 96 | 98 | 1 | 0 | 0 |
| S6_cylinder cooling fin 05 | 96 | 98 | 1 | 0 | 0 |
| S6_cylinder cooling fin 06 | 96 | 98 | 1 | 0 | 0 |
| S6_cylinder head | 128 | 129 | 1 | 0 | 0 |
| S6_rear silencer | 48 | 34 | 1 | 0 | 0 |
| S6_silencer outlet | 32 | 18 | 1 | 0 | 0 |

## Границы объектов в мировых координатах

- S12_EXPANSION_CHAMBER_COMPACT: [[0.607961, -0.248951, 0.418388], [1.0169, -0.108159, 0.699584]]
- S12_EXHAUST_JOINT_0: [[0.78985, -0.15215, 0.65285], [0.83815, -0.10385, 0.70115]]
- S12_EXHAUST_JOINT_1: [[0.60225, -0.16375, 0.58825], [0.63375, -0.13225, 0.61975]]
- S6_cylinder barrel: [[0.695567, -0.077, 0.585751], [0.826187, 0.077, 0.722654]]
- S6_cylinder cooling fin 00: [[0.683126, -0.095, 0.686227], [0.828113, 0.095, 0.693948]]
- S6_cylinder cooling fin 01: [[0.683126, -0.095, 0.67229], [0.828113, 0.095, 0.680011]]
- S6_cylinder cooling fin 02: [[0.683126, -0.095, 0.658354], [0.828113, 0.095, 0.666075]]
- S6_cylinder cooling fin 03: [[0.683126, -0.095, 0.644418], [0.828113, 0.095, 0.652139]]
- S6_cylinder cooling fin 04: [[0.683126, -0.095, 0.630481], [0.828113, 0.095, 0.638202]]
- S6_cylinder cooling fin 05: [[0.683126, -0.095, 0.616545], [0.828113, 0.095, 0.624266]]
- S6_cylinder cooling fin 06: [[0.683126, -0.095, 0.602608], [0.828113, 0.095, 0.610329]]
- S6_cylinder head: [[0.692871, -0.087, 0.704973], [0.823309, 0.087, 0.755554]]
- S6_rear silencer: [[-0.061904, -0.178981, 0.759257], [0.256852, -0.101019, 0.947541]]
- S6_silencer outlet: [[-0.085474, -0.161, 0.898158], [-0.04016, -0.119, 0.946977]]

## Приближённые расстояния от главного объекта

Это расстояния между выборками вершин (до 400 на объект), а не проверка пересечений или герметичности соединений. Нулевое расстояние не доказывает правильность стыка; положительное не доказывает зазор поверхностей.

- S12_EXHAUST_JOINT_0: 0.00183 м
- S12_EXHAUST_JOINT_1: 0.00087 м
- S6_cylinder barrel: 0.04061 м
- S6_cylinder cooling fin 00: 0.02799 м
- S6_cylinder cooling fin 01: 0.01853 м
- S6_cylinder cooling fin 02: 0.01663 м
- S6_cylinder cooling fin 03: 0.02171 м
- S6_cylinder cooling fin 04: 0.03203 м
- S6_cylinder cooling fin 05: 0.04425 м
- S6_cylinder cooling fin 06: 0.0542 м
- S6_cylinder head: 0.04426 м
- S6_rear silencer: 0.40794 м
- S6_silencer outlet: 0.73313 м

## Ракурсы

Оранжевый — главный объект, серый — видимые детали двигателя и выхлопа. Фотоплоскости и прочие объекты исключены только из этих снимков. Файл проекта не изменён.

![geometry_01_report_side](geometry_01_report_side.png)
![geometry_01_report_front](geometry_01_report_front.png)
![geometry_01_report_top](geometry_01_report_top.png)
![geometry_01_report_perspective](geometry_01_report_perspective.png)

Полная вычисленная сетка (после модификаторов): C:\Users\vladr\Documents\Codex\2026-11-01\referenced-chatgpt-conversation-this-is-an\outputs\YZ250_AI_WORK\run_u4d9whqq\geometry_01_report_meshes.json

Много компонентов или открытые рёбра сами по себе не доказывают дефект: объект может содержать отдельные детали или открытые концы трубы. Соответствие реальному Yamaha по этим данным не установлено.