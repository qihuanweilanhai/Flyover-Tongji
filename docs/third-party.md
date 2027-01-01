# 第三方来源与使用说明

## 地图

© OpenStreetMap contributors · https://www.openstreetmap.org/copyright

道路和建筑轮廓部分采用 OpenStreetMap 数据，数据库按 Open Data Commons Open Database License 1.0（ODbL）提供。许可原文 https://opendatacommons.org/licenses/odbl/1-0/ 。

`flight25/refs/big.json` 是供模型使用的简化摘录。保留公开节点与路线编号、坐标、节点顺序、建筑类别、楼层、高度、道路类别、水体、隧道信息，以及源代码用于避让的“爱校路”名称前缀。去掉了联系信息、门牌、一般名称和其他非建模字段。再发布地图、派生数据库或基于地图的成果时，请查阅 ODbL 的署名与相应共享要求。

## 贴图与环境光

`flight25/pbr/` 内的材质和天空来自 Poly Haven，资产许可为 CC0。授权说明 https://polyhaven.com/license 。以下为对应的资产页面。

- https://polyhaven.com/a/asphalt_02
- https://polyhaven.com/a/asphalt_04
- https://polyhaven.com/a/concrete_floor_worn_02
- https://polyhaven.com/a/concrete_pavement_02
- https://polyhaven.com/a/concrete_wall_004
- https://polyhaven.com/a/concrete_wall_007
- https://polyhaven.com/a/granite_tile_02
- https://polyhaven.com/a/leafy_grass
- https://polyhaven.com/a/red_brick_03
- https://polyhaven.com/a/rubberized_track
- https://polyhaven.com/a/kloofendal_38d_partly_cloudy_puresky
- https://polyhaven.com/a/kloppenheim_06_puresky
- https://polyhaven.com/a/kloppenheim_07_puresky
- https://polyhaven.com/a/qwantani_dusk_1_puresky
- https://polyhaven.com/a/shanghai_riverside
- https://polyhaven.com/a/sunflowers_puresky

前景树叶、樱花与树冠图集（leafclose、sakura、foliage、vol）及远景立面 front0 至 front3 为项目程序生成贴图。sign.png 是建筑题字用的灰度图集。文档或源码中的实景照片网址只列作建筑观察依据，未收录外部参考原图。

## 字体

- Ma Shan Zheng，`flight25/brush.ttf`，许可见 `flight25/license/MaShanZheng-OFL.txt`。
- LXGW WenKai，`flight25/library_refs/kaishu.ttf`，许可与保留字体名称见 `flight25/license/LXGWWenKai-OFL.txt`。
- Noto Sans CJK 与 Noto Serif CJK，`flight25/fonts/` 中的 TTC，许可见同目录的 Noto-COPYRIGHT.txt。附录保留上游字体版权和完整 SIL OFL 条款，未包含无关的 Debian 打包脚本或其许可段落。

## 其他

上述许可仅适用于相应来源的素材。校名、校徽、建筑标识和商标的权利归各自权利人。本包不代表学校官方发布，不随附独立音频，不对其他项目文件另行授予第三方许可。发布方如有项目使用条款，请一并查阅。
