<script setup lang="ts">
import { ref } from 'vue'

const props = defineProps<{ zoom: number; svgString: string }>()
const lens = ref<HTMLElement | null>(null)
const isActive = ref(false)
const lensPos = ref({ x: 0, y: 0 })
const lineCount = ref(0)

function onMouseMove(e: MouseEvent) {
  isActive.value = true
  lensPos.value = { x: e.clientX, y: e.clientY }
  if (lens.value) {
    const el = lens.value.querySelector('.lens-content') as HTMLElement | null
    if (el) {
      const rect = lens.value.parentElement?.getBoundingClientRect()
      if (rect) {
        const px = ((e.clientX - rect.left) / rect.width) * 100
        const py = ((e.clientY - rect.top) / rect.height) * 100
        el.style.transformOrigin = px + '% ' + py + '%'
      }
    }
  }
}

function onMouseLeave() { isActive.value = false }
</script>

<template>
  <div class="magnifier-area" @mousemove="onMouseMove" @mouseleave="onMouseLeave">
    <div class="base-svg" v-html="svgString" />
    <div
      v-if="isActive"
      ref="lens"
      class="magnifier-lens"
      :style="{ left: lensPos.x - 90 + 'px', top: lensPos.y - 90 + 'px' }"
    >
      <div class="lens-content" :style="{ transform: 'scale(' + zoom + ')' }">
        <div v-html="svgString" />
      </div>
      <div class="lens-grid" />
      <div class="lens-crosshair" />
      <span class="lens-label">{{ zoom }}×</span>
    </div>
  </div>
</template>

<style scoped>
.magnifier-area { position: relative; width: 100%; height: 100%; cursor: none; overflow: hidden; }
.base-svg :deep(svg) { max-width: 100%; max-height: 60vh; }
.magnifier-lens {
  position: fixed; width: 180px; height: 180px; border-radius: 50%;
  border: 2px solid var(--accent); overflow: hidden;
  box-shadow: 0 0 0 4px rgba(0,0,0,0.3), 0 8px 32px rgba(0,0,0,0.4);
  z-index: 300; pointer-events: none; background: var(--canvas);
}
.lens-content { width: 100%; height: 100%; transition: transform-origin 0.05s; }
.lens-content :deep(svg) { width: 100%; height: 100%; }
.lens-grid {
  position: absolute; inset: 0; border-radius: 50%;
  background:
    repeating-linear-gradient(0deg, transparent, transparent 17px, rgba(0,0,0,0.06) 17px, rgba(0,0,0,0.06) 18px),
    repeating-linear-gradient(90deg, transparent, transparent 17px, rgba(0,0,0,0.06) 17px, rgba(0,0,0,0.06) 18px);
}
.lens-crosshair {
  position: absolute; inset: 0; border-radius: 50%;
  background: linear-gradient(to right, transparent calc(50% - 0.5px), rgba(0,0,0,0.2) calc(50% - 0.5px), rgba(0,0,0,0.2) calc(50% + 0.5px), transparent calc(50% + 0.5px)),
              linear-gradient(to bottom, transparent calc(50% - 0.5px), rgba(0,0,0,0.2) calc(50% - 0.5px), rgba(0,0,0,0.2) calc(50% + 0.5px), transparent calc(50% + 0.5px));
}
.lens-label {
  position: absolute; bottom: 8px; right: 14px;
  font-family: var(--font-ui); font-size: 10px; color: var(--ink-2);
  background: var(--canvas); padding: 2px 6px; border-radius: 3px; opacity: 0.8;
}
</style>
