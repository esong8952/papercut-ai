<script setup lang="ts">
import { reactive, ref } from 'vue'
import type { RepaintParams, RepaintResult } from '@/api/comfyui'
import { isMockMode, repaint } from '@/api/comfyui'
import SketchInput from '@/components/repaint/SketchInput.vue'
import ParamSliders from '@/components/repaint/ParamSliders.vue'
import ResultViewer from '@/components/repaint/ResultViewer.vue'

const sketchRef = ref<InstanceType<typeof SketchInput>>()
const params = reactive<RepaintParams>({ grammarStrength: 70, symmetry: 8, lineDensity: 60 })
const loading = ref(false)
const result = ref<RepaintResult | null>(null)
const error = ref('')

async function doRepaint() {
  if (loading.value) return
  const sketch = sketchRef.value
  if (!sketch || sketch.isEmpty()) {
    error.value = '先在左侧画几笔线稿，再来转绘。'
    result.value = null
    return
  }
  loading.value = true
  error.value = ''
  try {
    result.value = await repaint(sketch.getDataUrl(), params)
  } catch (e) {
    error.value = e instanceof Error ? e.message : '转绘失败，稍后再试。'
    result.value = null
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="repaint-view">
    <header class="rp-head">
      <h1 class="rh-title">AI 转绘</h1>
      <p class="rh-sub">
        SKETCH TO PATTERN · 随手线稿，按细纹刻纸语法重新演绎
        <span v-if="isMockMode()" class="mock-hint">当前为 MOCK 模式 · LoRA 训练完成后接入 ComfyUI</span>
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
          <button class="go" :disabled="loading" @click="doRepaint">
            {{ loading ? '转绘中……' : '一键转绘' }}
          </button>
        </div>
        <h3 class="col-title">转绘结果</h3>
        <ResultViewer :loading="loading" :result="result" :error="error" />
      </section>
    </div>
  </div>
</template>

<style scoped>
.repaint-view { max-width: 1080px; margin: 0 auto; padding: 36px 24px 64px; }

.rp-head { text-align: center; margin-bottom: 32px; }
.rh-title { font-family: var(--font-cn); font-size: clamp(22px, 3.2vw, 30px); letter-spacing: 10px; color: var(--ink); font-weight: 500; }
.rh-sub { margin-top: 10px; font-size: 12px; letter-spacing: 2px; color: var(--ink-3); }
.mock-hint { display: block; margin-top: 6px; font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 2px; color: var(--red); }

.rp-grid { display: grid; grid-template-columns: 1.2fr 1fr; gap: 24px; align-items: start; }
.rp-col { display: flex; flex-direction: column; gap: 12px; }
.col-title { font-family: var(--font-cn); font-size: 14px; letter-spacing: 4px; color: var(--ink); display: flex; align-items: center; gap: 10px; }
.col-title::after { content: ""; flex: 1; height: 1px; background: var(--ink-4); }

.param-card { border: 1px solid var(--ink-4); background: var(--bg-card); padding: 20px; }
.go { width: 100%; margin-top: 20px; padding: 12px 0; font-family: var(--font-cn); font-size: 15px; letter-spacing: 6px; color: #fff; background: var(--red); border: none; cursor: pointer; transition: background 0.25s var(--ease-out); }
.go:hover:not(:disabled) { background: var(--red-d); }
.go:disabled { opacity: 0.55; cursor: wait; }

@media (max-width: 860px) {
  .rp-grid { grid-template-columns: 1fr; }
}
</style>
