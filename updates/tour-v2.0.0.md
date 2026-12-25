# 新华漫游 2.0 · 临街弧墙版

[从正门进入](https://foamfish01.github.io/Xinhua-Rebuild/) · [临街弧墙](https://foamfish01.github.io/Xinhua-Rebuild/#roadbend) · [临街侧门](https://foamfish01.github.io/Xinhua-Rebuild/#sidegate) · [新华楼](https://foamfish01.github.io/Xinhua-Rebuild/#xinhua)

本次将 Project99「校园漫游」从 V5 切换到 [@bigkekn](https://github.com/bigkekn) 在 [PR #1](https://github.com/Foamfish01/Xinhua-Rebuild/pull/1) 贡献的 [Arc 工程](https://github.com/Foamfish01/Xinhua-Rebuild/tree/8ea3a72aa94e25b51961267cbf7786d70af198ff/Blender/Arc)。可从街角俯瞰新华楼圆厅、沿街围墙和停车区，再到侧门近看铁门与校名竖匾。

- 保留原先 10 个地点及其直达链接，新增「临街弧墙」和「临街侧门」。12 处全景均为 4096 × 2048，并配有新的地点缩略图。
- 自由行走重新导出建筑、街景和文字，重新烘焙地面与墙面光照。树木和花丛复用网格，按区域绘制。模型和光照合计约 21 MB，首次进入自由行走时才会下载。
- 「门内漫游」用 Arc 日景重新渲染。23 秒连续镜头从正门右转进入架空廊，终点为教学楼天井。「去天井看看」按地点名称对应的固定标识跳转。
- 页面显示 Arc 版本。全景、模型、短片与脚本按各自的文件内容刷新缓存。

## 保留的版本

原版 Blender 工程与 Unity 场景均保留。可下载 [V5 完整网页存档](https://github.com/Foamfish01/Xinhua-Rebuild/releases/tag/tour-v1.0.0) 恢复先前的十处全景、行走模型与短片。

本次发布的 ZIP 包包含完整静态站点。请用同名 `.sha256` 文件核对下载内容，解压后通过静态 HTTP 服务打开。建筑模型、场景和渲染图沿用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，代码沿用 MIT。其他素材来源和许可见[项目说明](https://github.com/Foamfish01/Xinhua-Rebuild#许可和来源)。
