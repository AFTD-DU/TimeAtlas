# TimeAtlas Android 界面设计规范

> 目标：让地图始终是产品主角，以清晰的信息层级和稳定的组件规范提升可读性；不为了视觉效果牺牲数据准确性、地图面积或低端设备性能。

## 设计参考

- [Material 3：应用栏指南](https://m3.material.io/components/app-bars/guidelines)：标题、导航与少量关键动作应有明确层级。
- [Android Developers：Material 3](https://developer.android.com/develop/ui/compose/designsystems/material3)：使用 primary / secondary / surface 等语义化色彩角色，并保持前景与容器的对比。
- [Android Developers：自适应导航](https://developer.android.com/develop/adaptive-apps/guides/build-adaptive-navigation)：窄屏使用底部导航，宽屏按窗口尺寸考虑导航栏/rail。
- [Android Developers：系统栏与 edge-to-edge](https://developer.android.com/design/ui/mobile/guides/foundations/system-bars)：处理状态栏、导航栏、手势区域和安全内边距。

## 品牌与色彩

| 角色 | 当前基准 | 用途 |
|---|---|---|
| Ink | #182A35 | 标题、正文与深色品牌底 |
| Sea | #1F6670 | 主操作、选中态、交互强调 |
| Paper | #F4F2EC | 页面底色 |
| Gold | #C19A58 | 少量装饰强调，不承载唯一状态信息 |
| Surface | #FFFFFF | 搜索框、信息卡片、导航栏 |

后续应将这些值整理为统一 ColorScheme/Theme，不在各页面重复写颜色常量；暗色主题作为独立任务评估。

## 页面结构

1. **地图首页**：品牌栏 → 搜索 → 尽可能大的地图画布 → 轻量浮动地图操作 → 可收起的地点/属性信息面板 → 底部主导航。
2. **图层页**：按人口、自然地理、语言、历史等专题分组；每层显示状态、图例、数据年份/分辨率、来源与许可；开发中数据不得伪装成已接入图层。
3. **时间轴页**：明确 BCE/CE，不出现公元 0 年；显示数据集真实覆盖区间，时间轴范围不等于每个年份都有数据。
4. **百科/行政区页**：突出实体名称、层级路径和来源；把统计口径、年份、单位和不确定性放在数值旁边。
5. **设置页**：语言、主题、缓存、数据来源、版本与项目说明分组呈现。

## 组件与交互

- 使用统一 8 dp 间距基准、圆角等级和图标尺寸；重要按钮保持足够点击面积。
- 每个页面只突出一个主要动作；次要动作放在工具栏、菜单或专题内容中。
- 图标按钮需有无障碍描述；不可仅用颜色表达选中、警告或数据状态。
- 所有网络内容都要有加载、空结果、失败、重试和缓存回退状态。
- 地图数据卡片不遮挡核心区域；长内容可折叠/滚动，关闭后恢复地图操作。
- 数值必须同时显示单位和数据性质；估算、预测、模型重建与官方统计明确区分。

## 响应式与验收

- 手机竖屏优先；窄屏避免多列控件挤压，横屏/平板可切换导航 rail 或地图+侧栏。
- 适配系统字体缩放、不同语言长文本、屏幕旋转和系统手势区域。
- 真实设备重点检查地图手势与页面滚动冲突、浮层遮挡、低内存性能和网络失败状态。
- 自动化截图/Compose UI 测试与实体设备验收未完成前，不宣称 UI 已全面适配。

## 当前实施状态（2027-01-01）

- 已完成：首页品牌栏、图标化底部导航、导航选中态、搜索框样式、地图画布圆角第一轮统一。
- 开发中：图层、时间轴、百科、行政区详情和设置页的统一组件化与视觉整理。
- 待验证：Android 构建、实机截图、字体缩放、横屏/平板布局、对比度与触控目标。


## 自适应界面与图层页（2027-01-01）

- Android 官方建议根据窗口宽度类别和设备姿态调整导航：紧凑窗口保留底部导航，展开窗口使用 Navigation Rail 或导航套件，并在需要时采用列表-详情双栏。
- 参考：[Compose Material 3 Adaptive](https://developer.android.com/jetpack/androidx/releases/compose-material3-adaptive)、[Android 自适应应用入门](https://developer.android.com/develop/adaptive-apps/guides/get-started-with-adaptive-apps)。
- TimeAtlas 采用不新增依赖的基础自适应策略：窗口宽度达到 600 dp 时使用 NavigationRail，较窄窗口保留底部 NavigationBar；后续再评估完整 Material 3 Adaptive NavigationSuite。

### 图层页视觉改造
- 图层按基础底图、自然地理、人口专题、人文与历史分组。
- 卡片统一图标容器、圆角、间距、说明和状态标签。
- 明确区分已启用、可开启、预览数据、点位查询、参考图层和建设中，避免把尚未上线的专题误认为已接入。
- 八种语言新增分组标题和状态标签。


当前已实现：按 `LocalConfiguration.screenWidthDp >= 600` 在底部导航和 NavigationRail 之间切换。该阈值为基础适配策略，仍需平板、横屏和分屏实机验证。
