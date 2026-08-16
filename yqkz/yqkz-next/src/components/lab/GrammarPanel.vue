<script setup lang="ts">
import { computed, onUnmounted, ref, watch } from 'vue'
import { useLabStore } from '@/stores/lab'
import type { VerdictLevel } from '@/core/grammar-rules.data'
import { RULES_VERSION } from '@/core/grammar-rules.data'
import type { Verdict } from '@/core/grammar-rules'
import {
  annotationFileName,
  buildAnnotation,
  buildExportSvg,
  downloadText,
} from '@/core/grammar-export'
import { buildShareCard } from '@/core/share-card'
import SealStamp from '@/components/shared/SealStamp.vue'

const lab = useLabStore()

const levelMeta: Record<VerdictLevel, { tag: string; mark: string }> = {
  classic: { tag: '传统', mark: '正' },
  rare: { tag: '少见', mark: '偏' },
  avoid: { tag: '忌用', mark: '忌' },
}

/* 批注气泡：规则溯源标签（Figma 评论模式） */
const sourceLabel: Record<Verdict['source'], string> = {
  global: '整体规矩',
  slot: '圈层规矩',
  pair: '搭配规矩',
}
const stateMeta: Record<VerdictLevel, string> = {
  classic: '✓ 合规',
  rare: '◈ 少见有出处',
  avoid: '✕ 违规',
}

/* 落章错峰间隔与打字机字速 */
const STAGGER = 350
const TYPE_MS = 30
const reduced =
  typeof window !== 'undefined' &&
  window.matchMedia('(prefers-reduced-motion: reduce)').matches

/** 面板展示的评语单一来源：模板 v-for 与打字机 typed 都从这里派生，
    将来若把条数截断从引擎挪到展示层，两数组仍天然同长不会越界 */
const panelVerdicts = computed(() => lab.verdicts)

/** 每条评语已打出的字数（落章后开始逐字浮现） */
const typed = ref<number[]>([])
let typeRaf = 0

function startTyping() {
  cancelAnimationFrame(typeRaf)
  if (reduced) {
    typed.value = panelVerdicts.value.map((v) => v.text.length)
    return
  }
  typed.value = panelVerdicts.value.map(() => 0)
  const t0 = performance.now()
  const tick = (now: number) => {
    let done = true
    typed.value = panelVerdicts.value.map((v, i) => {
      const begin = t0 + i * STAGGER + 520 // 等印章盖完再开写
      const n = Math.max(0, Math.floor((now - begin) / TYPE_MS))
      if (n < v.text.length) done = false
      return Math.min(n, v.text.length)
    })
    if (!done) typeRaf = requestAnimationFrame(tick)
  }
  typeRaf = requestAnimationFrame(tick)
}

watch(() => lab.verdictGen, startTyping, { immediate: true })
onUnmounted(() => cancelAnimationFrame(typeRaf))

function exportSvg() {
  downloadText(
    buildExportSvg(lab.state, lab.render),
    annotationFileName(lab.state, 'svg'),
    'image/svg+xml',
  )
}

function exportJson() {
  const anno = buildAnnotation(lab.state, lab.verdicts, lab.render, lab.sampleCount)
  downloadText(JSON.stringify(anno, null, 2), annotationFileName(lab.state, 'json'), 'application/json')
}

/* 分享卡导出：loading 防重复点击，失败时面板内提示 */
const sharing = ref(false)
const shareError = ref('')

async function exportShareCard() {
  if (sharing.value) return
  sharing.value = true
  shareError.value = ''
  try {
    const blob = await buildShareCard(lab.state, lab.verdicts, lab.render)
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = annotationFileName(lab.state, 'png')
    a.click()
    URL.revokeObjectURL(a.href)
  } catch (e) {
    shareError.value = e instanceof Error ? e.message : '分享卡生成失败，请重试'
  } finally {
    sharing.value = false
  }
}
</script>

