<script setup lang="ts">
import type { VerdictLevel } from '@/core/grammar-rules.data'

/**
 * 朱砂印章（判定层专用）：悬停 → 落章 → 晕开 三拍节奏
 * 三等级视觉：classic 朱砂勾章 / rare 靛蓝虚线（数据层语义，不盖朱砂）/ avoid 饱和朱砂实章
 */
const props = withDefaults(
  defineProps<{
    level: VerdictLevel
    mark: string
    /** 落章动画起始延迟（ms），用于多卡错峰 */
    delay?: number
  }>(),
  { delay: 0 },
)
</script>

<template>
  <span class="seal-stamp" :class="level" :style="{ '--d': `${props.delay}ms` }" aria-hidden="true">
    <i class="halo" />
    <b class="face">{{ mark }}</b>
  </span>
</template>

<style scoped>
.seal-stamp { position: relative; flex: none; width: 26px; height: 26px; margin-top: 1px; }
.face {
  position: relative;
  z-index: 1;
  width: 100%;
  height: 100%;
  display: grid;
  place-items: center;
  font-family: var(--font-cn);
  font-size: 13px;
  font-weight: 500;
  border: 1px solid currentColor;
}
.halo { position: absolute; inset: -4px; border-radius: 50%; pointer-events: none; opacity: 0; }

/* 三等级配色：传统=朱砂勾章（品牌符号），少见=墨色虚线（不再用靛蓝），忌用=朱砂实底 */
.classic .face { color: var(--red); }
.classic .halo { background: var(--red-tint); border: 1px solid rgba(194, 55, 32, 0.35); }
.rare .face { color: var(--ink-2); border-style: dashed; }
.rare .halo { background: var(--accent-dim); border: 1px solid var(--line); }
.avoid .face { color: #fff; background: var(--red); border-color: var(--red-d); }
.avoid .halo { background: var(--red-tint); border: 1px solid rgba(194, 55, 32, 0.45); }

@media (prefers-reduced-motion: no-preference) {
  /* 落章：1.5 倍悬停 0.18s → spring 盖下（-8° 收到 -3°） */
  .face {
    opacity: 0;
    animation: seal-drop 0.5s var(--ease-spring) var(--d) both;
  }
  /* 落章瞬间一圈淡晕扩散 */
  .halo { animation: seal-halo 0.45s ease-out calc(var(--d) + 320ms) both; }
}

@keyframes seal-drop {
  0% { opacity: 0; transform: scale(1.5) rotate(-8deg) translateY(-4px); }
  35% { opacity: 1; transform: scale(1.5) rotate(-8deg) translateY(-4px); }
  100% { opacity: 1; transform: scale(1) rotate(-3deg) translateY(0); }
}
@keyframes seal-halo {
  0% { opacity: 0.9; transform: scale(0.4); }
  100% { opacity: 0; transform: scale(1.9); }
}
</style>
