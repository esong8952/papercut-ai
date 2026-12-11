<script setup lang="ts">
/* 数据看板：三卡数字滚动（进视口起播）+ FID/SSIM 折线描边 + 传承人评分雷达图
   数据层一律靛蓝，与判定层朱砂严格分离 */
import { computed, ref, watch } from 'vue'
import type { CompareDashboardEntry } from '@/types/work'
import { useInView } from '@/composables/useInView'

const props = defineProps<{ entries: CompareDashboardEntry[] }>()

const root = ref<HTMLElement | null>(null)
const inView = useInView(root)
const reduced =
  typeof window !== 'undefined' &&
  window.matchMedia('(prefers-reduced-motion: reduce)').matches

/** 以最后一期为当前值，逐期数值作为趋势行 */
const latest = computed(() => props.entries[props.entries.length - 1])
const isMock = computed(() => props.entries.some((e) => e.mock))

/* ── 三卡数字滚动：进入视口后从 0 滚到目标值 ── */
const targets = computed(() => {
  const l = latest.value
  return l ? [l.metrics.fid, l.metrics.ssim, l.metrics.score] : [0, 0, 0]
})
const shown = ref([0, 0, 0])
const ROLL_MS = 1100
let rollRaf = 0

watch(
  [inView, targets],
  ([vis, to]) => {
    if (!vis) return
    cancelAnimationFrame(rollRaf)
    if (reduced) {
      shown.value = [...to]
      return
    }
    const from = [...shown.value]
    const t0 = performance.now()
    const tick = (now: number) => {
      const p = Math.min(1, (now - t0) / ROLL_MS)
      const e = 1 - Math.pow(1 - p, 3)
      shown.value = from.map((f, i) => f + (to[i] - f) * e)
      if (p < 1) rollRaf = requestAnimationFrame(tick)
    }
    rollRaf = requestAnimationFrame(tick)
  },
  { immediate: true },
)

const cards = computed(() => [
  { key: 'fid', label: 'FID', dir: '↓ 越低越好', value: shown.value[0].toFixed(1), unit: '', pick: (e: CompareDashboardEntry) => e.metrics.fid.toFixed(1) },
  { key: 'ssim', label: 'SSIM', dir: '↑ 越高越好', value: shown.value[1].toFixed(2), unit: '', pick: (e: CompareDashboardEntry) => e.metrics.ssim.toFixed(2) },
  { key: 'score', label: '传承人评分', dir: '↑ 满分 5 分', value: shown.value[2].toFixed(1), unit: '/5', pick: (e: CompareDashboardEntry) => e.metrics.score.toFixed(1) },
])

/* ── 折线图：FID（实线）/ SSIM（虚线）四期走向 ── */
const CHART = { w: 240, h: 110, x0: 24, x1: 216, yTop: 16, yBot: 88 }
function xAt(i: number) {
  const n = Math.max(1, props.entries.length - 1)
  return CHART.x0 + ((CHART.x1 - CHART.x0) * i) / n
}
function yOf(v: number, min: number, max: number) {
  if (max === min) return (CHART.yTop + CHART.yBot) / 2
  return CHART.yBot - ((v - min) / (max - min)) * (CHART.yBot - CHART.yTop)
}
const fidLine = computed(() => {
  const vs = props.entries.map((e) => e.metrics.fid)
  const [min, max] = [Math.min(...vs), Math.max(...vs)]
  return vs.map((v, i) => `${xAt(i)},${yOf(v, min, max)}`).join(' ')
})
const ssimLine = computed(() =>
  props.entries.map((e, i) => `${xAt(i)},${yOf(e.metrics.ssim, 0, 1)}`).join(' '),
)

