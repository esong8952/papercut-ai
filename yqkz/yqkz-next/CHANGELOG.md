# 更新日志（CHANGELOG）

本文件记录「乐清细纹刻纸 · yqkz-next」前端工程的功能更新历史。

---

## 2026-07-28 · 呈现功能整体实施（Step 1–6）

> 本轮按《呈现功能逐项实施计划》完成六个步骤的开发、验证与三维度代码评审。
> 唯一新增运行时依赖：`qrcode`（另含开发依赖 `@types/qrcode`）。

### 新增 · 成果对比页（Step 1，P0）

- 重写 `src/views/CompareView.vue`：保留四期训练进度条，新增三大区块——真迹 × AI 拉杆对比、合规 × 违规传承人评语对、数据看板。
- 新建 `src/components/compare/BeforeAfterSlider.vue`：CSS `clip-path` 左右遮罩对比滑块；Pointer Events 统一鼠标/触屏拖动（`touch-action: none`）；键盘 ←/→ 微调（可访问性）；`requestAnimationFrame` 节流 + `will-change` 性能优化；图片 `loading="lazy"`。
- 新建 `src/components/compare/VerdictPairCard.vue`：合规/违规纹样并排 + 传承人原话评语，复用三等级视觉规范。
- 新建 `src/components/compare/DataDashboard.vue`：FID↓ / SSIM↑ / 传承人评分三卡看板，数值一律靛蓝 + mono 字体。
- 新建 `src/data/compare-data.json`：sliderPairs / verdictPairs / dashboard 三段结构，当前为 mock 数据并带 `"mock": true` 标记，模型训练完成后仅替换 JSON 即可。
- 修改 `src/types/work.d.ts`：新增 `CompareMetrics`、`CompareMedia`、`CompareSliderPair`、`CompareVerdictLevel`、`VerdictPair`、`CompareDashboardEntry` 类型。

### 修正 · 实验室评语三等级视觉（Step 2，P0）

- 修改 `src/components/lab/GrammarPanel.vue`，三等级样式对齐设计规范：
  - ✓ 经典：墨色边框 + 朱砂"正"字勾标记；
  - ◈ 少见：靛蓝虚线边框（设计规范批准的例外用法），标记色同步靛蓝；
  - ✕ 忌讳：朱砂实线边框 + 微倾斜（rotate ≈ -0.6deg），保留朱砂底色。

### 新增 · 刻线动画圈层顺序与透光模式（Step 3，P1）

- 修改 `src/core/pattern-renderer.ts`：导出 `LayerId`（`frame | mid | core`），`PathSpec` 增加可选 `layer` 字段，`toSvgString` 输出按圈层分组的 `<g data-layer>` 结构（纯函数内改动，下游消费方经评审确认零回归）。
- 修改 `src/components/lab/PatternPreview.vue`：刻制动画改为 GSAP timeline 圈层串行——外框刻完 → 中圈 → 主体，组内保留错峰；新增透光模式切换按钮（暖黑底 + 暖白描边 + 发光，模拟灯下镂空）；渲染 watch 由 `deep: true` 改为 `[frame, mid, core]` 元组监听，减少无效重绘。
- 修改 `src/components/gallery/StrokeReveal.vue`：新增可选 props `layerSelectors?: string[]`（圈层分批刻制）与 `mode?: 'normal' | 'lightbox'`（透光模式）；未传时行为与旧版完全一致，向后兼容。

### 修正 · AI 转绘等待动画（Step 4，P1）

- 修改 `src/components/repaint/ResultViewer.vue`：加载态由两个同心圆改为四条 `<line>` 从四角 45° 指向中心，`stroke-dasharray/dashoffset` 实现"刻入 → 提刀"循环动画，四条线错峰 0.15s；保留原 track/blade 朱砂配色，未新建组件。

### 新增 · 语法分享卡导出（Step 5，P1）

- 新建 `src/core/share-card.ts` 纯函数：`buildShareCard(state, verdicts, render, opts?): Promise<Blob>`。Canvas 直绘，逻辑尺寸 1080×1350、实际 2x（2160×2700）防模糊；绘制顺序：纸色底 → 四角朱砂十字 → 纹样 SVG 栅格化居中（含 5s 超时保护）→ 语法标注行（靛蓝 mono）→ 评语行（三等级色规）→ 右下角项目二维码 → PNG Blob。
- 修改 `src/components/lab/GrammarPanel.vue`：导出区新增"生成分享卡"按钮，含生成中 loading 防重复点击与面板内错误提示。
- 修改 `src/core/grammar-export.ts`：`annotationFileName` 扩展支持 `png` 扩展名。
- 依赖：新增 `qrcode ^1.5.4`、`@types/qrcode ^1.5.6`（经评审确认仅打入实验室懒加载 chunk，不影响其他页面首屏）。

### 新增 · 移动端浏览版与关于页（Step 6，P2）

- 新建 `src/components/shared/DesktopHint.vue`：≤640px 全屏提示层"此工具为电脑端设计"，附"仍要尝试"按钮可关闭；挂入 `src/views/LabView.vue` 与 `src/views/RepaintView.vue`。
- 对比页及其三个子组件、关于页追加 `@media (max-width: 640px)` 单列布局、字号 clamp、看板纵排。
- 重写 `src/views/AboutView.vue`（原为 Coming soon 占位）：项目简介、传承人介绍、四阶段技术路线、项目链接，作为移动端扫码浏览落地页；移除冗余的 `currentPage` 手动设置（已由 App.vue 路由 watcher 统一维护）。

### 修复 · 评审跟进

- `src/components/compare/BeforeAfterSlider.vue`：`moveTo` 增加 `rect.width <= 0` 防御，避免元素未布局时 `0/0 = NaN` 写入位置导致 clip-path 失效。

### 修复 · 页面无法滚动（发布后反馈）

- 根因：`src/styles/base.css` 对 `html, body` 设置的 `overflow: hidden` 全局锁死滚动，本轮新增的长页面（成果对比、关于）被裁切无法浏览。
- 修复：移除该 `overflow: hidden`；同时 `src/App.vue` 的 `.main-area` 由 `height: 100dvh` 改为 `min-height: 100dvh`，让长内容自然撑高。
- 验证：四页浏览器实测——对比页/关于页可滚动到底，实验室三栏工作台与转绘页布局零回归，控制台零错误；类型检查零错误。

### 验证记录

- 构建与类型检查：`vue-tsc --noEmit` + `vite build` 零错误；颜色语义抽查零违规（靛蓝只用于数据、朱砂只用于判定）。
- 浏览器端到端（桌面）：滑块拖动/键盘微调、三等级评语视觉、拖放评判实时刷新、圈层串行刻制动画、透光模式切换、四角刻线加载动画、分享卡 PNG 下载，全部通过。
- 三维度并行代码评审（完整性 / 正确性 / 影响面）：无 Critical / Major 问题；影响面评审确认 SVG 分组、watch 元组化、新增 props 对全部下游消费方零回归。

### 已知遗留（不影响本次交付）

- 待素材/数据替换：真迹照片、FID/SSIM 真实指标、分享卡二维码目标 URL、传承人访谈内容——均只需替换 JSON / 常量。
- 既有历史问题（非本轮引入）：IndexedDB 旧数据反序列化的 DataCloneError（建议 lab store hydrate 增加降级清理）；面包屑组件引用的 5 个 `nav.*` i18n key 缺失。
- 移动端 375px 视觉因浏览器限制以代码审查方式验证，建议真机扫码抽查。
