# 德川家康 · 金扇马印

[查看全景与细节](renders/study.jpg) · [棋座](renders/base-preview.jpg) · [正面圆章](renders/badge-preview.jpg) · [杆座](renders/socket-preview.jpg) · [扇面](renders/fan-preview.jpg) · [背面](renders/reverse-preview.jpg) · [沙盘俯视](renders/high-preview.jpg)

双击本目录的 [inspect.html](inspect.html) 可离线查看。鼠标左键拖动旋转，右键拖动平移，滚轮缩放。触摸屏支持单指旋转和双指缩放。数字 1 至 7 依次切换全景、扇面、扇轴、金箔、背面、俯视和棋座。按 M 切换精细版与地图版，按 F 显隐绢面，按 B 显隐底座，按 R 复位。选择棋座特写会自动显示底座。

## 形制与取舍

本版以金扇、长杆、装配件和可拆卸圆形棋座组成一枚独立棋子。没有旗手、随从和外牵绳。金扇固定在展开状态。

棋座沿用项目上杉家棋子的直径和高度，采用武田家棋子的黑漆金边。深灰石面嵌入暗金色三叶葵，正面加一枚黑底金纹圆章。两处家纹均依据项目的[德川葵图稿](../../../kamon/05-东海/德川家/tokugawa-aoi.black.png)生成独立几何。长杆由中央带六枚铆钉的金属插座固定。棋座与插座专为沙盘设计。

![金扇马印和棋座](renders/preview.jpg)

造型参考[久能山东照宫博物馆金扇马标藏品图](https://www.toshogu.or.jp/kt_museum/collect/img/pho_07_b.jpg)和[日本观光厅收录的静冈市解说](https://www.mlit.go.jp/tagengo-db/R3-00065.html)。馆藏金扇长约 2.2 米，扇面以四幅绢拼接，有十根黑漆竹骨，扇轴用黑皮束紧，靠杆一侧有三道固定皮带。模型保留大扇偏向杆侧展开的外形，按照片处理下方几处横向小件。照片仅供造型参考。模型、金箔表面、绢纹及漆面均为自制。

棋座直径约 1.437 米，座面高 0.076 米。模型含底座高 4.791 米，杆高 4.715 米，扇轴距杆底 2.456 米，扇轴至外沿约 2.18 米。长杆尺寸、扇面开角、背面绢套、箔片大小、局部铜饰、横扣固定方式以及近轴处短束绳均为本次美术复原设定。史料所述约 2.2 米指金扇本身。这里没有对原物连杆总长作出推断。

## 文件及放置

| 资源 | 规格 |
| --- | --- |
| [Blender 母版](tokugawa-kinsen.blend) | 分件模型、打包贴图、灯光和相机 |
| [精细版 GLB](../../../../public/assets/models/markers/tokugawa-kinsen.glb) | 239,124 个三角面，16 个绘制分组，约 11.45 MB |
| [地图版 GLB](../../../../public/assets/models/markers/tokugawa-kinsen-map.glb) | 14,004 个三角面，7 个绘制分组，约 629 KB |
| [透明底渲染](renders/) | PNG 可直接用于合成，JPG 适合查看 |

两版均以米为单位。Blender 以 Z 轴朝上，正面朝 −Y。GLB 以 Y 轴朝上，正面朝 +Z，向 +X 展开。含棋座的精细版外廓约宽 3.018 米、深 1.440 米。放置原点在底面中心，与杆轴对齐。扇面偏向一侧，请保留这个原点。隐藏 Plinth 后将其余部件整体下移 0.076 米，杆底即可接地。离线查看器会自动完成这一步。模型尚未接入前端地图。

GLB 顶层节点为 Standard（含握柄和杆端）、Frame（含竹骨和枢轴）、Silk（含折面和骨套）、Mounts（含皮带与束绳）及 Plinth（含座面、圆章和插座）。两版均有双面绢面、颜色、粗糙度与金属度、切线空间法线和独立贴图坐标，精细版贴图为 1536 像素，地图版为 256 像素。其余几何保留顶点色。地图版沿折峰、折谷、骨架和绢套重新布点，保留两处三叶葵，简化了叶脉、金边和插座，省去细缝线、箔边和部分小五金。预览页的接触阴影和环境光只用于查看。

## 重建

在仓库根目录使用 Blender 4.5.3、Python（NumPy、OpenCV、Pillow）、Node.js 及本项目已安装的 Three.js 和 Rolldown。图版排字使用 Windows 上的 Noto Serif SC 和 Georgia。先将下方 Blender 的路径指向本地可执行文件。重建会覆盖对应成品，手工修改母版后请先留副本。

~~~powershell
$blender = 'blender.exe'
$source = 'art/models/markers/tokugawa-kinsen'
python "$source/leaf.py"
python "$source/aoi.py"
& $blender --background --factory-startup --quiet --python-exit-code 1 --python "$source/build.py" -- export hero fan joint hinge reverse gilding high angle fastening front base socket badge
python "$source/prints.py"
node "$source/viewer/build.mjs"
python "$source/verify.py"
~~~

在 build.py 的双短横线后加入 draft 可把试作品写入仓库下的 build/tokugawa-kinsen。reuse 会重新打开保存的母版，精细版取母版的网格和打包贴图，地图版依照脚本独立生成。对扇骨或皮带作手工调整后，应同步修改生成脚本或单独更新地图版。金箔贴图与葵纹轮廓生成脚本只写入临时目录，已交付的母版及两份 GLB 均可独立打开。

离线页复用了本仓库上杉军旗查看器的相机交互和打包方法，并为独立马印重新配置取景、灯光与显示开关。Three.js 许可附在离线页中。