<template>
  <aside class="grammar-panel">
    <h3 class="gp-title">语法评判</h3>
    <p class="gp-sub">GRAMMAR VERDICT · 规则 v{{ RULES_VERSION }} 待传承人校对</p>

    <TransitionGroup name="verdict" tag="div" class="verdict-list">
      <div
        v-for="(v, i) in panelVerdicts" :key="`${lab.verdictGen}-${i}`"
        class="verdict" :class="v.level"
        :style="{ '--i': i }"
      >
        <SealStamp :level="v.level" :mark="levelMeta[v.level].mark" :delay="i * STAGGER + 180" />
        <div class="vb">
          <span class="vt">
            {{ levelMeta[v.level].tag }}
            <i class="anchor" tabindex="0" aria-label="传承人批注">
              <span class="bubble">
                <b :class="v.level">{{ stateMeta[v.level] }}</b> · {{ sourceLabel[v.source] }}
                <em>「{{ v.text }}」</em>
                <u>传承人口述 · 规则表 v{{ RULES_VERSION }}</u>
              </span>
            </i>
          </span>
          <p class="vn">{{ v.text.slice(0, typed[i] ?? v.text.length) }}<span v-if="(typed[i] ?? 0) < v.text.length" class="caret" /></p>
          <span class="sig" :class="{ show: (typed[i] ?? 0) >= v.text.length }">—— 传承人评语</span>
        </div>
      </div>
    </TransitionGroup>

    <div class="gp-actions">
      <button class="act" @click="lab.taboo()">试一次犯忌</button>
      <button class="act" @click="lab.randomClassic()">随机灵感</button>
      <button class="act" @click="lab.reset()">还原老样</button>
    </div>
    <div class="gp-actions">
      <button class="act ghost" @click="exportSvg">导出 SVG</button>
      <button class="act ghost" @click="exportJson">导出语法 JSON</button>
      <button class="act ghost" :disabled="sharing" @click="exportShareCard">
        {{ sharing ? '生成中…' : '生成分享卡' }}
      </button>
    </div>
    <p v-if="shareError" class="gp-error">{{ shareError }}</p>

    <button class="gp-count" title="查看样本集" @click="lab.drawerOpen = true">
      已积累语法样本 <b>{{ lab.sampleCount }}</b> 组
      <span class="gc-en">SAMPLES FOR LORA DATASET · 点击查看</span>
    </button>
  </aside>
</template>

<style scoped>
.grammar-panel { border: 1px solid var(--ink-4); background: var(--bg-card); padding: 20px; display: flex; flex-direction: column; }
.gp-title { font-family: var(--font-cn); font-size: 16px; letter-spacing: 4px; color: var(--ink); display: flex; align-items: center; gap: 10px; }
.gp-title::after { content: ""; flex: 1; height: 1px; background: var(--ink-4); }
.gp-sub { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 2px; color: var(--ink-3); text-transform: uppercase; margin: 6px 0 14px; }

.verdict-list { display: flex; flex-direction: column; gap: 8px; min-height: 200px; }
.verdict { display: flex; gap: 10px; align-items: flex-start; border: 1px solid var(--ink-4); background: var(--bg); padding: 10px 12px; }
.vt { font-family: var(--font-mono); font-size: 9px; letter-spacing: 2px; text-transform: uppercase; display: inline-flex; align-items: center; gap: 6px; }
.vn { margin-top: 3px; font-size: 12.5px; line-height: 1.7; color: var(--ink-2); letter-spacing: 0.5px; min-height: 21px; }

/* 打字机光标 */
.caret { display: inline-block; width: 7px; height: 13px; margin-left: 1px; vertical-align: -2px; background: currentColor; opacity: 0.6; animation: caret-blink 0.8s steps(1) infinite; }
@keyframes caret-blink { 50% { opacity: 0; } }

/* 落款：打完字后淡入 */
.sig { display: block; margin-top: 4px; text-align: right; font-size: 10px; letter-spacing: 1.5px; color: var(--ink-3); opacity: 0; transition: opacity 0.4s var(--ease-out); }
.sig.show { opacity: 1; }

