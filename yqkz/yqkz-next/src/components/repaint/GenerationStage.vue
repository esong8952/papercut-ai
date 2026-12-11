<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { PAIR_RULES, SLOT_RULES } from '@/core/grammar-rules.data'

/**
 * AI 生成过场（ComfyUI 节点流水线式）：
 * 提取线稿结构 → 匹配语法规则库 → 三才式结构分解 → 刻刀走线生成
 * 纯表演层：时序走完 emit done，与 API 实际耗时由父级对齐
 */
const props = defineProps<{ sketch: string }>()
const emit = defineEmits<{ done: [] }>()

const STAGES = [
  { label: '提取线稿结构', en: 'EXTRACT', dur: 1000 },
  { label: '匹配语法规则库', en: 'MATCH RULES', dur: 1500 },
  { label: '三才式结构分解', en: 'DECOMPOSE', dur: 1500 },
  { label: '生成中', en: 'GENERATING', dur: 1300 },
]

/* 规则库滚动行：直接取真实规则表（评委看到的是真数据） */
const RULE_ROWS = [
  ...PAIR_RULES.map((r) => ({ id: `${r.a} × ${r.b}`, note: r.note })),
  ...SLOT_RULES
    .filter((r) => r.when.unit || r.when.kind)
    .map((r) => ({ id: `${r.when.unit ?? r.when.kind} @ ${r.when.slot}`, note: r.note })),
].slice(0, 9)

/* 三才式分解圈层 */
const RINGS = [
  { r: 44, label: '外框' },
  { r: 33, label: '中圈' },
  { r: 20, label: '主体' },
]

const stage = ref(0)
const reduced =
  typeof window !== 'undefined' &&
  window.matchMedia('(prefers-reduced-motion: reduce)').matches
let timer = 0

onMounted(() => {
  if (reduced) {
    stage.value = STAGES.length - 1
    timer = window.setTimeout(() => emit('done'), 300)
    return
  }
  const next = (i: number) => {
    stage.value = i
    timer = window.setTimeout(() => {
      if (i + 1 < STAGES.length) next(i + 1)
      else emit('done')
    }, STAGES[i].dur)
  }
  next(0)
})

onUnmounted(() => clearTimeout(timer))
</script>

<template>
  <div class="gen-stage">
    <!-- 节点流水线：当前节点靛蓝高亮，完成节点打勾 -->
    <div class="pipeline">
      <template v-for="(s, i) in STAGES" :key="s.en">
        <div class="node" :class="{ active: i === stage, done: i < stage }">
          <span class="nd">{{ i < stage ? '✓' : i + 1 }}</span>
          <span class="nl">{{ s.label }}</span>
        </div>
        <i v-if="i < STAGES.length - 1" class="link" :class="{ done: i < stage }" />
      </template>
    </div>

    <!-- 各阶段视觉 -->
    <div class="viewport">
      <!-- ① 线稿扫描 -->
      <div v-if="stage === 0" class="vp-scan">
        <img :src="props.sketch" alt="线稿" />
        <i class="scanline" />
      </div>

      <!-- ② 规则库滚动高亮 -->
      <div v-else-if="stage === 1" class="vp-rules">
        <p
          v-for="(r, i) in RULE_ROWS" :key="r.id"
          class="rule-row" :style="{ '--i': i }"
        >
          <b>{{ r.id }}</b><span>{{ r.note }}</span>
        </p>
      </div>

      <!-- ③ 三才式圈层分解 -->
      <div v-else-if="stage === 2" class="vp-rings">
        <img :src="props.sketch" alt="线稿" class="dim" />
        <svg viewBox="0 0 100 100" aria-hidden="true">
          <g v-for="(ring, i) in RINGS" :key="ring.label" class="ring-g" :style="{ '--i': i }">
            <circle cx="50" cy="50" :r="ring.r" />
            <text x="50" :y="50 - ring.r + 4.5">{{ ring.label }}</text>
          </g>
        </svg>
      </div>

      <!-- ④ 刻刀走线（品牌等待动画：四线四角向中心，收四角朱砂十字） -->
      <div v-else class="vp-carve">
        <svg class="carving" viewBox="0 0 120 120" aria-hidden="true">
          <line x1="16" y1="16" x2="50" y2="50" class="track" />
          <line x1="104" y1="16" x2="70" y2="50" class="track" />
          <line x1="104" y1="104" x2="70" y2="70" class="track" />
          <line x1="16" y1="104" x2="50" y2="70" class="track" />
          <line x1="16" y1="16" x2="50" y2="50" class="blade" />
          <line x1="104" y1="16" x2="70" y2="50" class="blade d2" />
          <line x1="104" y1="104" x2="70" y2="70" class="blade d3" />
          <line x1="16" y1="104" x2="50" y2="70" class="blade d4" />
          <g class="mid-cross">
            <line x1="60" y1="54" x2="60" y2="66" />
            <line x1="54" y1="60" x2="66" y2="60" />
          </g>
        </svg>
        <p class="cv-text">刻刀走线中……</p>
      </div>
    </div>

    <p class="stage-en">{{ STAGES[stage].en }}</p>
  </div>
