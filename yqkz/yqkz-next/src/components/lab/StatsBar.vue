<script setup lang="ts">
import { computed, onUnmounted, ref, watch } from 'vue'
import { useLabStore } from '@/stores/lab'

const lab = useLabStore()

/** px → mm（实物直径 300mm / 画布外圈 468px） */
const PX_TO_MM = 300 / 468

const minStrokeMm = computed(() => {
  const min = Math.min(...lab.render.paths.map((p) => p.sw))
  return min * PX_TO_MM
})

/* 数字滚动：目标值变化时从当前显示值滑向新值（时长对齐刻制动画节奏） */
const ROLL_MS = 1100
const reduced =
  typeof window !== 'undefined' &&
  window.matchMedia('(prefers-reduced-motion: reduce)').matches

const targets = computed(() => [
  lab.render.cuts,
  lab.measuredLenCm,
  lab.render.symmetry,
  minStrokeMm.value,
])
const shown = ref<number[]>([0, 0, 0, 0])
let rollRaf = 0

/* 总刀程依赖 DOM 量测，量测完成前显示"—"；首次出值直接落定，
   不从 0 爬升（刀数/对称/线宽的开场滚动是刻意节奏，保留） */
let lenSeeded = false

watch(
  targets,
  (to) => {
    cancelAnimationFrame(rollRaf)
    if (!lenSeeded && to[1] > 0) {
      lenSeeded = true
      shown.value[1] = to[1]
    }
    if (reduced) {
      shown.value = [...to]
      return
    }
    const from = [...shown.value]
    const t0 = performance.now()
    const tick = (now: number) => {
      const t = Math.min(1, (now - t0) / ROLL_MS)
      const e = 1 - (1 - t) ** 3 // easeOutCubic
      shown.value = to.map((v, i) => from[i] + (v - from[i]) * e)
      if (t < 1) rollRaf = requestAnimationFrame(tick)
    }
    rollRaf = requestAnimationFrame(tick)
  },
  { immediate: true },
)
onUnmounted(() => cancelAnimationFrame(rollRaf))

const stats = computed(() => [
  { label: '估算刀数', value: String(Math.round(shown.value[0])), unit: '刀' },
  { label: '总刀程', value: lab.measuredLenCm ? String(Math.round(shown.value[1])) : '—', unit: 'cm' },
  { label: '对称重数', value: String(Math.round(shown.value[2])), unit: '轴' },
  { label: '最细线宽', value: shown.value[3].toFixed(2), unit: 'mm' },
])
</script>

<template>
  <div class="stats-bar" role="status">
    <div v-for="s in stats" :key="s.label" class="stat">
      <span class="sv">{{ s.value }}<i>{{ s.unit }}</i></span>
      <span class="sl">{{ s.label }}</span>
    </div>
  </div>
</template>

<style scoped>
/* 冷调展陈：去掉外框与格线，用一条顶线 + 留白分组；数据层用墨色等宽数字 */
.stats-bar {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
  width: 100%;
  max-width: 560px;
  margin-top: 28px;
  padding-top: 20px;
  border-top: 1px solid var(--line);
}
.stat { text-align: left; }
.sv {
  display: block;
  font-family: var(--font-mono); font-size: 22px; line-height: 1.2;
  color: var(--ink);
}
.sv i { font-style: normal; font-size: 11px; margin-left: 3px; color: var(--ink-3); }
.sl {
  display: block; margin-top: 4px;
  font-size: var(--fs-label); letter-spacing: 0.04em; color: var(--ink-3);
}
</style>
