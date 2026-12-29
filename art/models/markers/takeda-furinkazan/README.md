# 武田家「風林火山」行军棋子

大型圆形地图棋子。中央旗手双手执杆，四名随从分列四周，各用双手牵引一根独立绳。黑漆金边棋座和正面的四菱武田菱沿用已修正版本。

## 完整枪足轻与行军姿势

四名随从均来自当前项目的完整枪足轻母版，每人保留 1,580 个分件。四人整体分别缩放至母版的 46.3%、44.3%、45.2% 和 45.7%。保留原模型的面部、阵笠、胴甲、草摺、锁环、手甲、胫当、足袋、草鞋和腰刀。

复制后重新调整了肩、肘、腕和双腿。双手在同一根绳上上下握持，握持轴线对准上方锚点，肘部下垂，双脚前后错开。手部和手甲使用原网格刚体转动，手臂长度保持母版数值。布袖按母版同一套构造在新关节位置重新拟合，裤褶与小腿部件随步态调整。整体缩放始终等比。原枪、背旗、原棋座与摄影棚未复制进随从。

中央红甲旗手、旗布、主旗杆、金边底座和武田菱通过几何指纹比对，保持不变。四根主绳沿锚点到双手的方向受拉，保留单一、轻微的重力弧度。下方手的位置和手腕角度随牵引方向调整，移除原先接近双手处的反复折弯。绳尾顺着下方手松开后自然垂落，并检查与身体、腰刀和旗面的穿插。

![完整枪足轻与双手牵绳行军](renders/marchers.png)

![牵绳动作近景](renders/guide-front.png)

## 底座与家纹

