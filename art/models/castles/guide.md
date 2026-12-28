# 西欧微缩城堡

在 Blender 中打开下表中的场景，按 F12 可用场景内的正交相机重绘整张景观。渲染预览为 2700 × 1800 像素，使用 Cycles 和 64 次采样。首次检出请用 `git lfs pull` 取回模型。

| 景观 | 完整场景 | 预览图 | 独立城堡 | 三角面数 |
| --- | --- | --- | --- | ---: |
| 柳湾堡 · 法国河谷 | [Blender](castle-river.blend) | [河岛与水磨坊](../../concepts/castles/castle-river.png) | [GLB](../../../public/assets/models/castles/castle-river.glb) | 107,510 |
| 潮岬堡 · 英伦海崖 | [Blender](castle-coast.blend) | [海蚀崖与石桥](../../concepts/castles/castle-coast.png) | [GLB](../../../public/assets/models/castles/castle-coast.glb) | 93,447 |
| 赤松关堡 · 阿尔卑斯山口 | [Blender](castle-alpine.blend) | [盘山路与秋林](../../concepts/castles/castle-alpine.png) | [GLB](../../../public/assets/models/castles/castle-alpine.glb) | 40,432 |

## 地图使用

Three.js 可从 `/assets/models/castles/castle-river.glb` 等路径加载。每个文件包含一个网格、一个材质，颜色保存在顶点属性 `COLOR_0` 中。Y 轴向上，原点在包围盒底部中心，1 单位对应 1 米。城堡的底部已适配平地，放在斜坡时需留出平坦区域。多座同时显示前建议根据地图上的实际大小测试帧率。

GLB 只取场景中的 `Fortress` 网格。河道、山体、桥梁、植被、灯光以及石材纹理和景深等效果保留在完整场景中。城堡的塔楼和城墙合并在同一个网格内，在编辑模式下可按连通区域选择部件。

## 修改与重新生成

脚本使用 Blender 4.5.3 LTS 自带的 Python 和 NumPy。以下命令从仓库根目录运行，`blender` 代表 Blender 可执行文件。无需 MCP 或外部贴图。

- [建筑](src/forts/)定义城堡平面、屋顶、拱门和旗帜。[地形](src/terrain/)控制地势、水体和道路。[村落](src/village.py)包含河谷石桥、水磨坊和民居。
- [植被](src/trees.py)生成树种和灌木变体。[场景脚本](src/render.py)为网格创建材质节点，布置灯光与相机，并按画面深度合成雾气和虚化。
- 试渲染时可将 `river` 换成 `coast` 或 `alpine`。后两个数字是图像宽度和采样次数，预览图写入 `build/castle-tests/810/`。

```sh
blender -b --factory-startup -noaudio --python-exit-code 1 -P art/models/castles/src/render.py -- river 810 6
```

**添加 `save` 会根据脚本重建并覆盖对应的 .blend 和 PNG。** 如果手工编辑过场景，请直接保存并渲染，再运行最后一条导出命令，以保留手工修改。

```sh
blender -b --factory-startup -noaudio --python-exit-code 1 -P art/models/castles/src/render.py -- river 2700 64 save
blender -b --factory-startup -noaudio --python-exit-code 1 -P art/models/castles/src/export.py
```

[导出脚本](src/export.py)依次读取三份 .blend，在内存中处理地基，将材质的显示色转为顶点色，写入三份 GLB，再逐个重新导入检查。手工修改时请保留 `Fortress` 的名称、原点、变换和场景渲染路径。山口城堡的上层地基取自 [alpine.py](src/forts/alpine.py) 的 `upper` 轮廓，调整上层城墙平面时需要同步这一轮廓。
