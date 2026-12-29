**上杉家「毘」字旗 · 玄甲旗手**

白麻地墨书军旗，一名身着黑衣黑漆甲的旗手双手执竹竿迈步前行。人物以约 1.65 米直立身高设计，配二十四间筋兜、四层护颈、黑漆佛胴式二枚胴、四层悬挂袖甲、八间五层草摺、筱笼手、肘部锁甲、手甲、胫甲和腰间佩刀。旗面有织纹、墨色颗粒、缝边及受风褶皱。

2026 年 12 月 29 日第二次细化了胸胴、裤子和佩刀。胸胴保留连续前后片结构，增加浅锻造起伏、细颗粒漆面、局部光泽变化、微小擦痕、皮革包边、缝线及侧缘铆钉。颜色、粗糙度／金属度和法线贴图由 `surfaces.py` 程序生成，随 Blender 母版打包，并内嵌于两版 GLB。它们用于表现经过整修的黑漆铁甲，无意模拟某件文物的保存状态。

裤子参照项目枪足轻的工作裤剪裁，放宽大腿与膝上轮廓，重做纵向窄褶、斜向牵拉褶和膝部细褶，采用轻薄黑麻布的哑光织纹。草摺内侧的上裤腰仍作贴合处理。肩部延续软衬、短悬带和四层重叠袖甲。

佩刀保持入鞘状态。此次重新制作刀装，鞘长约 69.9 厘米，柄身长约 21.8 厘米，含装具总长约 93 厘米，鞘弧相对首尾连线的最大偏移约 1.9 厘米。扁椭圆截面、缓收鞘尾、薄铁刀镡、低矮柄头、菱形柄卷、目贯、目钉、鞘口、栗形和下绪分别建模。具体佩戴角度经过手肘与草摺间隙检查。最初版本备份在 `build/uesugi-bi/rev01`，上次交付版本备份在 `build/uesugi-bi/rev02`。

双击 `inspect.html` 可离线旋转查看。按数字 `1` 至 `6` 切换全景、旗面、旗手、甲胄、背面和俯视，按 `M` 切换精细版与地图版，`F` 切换旗布和系耳，`B` 切换底座，`R` 重置。支持鼠标、触摸、手机竖屏和横屏。

| 文件 | 内容 |
| --- | --- |
| [inspect.html](F:/Project/sand/art/models/markers/uesugi-bi/inspect.html) | 自带两版模型及 Three.js 的离线查看器 |
| [uesugi-bi.blend](F:/Project/sand/art/models/markers/uesugi-bi/uesugi-bi.blend) | 可编辑棋子母版，分件网格、材质、棚灯、相机，以及已打包的旗面和胸胴贴图 |
| [uesugi-bi.glb](F:/Project/sand/public/assets/models/markers/uesugi-bi.glb) | 精细展示版，521,833 个三角面，16 个绘制分组，18.40 MB |
| [uesugi-bi-map.glb](F:/Project/sand/public/assets/models/markers/uesugi-bi-map.glb) | 地图版，35,703 个三角面，10 个绘制分组，1.38 MB |
| [march.blend](F:/Project/sand/art/models/markers/uesugi-bi/march.blend) | 山道行军展示场景，64 名随行足轻、草木、碎石和已打包的远山背景 |
| [column.blend](F:/Project/sand/art/models/markers/uesugi-bi/column.blend) | 原有 64 名随行足轻的本地几何库，供行军场景重建使用 |
| [renders/hero.png](F:/Project/sand/art/models/markers/uesugi-bi/renders/hero.png) | 单人棋子主视图 |
| [renders/detail.png](F:/Project/sand/art/models/markers/uesugi-bi/renders/detail.png) | 甲胄与双手握姿特写 |
| [renders/cuirass.png](F:/Project/sand/art/models/markers/uesugi-bi/renders/cuirass.png) | 黑漆胸胴与包边细节 |
| [renders/sword.png](F:/Project/sand/art/models/markers/uesugi-bi/renders/sword.png) | 入鞘佩刀的侧面细节 |
| [renders/feet.png](F:/Project/sand/art/models/markers/uesugi-bi/renders/feet.png) | 放宽裤腿、膝部褶皱与胫甲 |
| [renders/revision-03-comparison.jpg](F:/Project/sand/art/models/markers/uesugi-bi/renders/revision-03-comparison.jpg) | 与上次交付版本的同机位对比 |
| [renders/march.png](F:/Project/sand/art/models/markers/uesugi-bi/renders/march.png) | 3760 × 1600 行军宽景 |
| [renders/vanguard.png](F:/Project/sand/art/models/markers/uesugi-bi/renders/vanguard.png) | 同一队列的近景展示 |

MB 按十进制计算。两版 GLB 均为静态网格，内嵌旗面贴图及三张胸胴 PBR 贴图。旗手、竹竿、旗布和棋座分别保存在 `Bearer`、`Standard`、`Banner`、`Plinth` 四个顶层节点中。`Banner` 包含旗布、缝边和短系耳。地图版保留竹雀纹，简化面部、指节、锁环和细小铆钉。

