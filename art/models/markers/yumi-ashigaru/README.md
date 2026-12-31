# 弓足轻 · 引满

## 当前修订

第四版按引弓站姿重新整理甲裙下的两条裤腿。膝上保留松量，沿大腿垂下的褶线在绑腿上方分散收拢。裤缝跟随新布面。

下颌、颈侧和后颈由同一张闭合网格构成，领口沿后颈连续绕到两侧。头部和头盔整体向模型的 +X 方向移动 11 毫米、向 +Y 方向移动 17 毫米。头部朝向、瞄准高度、手臂、弓箭、护胫和棋座保持原样。

## 文件

- yumi-ashigaru.blend 为独立可编辑母版。
- inspect.html 为离线旋转预览，包含精细与地图两版。1 至 6 切换原视角，7 查看裤装，8 查看颈部，M切换精度，B切换棋座，R重置。
- public/assets/models/markers/yumi-ashigaru.glb 为精细版，705,094个三角面，20,953,148字节，9张内嵌PNG。
- public/assets/models/markers/yumi-ashigaru-map.glb 为地图版，28,973个三角面，562,072字节，无贴图。
- renders/head-comparison.jpg 与 trousers-comparison.jpg 为本轮同相机对比。
- renders/head-multiview.jpg 与 trousers-multiview.jpg 为三视角检查图。
- references.md 记录馆方及地方政府原文、采用范围和创作性复原边界。

所有GLB以米为单位，Y轴朝上，原点位于棋座底面。五个顶层节点为 Ashigaru、Yumi、Ebira、Uchigatana、Plinth。地图版省略部分缝线、锁环和材质细节，适合远景。实际同屏性能尚需在目标地图场景测量。

## 验证

本轮严格开弓检查50项通过。左右腿各408对护胫与软装配合检查通过。每条裤腿分别对248件草摺及腰间装备进行检查，检测范围为可见下段。两条裤腿的评估网格封闭、正体积，自穿为0。兜壳与脸、头发未检测到穿插，头颈网格没有开边、反向接缝或自穿。1,795 个网格的顶点、面和材质分配保持一致，另有 208 个头部及头盔网格只做了整体平移。

两版GLB已检查索引、有限数值、法线、切线、内嵌图片和预览嵌入一致性。离线WebGL已测试八视角、精度切换、棋座开关与桌面、手机窗口，未发现脚本错误。

开弓和护胫检查见 build/yumi-ashigaru，头颈及裤装检查见 build/ashigaru-drape-neck/finalchecks。该角色为静态展示兵模，尚未验证为可直接打印的单体，也没有动作骨架。

## 重新构建

在仓库根目录使用本机Blender 4.5.3运行。正式构建会重写本目录母版、两份GLB和指定展示图，手工修改过的母版应先另存。



    blender --background --factory-startup --python-exit-code 1 --python art/models/markers/yumi-ashigaru/build.py -- export hero figure front back table profile detail face head-front head-side head-back neck-side neck-back grip greaves shin bindings trousers trousers-side trousers-back
    node art/models/markers/yumi-ashigaru/viewer/build.mjs

将export改为draft可以只生成试图，不覆盖正式母版。neckline.py 连接下颌与颈部，上级目录的 fitted_hakama.py 负责最终裤型、褶线和裤缝。trouser-drape.npz 保留初始布料垂落缓存，几何初始签名不符时会跳过并提示重新生成。
