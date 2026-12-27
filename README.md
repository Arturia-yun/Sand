# Sand · 架空世界地图沙盘

默认打开「雾岬群岛」。左上角可切换四张日本战国题材的地形测试图，切换后自动回到全图。节点和贴地折线是 v0.1 的后续任务。

开发以 [v0.1 任务清单与技术选型](V0.1.md) 为准。[原始方案](PLAN.md) 保留作长期玩法参考。

## 首次加入

接受 GitHub 仓库邀请后，安装 Git 和 Git LFS，在本机执行以下命令。

```bash
git lfs install
git clone https://github.com/Arturia-yun/Sand.git
cd Sand
```

## 本地开发

项目使用 JavaScript（JSX）、React 和 Vite 构建，3D 场景使用 React Three Fiber 和 Three.js。需要 Node.js 20.19+ 或 22.12+，以及支持 WebGL 2 的浏览器。

```bash
npm ci
npm run dev
```

打开终端输出的本地地址。左键拖动平移，右键拖动旋转或倾斜，滚轮缩放，点击「回到全图」复位。

- `npm test` 运行 `tests/` 下的单元测试。
- `npm run build`：构建静态文件到 `dist/`。
- `npm run preview`：在本地预览构建产物。

### 地图范围与缩放

水平面上 1 个场景单位代表 50 公里。左下比例尺表示屏幕横向的地面距离，随正交相机缩放更新。斜视会压缩地面纵向距离，比较任意方向的平面距离请切到俯视。「雾岬群岛」的 800 × 600 公里是测试设定。

| 测试图 | 范围（公里） | 地形网格间距 | 建议测试 |
|---|---:|---:|---|
| 战国列岛 | 1800 × 1350 | 4.5 公里 | 九州至本州北部的全局布局 |
| 东海道 | 480 × 300 | 1.2 公里 | 山脊、关隘和沿海通道 |
| 濑户内海 | 400 × 240 | 1 公里 | 岛屿、海峡和岸线拾取 |
| 关东平原 | 240 × 180 | 600 米 | 平原与山脚的密集落点 |

先在东海道测试跨山折线，再用关东或列岛对照。每张图横向 400 格，地表贴图宽 1600 像素。切图时加载本地资源，放大至 6 倍也沿用同一张拾取网格。若只需减少远景遮挡，可按屏幕间距显示标注。若要在列岛全图连续推近到 600 米一格，整图约需 1350 万个三角形，届时再评估分块和多级细节（LOD）。

日本测试图采用现代地形，未复原战国海岸线、城池和势力。使用以各图中心为原点的方位等距投影，按海拔和距岸距离着色。高度图平滑后按每级 16 米量化，海面为零，渲染时列岛高差放大 18 倍、区域图放大 5 倍。地图边缘的距离为近似值。

数据来自 [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/)（[来源与许可](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)）。SRTM and GMTED2010 terrain data courtesy of the U.S. Geological Survey. Global ETOPO1 terrain data from the U.S. National Oceanic and Atmospheric Administration. 琵琶湖轮廓采用 [Natural Earth 1:10m Lakes](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-lakes/) 公有领域数据。

### 界面开发

- **通用控件**使用 Mantine Core（`@mantine/core`）。例如，视角工具栏用 `Group`、`ActionIcon` 和 `Button`，操作指南用 `Popover`。图标使用 Lucide React，纯图标按钮需提供中文 `aria-label`。
- **界面交互**使用 Mantine Hooks（`@mantine/hooks`）管理开关和快捷键。操作指南打开时按 `Esc` 可关闭。地图编辑规则仍由 React 状态和普通 JavaScript 管理。
- **主题与样式**：`src/main.jsx` 引入 Mantine 样式并挂载 `MantineProvider`。主色、字体和圆角在 `src/ui/theme.js` 统一配置；地图浮层布局写在同目录的 `*.module.css`，页面和画布的全局样式留在 `src/style.css`。
- **动效**：工具栏入场和按钮按压使用 Motion for React。Mantine 和 Motion 均尊重系统的「减少动态效果」设置。

## 两人协作

**美术开发**：按 [美术开发与提交规范](CONTRIBUTING.md) 在 `develop` 分支开发并直接推送到 `origin/develop`。资源目录与交付规格见 [美术资源清单](ART_ASSETS.md)。下面的 `main` 分支流程不适用于美术交付。

### 其他工作

开始一项工作前，先同步 `main` 并新建自己的分支。以下示例以修订方案为例。

```bash
git switch main
git pull --ff-only
git switch -c docs/map-plan
```

修改完成后，检查差异并推送分支。

```bash
git diff -- PLAN.md
git add PLAN.md
git commit -m "docs: 更新地图方案"
git push -u origin HEAD
```

