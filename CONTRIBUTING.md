# Sand · 美术开发与提交规范

**美术资源及配套代码统一在 `develop` 分支开发，直接推送到 `origin/develop`。** 不向 `main` 推送，也不需要为日常美术交付向 `main` 提 Pull Request。

首批交付默认地图的高度图和颜色贴图。制作规格、优先级和验收标准见 [美术资源清单](ART_ASSETS.md)，功能范围见 [v0.1 计划](V0.1.md)。图标、基础控件和交互动效由前端使用 Lucide React、Mantine 和 Motion 实现，无需切图。

## 1. 开工前同步

首次加入：接受 GitHub 仓库邀请，安装 Git 和 Git LFS。没有本地仓库时执行：

```bash
git lfs install
git clone --branch develop https://github.com/Arturia-yun/Sand.git
cd Sand
```

已有仓库无需重复克隆。首次使用 Git LFS 时先运行一次 `git lfs install`。每次开工前，在项目根目录运行 `git status -sb`；如有未提交的修改，先确认并保存自己的工作，不要直接切分支或覆盖文件。工作区干净后执行：

```bash
git fetch origin
git switch develop
git pull --ff-only origin develop
git lfs pull
git status -sb
```

确认第一行显示 `## develop...origin/develop`。若同步失败或本地与远端已分叉，先和同伴核对。修改 PSD、BLEND 等二进制文件前先约定由谁编辑，同一时间只由一人修改同一个文件。

## 2. 资源放在哪里

路径均相对于仓库根目录。**可编辑源文件放 `art/`，网页加载的导出文件放 `public/assets/`。** 目录不存在时按需创建，不提交空目录、压缩包、自动备份或软件缓存。

| 目录 | 放置内容 | 文件示例 |
|---|---|---|
| `art/concepts/` | 大陆设计稿与参考图 | `world-concept.png` |
| `art/maps/` | 分层地图源文件 | `world-height.psd`、`world-color.kra` |
| `art/models/` | 可编辑模型 | `trees.blend`、`rocks.blend` |
| `public/assets/maps/default/` | 默认地图高度图、颜色贴图和遮罩 | `world-height.png`、`world-color.webp` |
| `public/assets/textures/terrain/` | 可平铺地表纹理 | `grass.webp` |
| `public/assets/textures/water/` | 水面纹理 | `water-normal.webp` |
| `public/assets/models/vegetation/` | 植被模型 | `pine-01.glb` |
| `public/assets/models/rocks/` | 岩石模型 | `rock-small.glb` |
| `public/assets/models/markers/` | 可选沙盘棋子 | `marker-default.glb` |

- 文件名和扩展名使用小写英文、数字及连字符。变体用 `-01`、`-02`；同一资源修订时沿用原路径，不加 `final`、日期或版本后缀。改名、移动或删除已接入的资源前，先与前端确认并同步更新引用。
- 高度图与颜色贴图必须同范围、同朝向、同宽高比。模型导出为 GLB，原点放在底部中心，Y 轴向上。源文件有改动时，重新导出并一并提交对应成品。
- [仓库 LFS 规则](.gitattributes) 已覆盖 `.blend`、`.glb`、`.fbx`、`.psd`、`.kra`、`.exr`。暂存后用 `git lfs status` 核对。PNG、WebP 当前走普通 Git；异常大的文件先与同伴确认，不自行更改全仓库规则。
- 只提交原创或允许在仓库中分发的资源。第三方素材随附来源、作者和许可说明。不要提交 `node_modules/`、`dist/`、个人配置或无关代码。

## 3. Commit message 怎么写

格式：`类型(范围): 中文动词短语`。类型和范围用小写英文，半角冒号后留一个空格。每次提交只处理一件事，写明改了什么，不用「更新」「修改」「上传文件」这类笼统描述。

| 类型 | 适用情况 | 示例 |
|---|---|---|
| `art` | 新增或调整美术资源 | `art(map): 新增默认大陆高度图与颜色贴图` |
| `fix` | 修复资源或显示问题 | `fix(model): 修正针叶树底部原点偏移` |
| `perf` | 减少资源体积或渲染开销 | `perf(texture): 压缩草地纹理并保留平铺边缘` |
| `feat` | 新增配套前端功能 | `feat(map): 加载默认大陆地表贴图` |
| `docs` | 更新说明或交付规范 | `docs(art): 补充水面纹理导出要求` |

## 4. 检查、提交并推送

以下示例交付两张默认地图成品。按实际修改列出文件，若修改了源文件也要逐个添加。不要使用 `git add .` 把其他工作一起提交。

```bash
git status -sb
git add -- public/assets/maps/default/world-height.png public/assets/maps/default/world-color.webp
git diff --cached --name-status
git lfs status
```

提交前确认：

- [ ] 当前分支为 `develop`，暂存区只有本次交付内容，源文件与导出文件对应。
- [ ] 图片或模型能重新打开，无缺失贴图、翻转、拉伸或原点偏移。已接入的资源按 [本地开发说明](README.md#本地开发) 运行 `npm run dev` 检查远近景；仅放入目录不会自动替换示例地形。
- [ ] 如果改了配套代码，运行 `npm test` 和 `npm run build` 并确认通过。尚未接入的资源在交接时标明「待前端接入」。

```bash
git commit -m "art(map): 新增默认大陆高度图与颜色贴图"
git push origin develop
git status -sb
git log -1 --oneline
```

推送成功后，把提交短哈希、资源路径和预览结果发给同伴。若推送被拒绝，保留本地提交，运行 `git fetch origin` 后核对远端变化；遇到二进制冲突先备份双方文件并协商。**禁止强制推送或直接覆盖他人版本。**
