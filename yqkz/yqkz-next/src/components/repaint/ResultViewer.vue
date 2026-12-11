<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type { RepaintResult } from '@/api/comfyui'
import type { VerdictLevel } from '@/core/grammar-rules.data'
import { evaluateGrammar } from '@/core/grammar-rules'
import { SLOT_NAMES, unitById } from '@/core/pattern-data'
import SealStamp from '@/components/shared/SealStamp.vue'

const props = defineProps<{
  loading: boolean
  result: RepaintResult | null
  error: string
}>()

const SLOTS = ['frame', 'mid', 'core'] as const

/* 语法标注条（靛蓝 · 数据层）：mock 结果携带 units 时展示三圈层构成 */
const tags = computed(() => {
  const u = props.result?.units
  if (!u) return []
  return SLOTS.map((s, i) => ({ slot: SLOT_NAMES[s], name: unitById(u[i]).name }))
})

/* 判定印章（朱砂 · 判定层）：整体等级取最严重一条 */
const LEVEL_ORDER: VerdictLevel[] = ['avoid', 'rare', 'classic']
const sealMeta: Record<VerdictLevel, { mark: string; label: string }> = {
  classic: { mark: '正', label: '经典搭配' },
  rare: { mark: '偏', label: '少见 · 有出处' },
  avoid: { mark: '忌', label: '犯忌搭配' },
}
const verdictLevel = computed<VerdictLevel | null>(() => {
  const u = props.result?.units
  if (!u) return null
  const vs = evaluateGrammar({ frame: u[0], mid: u[1], core: u[2] })
  return LEVEL_ORDER.find((lv) => vs.some((v) => v.level === lv)) ?? null
})

/* 揭示节奏：新一次转绘（seed 变化）走镂空显影；参数切档只轻快淡入 */
const anim = ref<'reveal' | 'swap'>('reveal')
let lastSeed = -1
watch(
  () => props.result,
  (r) => {
    if (!r) { lastSeed = -1; return }
    anim.value = r.seed === lastSeed ? 'swap' : 'reveal'
    lastSeed = r.seed
  },
)
</script>

<template>
  <div class="result-viewer">
    <!-- 加载态：刻刀走线，四条线从四角向中心刻入 -->
    <div v-if="loading" class="rv-state">
      <svg class="carving" viewBox="0 0 120 120" aria-hidden="true">
        <line x1="16" y1="16" x2="50" y2="50" class="track" />
        <line x1="104" y1="16" x2="70" y2="50" class="track" />
        <line x1="104" y1="104" x2="70" y2="70" class="track" />
        <line x1="16" y1="104" x2="50" y2="70" class="track" />
        <line x1="16" y1="16" x2="50" y2="50" class="blade" />
        <line x1="104" y1="16" x2="70" y2="50" class="blade d2" />
        <line x1="104" y1="104" x2="70" y2="70" class="blade d3" />
        <line x1="16" y1="104" x2="50" y2="70" class="blade d4" />
      </svg>
      <p class="rs-text">刻刀走线中……</p>
      <p class="rs-en">GENERATING</p>
    </div>

    <!-- 错误态 -->
    <div v-else-if="error" class="rv-state">
      <p class="rs-text err">{{ error }}</p>
    </div>

    <!-- 结果：镂空显影揭示 → 语法标注 → 判定落章 -->
    <div v-else-if="result" class="rv-result">
      <img :key="result.image" :src="result.image" alt="AI 转绘结果" :class="anim" />
      <div v-if="tags.length" class="rv-tags">
        <span v-for="(t, i) in tags" :key="t.slot" class="tag" :style="{ '--i': i }">
          {{ t.slot }} · {{ t.name }}
        </span>
        <span v-if="verdictLevel" class="seal-slot">
          <SealStamp :key="result.seed" :level="verdictLevel" :mark="sealMeta[verdictLevel].mark" :delay="anim === 'reveal' ? 900 : 120" />
          <em class="seal-label" :class="verdictLevel">{{ sealMeta[verdictLevel].label }}</em>
        </span>
      </div>
      <p class="rv-meta">
        seed {{ result.seed }} · {{ (result.elapsedMs / 1000).toFixed(1) }}s
        <span v-if="result.mock" class="mock-tag">规则引擎基线 · RULE-BASED BASELINE</span>
      </p>
      <a class="rv-dl" :href="result.image" download="细纹刻纸-AI转绘.svg">下载结果</a>
    </div>

    <!-- 空状态 -->
    <div v-else class="rv-state">
      <p class="rs-text dim">左侧画好线稿，点「一键转绘」<br />AI 会按细纹刻纸的语法重新演绎</p>
    </div>
  </div>