Blender 以 XY 为地面，Z 轴朝上，行进方向为 −Y。GLB 以 XZ 为地面，Y 轴朝上，行进方向为 +Z，以米为单位。棋座原点位于底面中心，直径约 1.44 米，旗竿最高点距底面约 4.33 米。隐藏棋座后，整组沿竖直轴下移 0.076 米，人物即可接地。无贴图部件的顶点颜色保存在 `COLOR_0`，法线使用 `KHR_mesh_quantization`，替换材质时需保留顶点色。胸胴与旗面使用 `TEXCOORD_0`。胸胴保留颜色、金属度／粗糙度和法线贴图，精细版使用 1536 像素贴图，地图版使用 384 像素贴图。其余部件采用简化的 PBR 材质，Blender 中的细小程序织纹、轻微透光和涂层仍留在母版中。本次交付为独立静态资产，尚未接入地图程序。

尺寸与材料依据来自国立历史民俗博物馆 khirin 调查卡「軍旗 毘の字」，编号 `10647084`。卡片记载白麻地墨书、楷书风「毘」，旗幅长 230 厘米、宽 112 厘米，字形高 132 厘米、宽 97 厘米。本模型按上述尺寸排版，字形沿用项目内已有的上杉家旗文图稿，并加入布纹和墨迹质感。

这次查到的资料不足以确认该旗在谦信时代固定配有四根外牵绳。模型采用一人双手执竿的步行场景复原。沿竿和横竹的短布环用于挂旗，它们不连接随行人员。横向五环、竖向十二环取后世《軍用記》的「乳付旗」记述作为构造参照，该书亦记有骑乘旗差，因此不能据此认定本模型的挂法、步行持旗或人员编制就是上杉家的确切原制。

玄甲黑衣、竹雀纹在兜前与胸甲上的位置、佛胴式胸胴的具体轮廓、随行足轻装具和无字背旗均为本次美术设定。行军图以低机位、宽银幕、逆光晨雾与错列队伍表现电影感。远山为程序绘制背景，近景道路、草木、碎石和人物为三维几何。

本次胸胴造型参考土浦市立博物馆馆刊第 44 号对黑漆涂佛二枚胴的说明，采用少显重叠边的连续胸腹表面，仍保留前后片侧接结构。佩刀的比例参照八代市立博物馆未来之森博物馆所列刀拵实物的尺度范围，目录中三件打刀拵总长分别为 95.5、90.0 和 99.8 厘米，年代均标为江户时代。这些后世实物仅用于一般比例参照，本模型不声称复原某件上杉家传世具足或刀拵。

第二次细化时，对照日本美术刀剑保存协会刀剑博物馆的刀装部件图与柄卷实物照片，调整了刀鞘截面、柄鞘衔接、薄铁刀镡、栗形与下绪的位置。胸胴材质细节亦参考大都会艺术博物馆藏佛胴的表面照片，馆藏编号 `04.4.34`、网站对象编号 `22028`。这些资料用于形制与表面观察，贴图均为原创程序生成。

参考资料可查阅[国立历史民俗博物馆军旗调查卡](https://khirin.rekihaku.ac.jp/pid/nmjh_rekimin_h/10647084.html)、[《軍用記》](https://ja.wikisource.org/wiki/軍用記)、[土浦市立博物馆馆刊第 44 号](https://www.city.tsuchiura.lg.jp/data/doc/1343782991_doc_44.pdf)和[八代市立博物馆刀剑与刀装具目录](https://www.city.yatsushiro.kumamoto.jp/museum/search/list.jsp?cgid=67)。

新增参考为[刀剑博物馆刀装具说明](https://touken.or.jp/museum/sword/tousougu.html)和[大都会艺术博物馆藏佛胴](https://www.metmuseum.org/art/collection/search/22028)。

源脚本在本目录中，旗手部分复用相邻 `ashigaru` 目录的几何模块，行军队列从本目录的 `column.blend` 读取原有随行足轻。此次保留的队列几何原先由项目的武田旗队列脚本制作，已经存为自包含本地库，避免共享人物脚本接口变化影响本场景重建。完整重建需保留 `ashigaru` 源目录及 `column.blend`。下列命令从仓库根目录运行，使用本地 Blender 4.5.3、Python、Pillow、NumPy、OpenCV、Node.js、Three.js 和 Rolldown。正式重建会覆盖同名输出，手工修改母版后请先另存。

```powershell
$blender = "build/castle-runtime/blender-4.5.3-windows-x64/blender.exe"
python art/models/markers/uesugi-bi/surfaces.py
& $blender --background --quiet --factory-startup --python-exit-code 1 --python art/models/markers/uesugi-bi/build.py -- export hero figure detail rear flag left table waist feet sword cuirass
node art/models/markers/uesugi-bi/viewer/build.mjs
python art/models/markers/uesugi-bi/valley.py
& $blender --background --quiet --factory-startup --python-exit-code 1 --python art/models/markers/uesugi-bi/cinematic.py -- save
& $blender --background --quiet --factory-startup --python-exit-code 1 --python art/models/markers/uesugi-bi/cinematic.py -- close
```

仅导出当前棋子母版时，在 `build.py` 后使用 `-- reuse export`。试渲染加入 `draft`，例如 `-- draft hero detail`，输出写入 `build/uesugi-bi`。`linen.py` 可依据项目 `art/kamon/04-北陆/上杉家` 中的图稿重新生成旗面纹理与竹雀轮廓。

已检查 GLB 的顶点、索引、法线、贴图坐标、内嵌图片与底部接地位置。两份 Blender 文件均已重新打开，并确认贴图全部打包。离线 Chrome 验证通过，覆盖六个视角、两版模型、部件开关、旋转缩放和 320 至 1440 像素宽度布局。实际地图同屏性能仍取决于接入后的场景与实例数量。
