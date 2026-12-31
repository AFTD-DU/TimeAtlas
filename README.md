# 时空地图（TimeAtlas）

**探索世界的历史与地理** —— 面向 Android 的中文地图百科。

## 当前版本：0.1.0（基础预览版）

### 已实现
- 中文 Android 应用首页与地图工作区
- MapLibre 地图视图，使用公开演示样式加载全球底图
- 地图、图层、时间轴、百科四个中文入口
- 图层开关界面（人口、民族、语言、地形、河流、历史疆域为规划入口）
- GitHub Actions 自动构建 Debug APK

### 当前限制
这是第一阶段可运行骨架。人口、民族、语言、历史疆域等专题数据尚未接入，界面入口不代表数据已完整上线。地图底图需要网络；离线地图、行政区逐级边界与历史时间序列将在后续版本实现。请以应用内实际加载结果为准。

## 构建
在 GitHub 仓库的 **Actions** 页面运行“构建时空地图 APK”工作流，成功后从 Artifacts 下载 `TimeAtlas-debug-apk`，解压即可获得 APK。

## 数据与致谢
- 地图渲染：MapLibre Native
- 地图样式：MapLibre Demo Tiles（演示用途）
- 后续计划接入 OpenStreetMap、Natural Earth 等公开数据，并在应用内标注数据年份、来源与许可。

## 技术栈
Kotlin、Jetpack Compose、MapLibre Native、Gradle、GitHub Actions。
