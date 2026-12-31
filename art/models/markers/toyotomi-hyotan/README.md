# 丰臣秀吉 · 金瓢箪马印

双击 [inspect.html](inspect.html) 即可离线查看。拖动旋转，滚轮缩放，右键拖动平移。触屏使用单指旋转、双指缩放或平移。按 1 至 4 查看整体、马印、底座、俯视，按 M 切换精细版和地图版，按 L 切换背景明暗，按 R 复位。

![金瓢箪、金色裁条和黑漆金边圆座](renders/preview.jpg)

## 造型

立杆顶端为一只倒置的金瓢箪，大腹朝上，口朝下。下方的金色裁条分别挂在环架上，呈微风吹动的静态姿势。杆身为黑漆，分段设金箍。底座正面和顶面各有一处丰臣五七桐金色嵌纹。模型中没有人物。

形制参考江户时期《御馬印》卷四「豊臣秀吉公」的「御馬志るし」图，参照日本国立国会图书馆的 [Japan Search 专题](https://jpsearch.go.jp/en/gallery/ndl-AE4jD0DKdrZ)、[卷四书目](https://ndlsearch.ndl.go.jp/books/R100000039-I1288217)和[日本国立公文书馆展览图录照片](https://tetsuro-adachi.hatenablog.jp/entry/2026/06/24/041233)。日本国土交通省[丰国神社馆藏说明](https://www.mlit.go.jp/tagengo-db/common/001562203.pdf)也区分了单只葫芦与后世千成瓢箪的故事。

图像只用于判断轮廓。总高、立杆粗细、24 片金带、八根斜撑、黑漆圆座和五七桐的位置是为沙盘棋子设计的，未按文物实测复原。桐纹取自项目内丰臣家五七桐图稿。葫芦的贴箔接缝和金带的经纬纹由程序生成。

## 交付文件

| 文件 | 内容 |
| --- | --- |
| [toyotomi-hyotan.blend](toyotomi-hyotan.blend) | 可编辑母版，383 个模型分件，内嵌 5 张贴图。棚拍相机、灯光和背景单独放在 Studio 集合 |
| [toyotomi-hyotan.glb](../../../../public/assets/models/markers/toyotomi-hyotan.glb) | 精细版，319,460 个三角面，16 个绘制分组，16,281,264 字节 |
| [toyotomi-hyotan-map.glb](../../../../public/assets/models/markers/toyotomi-hyotan-map.glb) | 地图版，13,914 个三角面，10 个绘制分组，606,984 字节 |
| [inspect.html](inspect.html) | 自包含查看器，内嵌两版 GLB 和备用静态图 |
| [validation.json](validation.json) | 文件摘要、几何检查、回导尺寸、查看器内容比对 |

[主视图](renders/hero.png) · [马印特写](renders/standard.png) · [环架](renders/mount.png) · [棋座](renders/plinth.png) · [高视角](renders/high.png) · [背面](renders/reverse.png) · [仰视](renders/under.png)

模型总高约 4.33 米，底座直径 1.44 米，底面中心位于原点。Blender 以 Z 为上、−Y 为正面，GLB 以 Y 为上、+Z 为正面。两版 GLB 都按 Plinth、Staff、Gourd、Ribbons 分组，依次为棋座与插座、立杆、金瓢箪、环架与金带。仅模型网格随 GLB 输出。金带为双面布片，用于实时展示。没有动画、骨骼或打印结构，未修改地图程序。

## 复现与检查

直接编辑母版或使用 GLB 无需重建。若要在本项目中重新生成，使用 Blender 4.5.3、Python 3.12（NumPy、OpenCV、Pillow）和 Node.js（three、rolldown）。在仓库根目录运行下面的 PowerShell 命令会重建并替换本棋子的同名文件，有手工编辑时请先另存母版。

~~~powershell
$art = 'art/models/markers/toyotomi-hyotan'
$blender = 'build/castle-runtime/blender-4.5.3-windows-x64/blender.exe'
python "$art/finishes.py"
& $blender --factory-startup --background --python-exit-code 1 --python "$art/build.py" -- export hero standard plinth mount high reverse under
python "$art/photographs.py"
node "$art/viewer/build.mjs"
& $blender --factory-startup --background --python-exit-code 1 --python "$art/verify.py"
~~~

加上 draft 参数会把预览母版、图像和 GLB 写入 build/toyotomi-hyotan。复用现成母版渲染时改用 reuse hero 等参数，避免覆盖手工修改。地图版由简化曲面和较小贴图重新生成。

本次检查包含全部 24 片裁条与环架的接触、裁条相互穿插、两处桐纹闭合与自交、所有模型分件的接触关系、两版 GLB 的 Blender 回导和查看器内嵌内容一致性。两版均通过 Khronos glTF Validator 校验。
