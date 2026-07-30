# 乐清细纹刻纸 · Design System

> **美学方向：纸墨朱砂（Paper, Ink & Cinnabar）**
> 暖纸基底 + 墨色阶梯 + 靛蓝/朱砂双强调色。气质关键词是"刀与纸"：
> 直角边框、细墨线、印章、笔顺——**禁止** 3D 粒子、毛玻璃、大圆角卡片、通用进度条。
> 唯一事实来源：`src/styles/tokens.css`（本文档是它的说明书，冲突时以 tokens.css 为准）。

## 颜色语义铁律

| 色 | Token | 只允许出现在 |
|----|-------|------------|
| 靛蓝 | `--accent` `#2B5C8F` | **数据 / 标注层**：语法标签、统计数字、圈层标注、图表、流水线状态、参数联动提示 |
| 朱砂 | `--red` `#C23720` | **判定 / 评语层**：印章、违例圈注、忌用标记、演示模式指示灯、品牌十字 |

两色不得混用场景。若一个元素既是数据又是判定，以判定语义优先（朱砂）。

## Color Tokens（摘要）

| Token | Light | Dark | Role |
|-------|-------|------|------|
| `--bg` | `#F4F3ED` | `#12110E` | 主背景（纸底） |
| `--bg-card` | `#FBFAF4` | `#1A1915` | 卡片（暖纸白） |
| `--ink` ~ `--ink-4` | `#161511` → `#CFC9B8` | 反转阶梯 | 墨色四级（文字/边线） |
| `--accent` | `#2B5C8F` | `#5B8BC0` | 靛蓝 · 数据层 |
| `--red` | `#C23720` | `#D6543C` | 朱砂 · 判定层 |
| `--canvas` | `#FFFFFF` | `#FAFAF8` | 团花画布（暗色下仍是纸白） |

## Typography

| Role | Token | Stack | Notes |
|------|-------|-------|-------|
| 中文标题/评语 | `--font-cn` | Noto Serif SC → Source Han Serif CN → SimSun | 大 letter-spacing（标题 6-10px） |
| 英文铭牌 | `--font-en` | Cormorant Garamond → Georgia | italic 副标 |
| UI 标签 | `--font-ui` | system-ui | 小号 + uppercase |
| 数据/代码 | `--font-mono` | IBM Plex Mono → Consolas | 所有数字、期数、seed |

**全部为系统字体栈，无外链字体、无 @font-face**——答辩现场断网也不掉字体。

## 品牌符号

- **装裱边框 + 四角朱砂十字**：团花画幅常驻（`PatternPreview.vue` `.mount-frame`/`.cross`）。
- **刻刀走线等待动画**：四条线从四角向中心刻入，收一枚朱砂十字（`ResultViewer.vue`/`GenerationStage.vue` `.carving`）。全站不允许出现通用 spinner/进度条。
- **朱砂印章**：`components/shared/SealStamp.vue`，三拍节奏（悬停 1.5×→spring 盖下 -8°→-3°→淡晕扩散）。三等级：✓经典=朱砂勾章、◈少见=靛蓝虚线章（数据语义）、✕忌讳=白字朱砂实底章。

## Motion

- Easing：`--ease-out: cubic-bezier(0.16,1,0.3,1)`；`--ease-spring: cubic-bezier(0.34,1.56,0.64,1)`（仅落章/弹出）。
- 笔顺绘制：SVG `pathLength="100"` + dashoffset 100→0，起笔位置 `rotate(-80°)`。
- 数字滚动：rAF + easeOutCubic，约 1.1s；进入视口触发用 `composables/useInView.ts`。
- 动画重放：靠 `lab.verdictGen` 代数计数器 + `:key` 强制重建。
- `prefers-reduced-motion: reduce` 全站尊重：直接呈现终态。

## 演示模式（Demo Mode）

- 开关：URL `?demo` 或 `Ctrl+Shift+D`（`stores/app.ts` `demoMode`）。
- 开启后：大字模式（`--text-scale: 1.25`）、转绘页预填 mock 成果、Header 朱砂呼吸圆点。
- `Ctrl+Shift+R`：清开场标记，3 秒内回到演示起点（刻制开场重播）。
- demo 下按 `?` 唤出快捷键面板；首次进实验室右下角浮现三步法引导（`GuideSteps.vue`）。

## Accessibility Targets (WCAG 2.1 AA)

- Contrast: 4.5:1 body, 3:1 large text (18px+)
- Focus: `:focus-visible` only
- 装饰性 SVG 一律 `aria-hidden="true"`；动态区 `role="status"`
- Text scale: 3 levels via `--text-scale`（normal / large / xlarge）
