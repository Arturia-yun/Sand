# 农兵 · 迎敌

Sand 战国系列，约 1575 年。第三轮轻薄布料修订版。

这枚棋子表现临时征召的轻装战斗农兵。装备沿用已确认的腹当、铁护额与削尖竹枪，穿褪色蓝布小袖、土褐工作裤、麻布绑腿和草鞋。

## 本次修改

- 收减臀部、上大腿和膝周的鼓胀体积，保持屈膝迎敌姿势和完整连续的裤身。褶皱改为较浅、较窄的拉褶与膝后压褶，减轻圆滚的厚重感。
- 小袖下摆改成开放内侧的薄布壳，布厚设为 1.1 个模型毫米。窄折边、领口、卷袖、腰带垂尾和两块补丁均同步收薄，缝线也作了细化。
- 保留原创平纹麻布的经纬交错、纱线粗细变化、纱结和染色层次，降低微法线起伏。织纹继续沿各裁片展开。
- 保留上一轮确认的小型铁护额、锻铁擦痕与氧化斑、腹当旧褐漆面、捻股缀绳和竹枪纤维。
- 新增与用户指出部位相近的低角度布料检查图，以及查看器的「布料」近景。renders/cloth-comparison.jpg 为本轮修改前后的同机位对照。

## 文件

| 文件 | 用途 |
| --- | --- |
| nouhei.blend | 独立可编辑主文件，924 个对象，15 张内嵌贴图 |
| ../../../../public/assets/models/markers/nouhei.glb | 精细版，376,407 三角面，11,177,396 字节，15 张内嵌 PBR 贴图 |
| ../../../../public/assets/models/markers/nouhei-map.glb | 地图版，17,134 三角面，308,996 字节 |
| inspect.html | 可离线打开的自包含预览，嵌入两版模型与查看器代码 |
| renders/ | 整身、正面、侧面、背面、俯视、面部、裤褶、铁片、织纹和低角度衣摆图 |

预览支持拖动旋转、滚轮缩放与右键平移。可切换精细版和地图版，隐藏竹枪或棋座。「面部」「衣甲」「裤褶」「布料」提供近景。键盘 R 重置，M 切换精度，数字 1 至 8 切换视角。

地图版保留主要轮廓、染色与材质响应，省略微小配件和纹理贴图。近景检视请使用精细版。Blender 主文件保留程序化细节和完整材质节点，两版 GLB 的实时光照与 Blender 工作室渲染存在正常差异。

## 造型参考

以下资料用于装备形制与服装研究。竹枪与腹当的这套组合按本项目已确认的艺术设定制作，未将它当作约 1575 年农兵的统一制式。

- 风俗博物馆，[腹当をつけた雑兵](https://www.iz2.or.jp/fukushoku/f_disp.php?page_no=0000089)。
- 千叶县立博物馆，[甲胄解说](https://www.chiba-muse.or.jp/SONAN/kikaku/yoroi/sub0001.htm)。
- 日本甲胄武具研究保存会，[额当与护额资料](https://japanese-armor.or.jp/jpn/archives/6782)。
- 国立历史民俗博物馆，[人物服装图像](https://www.rekihaku.ac.jp/database/rakuchu/images/people/1468.jpg)。

## 重建与验证

在项目根目录，以 Blender 4.5 LTS 后台运行 build.py，传入 export 与所需视角。公共造型工具来自相邻 ashigaru 文件夹。此轮未修改公共工具。导出后运行 viewer/build.mjs 重新嵌入两版模型。

本次提交随附农兵构建实际使用的共用模块 kit.py、legs.py、equipment.py 和 portrait.py。模型构建需要 Blender 4.5 LTS 自带的 Python 和 NumPy。查看器重建需要项目的 Node.js 依赖，其中包含 three 和 rolldown。

```powershell
blender --background --factory-startup --python-exit-code 1 --python art/models/markers/nouhei/build.py -- draft hero drape
blender --background --factory-startup --python-exit-code 1 --python art/models/markers/nouhei/build.py -- export hero detail profile back table front face folds seat iron weave plates drape
node art/models/markers/nouhei/viewer/build.mjs
```

交付前已重新打开主文件，验证两版 GLB 的导入与三角面数量、索引与法线、内嵌 PNG、离线模型字节一致性，以及桌面与手机的查看器操作。裤身和上衣薄壳均为封闭连续网格，无自相交。护额与布带、两块补丁与衣裤表面均通过贴合检查。

实时 Blender 的农兵场景已更新为本轮精细 GLB 预览，保留人物、竹枪和棋座三个可独立选择的部件。需要逐片编辑衣料、甲片和缝线时，请使用这里的独立 nouhei.blend 主文件。实时会话中其他兵种场景保持不变，未把本棋子接入主地图。