在 GitHub 上向 `main` 提交 Pull Request，请另一人查看变更。开始修改同一个二进制模型前先沟通分工，避免两人同时编辑导致难以合并。

## 项目结构

以下是 v0.1 逐步完善后的目标结构，并非当前文件清单。未实现的模块和未交付的资源按需创建，不提交空目录。

```text
Sand/
├── src/                         # 前端源代码
│   ├── main.jsx                 # React 入口、WebGL 2 检查、动效偏好
│   ├── App.jsx                  # 组合场景与界面，管理共享状态
│   ├── style.css                # 全局样式
│   │
│   ├── scene/                   # 3D 场景、渲染与地表拾取
│   │   ├── World.jsx            # 场景入口
│   │   ├── CameraControls.jsx   # 相机控制
│   │   ├── terrain.js           # 雾岬群岛示例地形
│   │   ├── maps.js              # 预设地图、比例尺与高度图加载
│   │   ├── surfacePicking.js    # 地表拾取与坐标转换
│   │   ├── Markers.jsx          # 节点模型渲染
│   │   └── lineTexture.js       # 贴地折线绘制与点击检测
│   │
│   ├── editor/                  # 编辑器业务逻辑
│   │   ├── nodes.js             # 节点增删改
│   │   └── lines.js             # 折线编辑与草稿管理
│   │
│   └── ui/                      # React + Mantine 界面
│       ├── theme.js             # Mantine 深色主题与沙金色板
│       ├── MapOverlay.module.css # 地图标题、操作指南与工具栏布局
│       ├── Toolbar.jsx          # 编辑工具栏
│       ├── CameraToolbar.jsx    # 视角工具栏
│       ├── NodePanel.jsx        # 节点属性面板
│       └── HelpPanel.jsx        # 操作指南
│
├── tests/                       # 单元测试，目录结构与 src/ 对应
│   ├── scene/
│   │   ├── terrain.test.js
│   │   └── surfacePicking.test.js
│   └── editor/
│       ├── nodes.test.js
│       └── lines.test.js
│
├── public/
│   └── assets/                  # 网页实际加载的资源
│       ├── maps/
│       │   └── default/
│       │       ├── world-height.png
│       │       └── world-color.webp
│       ├── textures/
│       │   ├── terrain/
│       │   └── water/
│       └── models/
│           ├── vegetation/
│           ├── rocks/
│           └── markers/
│
├── art/                         # 美术源文件，不参与构建
│   ├── concepts/                # 概念设计
│   ├── maps/                    # PSD、KRA
│   └── models/                  # Blender 工程
│
├── .github/                     # GitHub 协作配置
├── .gitattributes               # Git LFS 配置
├── .gitignore
├── index.html
├── package.json
├── package-lock.json
├── vite.config.js
├── README.md                    # 项目介绍与目录规范
├── V0.1.md                      # 当前版本开发计划
├── PLAN.md                      # 长期规划（已归档）
├── ART_ASSETS.md                # 美术资源规范
└── CONTRIBUTING.md              # 协作与提交规范
```

### 新功能放在哪里

`App.jsx` 用 React 状态连接两端：`scene/` 上报地图命中结果，`ui/` 上报用户操作，`editor/` 用普通 JavaScript 判断如何更新数据。场景和界面不互相调用，编辑规则不依赖 Three.js 或 DOM。

| 开发阶段 | 文件与职责 |
|---|---|
| 预设地图 | `scene/maps.js` 根据高度图生成网格。渲染与拾取共用这张网格。 |
| 放置节点 | `scene/` 区分点击与拖动，提供三维交点；`editor/nodes.js` 管理节点名称和位置；`scene/Markers.jsx` 绘制标记；`ui/` 提供工具栏和编辑面板。 |
| 贴地折线 | `editor/lines.js` 单独维护 UV 草稿，校验通过才提交，不引用节点 ID。`scene/lineTexture.js` 将 UV 转为纹理坐标，让绘制与点击检测共用同一条 `Path2D`。 |

单元测试统一放在项目根目录的 `tests/` 下，子目录与 `src/` 保持一致，文件命名为 `*.test.js`。例如，`src/scene/terrain.js` 的测试放在 `tests/scene/terrain.test.js`。浏览器验收按 [v0.1 任务清单](V0.1.md) 执行。资源子目录和命名以 [美术资源清单](ART_ASSETS.md) 为准。

新增测试图时在 `public/assets/maps/<地图标识>/` 放入 `world-height.png` 和 `world-color.webp`，在 `src/scene/maps.js` 登记范围和高差倍率。高度图每个顶点一个样本，如 400 × 300 格对应 401 × 301 像素，颜色图按地图宽高比输出。若引入存档，只读写地图标识和已提交的标注。
