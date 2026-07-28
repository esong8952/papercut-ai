<script setup lang="ts">
/* 成果对比页：占位结构，训练日志与四期对比图就位后填充 */

const phases = [
  { no: '一', name: '语法采集', desc: '纹样单元库 + 传承人访谈校对规则表', status: '进行中' },
  { no: '二', name: '数据构建', desc: '语法标注样本集 → LoRA 训练数据', status: '待开始' },
  { no: '三', name: '模型训练', desc: 'kohya_ss 训练 · 触发词 yueqing_xwkz', status: '待开始' },
  { no: '四', name: '效果对比', desc: '通用模型 vs 语法约束模型 拉杆对比', status: '待开始' },
]
</script>

<template>
  <div class="compare-view">
    <header class="cp-head">
      <h1 class="ch-title">成果对比</h1>
      <p class="ch-sub">TRAINING PROGRESS · 每一期模型的进步，都对着传承人的标准来量</p>
    </header>

    <div class="phase-list">
      <div v-for="p in phases" :key="p.no" class="phase" :class="{ active: p.status === '进行中' }">
        <span class="pn">第{{ p.no }}期</span>
        <div class="pb">
          <h3 class="pt">{{ p.name }}</h3>
          <p class="pd">{{ p.desc }}</p>
        </div>
        <span class="ps">{{ p.status }}</span>
      </div>
    </div>

    <div class="placeholder">
      <p class="ph-text">对比图区域 · 虚位以待</p>
      <p class="ph-en">BEFORE / AFTER SLIDER — 第一期模型出图后上线</p>
    </div>
  </div>
</template>

<style scoped>
.compare-view { max-width: 860px; margin: 0 auto; padding: 36px 24px 64px; }

.cp-head { text-align: center; margin-bottom: 36px; }
.ch-title { font-family: var(--font-cn); font-size: clamp(22px, 3.2vw, 30px); letter-spacing: 10px; color: var(--ink); font-weight: 500; }
.ch-sub { margin-top: 10px; font-size: 12px; letter-spacing: 2px; color: var(--ink-3); }

.phase-list { display: flex; flex-direction: column; gap: 10px; margin-bottom: 32px; }
.phase { display: flex; align-items: center; gap: 18px; border: 1px solid var(--ink-4); background: var(--bg-card); padding: 16px 20px; }
.phase.active { border-color: var(--red); }
.pn { font-family: var(--font-cn); font-size: 14px; letter-spacing: 2px; color: var(--ink-2); flex: none; }
.phase.active .pn { color: var(--red); }
.pb { flex: 1; }
.pt { font-family: var(--font-cn); font-size: 15px; letter-spacing: 3px; color: var(--ink); }
.pd { margin-top: 3px; font-size: 12px; letter-spacing: 1px; color: var(--ink-3); }
.ps { font-family: var(--font-mono); font-size: 10px; letter-spacing: 2px; color: var(--ink-3); border: 1px solid var(--ink-4); padding: 4px 10px; }
.phase.active .ps { color: var(--red); border-color: var(--red); background: var(--red-tint); }

.placeholder { border: 1px dashed var(--ink-4); padding: 64px 20px; text-align: center; }
.ph-text { font-family: var(--font-cn); font-size: 14px; letter-spacing: 4px; color: var(--ink-3); }
.ph-en { margin-top: 8px; font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 2px; color: var(--ink-3); }
</style>
