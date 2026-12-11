# 乐清细纹刻纸 · Design System

> **美学方向：冷调展陈（2026-12-11 重构）**
> 冷灰白 + 石色中性 + 单一朱砂。气质关键词是"展厅与标签"：细线、留白、等宽数字。
> **禁止** 暖纸底、靛蓝数据色、3D 粒子、毛玻璃、大圆角卡片、胶囊导航、通用 spinner/进度条。
> 唯一事实来源：`src/styles/tokens.css`（本文档是它的说明书，冲突时以 tokens.css 为准）。

## 色彩语义铁律

| 色 | Token | 只允许出现在 |
|----|-------|------------|
| 朱砂 | `--red` `#C23720` | **判定层**：印章、违例圈注、忌用标记、警示、演示模式指示灯 |
| 墨色 | `--ink` `#14161A` | 文字、线、选中态、主按钮、**数据层**（统计数字、标签、参数） |

- 靛蓝（`#2B5C8F`）已于本次重构退役：数据层改用墨色中性色，页面只有一个强调色。
- 选中态、当前页、主按钮一律用墨色，**不得**用朱砂（朱砂只表示"判定/违例/警示"）。
- 装饰性朱砂（十字、圆点、角标）已全部移除或降级为中性色。

## Color Tokens（摘要）

| Token | Light | Dark | Role |
|-------|-------|------|------|
| `--bg` | `#F4F5F6` | `#0E0F11` | 页面底 |
| `--bg-2` / `--bg-3` | `#ECEEF0` / `#E3E6E9` | `#15171A` / `#1D2024` | 次级面 |
| `--surface` | `#FCFDFD` | `#17191C` | 承载面（近白，非纯白） |
| `--ink` ~ `--ink-4` | `#14161A` → `#B9BEC6` | 反转阶梯 | 墨色四级（文字/线） |
| `--line` | `rgba(20,22,26,.08)` | `rgba(232,234,237,.10)` | 细线 |
| `--red` | `#C23720` | `#E0563C` | 朱砂 · 判定层 |
| `--canvas` | `#FFFFFF` | `#FAFAF8` | 团花画布（保持纸白，保证红色纹样对比） |

## Typography

| Role | Token | Stack | Notes |
|------|-------|-------|-------|
| 标题与正文 | `--font-sans` | Noto Sans SC Variable → Noto Sans SC → PingFang SC → Microsoft YaHei | 无衬线；标题 600 字重，字距 0.01em |
| 数据/标签 | `--font-mono` | IBM Plex Mono → Consolas | 所有数字、编号、英文铭牌 |

**全部自托管**（`@fontsource-variable/noto-sans-sc` + `@fontsource/ibm-plex-mono`），无外链字体——答辩现场断网也不掉字体。
衬线体（Noto Serif SC / Cormorant Garamond）已于本次重构退役；`--font-cn` / `--font-en` / `--font-ui` 保留为 `--font-sans` 的别名，迁移期无需改组件。

## 形状与层级

- **圆角**：全站统一 `--radius: 2px`。不用胶囊、不用大圆角卡片。
- **层级靠留白与字重**，不靠框线堆叠：面板不画外框，分组用一条 `--line` 细线。
- **阴影**只在弹层与浮层使用，冷调、不用纯黑。

## 品牌符号（保留）

- **装裱边框**：细墨线内框（`PatternPreview.vue` `.mount-frame`）。四角朱砂十字已退役。
- **刻刀走线等待动画**：四条线从四角向中心刻入，收一枚朱砂十字。全站不允许通用 spinner/进度条。
- **朱砂印章**：`components/shared/SealStamp.vue`，三拍节奏。三等级：传统=朱砂勾章、少见=墨色虚线章、忌用=朱砂实底章。

## Motion

- Easing：`--ease-out: cubic-bezier(0.16,1,0.3,1)`；`--ease-spring: cubic-bezier(0.34,1.56,0.64,1)`（仅落章/弹出）。
- 笔顺绘制：SVG `pathLength="100"` + dashoffset 100→0。
- 数字滚动：rAF + easeOutCubic，约 1.1s；进入视口触发用 `composables/useInView.ts`。
- 动画重放：靠 `lab.verdictGen` 代数计数器 + `:key` 强制重建。
- `prefers-reduced-motion: reduce` 全站尊重：直接呈现终态。

## 演示模式（Demo Mode）

- 开关：URL `?demo` 或 `Ctrl+Shift+D`（`stores/app.ts` `demoMode`）。
- 开启后：大字模式（`--text-scale: 1.25`）、转绘页预填 mock 成果、Header 朱砂呼吸圆点。
- `Ctrl+Shift+R`：清开场标记，回到演示起点重播。

## Accessibility Targets (WCAG 2.1 AA)

- Contrast: 4.5:1 body, 3:1 large text (18px+)
- Focus: `:focus-visible` only，墨色 2px 描边
- 装饰性 SVG 一律 `aria-hidden="true"`；动态区 `role="status"`
- Text scale: 3 levels via `--text-scale`（normal / large / xlarge）

## 改动红线

1. 朱砂只用于判定/违例/警示，不得用于选中态与主按钮。
2. `src/core/` 保持零 UI 依赖。
3. Canvas 直绘模块（share-card / postcard / summary-sheet / ar-camera）的颜色与字体是**硬编码**的，改 token 必须四处同步。
4. 明信片与 AR 的像素同源设计不能破坏。
5. 演示模式不能退化。