</template>

<style scoped>
.result-viewer { border: 1px solid var(--line); background: var(--bg-card); aspect-ratio: 1; display: grid; place-items: center; padding: 16px; }

.rv-state { text-align: center; }
.rs-text { font-family: var(--font-cn); font-size: 14px; letter-spacing: 0.04em; color: var(--ink-2); line-height: 2; }
.rs-text.dim { color: var(--ink-3); font-size: 13px; }
.rs-text.err { color: var(--red-d); }
.rs-en { margin-top: 4px; font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.04em; color: var(--ink-3); }

.carving { width: 90px; height: 90px; margin: 0 auto 14px; display: block; }
.carving line { fill: none; stroke-width: 1.5; stroke-linecap: round; }
.carving .track { stroke: var(--ink-4); }
/* 四条对角线长≈√(34²+34²)≈48.1：dashoffset 从满长到 0 是“刻入”，再到负满长是“提刀”，循环播放 */
.carving .blade { stroke: var(--red); stroke-dasharray: 49; stroke-dashoffset: 49; animation: carve 1.8s ease-in-out infinite; }
.carving .blade.d2 { animation-delay: 0.15s; }
.carving .blade.d3 { animation-delay: 0.3s; }
.carving .blade.d4 { animation-delay: 0.45s; }
@keyframes carve {
  0% { stroke-dashoffset: 49; }
  45%, 60% { stroke-dashoffset: 0; }
  100% { stroke-dashoffset: -49; }
}

.rv-result { width: 100%; height: 100%; display: flex; flex-direction: column; align-items: center; }
.rv-result img { flex: 1; min-height: 0; width: 100%; object-fit: contain; background: var(--canvas); border: 1px solid var(--line); }

/* 语法标注条：圈层构成走靛蓝数据语义，判定章走朱砂 */
.rv-tags { margin-top: 10px; display: flex; align-items: center; gap: 6px; flex-wrap: wrap; justify-content: center; }
.tag { padding: 3px 9px; font-size: 10.5px; letter-spacing: 1px; color: var(--accent); border: 1px solid var(--accent); background: var(--accent-dim); white-space: nowrap; }
.seal-slot { display: flex; align-items: center; gap: 6px; margin-left: 4px; }
.seal-label { font-style: normal; font-size: 10.5px; letter-spacing: 1.5px; }
.seal-label.classic, .seal-label.avoid { color: var(--red); }
.seal-label.rare { color: var(--accent); }

@media (prefers-reduced-motion: no-preference) {
  /* 镂空显影：纸面从中心透出成品（新一次转绘） */
  .rv-result img.reveal { animation: hollow-in 0.9s var(--ease-out) both; }
  /* 参数切档：轻快淡入，不打断拖动节奏 */
  .rv-result img.swap { animation: swap-in 0.18s ease-out both; }
  .tag { opacity: 0; animation: tag-in 0.35s var(--ease-out) calc(0.45s + var(--i) * 0.12s) both; }
}
@keyframes hollow-in {
  0% { clip-path: circle(0% at 50% 50%); opacity: 0.4; }
  100% { clip-path: circle(75% at 50% 50%); opacity: 1; }
}
@keyframes swap-in {
  from { opacity: 0.35; }
  to { opacity: 1; }
}
@keyframes tag-in {
  from { opacity: 0; transform: translateY(5px); }
  to { opacity: 1; transform: translateY(0); }
}
.rv-meta { margin-top: 10px; font-family: var(--font-mono); font-size: 10px; letter-spacing: 1px; color: var(--ink-3); text-align: center; }
/* 技术状态标注属数据层 → 靛蓝；朱砂只留给判定 */
.mock-tag { display: block; margin-top: 3px; color: var(--accent); letter-spacing: 1.5px; }
.rv-dl { margin-top: 8px; padding: 7px 22px; font-family: var(--font-cn); font-size: 12.5px; letter-spacing: 0.04em; color: var(--ink); border: 1px solid var(--ink); text-decoration: none; transition: all 0.2s var(--ease-out); }
.rv-dl:hover { background: var(--ink); color: var(--bg); }
</style>