/* ── 雷达图：四期评分作四轴，polygon 0.8s 描边 ── */
const R = 40
const RC = { x: 60, y: 62 }
function radarPt(i: number, ratio: number) {
  const a = (Math.PI * 2 * i) / Math.max(1, props.entries.length) - Math.PI / 2
  return `${RC.x + Math.cos(a) * R * ratio},${RC.y + Math.sin(a) * R * ratio}`
}
const radarPoly = computed(() =>
  props.entries.map((e, i) => radarPt(i, e.metrics.score / 5)).join(' '),
)
const radarGrid = computed(() =>
  [0.33, 0.66, 1].map((r) => props.entries.map((_, i) => radarPt(i, r)).join(' ')),
)
</script>

<template>
  <div ref="root" class="dashboard" :class="{ 'in-view': inView }">
    <div class="dash-grid" role="status">
      <div v-for="c in cards" :key="c.key" class="card">
        <span class="cl">{{ c.label }}<i class="cd">{{ c.dir }}</i></span>
        <span class="cv">{{ c.value }}<i>{{ c.unit }}</i></span>
        <div class="trend">
          <span v-for="e in props.entries" :key="e.phase" class="tp">
            <b>{{ e.phase }}</b>{{ c.pick(e) }}
          </span>
        </div>
      </div>
    </div>

    <div class="chart-row">
      <!-- 折线：四期指标走向 -->
      <figure class="chart">
        <figcaption class="ct">指标走向 <i>FID ─ 实线 · SSIM ┈ 虚线</i></figcaption>
        <svg :viewBox="`0 0 ${CHART.w} ${CHART.h}`" aria-hidden="true">
          <line v-for="(e, i) in props.entries" :key="e.phase" class="grid-v" :x1="xAt(i)" :y1="CHART.yTop" :x2="xAt(i)" :y2="CHART.yBot" />
          <polyline class="ln fid" :points="fidLine" pathLength="100" />
          <polyline class="ln ssim" :points="ssimLine" pathLength="100" />
          <g v-for="(e, i) in props.entries" :key="`d-${e.phase}`">
            <circle class="dot" :cx="xAt(i)" :cy="yOf(e.metrics.fid, Math.min(...props.entries.map(x => x.metrics.fid)), Math.max(...props.entries.map(x => x.metrics.fid)))" r="2" :style="{ '--i': i }" />
            <text class="ax" :x="xAt(i)" :y="CHART.yBot + 14">{{ e.phase }}期</text>
          </g>
        </svg>
      </figure>

      <!-- 雷达：四期传承人评分 -->
      <figure class="chart radar">
        <figcaption class="ct">传承人评分 <i>满分 5 分</i></figcaption>
        <svg viewBox="0 0 120 124" aria-hidden="true">
          <polygon v-for="(g, i) in radarGrid" :key="i" class="grid-p" :points="g" />
          <line v-for="(e, i) in props.entries" :key="`ax-${e.phase}`" class="grid-v" :x1="RC.x" :y1="RC.y" :x2="radarPt(i, 1).split(',')[0]" :y2="radarPt(i, 1).split(',')[1]" />
          <polygon class="radar-poly" :points="radarPoly" pathLength="100" />
          <text v-for="(e, i) in props.entries" :key="`t-${e.phase}`" class="ax" :x="radarPt(i, 1.24).split(',')[0]" :y="radarPt(i, 1.24).split(',')[1]" dy="2">{{ e.phase }}期 {{ e.metrics.score.toFixed(1) }}</text>
        </svg>
      </figure>
    </div>

    <p v-if="isMock" class="mock-note">阶段二 · 规则基线数据 · 模型训练后滚动更新</p>
  </div>
</template>

<style scoped>
.dashboard { width: 100%; }
.dash-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  border: 1px solid var(--line);
  background: var(--bg-card);
}
.card { padding: 18px 14px; text-align: center; }
.card + .card { border-left: 1px solid var(--line); }

.cl { display: block; font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.04em; color: var(--ink-2); text-transform: uppercase; }
.cd { display: block; font-style: normal; font-size: 9px; letter-spacing: 1px; color: var(--ink-3); margin-top: 2px; }

