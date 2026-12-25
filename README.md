# Sand · 架空世界地图沙盘

当前脚手架提供一张可平移、旋转、缩放的 3D 示例地图「雾岬群岛」。节点和贴地折线是 v0.1 的后续任务。

开发以 [v0.1 任务清单与技术选型](V0.1.md) 为准。[原始方案](PLAN.md) 保留作长期玩法参考。

## 首次加入

接受 GitHub 仓库邀请后，安装 Git 和 Git LFS，在本机执行以下命令。

```bash
git lfs install
git clone https://github.com/Arturia-yun/Sand.git
cd Sand
```

## 本地开发

使用 JavaScript（JSX）、React、Vite、React Three Fiber（Three.js）和 Motion for React。需要 Node.js 20.19+ 或 22.12+，以及支持 WebGL 2 的浏览器。

```bash
npm ci
npm run dev
```

打开终端输出的本地地址。左键拖动平移，右键拖动旋转或倾斜，滚轮缩放，点击「回到全图」复位。

- `npm test`：运行地形自检。
- `npm run build`：构建静态文件到 `dist/`。
- `npm run preview`：在本地预览构建产物。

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
