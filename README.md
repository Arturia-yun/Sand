# Sand · 架空世界地图沙盘

在一片可编辑的 3D 大陆上绘制国界、建立城镇和国家，观察并干预世界的演变。

项目处于方案阶段。详见 [完整技术方案](PLAN.md)。当前仓库只有文档和协作配置，尚无可运行的 Godot 工程。

## 首次加入

接受 GitHub 仓库邀请后，安装 Git 和 Git LFS，在本机执行以下命令。

```bash
git lfs install
git clone https://github.com/Arturia-yun/sand.git
cd sand
```

## 两人协作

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
