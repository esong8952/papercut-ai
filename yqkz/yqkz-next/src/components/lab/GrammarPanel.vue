<script setup lang="ts">
import { useLabStore } from '@/stores/lab'
import type { VerdictLevel } from '@/core/grammar-rules.data'
import {
  annotationFileName,
  buildAnnotation,
  buildExportSvg,
  downloadText,
} from '@/core/grammar-export'

const lab = useLabStore()

const levelMeta: Record<VerdictLevel, { tag: string; mark: string }> = {
  classic: { tag: '传统', mark: '正' },
  rare: { tag: '少见', mark: '偏' },
  avoid: { tag: '忌用', mark: '忌' },
}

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
</script>

<template>
  <aside class="grammar-panel">
    <h3 class="gp-title">语法评判</h3>
    <p class="gp-sub">GRAMMAR VERDICT · 规则 v0.2 待传承人校对</p>

    <TransitionGroup name="verdict" tag="div" class="verdict-list">
      <div
        v-for="(v, i) in lab.verdicts" :key="v.text + i"
        class="verdict" :class="v.level"
      >
        <span class="vm">{{ levelMeta[v.level].mark }}</span>
        <div class="vb">
          <span class="vt">{{ levelMeta[v.level].tag }}</span>
          <p class="vn">{{ v.text }}</p>
        </div>
      </div>
    </TransitionGroup>

    <div class="gp-actions">
      <button class="act" @click="lab.randomClassic()">随机灵感</button>
      <button class="act" @click="lab.reset()">还原老样</button>
    </div>
    <div class="gp-actions">
      <button class="act ghost" @click="exportSvg">导出 SVG</button>
      <button class="act ghost" @click="exportJson">导出语法 JSON</button>
    </div>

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
.vm { flex: none; width: 26px; height: 26px; display: grid; place-items: center; font-family: var(--font-cn); font-size: 13px; border: 1px solid currentColor; border-radius: 50%; margin-top: 1px; }
.vt { font-family: var(--font-mono); font-size: 9px; letter-spacing: 2px; text-transform: uppercase; }
.vn { margin-top: 3px; font-size: 12.5px; line-height: 1.7; color: var(--ink-2); letter-spacing: 0.5px; }

/* 判定层专用朱砂；rare 用墨，avoid 朱砂虚线警示 */
.verdict.classic { border-color: var(--red); }
.verdict.classic .vm, .verdict.classic .vt { color: var(--red); }
.verdict.rare .vm, .verdict.rare .vt { color: var(--ink-2); }
.verdict.avoid { border-style: dashed; border-color: var(--red-d); background: var(--red-tint); }
.verdict.avoid .vm, .verdict.avoid .vt { color: var(--red-d); }
.verdict.avoid .vn { color: var(--ink); }

.verdict-enter-active { transition: all 0.35s var(--ease-out); }
.verdict-enter-from { opacity: 0; transform: translateY(6px); }
.verdict-leave-active { display: none; }

.gp-actions { display: flex; gap: 8px; margin-top: 12px; }
.act { flex: 1; padding: 9px 0; font-family: var(--font-cn); font-size: 13px; letter-spacing: 3px; color: var(--ink); background: var(--bg); border: 1px solid var(--ink); cursor: pointer; transition: all 0.25s var(--ease-out); }
.act:hover { background: var(--ink); color: var(--bg); }
.act.ghost { border-color: var(--ink-4); color: var(--ink-2); letter-spacing: 1.5px; }
.act.ghost:hover { border-color: var(--ink); background: var(--bg); color: var(--ink); }

.gp-count { margin-top: auto; padding: 16px 0 0; font-size: 12px; letter-spacing: 1px; color: var(--ink-3); background: none; border: none; text-align: left; cursor: pointer; font-family: inherit; transition: color 0.2s; }
.gp-count:hover { color: var(--ink); }
.gp-count:hover .gc-en { color: var(--accent); }
.gp-count b { font-family: var(--font-mono); font-size: 15px; color: var(--accent); font-weight: 500; }
.gc-en { display: block; font-family: var(--font-mono); font-size: 8.5px; letter-spacing: 2px; margin-top: 3px; text-transform: uppercase; }
</style>