/* 传承人批注锚点 + 气泡（Figma 评论模式，朱砂属判定层） */
.anchor { position: relative; width: 7px; height: 7px; border-radius: 50%; background: var(--red); cursor: help; flex: none; }
.anchor::after { content: ""; position: absolute; inset: -6px; }
.bubble {
  position: absolute;
  right: -8px;
  top: 14px;
  z-index: 5;
  width: 190px;
  padding: 9px 11px;
  background: var(--bg-card);
  border: 1px solid var(--ink);
  box-shadow: var(--shadow);
  font-family: var(--font-cn);
  font-size: 11px;
  letter-spacing: 0.5px;
  line-height: 1.6;
  color: var(--ink-2);
  text-transform: none;
  opacity: 0;
  transform: translateY(-4px);
  pointer-events: none;
  transition: all 0.22s var(--ease-out);
}
.anchor:hover .bubble, .anchor:focus-visible .bubble { opacity: 1; transform: translateY(0); }
.bubble b { font-weight: 500; letter-spacing: 1px; }
.bubble b.classic { color: var(--red); }
.bubble b.rare { color: var(--accent); }
.bubble b.avoid { color: var(--red-d); }
.bubble em { display: block; font-style: normal; margin-top: 5px; color: var(--ink); }
.bubble u { display: block; margin-top: 5px; text-decoration: none; font-family: var(--font-mono); font-size: 8.5px; letter-spacing: 1px; color: var(--ink-3); text-transform: uppercase; }

/* 三等级视觉规范：classic 墨框朱砂勾；rare 靛蓝虚线（设计规范批准的例外）；avoid 朱砂实线+微倾斜警示 */
.verdict.classic { border-color: var(--ink); }
.verdict.classic .vt { color: var(--red); }
.verdict.rare { border: 1px dashed var(--accent); }
.verdict.rare .vt { color: var(--accent); }
.verdict.rare .anchor { background: var(--accent); }
.verdict.avoid { border-style: solid; border-color: var(--red-d); background: var(--red-tint); transform: rotate(-0.6deg); }
.verdict.avoid .vt { color: var(--red-d); }
.verdict.avoid .vn { color: var(--ink); }

.verdict-enter-active { transition: all 0.35s var(--ease-out); transition-delay: calc(var(--i) * 350ms); }
.verdict-enter-from { opacity: 0; transform: translateY(6px); }
.verdict-leave-active { display: none; }

@media (prefers-reduced-motion: no-preference) {
  /* 落章瞬间卡片微震动（时序对齐 SealStamp 盖下的一拍） */
  .verdict.avoid { animation: card-thud 0.28s ease-out calc(var(--i) * 350ms + 500ms) both; }
}
@keyframes card-thud {
  0%, 100% { translate: 0 0; }
  30% { translate: -2.5px 1px; }
  60% { translate: 2px -1px; }
}

.gp-actions { display: flex; gap: 8px; margin-top: 12px; }
.act { flex: 1; padding: 9px 0; font-family: var(--font-cn); font-size: 13px; letter-spacing: 3px; color: var(--ink); background: var(--bg); border: 1px solid var(--ink); cursor: pointer; transition: all 0.25s var(--ease-out); }
.act:hover { background: var(--ink); color: var(--bg); }
.act.ghost { border-color: var(--ink-4); color: var(--ink-2); letter-spacing: 1.5px; }
.act.ghost:hover { border-color: var(--ink); background: var(--bg); color: var(--ink); }
.act:disabled { opacity: 0.5; cursor: wait; }
.gp-error { margin-top: 8px; font-size: 11px; letter-spacing: 1px; color: var(--red-d); }

.gp-count { margin-top: auto; padding: 16px 0 0; font-size: 12px; letter-spacing: 1px; color: var(--ink-3); background: none; border: none; text-align: left; cursor: pointer; font-family: inherit; transition: color 0.2s; }
.gp-count:hover { color: var(--ink); }
.gp-count:hover .gc-en { color: var(--accent); }
.gp-count b { font-family: var(--font-mono); font-size: 15px; color: var(--accent); font-weight: 500; }
.gc-en { display: block; font-family: var(--font-mono); font-size: 8.5px; letter-spacing: 2px; margin-top: 3px; text-transform: uppercase; }
</style>