正面武田菱由四枚等大菱形组成，中间保留窄斜缝，整体宽高为 10∶7，位于黑漆侧面上下边沿之间。图样参考[家紋のいろは「武田菱」](https://irohakamon.com/kamon/hishi/takedahishi.html)，采用独立几何绘制。上下外环为金色金属。

## 旗面与牵绳

旗面以雲峰寺藏「孫子の旗」为原型。靛青绢地上以金泥样式书写，正面留出原有的素边。由上往下读完右列，再读左列，两列各七字。

| 右列 | 左列 |
| --- | --- |
| 疾如風徐如林侵 | 掠如火不動如山 |

旗幅长宽比取自长野县立历史馆展览目录第 22 项所载雲峰寺藏旗的 421 × 110 厘米记录，约为 3.83∶1。旗文按馆藏排布重新绘制。模型参考山梨县立博物馆寄托审议资料中的三幅平绢拼接和上沿、左沿的短系耳。资料记有 38 处皮革系耳，但未注明这件同名旗的藏家，无法确认是否为雲峰寺藏旗。

四根长牵引绳与四方人员站位按项目要求作行军情景复原。现有资料未证实武田家这面旗在战国时期固定使用四根长绳。江户时期《軍用記》所记的杆头系绳和津和野藩行列中随旗牵绳的人员，提供了其他时期的参照。

## 史料出处

- [山梨县文化财数据库「孫子の旗」](https://www.pref.yamanashi.jp/bunka/bunkazaihogo/bunkazai_data/yamanashinobunkazai_rc0003.html)收录雲峰寺藏旗照片和绀绢、金泥的说明。
- [长野县立历史馆《諏訪と武田氏》展品目录](https://www.npmh.net/exhibition/2022/11/09/b3c5aacea6fb80515d42499111d3ca8c.pdf)第 22 项载有雲峰寺藏旗的长宽。
- [山梨县立博物馆运营委员会会议资料](https://www.pref.yamanashi.jp/documents/95769/r8_1kaigisiryou.pdf#page=26)第 26 页描述平绢拼接和皮革系耳的位置与数量。
- [山梨市文化财数据库「孫子の旗」](https://www.city.yamanashi.yamanashi.jp/site/cultural-assets/1658.html)收录另一件同名文物，可与雲峰寺藏旗照片对照确认双列排字。
- [东京国立博物馆藏《武田信玄出陣屏風絵》](https://online.bunka.go.jp/heritages/detail/511449)为足轻装束和列队方式提供绘画参考。
- [《軍用記》录文](https://ja.wikisource.org/wiki/軍用記)的旗帜章节记有系绳和系耳结构。[津和野町日本遗产中心《津和野百景図》第 98 图解说](https://japan-heritage-tsuwano.jp/jp-news/story/5799/)提到后世当地行列中每面旗配有一名旗手和两名牵绳者。

## 文件与坐标

| 文件 | 用途 |
| --- | --- |
| [takeda-furinkazan.blend](takeda-furinkazan.blend) | 完整可编辑模型，含内嵌旗面贴图 |
| [inspect.html](inspect.html) | 自包含离线查看器，可旋转、切换版本、隐藏旗面 |
| [renders/hero.png](renders/hero.png) | 整体预览 |
| [renders/marchers.png](renders/marchers.png) | 五人与牵绳姿势 |
| [renders/guide-front.png](renders/guide-front.png) | 前侧随从近景 |
| [renders/guide-flank.png](renders/guide-flank.png) | 侧翼随从近景 |
| [renders/rig-overview.png](renders/rig-overview.png) | 四绳走线与队形 |
| [renders/pose-comparison.png](renders/pose-comparison.png) | 人物替换前后对照 |
| [renders/rope-comparison.png](renders/rope-comparison.png) | 绳路调整前后对照 |
| [完整 GLB](../../../../public/assets/models/markers/takeda-furinkazan.glb) | 3,590,226 个三角面，103,906,676 字节 |
| [地图 GLB](../../../../public/assets/models/markers/takeda-furinkazan-map.glb) | 3,499,903 个三角面，101,903,124 字节 |

地图版保留四名完整随从的几何，仅继续优化旗帜、绳索、中央旗手和棋座。此次优先保留人物细节，因此两版体积接近，地图版尚未作为同屏大量单位进行性能测试。离线查看器同时内嵌两版文件，离线 HTML 约 262.3 MiB，首次打开需要较多内存。

Blender 母版、两版 GLB 和内嵌模型的 inspect.html 使用 Git LFS 存储。克隆仓库后需取得对应的 LFS 文件内容，才能打开完整模型和离线查看器。

Blender 以 XY 为地面、Z 轴朝上，行军方向为 −Y。GLB 以 XZ 为地面、Y 轴朝上，行军方向为 +Z。本次未修改地图应用代码。

## 编辑与导出

母版已包含全部人物几何，日常编辑和导出无需再次读取参考枪足轻。两个导出文件均保留五人、四根绳和旗面贴图。

~~~powershell
& 'build/castle-runtime/blender-4.5.3-windows-x64/blender.exe' --factory-startup --background 'art/models/markers/takeda-furinkazan/takeda-furinkazan.blend' --python-exit-code 1 --python 'art/models/markers/takeda-furinkazan/export_takeda.py'
node art/models/markers/takeda-furinkazan/viewer/build.mjs
~~~

重新从完整枪足轻复制四名随从时，使用本轮冻结快照。该命令保留输入场景的中央旗手、旗帜与棋座，输出另存副本。

~~~powershell
& 'build/castle-runtime/blender-4.5.3-windows-x64/blender.exe' --factory-startup --background --python-exit-code 1 --python 'art/models/markers/takeda-furinkazan/build_marker.py' -- --references 'build/takeda-furinkazan/full-yari-guides/ref' --output 'build/takeda-furinkazan/rebuilt-complete-yari/takeda-furinkazan.blend'
~~~

复制和姿态代码分别位于 direct_yari.py 与 articulate_yari.py。figures.py 保留为此前中央旗手的构造记录，本轮入口不再通过它重建四名随从。

本轮来源为 art/models/markers/ashigaru/ashigaru.blend，SHA256 为 b2bef42bba17559a75e89f05cb9bed283a7714ed13ddf79c23f48da68a564f53。源母版与相关构造脚本已冻结到 build/takeda-furinkazan/full-yari-guides/ref/ashigaru/。原枪足轻与弓足轻资产均未回写。

## 核验范围

- 四人各保留完整源人物的部件数量，整体缩放等比，原手部网格和固定甲胄细节保留。
- 检查四名随从的八处握绳接触，脚部接地及棋座范围。
- 检查四根主绳与非手部身体、其他人物、旗面的穿插。
- 检查锚点与双手握持轴线一致，主绳长度接近锚点间直线距离，并保留少量重力偏移。
- 两版 GLB 回导 Blender，检查五人、四根独立绳、旗面贴图和八个握点。
- 非替换部分以几何指纹确认保持不变。源资产与正式交付的 SHA256 和导出统计见 validation.json。

模型为静态地图与展示兵模，未做可动骨骼和 3D 打印验证。
