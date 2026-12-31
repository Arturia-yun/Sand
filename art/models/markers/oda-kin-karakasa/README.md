# 织田信长 · 金唐伞马印

[离线查看器](inspect.html)　[全景与细节](renders/preview.jpg)　[Blender 母版](oda-kin-karakasa.blend)

这枚棋子由金唐伞马印和织田木瓜纹圆座组成。伞内外贴金，32 根竹骨撑起伞面。16 根黑漆弯撑在伞下收束到黑色圆形接头，长柄上有五段包金。伞面保留金箔接缝、细小折痕和起伏。家纹分别嵌在圆座上表面和正面。模型不含人物、随从、牵绳、旗帜或其他场景道具。

![整件、伞头和底座](renders/preview.jpg)

## 查看

双击 `inspect.html` 即可离线打开。鼠标左键拖动旋转，滚轮缩放，右键拖动平移。在触屏上可单指旋转、双指缩放或平移。

| 快捷键 | 功能 |
| --- | --- |
| 1、2、3、4、5 | 全景、伞头近观、仰视伞内、俯视伞面、底座特写 |
| M | 切换精细版和地图版 |
| B | 隐藏或显示底座 |
| R | 恢复精细版全景及底座 |

其他视角包括[整体](renders/hero.png)、[伞下](renders/rim.png)、[伞面](renders/crown.png)、[伞骨](renders/inside.png)、[弯撑接头](renders/hub.png)、[伞顶俯视](renders/top.png)、[家纹与底座](renders/base.png)和[沙盘视角](renders/map.png)。这些静帧均由 Blender 精细版渲染。

## 形制依据

日本国立国会图书馆藏[《御馬印》卷四第六图](https://dl.ndl.go.jp/pid/1288217/1/6)中，「信長公 一」一项的伞位于永乐通宝旗左边。绘图可见阔开的浅拱伞、圆帽状顶饰、金色伞里、向下收束的黑色弯撑、黑色圆接头以及黑柄上的五段金色装具。可对照[日本搜索的织田信长图录](https://jpsearch.go.jp/gallery/ndl-wamZdxorZdZ)和[馆藏原图](https://dl.ndl.go.jp/api/iiif/1288217/R0000006/full/1800,/0/default.jpg)。

本作据图重建可辨认的外轮廓和配色。图中未标明具体尺寸、材质层次、伞骨根数、榫接或缠线方法，这些细节按沙盘棋子比例设计。黑漆金边棋座沿用项目系列风格，纹样取自项目[织田木瓜图稿](../../../kamon/src/chubu/oda-mokko.svg)。

## 模型使用

| 资源 | 三角面 | 文件大小 | 金箔贴图 |
| --- | ---: | ---: | --- |
| [精细版 GLB](../../../../public/assets/models/markers/oda-kin-karakasa.glb) | 342,508 | 17.33 MB | 4096 × 1024 |
| [地图版 GLB](../../../../public/assets/models/markers/oda-kin-karakasa-map.glb) | 12,734 | 0.62 MB | 512 × 128 |

两版均为静态 glTF 2.0，包含 2 个顶层节点、5 种材质、7 个绘制分组。可用 `Standard` 单独操作马印，用 `Plinth` 控制棋座和座套。模型没有动画、灯光或外部文件依赖。伞顶与伞面使用内嵌底色、金属度与粗糙度、切线空间法线贴图。其他部件使用 `COLOR_0` 顶点色。换材质时请保留顶点色，金属建议配合环境反射查看。

- 底面中心为原点。GLB 的 Y 轴向上，+Z 为正面。Blender 的 Z 轴向上，−Y 为正面。
- 项目单位为米，含座总高 4.33，伞径约 1.57，座径 1.44，座面高 0.076，座套顶端高 0.272。去掉棋座后，马印沿竖直轴下移 0.076 米即可接地。
- Blender 母版按棋座、马印、摄影设备分组。伞骨与弯撑等重复部件使用关联副本，修改共享网格会同时更改同类部件。母版打包了贴图，摄影灯和相机默认隐藏于视口。预览图的接影地面仅在拍摄时加入。
- 地图版保留 32 根伞骨、16 根弯撑、五段包金装具与两处木瓜纹，省去细小的缠线、局部刻线和铆钉。模型作为独立资源交付，未修改地图程序。

## 重建与检查

从项目根目录运行，需要 Blender 4.5、Python 3、NumPy、Pillow、OpenCV。离线查看器打包需要 Node.js、Three.js 和 Rolldown，可从本项目已有的 `build/castle-publish/node_modules` 解析依赖。手工修改过的母版请先另存，重新生成会覆盖同名输出。

~~~powershell
$dir = 'art/models/markers/oda-kin-karakasa'
$blender = 'build/castle-runtime/blender-4.5.3-windows-x64/blender.exe'
python "$dir/foil.py"
& $blender --background --factory-startup --quiet --python-exit-code 1 --python "$dir/build.py" -- export hero rim crown inside base top hub map
python "$dir/preview.py"
node "$dir/viewer/build.mjs"
~~~

加入 `draft` 会把试制文件写到 `build/oda-kin-karakasa`。使用 `reuse export` 时，精细版从现有母版导出，地图版始终由单独简化的参数重建。外形变更若需同时作用于两版，请调整对应的几何脚本。

两份 GLB 均通过 Khronos glTF Validator 检查，并在全新 Blender 场景中重新导入，核对了两个节点、尺寸、三角面数和三张内嵌贴图。离线查看器经过桌面及手机尺寸测试。
