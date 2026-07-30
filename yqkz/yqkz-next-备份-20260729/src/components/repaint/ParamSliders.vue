<script setup lang="ts">
import type { RepaintParams } from '@/api/comfyui'

const params = defineModel<RepaintParams>({ required: true })

const symOptions: RepaintParams['symmetry'][] = [4, 8, 12]
</script>

<template>
  <div class="param-sliders">
    <div class="pr">
      <label class="pl">语法约束强度<span class="pv">{{ params.grammarStrength }}</span></label>
      <input v-model.number="params.grammarStrength" type="range" min="0" max="100" step="5" />
      <p class="ph">越高越贴近传承人认可的传统构图</p>
    </div>

    <div class="pr">
      <label class="pl">线条密度<span class="pv">{{ params.lineDensity }}</span></label>
      <input v-model.number="params.lineDensity" type="range" min="0" max="100" step="5" />
      <p class="ph">细纹刻纸以细密见功夫，密度对应刀数</p>
    </div>

    <div class="pr">
      <span class="pl">对称重数</span>
      <div class="sym-opts">
        <button
          v-for="s in symOptions" :key="s"
          class="so" :class="{ active: params.symmetry === s }"
          @click="params.symmetry = s"
        >{{ s }} 轴</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.param-sliders { display: flex; flex-direction: column; gap: 18px; }
.pr { display: flex; flex-direction: column; gap: 6px; }
.pl { display: flex; justify-content: space-between; font-family: var(--font-cn); font-size: 13px; letter-spacing: 2px; color: var(--ink); }
/* 参数读数属数据层：靛蓝 */
.pv { font-family: var(--font-mono); font-size: 13px; color: var(--accent); }
.ph { font-size: 11px; letter-spacing: 0.5px; color: var(--ink-3); }

input[type='range'] { -webkit-appearance: none; appearance: none; height: 2px; background: var(--ink-4); outline: none; }
input[type='range']::-webkit-slider-thumb { -webkit-appearance: none; appearance: none; width: 14px; height: 14px; background: var(--bg); border: 1.5px solid var(--ink); border-radius: 50%; cursor: pointer; transition: border-color 0.2s; }
input[type='range']::-webkit-slider-thumb:hover { border-color: var(--red); }
input[type='range']::-moz-range-thumb { width: 14px; height: 14px; background: var(--bg); border: 1.5px solid var(--ink); border-radius: 50%; cursor: pointer; }

.sym-opts { display: flex; gap: 6px; }
.so { flex: 1; padding: 7px 0; font-family: var(--font-mono); font-size: 12px; letter-spacing: 1px; color: var(--ink-2); background: var(--bg); border: 1px solid var(--ink-4); cursor: pointer; transition: all 0.2s var(--ease-out); }
.so:hover { border-color: var(--ink); color: var(--ink); }
.so.active { border-color: var(--red); color: var(--red); background: var(--red-tint); }
</style>
