<script setup lang="ts">
import { computed } from 'vue'
import { useLabStore } from '@/stores/lab'

const lab = useLabStore()

/** px → mm（实物直径 300mm / 画布外圈 468px） */
const PX_TO_MM = 300 / 468

const minStrokeMm = computed(() => {
  const min = Math.min(...lab.render.paths.map((p) => p.sw))
  return (min * PX_TO_MM).toFixed(2)
})

const stats = computed(() => [
  { label: '估算刀数', value: String(lab.render.cuts), unit: '刀' },
  { label: '总刀程', value: lab.measuredLenCm ? String(lab.measuredLenCm) : '—', unit: 'cm' },
  { label: '对称重数', value: String(lab.render.symmetry), unit: '轴' },
  { label: '最细线宽', value: minStrokeMm.value, unit: 'mm' },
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
.stats-bar {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  border: 1px solid var(--ink-4);
  background: var(--bg-card);
  margin-top: 20px;
  width: 100%;
  max-width: 520px;
}
.stat { padding: 12px 8px; text-align: center; }
.stat + .stat { border-left: 1px solid var(--ink-4); }
/* 数据层一律靛蓝，与判定层朱砂严格分离 */
.sv { display: block; font-family: var(--font-mono); font-size: 19px; color: var(--accent); }
.sv i { font-style: normal; font-size: 10px; margin-left: 2px; color: var(--ink-3); }
.sl { display: block; margin-top: 3px; font-size: 10.5px; letter-spacing: 2px; color: var(--ink-3); }
</style>
