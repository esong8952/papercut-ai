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
      <p class="rh-sub">随手线稿，按细纹刻纸语法重新演绎</p>
      <p v-if="isMockMode()" class="mock-hint">语法规则引擎驱动 · 阶段三接入 LoRA 推理</p>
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
.repaint-view { max-width: 1200px; margin: 0 auto; padding: 96px 32px 64px; }

.rp-head { margin-bottom: 40px; }
.rh-title {
  font-family: var(--font-sans);
  font-size: var(--fs-display); line-height: var(--lh-display);
  font-weight: 600; letter-spacing: 0.01em; color: var(--ink);
}
.rh-sub {
  margin-top: 8px; max-width: 65ch;
  font-size: var(--fs-body); line-height: var(--lh-body); color: var(--ink-2);
}
/* 技术状态标注：中性墨色，朱砂只留给判定 */
.mock-hint {
  margin-top: 6px; font-family: var(--font-mono); font-size: var(--fs-label);
  letter-spacing: 0.08em; color: var(--ink-3);
}

.rp-grid { display: grid; grid-template-columns: 1.2fr 1fr; gap: 48px; align-items: start; }
.rp-col { display: flex; flex-direction: column; gap: 12px; }
.col-title {
  font-family: var(--font-sans); font-size: var(--fs-h2); line-height: var(--lh-h2);
  font-weight: 600; color: var(--ink);
  display: flex; align-items: center; gap: 12px;
}
.col-title::after { content: ""; flex: 1; height: 1px; background: var(--line); }

.param-card { padding: 0; }
.live-hint {
  margin-top: 14px; font-family: var(--font-mono); font-size: var(--fs-label);
  letter-spacing: 0.08em; color: var(--ink-3);
  animation: live-blink 2s ease-in-out infinite;
}
@keyframes live-blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.45; }
}
.go {
  width: 100%; margin-top: 20px; height: 44px;
  font-family: var(--font-sans); font-size: 14px; font-weight: 500;
  color: var(--surface); background: var(--ink);
  border: 1px solid var(--ink); border-radius: var(--radius);
  cursor: pointer;
  transition: background-color 0.2s var(--ease-out), border-color 0.2s var(--ease-out);
}
.go:hover:not(:disabled) { background: var(--ink-2); border-color: var(--ink-2); }
.go:active:not(:disabled) { transform: scale(0.99); }
.go:disabled { opacity: 0.45; cursor: wait; }

@media (max-width: 860px) {
  .repaint-view { padding: 88px 24px 48px; }
  .rp-grid { grid-template-columns: 1fr; gap: 32px; }
}
</style>
