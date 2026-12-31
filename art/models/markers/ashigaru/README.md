# 枪足轻 · 临阵　第五版

双击 inspect.html 即可离线旋转查看，无需联网。按 1 至 9 切换斜前、侧面、背面、俯视、面部、臂甲、左手、右手和肘甲，0 切换裤装，R 重置，G 隐藏或显示长枪。右上角也可分别切换长枪、背旗和棋座。

## 本轮修改

- 按前腿屈膝、后腿伸展的姿势分别整理裤型。甲裙下的宽度逐渐放开，褶线沿大腿落到膝边，再贴着各自绑腿的斜口收拢。
- 保留重力模拟中的大幅起伏，减轻膝部突然折返和横向环形鼓包，外侧裤缝贴合新布面。灰白麻布仍为 0.35 毫米的表现厚度。
- 对照第四版，除两条裤腿和两条裤缝外，其余 1,694 个网格的顶点、面和材质分配保持一致。

renders/trouser-comparison.jpg 对比第四版与第五版的正面、侧面和背面。近景见 renders/trousers.png、trouser-side.png 和 trouser-back.png。截面数据见 trouser-comparison.json。

### 第三版保留的手臂修改

- 重做双手的连续皮肤网格，修正虎口、拇指根部、指缝和腕部衔接。分别调整两手的握姿、四指长度与弯曲程度，并补充指节、掌褶和贴合指尖的指甲。
- 重做笼手的连续布袖，收窄肘至腕的轮廓，保留内肘折叠空间。前臂铁条、上臂甲片和较小的扁平肘甲重新贴合手臂。
- 缩小手背甲，分离短拇指护片，加入皮衬、包边、穿孔、铆钉和绑绳。腕口使用布层和软连接过渡。
- 重新排列锁环、连接环、内侧系绳和缝线，修复曲面弯折处的挤压与重叠。压平握持区凸起木纹，改善手指与枪杆的接触。

renders/grip-comparison.jpg 为双手前后对比，renders/arm-comparison.jpg 为右整臂对比，renders/lead-comparison.jpg 为左手对比。均使用第二版和第三版母版，以相同相机及尺度渲染。旧 renders/comparison.jpg 保留第一版与第二版的人体比例对比。

## 模型

- ashigaru.blend 保留分件网格、材质、灯光和正交相机。可从 04 · Kosode & kote 和 05 · Grip 集合分别调整袖甲和手甲。母版另存了两只手的特写相机。操作前可另存为新文件。
- 仓库根目录 public/assets/models/markers/ashigaru.glb 为展示版，894,150 个三角面，19,556,480 字节。使用顶点色和按材质分组的金属度、粗糙度，Blender 的程序布纹及细微凹凸留在母版。
- 同目录 ashigaru-map.glb 为远景版，22,820 个三角面，430,016 字节。保留主要手型、裤褶与铁甲轮廓，省略锁环、缝线等细小组件。未改地图程序，实际同屏数量仍需在地图中测量。
- 两份 GLB 均以米为单位，Y 轴朝上，原点位于棋座底面中心。四个顶层节点为 Ashigaru、Yari、Sashimono 和 Plinth。隐藏棋座后将整组沿 Y 轴下移约 0.055 米，草鞋即可落地。顶点色保留在 COLOR_0，法线使用 KHR_mesh_quantization。替换材质时请保留顶点色。

## 造型依据

设定为战国后期的普通持枪足轻。按 1.65 米直立身高和约 7.2 头身设计，实模呈屈膝姿态。枪长 3.63 米，握距 0.617 米。肩外侧以三段小甲片覆盖，肘部留出屈曲空间。锁环是静态雕刻。具体配搭属于创作性复原，不能据此认定某支部队于 1575 年的统一装具。皮肤和布褶仍有程序化造型特征。

本轮核读了风俗博物馆的[「腹当をつけた雑兵」说明](https://www.iz2.or.jp/fukushoku/f_disp.php?page_no=0000089)。该馆室町时期复原将四幅袴与脛巾列入下级步兵衣装。此处仅用于衣装组合的参考，具体宽度、剪裁与褶皱属于本模型的造型判断，并非某一件 1575 年实物的精确复原。

以下三个链接从前一版资料中保留。本轮未重新核实这些藏品的年代和说明，后续细化历史考据时应回到馆方原始资料逐件核对。

- [南相马市博物馆「武士の装い」](https://www.city.minamisoma.lg.jp/portal/culture/museum/tenji/kikakuten_tokubetsuten/h31/9134.html)
- [克利夫兰艺术博物馆 1922.31.e](https://www.clevelandart.org/art/1922.31.e)
- [日本国立文化财机构电子国宝](https://emuseum.nich.go.jp/detail?content_base_id=100509&content_part_id=0&content_pict_id=0&langId=zh&webView=)

## 验证范围

verify.py 会重新打开母版与两份 GLB，并将结果写入 validation.json。第五版结果为 passed。检测覆盖手臂与双手各独立组件的封闭性、正体积、自相交，以及手部与枪杆的穿插和指腹接触间距。裤料检查覆盖细分薄壳的封闭性、正体积、自相交、双腿相交和与护裙甲片的穿插。两份 GLB 已重新导入，检查了顶点色、四个顶层节点、枪长、棋座原点和脚部接地高度。

布边包覆和缝绳埋入存在有意的组件间交叠。该检测不等于全角色组件互不相交，也不构成可直接 3D 打印的验证。模型仍为静态展示兵模。

离线查看器的本地 WebGL 测试覆盖十个视角、三个显隐开关、重置、旋转缩放、多种窗口尺寸与远景 GLB。

## 重新生成

从仓库根目录运行。正式构建会重写同名母版、模型和指定渲染图。手动编辑过的文件请先另存。使用 Blender 4.5.3 和本地 Three.js、Rolldown。查看器构建脚本也会在 build/castle-publish 查找已安装依赖。

~~~powershell
$blender = Join-Path $env:LOCALAPPDATA 'Programs/BlenderMCP/blender-4.5.3-windows-x64/blender.exe'
& $blender --background --factory-startup --python-exit-code 1 --python art/models/markers/ashigaru/build.py -- export hero detail profile front back arm table figure left right thumb knuckles elbow sleeve trailing trousers trouser-side trouser-back
node art/models/markers/ashigaru/viewer/build.mjs
& $blender --background --factory-startup --python-exit-code 1 --python art/models/markers/ashigaru/verify.py
~~~

单独试渲染时将双横线后参数改为 draft hero arm。试图输出到 build/ashigaru，省略 export 即不会导出正式 GLB。

trousers.py 生成初始裁片，上级目录的 fitted_hakama.py 负责最终轮廓、褶线和裤缝。仅修改最终轮廓时可直接运行正式构建。trouser-drape.npz 保存重力计算结果并记录初始网格签名。修改初始裁片后先用 Blender 后台执行 drape.py，重新生成垂坠缓存，再运行正式构建。drape.py 的碰撞体和模拟仅用于计算，不进入母版或 GLB。最终褶皱为静态网格，未附带可播放的布料动画。
