<script setup lang="ts">
import type { RepaintResult } from '@/api/comfyui'

defineProps<{
  loading: boolean
  result: RepaintResult | null
  error: string
}>()
</script>

<template>
  <div class="result-viewer">
    <!-- 加载态：刻刀走线 -->
    <div v-if="loading" class="rv-state">
      <svg class="carving" viewBox="0 0 120 120" aria-hidden="true">
        <circle cx="60" cy="60" r="46" class="track" />
        <circle cx="60" cy="60" r="46" class="blade" />
        <circle cx="60" cy="60" r="30" class="track" />
        <circle cx="60" cy="60" r="30" class="blade slow" />
      </svg>
      <p class="rs-text">刻刀走线中……</p>
      <p class="rs-en">GENERATING</p>
    </div>

    <!-- 错误态 -->
    <div v-else-if="error" class="rv-state">
      <p class="rs-text err">{{ error }}</p>
    </div>

    <!-- 结果 -->
    <div v-else-if="result" class="rv-result">
      <img :src="result.image" alt="AI 转绘结果" />
      <p class="rv-meta">
        seed {{ result.seed }} · {{ (result.elapsedMs / 1000).toFixed(1) }}s
        <span v-if="result.mock" class="mock-tag">MOCK · 模型训练完成后接入真实推理</span>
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
.result-viewer { border: 1px solid var(--ink-4); background: var(--bg-card); aspect-ratio: 1; display: grid; place-items: center; padding: 16px; }

.rv-state { text-align: center; }
.rs-text { font-family: var(--font-cn); font-size: 14px; letter-spacing: 2px; color: var(--ink-2); line-height: 2; }
.rs-text.dim { color: var(--ink-3); font-size: 13px; }
.rs-text.err { color: var(--red-d); }
.rs-en { margin-top: 4px; font-family: var(--font-mono); font-size: 9px; letter-spacing: 3px; color: var(--ink-3); }

.carving { width: 90px; height: 90px; margin: 0 auto 14px; display: block; }
.carving circle { fill: none; stroke-width: 1.5; }
.carving .track { stroke: var(--ink-4); }
.carving .blade { stroke: var(--red); stroke-dasharray: 60 230; stroke-linecap: round; transform-origin: center; animation: spin 1.6s linear infinite; }
.carving .blade.slow { stroke-dasharray: 40 150; animation-duration: 2.4s; animation-direction: reverse; stroke: var(--accent); }
@keyframes spin { to { transform: rotate(360deg); } }

.rv-result { width: 100%; height: 100%; display: flex; flex-direction: column; align-items: center; }
.rv-result img { flex: 1; min-height: 0; width: 100%; object-fit: contain; background: #fff; border: 1px solid var(--ink-4); }
.rv-meta { margin-top: 10px; font-family: var(--font-mono); font-size: 10px; letter-spacing: 1px; color: var(--ink-3); text-align: center; }
.mock-tag { display: block; margin-top: 3px; color: var(--red); letter-spacing: 1.5px; }
.rv-dl { margin-top: 8px; padding: 7px 22px; font-family: var(--font-cn); font-size: 12.5px; letter-spacing: 3px; color: var(--ink); border: 1px solid var(--ink); text-decoration: none; transition: all 0.2s var(--ease-out); }
.rv-dl:hover { background: var(--ink); color: var(--bg); }
</style>
