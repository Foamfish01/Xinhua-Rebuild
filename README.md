# Xinhua-Rebuild

[在线漫游](https://foamfish01.github.io/Xinhua-Rebuild/) · [教学楼天井](https://foamfish01.github.io/Xinhua-Rebuild/#court) · [圣功楼](https://foamfish01.github.io/Xinhua-Rebuild/#historic) · [反馈模型偏差](https://github.com/Foamfish01/Xinhua-Rebuild/issues)

![校园复原鸟瞰](web/art/bird.jpg)

天津市新华中学校园的非官方三维复原。可从正门走进架空廊，右转后看到教学楼天井，也可以查看实验楼、扇形楼、新华楼、体育馆和圣功楼的外观。基于不同时期的画面估建，楼间距、窗列、屋顶及周边街区存在偏差，请勿用作测绘、导航或校方资料。

## 打开工程

- **Blender 5.3**　直接打开 `Blender/XinhuaCampus.blend`。场景选择“漫游 | 正门右转进天井”，进入相机视图播放时间线。圣功楼单体见 `Blender/Shenggong.blend`。
- **[新华楼与圣功楼 · 临街弧墙版](Blender/Arc/README.md)**　可选的 Blender 5.3 工程，另附独立的铁门与弧墙 GLB。
- **Unity 2022.3.62f3c1**　使用 Git LFS 克隆仓库后，在 Unity Hub 中打开 `Unity`，运行 `Assets/XinhuaCampus.unity`。按 P 播放或停止漫游，Z、X、C、J 对应架空入口、廊内、天井和回望。左右方括号切换 32 个视角，WASD 移动，Q/E 升降，按住右键转向。
- **浏览器**　默认展示 Blender Cycles 全景。拖动环顾，点缩略图切换十处地点。选择「自由行走」进入第一人称，中心准星指向视线方向。电脑上移动鼠标转头，W 沿准星方向前进，S 反向后退，A 和 D 沿视野左右平移。抬头或低头再按 W 就能改变高度，按住 Shift 加速。按 Esc 释放鼠标后切换地点，点击画面重新锁定。触屏使用摇杆和滑动转向。在不支持 WebGL 2 的设备上仍能体验全景和 23 秒导览。

```sh
git lfs install
git clone https://github.com/Foamfish01/Xinhua-Rebuild.git
cd Xinhua-Rebuild
git lfs pull
```

`Unity/Assets/Campus/Campus.fbx` 和 `Blender/Arc` 下的两个模型使用 Git LFS。原版校园与圣功楼的 .blend 文件仍可直接下载。

## 建模与复核

生成脚本位于 `tools/`。已保存的模型可直接打开。仅在重新生成中文立体字时需要本机中文字体。Windows 默认查找楷体，其他环境将 `XINHUA_FONT` 指向有权使用的中文 TTF。字体文件未随仓库分发。

从仓库根目录运行下列命令。输出在 `build/v5/` 和 `tools/stage5/`。去掉第一条命令末尾的 `-- --model-only` 可一并渲染对照机位。重新生成的文件与已发布的 Blender、Unity 素材分开，替换前请复核。

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/site_v5.py -- --model-only
blender -b --factory-startup --python-exit-code 1 -P tools/walk5.py
blender -b --factory-startup --python-exit-code 1 -P tools/check_walk5.py
blender -b --factory-startup --python-exit-code 1 -P tools/validate_v5.py
blender -b --factory-startup --python-exit-code 1 -P tools/detail_v5.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_flights5.py
python tools/verify_cameras5.py
```

`tools/v5.json` 存放 18 个机位的拟合结果与 326 个手工参考点。另有 40 个地面参照点。若要重算机位，先在系统 Python 安装 NumPy、SciPy，再运行 `tools/fit5.py` 和 `tools/ground5.py`。图像偏差用于检查拟合，不能代替现场尺寸。预设漫游路线按 553 个时刻、三处水平位置、四种高度检查障碍。自由相机没有完整的角色物理系统。

## 运行与更新网站

仓库自带构建好的网页，打开本地 HTTP 服务即可运行。只运行网页时不需要 Unity、Blender 或 Git LFS。

```sh
python -m http.server 8080 --bind 127.0.0.1 --directory web
```

浏览器访问 `http://127.0.0.1:8080`。如修改 `web/src` 或 `web/places.json`，用 Node.js 22 或 24 重新构建。

```sh
cd web
npm ci
npm run build:site
```

每次推送到 `main` 都会触发 [GitHub Actions](https://github.com/Foamfish01/Xinhua-Rebuild/actions/workflows/pages.yml) 构建并发布到 [GitHub Pages](https://foamfish01.github.io/Xinhua-Rebuild/)。工作流只取网页及其静态资源，使用 Node.js 24 构建 `build/site`。访问网站无需登录，脚本、模型、光照数据和全景均从本站加载。自由行走第一次加载约需 18 MB，电脑开启鼠标锁定后可按 Esc 释放。

如自行部署，可将 `build/site` 放到任意静态网站的子目录。Fork 后使用 GitHub Pages 时，将仓库的 Pages 来源选为 GitHub Actions 后运行 Publish campus tour。

### 从 Blender 更新资源

自动部署使用已导出的网页资源。修改 Blender 工程后，请先重新导出受影响的资源，再把网页资源和模型一起提交。Blender 部分使用 5.3，外部 Python 环境需要 NumPy、Pillow 和 opencv-python。

下列命令从仓库根目录读取 `Blender/XinhuaCampus.blend` 且会更新 `web` 里的生成文件。建议先生成草稿，查看 `build/test`，再渲染正式全景。可在 `--` 后指定一个地点，例如 `gate`。全景和缩略图应同时更新。

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/panoramas.py -- --test
blender -b --factory-startup --python-exit-code 1 -P tools/panoramas.py
blender -b --factory-startup --python-exit-code 1 -P tools/cards.py
blender -b --factory-startup --python-exit-code 1 -P tools/panoramas.py -- sky
blender -b --factory-startup --python-exit-code 1 -P tools/bake_light.py
python tools/pack_light.py
blender -b --factory-startup --python-exit-code 1 -P tools/export_web.py
node tools/release.mjs --images
```

自由行走由 Three.js 在 WebGL 2 中绘制，直接读取 Blender 导出的几何。Cycles 烘焙地面和主要墙面的直射光与间接光，玻璃使用所在地点的全景近似反射。WebGL 着色器通过从同一场景导出的 AgX 色彩查找表显示结果。全景按机位打光，行走时全校使用统一的光照方向。烘焙过程不保存改动到原始 `.blend`。墙面展开结果位于 `build/light/mapping.npz`，导出几何时需要用与当前模型匹配的同一份结果。

`world/campus.xh` 是按网格量化、gzip 压缩的浏览器资源。网页使用 `web/src/motion.js` 检测视点与三维表面的距离，可从上方越过低墙。格式的写入和读取分别在 `tools/export_web.py` 与 `web/src/world.js`。自由行走仅覆盖室外部分，未模拟完整的台阶、室内和角色碰撞。请以全景判断材质，实时画面对树木、砖墙和玻璃做了简化。门内视频使用本轮天井重建时的版本，其他楼的最终细节以主模型为准。

`tools/portable.py` 与 `tools/release.mjs` 对发布副本就地清理路径元数据，勿直接对工作原件运行。视频重新渲染可使用 `tools/render_walk5.py`，它读取本轮生成的 `build/v5`，并跳过 `tools/walk5` 里已存在的帧。发布前用 FFmpeg 将新渲染的 552 帧编码为 24 fps 的 H.264 视频，替换 `web/tour.mp4`，再执行网站构建。

## 许可和来源

- 本项目原创代码采用 [MIT 许可证](LICENSE)。
- Foamfish01 及本项目贡献者创作的建筑模型、场景和渲染作品按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 分享。使用时请标明项目名称、作者、仓库链接、许可并说明改动。
- 校园轮廓数据见 [OpenStreetMap](https://www.openstreetmap.org/way/1008794738)。© OpenStreetMap contributors，[ODbL 1.0](https://www.openstreetmap.org/copyright)。`tools/campus-data.json` 所含地图数据沿用该许可。
- 网页左上角的校徽取自[天津市新华中学官网](https://xhzx.tj.edu.cn/)的[页眉原图](https://xhzx.tj.edu.cn/images/logo.png)，仅作校名识别，校徽与页眉不在本项目开放许可范围内。
- 三维显示使用 [Three.js](licenses/three.txt)。学校名称、标志及其他第三方权利归各自权利人。原始视频、参考照片、本机字体、个人配置均未分发。
- 外观另参考[教学楼内院照片](https://www.125school.com/xuexiao37/tuji/204.html)和[圣功楼照片](https://tj.sina.cn/news/2021-03-18/detail-ikkntiam4601032.d.html)。本项目与校方无隶属或代言关系。