.cv { display: block; margin-top: 10px; font-family: var(--font-mono); font-size: 30px; color: var(--accent); font-variant-numeric: tabular-nums; }
.cv i { font-style: normal; font-size: 12px; margin-left: 2px; color: var(--ink-3); }

.trend { margin-top: 10px; display: flex; justify-content: center; flex-wrap: wrap; gap: 4px 10px; }
.tp { font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.5px; color: var(--ink-3); }
.tp b { font-family: var(--font-cn); font-weight: 400; font-size: 9.5px; color: var(--ink-3); margin-right: 3px; }
.tp:last-child { color: var(--accent); }
.tp:last-child b { color: var(--ink-2); }

/* ── 图表行 ── */
.chart-row { display: grid; grid-template-columns: 1.6fr 1fr; border: 1px solid var(--line); border-top: none; background: var(--bg-card); }
.chart { margin: 0; padding: 14px 16px 10px; }
.chart + .chart { border-left: 1px solid var(--line); }
.ct { font-family: var(--font-cn); font-size: 12px; letter-spacing: 0.04em; color: var(--ink-2); margin-bottom: 6px; }
.ct i { font-style: normal; font-family: var(--font-mono); font-size: 9px; letter-spacing: 1px; color: var(--ink-3); margin-left: 8px; }
.chart svg { width: 100%; height: auto; display: block; }

.grid-v { stroke: var(--ink-4); stroke-width: 0.5; }
.grid-p { fill: none; stroke: var(--ink-4); stroke-width: 0.5; stroke-dasharray: 2 2; }
.ax { fill: var(--ink-3); font-family: var(--font-mono); font-size: 7.5px; text-anchor: middle; letter-spacing: 0.5px; }

.ln { fill: none; stroke: var(--accent); stroke-width: 1.4; stroke-linecap: round; stroke-linejoin: round; }
.ln.ssim { stroke-dasharray: 3 3; opacity: 0.65; }
.dot { fill: var(--accent); }
.radar-poly { fill: var(--accent-dim); stroke: var(--accent); stroke-width: 1.2; stroke-linejoin: round; }

/* 进入视口后：折线/雷达描边绘制（数据层动效一律靛蓝） */
@media (prefers-reduced-motion: no-preference) {
  .ln, .radar-poly { stroke-dasharray: 100; stroke-dashoffset: 100; }
  .ln.ssim { stroke-dasharray: 100; } /* 描边期间先按整线画，画完恢复虚线 */
  .dot { opacity: 0; }
  .radar-poly { fill-opacity: 0; }
  .in-view .ln { animation: draw-line 1s var(--ease-out) 0.2s forwards; }
  .in-view .ln.ssim { animation: draw-line 1s var(--ease-out) 0.45s forwards, ssim-dash 0.01s linear 1.5s forwards; }
  .in-view .dot { animation: dot-in 0.3s ease-out calc(0.3s + var(--i) * 0.2s) forwards; }
  .in-view .radar-poly { animation: draw-line 0.8s var(--ease-out) 0.3s forwards, radar-fill 0.4s ease-out 1.1s forwards; }
}
@keyframes draw-line { to { stroke-dashoffset: 0; } }
@keyframes ssim-dash { to { stroke-dasharray: 3 3; stroke-dashoffset: 0; } }
@keyframes dot-in { to { opacity: 1; } }
@keyframes radar-fill { to { fill-opacity: 1; } }

.mock-note { margin-top: 8px; text-align: right; font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.04em; color: var(--ink-3); text-transform: uppercase; }

/* 移动端：三卡横排改纵排，图表纵排 */
@media (max-width: 640px) {
  .dash-grid { grid-template-columns: 1fr; }
  .card + .card { border-left: none; border-top: 1px solid var(--line); }
  .cv { font-size: clamp(24px, 7vw, 30px); }
  .chart-row { grid-template-columns: 1fr; }
  .chart + .chart { border-left: none; border-top: 1px solid var(--line); }
}
</style>
