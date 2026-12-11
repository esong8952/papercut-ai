<script setup lang="ts">
/* 真迹 vs AI 对比滑块：clip-path 遮罩 + Pointer Events 拖动 + 键盘微调 */
import { ref, onBeforeUnmount } from 'vue'
import type { CompareSliderPair } from '@/types/work'

const props = defineProps<{ pair: CompareSliderPair }>()

/** 分割线位置（%），左侧真迹 / 右侧 AI */
const pos = ref(50)
const root = ref<HTMLElement | null>(null)

let dragging = false
let pendingX = 0
let rafId = 0

function moveTo(clientX: number) {
  const el = root.value
  if (!el) return
  const rect = el.getBoundingClientRect()
  if (rect.width <= 0) return
  pos.value = Math.min(100, Math.max(0, ((clientX - rect.left) / rect.width) * 100))
}

function onPointerDown(e: PointerEvent) {
  dragging = true
  ;(e.currentTarget as HTMLElement).setPointerCapture(e.pointerId)
  moveTo(e.clientX)
}

/* rAF 节流：一帧最多重排一次 */
function onPointerMove(e: PointerEvent) {
  if (!dragging) return
  pendingX = e.clientX
  if (!rafId) {
    rafId = requestAnimationFrame(() => {
      rafId = 0
      moveTo(pendingX)
    })
  }
}

function onPointerUp() {
  dragging = false
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'ArrowLeft') {
    pos.value = Math.max(0, pos.value - 2)
    e.preventDefault()
  } else if (e.key === 'ArrowRight') {
    pos.value = Math.min(100, pos.value + 2)
    e.preventDefault()
  }
}

onBeforeUnmount(() => {
  if (rafId) cancelAnimationFrame(rafId)
})
</script>

<template>
  <div
    ref="root"
    class="ba-slider"
    @pointerdown="onPointerDown"
    @pointermove="onPointerMove"
    @pointerup="onPointerUp"
    @pointercancel="onPointerUp"
  >
    <!-- 底层：真迹（左） -->
    <div class="layer">
      <div v-if="props.pair.before.svgString" class="media" v-html="props.pair.before.svgString" />
      <img v-else-if="props.pair.before.url" class="media" :src="props.pair.before.url" :alt="`${props.pair.title} · 真迹`" loading="lazy">
    </div>

    <!-- 顶层：AI 生成（右），clip-path 只露出分割线右侧 -->
    <div class="layer top" :style="{ clipPath: `inset(0 0 0 ${pos}%)` }">
      <div v-if="props.pair.after.svgString" class="media" v-html="props.pair.after.svgString" />
      <img v-else-if="props.pair.after.url" class="media" :src="props.pair.after.url" :alt="`${props.pair.title} · AI 生成`" loading="lazy">
    </div>

    <!-- 分割线 + 拖动手柄 -->
    <div
      class="handle"
      :style="{ left: `${pos}%` }"
      role="slider"
      tabindex="0"
      aria-label="真迹与 AI 生成对比分割线"
      :aria-valuenow="Math.round(pos)"
      aria-valuemin="0"
      aria-valuemax="100"
      @keydown="onKeydown"
    >
      <span class="grip">⇔</span>
    </div>

    <span class="tag left">真迹</span>
    <span class="tag right">AI 生成</span>
  </div>
</template>

<style scoped>
.ba-slider {
  position: relative;
  aspect-ratio: 1 / 1;
  border: 1px solid var(--line);
  background: var(--bg-2); /* 纯色占位，素材加载前不塌陷 */
  overflow: hidden;
  touch-action: none;
  cursor: ew-resize;
  user-select: none;
}
.layer { position: absolute; inset: 0; }
.layer.top { will-change: clip-path; background: var(--bg-2); }
.media { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.media :deep(svg) { display: block; width: 100%; height: 100%; }

.handle {
  position: absolute; top: 0; bottom: 0; width: 0;
  border-left: 1px solid var(--ink);
  outline: none;
}
.handle:focus-visible { border-left: 2px solid var(--ink); }
.grip {
  position: absolute; top: 50%; left: 0;
  transform: translate(-50%, -50%);
  width: 30px; height: 30px;
  display: grid; place-items: center;
  font-size: 13px; color: var(--bg-card);
  background: var(--ink); border-radius: 50%;
}

.tag {
  position: absolute; top: 10px;
  font-family: var(--font-cn); font-size: 11px; letter-spacing: 0.04em;
  color: var(--ink-2); background: var(--bg-card);
  border: 1px solid var(--line); padding: 3px 8px;
  pointer-events: none;
}
.tag.left { left: 10px; }
.tag.right { right: 10px; }

/* 移动端：角标与手柄缩小，避免遮挡画面 */
@media (max-width: 640px) {
  .tag { font-size: 10px; letter-spacing: 1px; padding: 2px 6px; }
  .tag.left { left: 6px; }
  .tag.right { right: 6px; }
  .grip { width: 26px; height: 26px; font-size: 12px; }
}
</style>
