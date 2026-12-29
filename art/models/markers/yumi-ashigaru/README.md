# 弓足轻 · 引满

## 当前修订

2026年12月29日重做头颈、头具和裤子。使用朴素黑漆头形兜，头壳、内衬、额庇和系带共享肖像坐标。颈部从领口接入颅底。裤型直接参照同系列枪足轻，按弓手站姿重新构建，独立模拟垂褶并整理收口。无背旗，保留弓、箭具、佩刀、护胫和原棋座。

## 文件

- yumi-ashigaru.blend 为独立可编辑母版。
- inspect.html 为离线旋转预览，包含精细与地图两版。1至6切换视角，M切换精度，B切换棋座，R重置。
- public/assets/models/markers/yumi-ashigaru.glb 为精细版，711,580个三角面，21,183,124字节，9张内嵌PNG。
- public/assets/models/markers/yumi-ashigaru-map.glb 为地图版，28,726个三角面，557,852字节，无贴图。
- renders/head-comparison.jpg 与 trousers-comparison.jpg 为本轮同相机对比。
- renders/head-multiview.jpg 与 trousers-multiview.jpg 为三视角检查图。
- references.md 记录馆方及地方政府原文、采用范围和创作性复原边界。

所有GLB以米为单位，Y轴朝上，原点位于棋座底面。五个顶层节点为 Ashigaru、Yumi、Ebira、Uchigatana、Plinth。地图版省略部分缝线、锁环和材质细节，适合远景。实际同屏性能尚需在目标地图场景测量。

## 验证

本轮严格开弓检查50项通过。左右腿各408对护胫与软装配合检查通过。每条裤腿分别对248件草摺及腰间装备进行检查，检测范围为可见下段。两条裤腿的评估网格封闭、正体积，自穿为0。兜壳与脸、头发未检测到穿插，颈部与颅底存在重叠连接。本轮范围之外的1,938个网格与旧母版一致。

两版GLB已检查索引、有限数值、法线、切线、内嵌图片和预览嵌入一致性。离线WebGL已测试六视角、精度切换、棋座开关与桌面、手机窗口，未发现脚本错误。

验证脚本和报告保存在 build/yumi-ashigaru。该角色为静态展示兵模，尚未验证为可直接打印的单体，也没有动作骨架。

## 重新构建

在仓库根目录使用本机Blender 4.5.3运行。正式构建会重写本目录母版、两份GLB和指定展示图，手工修改过的母版应先另存。



    blender --background --factory-startup --python-exit-code 1 --python art/models/markers/yumi-ashigaru/build.py -- export hero figure front back table profile detail face head-front head-side head-back grip greaves shin bindings trousers trousers-side trousers-back
    node art/models/markers/yumi-ashigaru/viewer/build.mjs

将export改为draft可以只生成试图，不覆盖正式母版。trouser-drape.npz保留本轮独立布料垂落缓存，几何初始签名不符时会跳过并提示重新生成。
