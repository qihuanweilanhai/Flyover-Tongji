# 飞越同济 · 风从四平路来

**[下载 4K60 原片（2.09 GB）](https://github.com/qihuanweilanhai/Flyover-Tongji/releases/download/video-v50/Tongji-V50-4K60.1.mp4)　·　[下载模型](https://github.com/qihuanweilanhai/Flyover-Tongji/releases/tag/v50-models)　·　[横版封面](assets/covers/JB-SW-4x3.jpg?raw=true)　·　[竖版封面](assets/covers/JB-SW-3x4.jpg?raw=true)　·　[32 段分镜](docs/shot-list.md)**

![飞越同济，风从四平路来。四平路校门、樱花大道、西南一楼、三好坞、国立柱、大礼堂和图书馆。](assets/covers/JB-SW-4x3.jpg)

> 如果青春可以重新渲染
>
> 这一次，带你从熟悉的校门出发，沿着记忆里的路，再走一遍青春。献给所有曾在四平路 1239 号追逐梦想的人。

《飞越同济》是一部以同济大学四平路校区为背景的三维飞行短片。V50 片长 **02:10.100**，每秒 60 帧，共 7,806 帧。[视频发布页](https://github.com/qihuanweilanhai/Flyover-Tongji/releases/tag/video-v50)和[模型发布页](https://github.com/qihuanweilanhai/Flyover-Tongji/releases/tag/v50-models)均可单独访问。

## 下载视频和模型

只看视频，点下表第一项即可，无需安装 Blender。想打开校园模型，下载第二项并解压。GitHub 自动打包的 **Source code** 只包含本仓库里的小文件。

| 下载 | 适合谁 | 包含什么 |
| --- | --- | --- |
| [《飞越同济》V50 · 4K60 原片](https://github.com/qihuanweilanhai/Flyover-Tongji/releases/download/video-v50/Tongji-V50-4K60.1.mp4) | 想保存或观看完整视频 | MP4 · 3840 × 2160 · 60 帧/秒 · 约 2.09 GB |
| [Blender 校园与局部模型](https://github.com/qihuanweilanhai/Flyover-Tongji/releases/download/v50-models/Tongji-Campus-Blender.zip) | 想直接打开、看场景或调整机位 | 一个含三个场景的 .blend、查看说明和素材来源 |
| [V50 局部模型](https://github.com/qihuanweilanhai/Flyover-Tongji/releases/download/v50-models/Tongji-V50-Local-Meshes.zip) | 想单独导入通道、前庭和树木 | 两个 GLB，原始 NPY 几何缓存和分组索引 |
| [校园基础模型与材质源码](https://github.com/qihuanweilanhai/Flyover-Tongji/releases/download/v50-models/Tongji-Base-V42-Source.zip) | 想研究建模、着色与镜头 | V42 基础网格、相机、材质、贴图及部分 V43–V45 修订 |
| [JB-SW 横版](assets/covers/JB-SW-4x3.jpg?raw=true) · [JB-SW 竖版](assets/covers/JB-SW-3x4.jpg?raw=true) | 想下载封面 | 《四平八景》西南一楼版，1824 × 1368 和 1368 × 1824 |

## 用 Blender 查看

解压后用 Blender 4.5 LTS 打开 `Tongji-V42-Campus-and-V50-Details.blend`。主场景有 1,016 万个三角形，第一次打开需要一点时间。保持自动脚本执行关闭即可。点击右上角的场景选择器，可以切换三个场景。

- **飞越同济 · V42 / Cycles** 是校园基础模型，包含 7,806 帧相机轨迹和 32 个时间标记。按小键盘 0 或选「视图 → 摄像机 → 活动摄像机」查看取景。
- **V50 局部 01** 保留人文学院立面、圆厅、下沉通道、出口花池和通往土木楼的人行空间。
- **V50 局部 02** 保留桥梁馆与风工程馆前庭、封墙、窗格、枇杷、水杉、车辆和自行车。

| 人文学院与下沉通道 | 风工程馆与桥梁馆前庭 |
| --- | --- |
| ![人文学院模型](docs/models/alley.png) | ![风工程馆模型](docs/models/wind.png) |

局部模型在原片中通过分段渲染和遮挡合成加入。这里将它们单独放置，避免和早期墙体、树木重叠。两张图展示实际模型范围。模型只重建了镜头需要的部分，因此局部场景中能看到留空的道路、墙体背面或场地边界。

**版本说明**　这是可编辑的基础校园与两处 V50 局部重建。原片使用专用渲染器和逐帧合成。Blender 版的树叶、玻璃、光照和调色会有差异。发布包未包含完整后期缓存和独立配乐，不能直接复现整部 V50 成片。

## 延伸资料

[章节时间码](assets/V50-chapters.ffmetadata)　·　[基础相机轨迹](assets/camera/camera42.npz)　·　[制作源码索引](source/)　·　[封面排版与机位](source/covers/)　·　[第三方来源](docs/third-party.md)

场景为艺术化三维重建，尺寸和位置仅供创作参考。地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，部分环境素材来自 [Poly Haven](https://polyhaven.com/license)。本项目为独立创作，校名、校徽、商标、字体、音乐等权利归各自权利人。再次发布或用于商业项目时，请先核实相关授权。