</template>

<style scoped>
.gen-stage { border: 1px solid var(--line); background: var(--bg-card); aspect-ratio: 1; display: flex; flex-direction: column; padding: 16px; }

/* ── 节点流水线 ── */
.pipeline { display: flex; align-items: flex-start; gap: 4px; }
.node { flex: none; display: flex; flex-direction: column; align-items: center; gap: 5px; width: 58px; }
.nd { width: 20px; height: 20px; display: grid; place-items: center; font-family: var(--font-mono); font-size: 10px; color: var(--ink-3); border: 1px solid var(--line); background: var(--bg); transition: all 0.3s var(--ease-out); }
.nl { font-size: 9.5px; letter-spacing: 1px; color: var(--ink-3); text-align: center; transition: color 0.3s; }
.link { flex: 1; height: 1px; background: var(--ink-4); margin-top: 10px; transition: background 0.3s; }
/* 数据层语义：流水线状态一律靛蓝 */
.node.active .nd { border-color: var(--accent); color: var(--accent); animation: node-pulse 1s ease-in-out infinite; }
.node.active .nl { color: var(--accent); }
.node.done .nd { border-color: var(--accent); background: var(--accent); color: #fff; }
.link.done { background: var(--accent); }
@keyframes node-pulse {
  0%, 100% { box-shadow: 0 0 0 0 var(--accent-dim); }
  50% { box-shadow: 0 0 0 5px var(--accent-dim); }
}

/* ── 阶段视觉区 ── */
.viewport { flex: 1; min-height: 0; margin-top: 14px; position: relative; display: grid; place-items: center; }

.vp-scan { position: relative; width: 100%; height: 100%; overflow: hidden; }
.vp-scan img { width: 100%; height: 100%; object-fit: contain; }
.scanline { position: absolute; left: 0; right: 0; top: 0; height: 2px; background: var(--accent); box-shadow: 0 0 12px 2px var(--accent-dim), 0 0 4px var(--accent); animation: scan 1s linear both; }
@keyframes scan { from { top: 0; } to { top: calc(100% - 2px); } }

.vp-rules { width: 100%; display: flex; flex-direction: column; gap: 4px; overflow: hidden; }
.rule-row { display: flex; gap: 8px; align-items: baseline; padding: 3px 8px; font-size: 10.5px; opacity: 0.35; animation: rule-flash 0.5s ease-out calc(var(--i) * 0.14s) both; }
.rule-row b { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.5px; color: var(--accent); font-weight: 500; white-space: nowrap; }
.rule-row span { color: var(--ink-2); letter-spacing: 0.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
@keyframes rule-flash {
  0% { opacity: 0.15; background: transparent; }
  40% { opacity: 1; background: var(--accent-dim); }
  100% { opacity: 0.8; background: transparent; }
}

.vp-rings { position: relative; width: 100%; height: 100%; }
.vp-rings img.dim { width: 100%; height: 100%; object-fit: contain; opacity: 0.25; }
.vp-rings svg { position: absolute; inset: 0; width: 100%; height: 100%; }
.ring-g circle { fill: none; stroke: var(--accent); stroke-width: 0.7; stroke-dasharray: 2.5 2; }
.ring-g text { fill: var(--accent); font-size: 4.5px; letter-spacing: 1px; text-anchor: middle; }
.ring-g { animation: ring-in 0.45s var(--ease-out) calc(var(--i) * 0.4s) both; }
@keyframes ring-in {
  from { opacity: 0; transform: scale(0.92); transform-origin: center; }
  to { opacity: 1; transform: scale(1); }
}

.vp-carve { text-align: center; }
.carving { width: 90px; height: 90px; margin: 0 auto 12px; display: block; }
.carving line { fill: none; stroke-width: 1.5; stroke-linecap: round; }
.carving .track { stroke: var(--ink-4); }
.carving .blade { stroke: var(--red); stroke-dasharray: 49; stroke-dashoffset: 49; animation: carve 1.8s ease-in-out infinite; }
.carving .blade.d2 { animation-delay: 0.15s; }
.carving .blade.d3 { animation-delay: 0.3s; }
.carving .blade.d4 { animation-delay: 0.45s; }
@keyframes carve {
  0% { stroke-dashoffset: 49; }
  45%, 60% { stroke-dashoffset: 0; }
  100% { stroke-dashoffset: -49; }
}
/* 四线汇合处收一枚朱砂十字（品牌符号） */
.mid-cross line { stroke: var(--red); stroke-width: 1.5; }
.mid-cross { animation: cross-in 0.4s var(--ease-spring) 0.9s both; transform-box: fill-box; transform-origin: center; }
@keyframes cross-in {
  from { opacity: 0; scale: 0.3; }
  to { opacity: 1; scale: 1; }
}
.cv-text { font-family: var(--font-cn); font-size: 13px; letter-spacing: 0.04em; color: var(--ink-2); }

.stage-en { margin-top: 10px; text-align: center; font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.04em; color: var(--ink-3); text-transform: uppercase; }
</style>
