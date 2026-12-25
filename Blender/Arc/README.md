# 新华楼与圣功楼 · 临街弧墙版

这是天津市新华中学校园的独立 Blender 工程。保留原工程的校园布局，重点调整新华楼圆厅外的前场、临街侧门和两楼之间的院子。[网页漫游 2.0](https://foamfish01.github.io/Xinhua-Rebuild/#roadbend) 的全景、自由行走和门内导览均由本工程生成。原版 Blender 工程和 Unity 场景仍保留原有资源。

![新华楼圆厅外，围墙沿街道转弯，墙内留出车道、车位与绿带](preview/roadbend.webp)

## 打开模型

- 用 Blender 5.3 打开 [XinhuaCampus-Arc.blend](XinhuaCampus-Arc.blend)。环境光已打包。默认场景为「99 • 新华中学日景」，按小键盘 0 查看街角机位 `99 • roadbend`，按 F12 渲染。
- 单独使用侧门时，导入 [Xinhua-StreetGate-Arc.glb](Xinhua-StreetGate-Arc.glb)。其中包含双扇铁门、校名竖匾、石柱、石基与弧形铁栏。两扇门可分别绕各自的门轴旋转。GLB 使用简化材质，树木和街道只在完整工程里提供。

从 Git 仓库获取时，两个模型均由 Git LFS 存储。若本地文件只有一百多字节，请先安装 Git LFS，在包含本目录的分支上从仓库根目录运行以下命令。已取得完整文件的离线包可直接打开。

```sh
git lfs pull --include="Blender/Arc/*"
```

## 查看细节

在大纲视图中搜索表内的相机名，选中相机后按 Ctrl + 小键盘 0 切换机位。前五个机位使用日景，最后一个使用「99 • 新华楼蓝调时刻」。

| 街角与侧门 | 建筑与庭院 |
| --- | --- |
| ![新华楼上空](preview/air21.webp) `99 • air21`　圆厅、车位及楼前道路 | ![楼间庭院](preview/between.webp) `99 • between`　庭院铺装、树池与台阶 |
| ![侧门上空](preview/wallair.webp) `99 • wallair`　门前铺地与墙线衔接 | ![圣功楼入口](preview/rainpipe.webp) `99 • rainpipe`　贴墙雨水管、雨棚与金字 |
| ![临街侧门](preview/sidegate.webp) `99 • sidegate`　铁艺、石柱和校名竖匾 | ![新华楼暮色](preview/lampArc.webp) `99 • lampArc`　新华楼圆厅的立面照明 |

## 复原范围与来源

墙线、建筑细部、车辆和绿化位置依据不同时期的照片与航拍估建。圆厅外柱轴线至围墙中心线在模型中约 13 米，包含绿带和停车区域。实际尺寸和通行宽度以现场为准。

基于 Foamfish01 和贡献者的 [Xinhua-Rebuild](https://github.com/Foamfish01/Xinhua-Rebuild) 修改。建筑模型、场景及渲染图沿用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。校园轮廓数据 © OpenStreetMap contributors，遵循 [ODbL 1.0](https://www.openstreetmap.org/copyright)。环境光来自 Poly Haven 的 [Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)，采用 CC0。校名、题字和标志的相关权利归各自权利人。包内仅含模型、说明及渲染预览，未附参考影像。
