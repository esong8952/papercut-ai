# 乐清细纹刻纸 · Design System

> **美学方向：冷墨素白 (Ink & Frost)**
> 回避 AI 默认 beige+brass+oxblood 暖色板，采用 cold monochrome + muted indigo 点色。
> 排版保留 Cormorant Garamond Italic × Source Han Serif CN 博物馆范式。

## Color Tokens

| Token | Light | Dark | Role |
|-------|-------|------|------|
| `--bg` | `#FAFAF8` | `#0F0F0F` | 主背景 |
| `--bg-card` | `#FFFFFF` | `#1A1A1A` | 卡片表面 |
| `--ink` | `#1C1C1C` | `#E8E6E0` | 主文字 |
| `--accent` | `#4A5568` | `#8B9DB5` | 强调色（muted indigo） |

**禁止使用：** `#faf7f1`, `#f5f1ea`, `#b8956a`, `#c73e3a`, `#8b1a1a`（AI-default warm beige/brass/oxblood 族）

## Typography

| Role | Font Stack | Notes |
|------|-----------|-------|
| 中文标题/正文 | Source Han Serif CN → STSong → SimSun | letter-spacing: -0.02em (display), 0 (body) |
| 英文标注/引言 | Cormorant Garamond Italic → Georgia | 仅 italic 使用，descender 预留 leading-[1.1] |
| UI 标签 | system-ui → Segoe UI → sans-serif | 11px, tracking-[0.15em], uppercase |

**Serif 在此项目的合理性：** 非遗学术语境 + 博物馆铭牌排版传统（满足 `design-taste-frontend` serif 例外条件）

## Spacing

- Section vertical: `py-28` (112px) minimum
- Card padding: `p-8` (32px)
- Grid gap: `gap-8` (32px)
- Breakpoints: `sm:640 / md:768 / lg:1024 / xl:1280`

## Component Architecture

### Double-Bezel (Doppelrand)
所有主卡片使用嵌套容器模式：
```html
<div class="bezel-outer">  <!-- bg-black/[0.03] ring-1 ring-black/[0.06] rounded-2xl p-[6px] -->
  <div class="bezel-inner">  <!-- bg-white rounded-[14px] shadow-[inset_0_1px_0_rgba(255,255,255,0.6)] -->
    <!-- content -->
  </div>
</div>
```

### Icon System
- Library: @phosphor-icons/vue (strokeWidth: 1.5)
- 禁止手绘 SVG path 作为图标

## Motion

- Easing: `cubic-bezier(0.16, 1, 0.3, 1)` (ease-out)
- Scroll entry: `translateY(12px) + opacity: 0` → resolve over 600ms
- Hover: `scale(0.98)` on :active, subtle shadow shift
- `prefers-reduced-motion`: all animations < 100ms or instant

## Accessibility Targets (WCAG 2.1 AA)

- Contrast: 4.5:1 body, 3:1 large text (18px+)
- Focus: 2px offset ring, `:focus-visible` only
- Screen reader: `aria-label` on all icons, `aria-live="polite"` for dynamic content
- Text scale: 3 levels via `--text-scale` custom property
