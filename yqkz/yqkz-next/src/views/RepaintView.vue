<script setup lang="ts">
import { onMounted, reactive, ref, watch } from 'vue'
import type { RepaintParams, RepaintResult } from '@/api/comfyui'
import { isMockMode, mockPreview, repaint } from '@/api/comfyui'
import { useAppStore } from '@/stores/app'
import SketchInput from '@/components/repaint/SketchInput.vue'
import ParamSliders from '@/components/repaint/ParamSliders.vue'
import ResultViewer from '@/components/repaint/ResultViewer.vue'
import GenerationStage from '@/components/repaint/GenerationStage.vue'
import DesktopHint from '@/components/shared/DesktopHint.vue'

const sketchRef = ref<InstanceType<typeof SketchInput>>()
const app = useAppStore()
const params = reactive<RepaintParams>({ grammarStrength: 70, symmetry: 8, lineDensity: 60 })
const staging = ref(false)
const result = ref<RepaintResult | null>(null)
const error = ref('')
const sketchUrl = ref('')

/** 生成请求与过场并行：过场走完后才揭示结果（过场即节奏，mock 耗时被其覆盖） */
let pending: Promise<RepaintResult> | null = null

function doRepaint() {
  if (staging.value) return
  const sketch = sketchRef.value
  if (!sketch || sketch.isEmpty()) {
    error.value = '先在左侧画几笔线稿，再来转绘。'
    result.value = null
    return
  }
  error.value = ''
  result.value = null
  sketchUrl.value = sketch.getDataUrl()
  staging.value = true
  pending = repaint(sketchUrl.value, params)
  pending.catch(() => {}) // 失败在 onStageDone 统一处理，避免过场期间 unhandled rejection
}

async function onStageDone() {
  try {
    result.value = await pending
  } catch (e) {
    error.value = e instanceof Error ? e.message : '转绘失败，稍后再试。'
    result.value = null
  } finally {
    staging.value = false
    pending = null
  }
}

/* Desmos 式参数即时联动：出图后拖滑块，mock 直接在结果池内切档，不重新排队 */
watch(params, () => {
  if (!result.value || !isMockMode() || staging.value) return
  const p = mockPreview(result.value.seed, params)
  result.value = { ...result.value, image: p.image, units: p.units }
})

/* 演示模式：预填一张 mock 成果，进页即有结果可拖参数，无空状态 */
onMounted(() => {
  if (!app.demoMode || result.value || !isMockMode()) return
  const seed = 20260729
  const p = mockPreview(seed, params)
  result.value = { image: p.image, seed, elapsedMs: 1400, mock: true, units: p.units }
})
</script>

<template>
  <div class="repaint-view">
    <DesktopHint />
    <header class="rp-head">
      <h1 class="rh-title">AI 转绘</h1>
      <p class="rh-sub">
        CH.3 · 刀在 AI 手里 · SKETCH TO PATTERN · 随手线稿，按细纹刻纸语法重新演绎
        <span v-if="isMockMode()" class="mock-hint">语法规则引擎驱动 · RULE-BASED BASELINE · 阶段三接入 LoRA 推理</span>
      </p>
    </header>

    <div class="rp-grid">
      <section class="rp-col">
        <h3 class="col-title">线稿输入</h3>
        <SketchInput ref="sketchRef" />
      </section>

      <section class="rp-col">
        <h3 class="col-title">转绘参数</h3>
        <div class="param-card">
          <ParamSliders v-model="params" />
          <p v-if="result && result.mock" class="live-hint">◉ 参数即时联动中 · LIVE PREVIEW</p>
          <button class="go" :disabled="staging" @click="doRepaint">
            {{ staging ? '转绘中……' : '一键转绘' }}
          </button>
        </div>
        <h3 class="col-title">转绘结果</h3>
        <GenerationStage v-if="staging" :sketch="sketchUrl" @done="onStageDone" />
        <ResultViewer v-else :loading="false" :result="result" :error="error" />
      </section>
    </div>
  </div>
</template>

<style scoped>
.repaint-view { max-width: 1080px; margin: 0 auto; padding: 36px 24px 64px; }

.rp-head { text-align: center; margin-bottom: 32px; }
.rh-title { font-family: var(--font-cn); font-size: clamp(22px, 3.2vw, 30px); letter-spacing: 10px; color: var(--ink); font-weight: 500; }
.rh-sub { margin-top: 10px; font-size: 12px; letter-spacing: 2px; color: var(--ink-3); }
/* 技术状态标注属数据层 → 靛蓝；朱砂只留给判定 */
.mock-hint { display: block; margin-top: 6px; font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 2px; color: var(--accent); }

.rp-grid { display: grid; grid-template-columns: 1.2fr 1fr; gap: 24px; align-items: start; }
.rp-col { display: flex; flex-direction: column; gap: 12px; }
.col-title { font-family: var(--font-cn); font-size: 14px; letter-spacing: 4px; color: var(--ink); display: flex; align-items: center; gap: 10px; }
.col-title::after { content: ""; flex: 1; height: 1px; background: var(--ink-4); }

.param-card { border: 1px solid var(--ink-4); background: var(--bg-card); padding: 20px; }
/* 即时联动提示属数据层：靛蓝 */
.live-hint { margin-top: 14px; font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 2px; color: var(--accent); animation: live-blink 2s ease-in-out infinite; }
@keyframes live-blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.45; }
}
.go { width: 100%; margin-top: 20px; padding: 12px 0; font-family: var(--font-cn); font-size: 15px; letter-spacing: 6px; color: #fff; background: var(--red); border: none; cursor: pointer; transition: background 0.25s var(--ease-out); }
.go:hover:not(:disabled) { background: var(--red-d); }
.go:disabled { opacity: 0.55; cursor: wait; }

@media (max-width: 860px) {
  .rp-grid { grid-template-columns: 1fr; }
}
</style>
