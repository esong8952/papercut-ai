<script setup lang="ts">
/* 成果对比页：期数进度 → 真迹×AI 滑块 → 合规vs违规 → 数据看板 */
import type { CompareDashboardEntry, CompareSliderPair, VerdictPair } from '@/types/work'
import compareData from '@/data/compare-data.json'
import BeforeAfterSlider from '@/components/compare/BeforeAfterSlider.vue'
import VerdictPairCard from '@/components/compare/VerdictPairCard.vue'
import DataDashboard from '@/components/compare/DataDashboard.vue'
import MagnifierLens from '@/components/compare/MagnifierLens.vue'
import ProjectFooter from '@/components/shared/ProjectFooter.vue'

const phases = [
  { no: '一', name: '语法采集', desc: '纹样单元库 + 传承人访谈校对规则表', status: '进行中' },
  { no: '二', name: '数据构建', desc: '语法标注样本集 → LoRA 训练数据', status: '待开始' },
  { no: '三', name: '模型训练', desc: 'kohya_ss 训练 · 触发词 yueqing_xwkz', status: '待开始' },
  { no: '四', name: '效果对比', desc: '通用模型 vs 语法约束模型 拉杆对比', status: '待开始' },
]

const sliderPairs = compareData.sliderPairs as CompareSliderPair[]
const verdictPairs = compareData.verdictPairs as VerdictPair[]
const dashboard = compareData.dashboard as CompareDashboardEntry[]

/** 放大镜目标：取最新一期的 AI 生成结果，看细线能不能经得起放大 */
const lensPair = sliderPairs[sliderPairs.length - 1]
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

    <!-- 滑块区：真迹 × AI -->
    <section class="sec">
      <h2 class="sec-title">真迹 × AI 拉杆对比</h2>
      <p class="sec-sub">BEFORE / AFTER SLIDER · 拖动分割线，键盘 ←/→ 微调</p>
      <div class="slider-grid">
        <div v-for="pair in sliderPairs" :key="pair.id" class="slider-item">
          <BeforeAfterSlider :pair="pair" />
          <h3 class="si-title">{{ pair.title }}</h3>
          <p v-if="pair.desc" class="si-desc">{{ pair.desc }}</p>
          <!-- 数据层一律靛蓝 -->
          <p class="si-metrics">
            FID <b>{{ pair.metrics.fid.toFixed(1) }}</b> · SSIM <b>{{ pair.metrics.ssim.toFixed(2) }}</b> · 评分 <b>{{ pair.metrics.score.toFixed(1) }}</b>/5
          </p>
        </div>
      </div>
    </section>

    <!-- 细节放大镜区 -->
    <section v-if="lensPair?.after.svgString" class="sec">
      <h2 class="sec-title">细节放大镜</h2>
      <p class="sec-sub">MAGNIFIER · 悬停查看 {{ lensPair.title }}（{{ lensPair.desc }}）的线条细节</p>
      <div class="lens-stage">
        <MagnifierLens :zoom="2.5" :svg-string="lensPair.after.svgString" />
      </div>
    </section>

    <!-- 合规 vs 违规区 -->
    <section class="sec">
      <h2 class="sec-title">合规 × 违规 · 传承人怎么看</h2>
      <p class="sec-sub">GRAMMAR VERDICT PAIRS · 同一纹样，一步排错就是另一张纸</p>
      <div class="verdict-grid">
        <VerdictPairCard v-for="pair in verdictPairs" :key="pair.id" :pair="pair" />
      </div>
    </section>

    <!-- 数据看板区 -->
    <section class="sec">
      <h2 class="sec-title">数据看板</h2>
      <p class="sec-sub">METRICS DASHBOARD · 四期指标走向，一眼看出语法约束的价值</p>
      <DataDashboard :entries="dashboard" />
    </section>

    <ProjectFooter />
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

.sec { margin-top: 48px; }
.sec-title { font-family: var(--font-cn); font-size: 18px; letter-spacing: 6px; color: var(--ink); font-weight: 500; display: flex; align-items: center; gap: 14px; }
.sec-title::after { content: ""; flex: 1; height: 1px; background: var(--ink-4); }
.sec-sub { margin: 8px 0 20px; font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 2px; color: var(--ink-3); text-transform: uppercase; }

.slider-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }
.slider-item:first-child { grid-column: 1 / -1; }
.si-title { margin-top: 12px; font-family: var(--font-cn); font-size: 14px; letter-spacing: 3px; color: var(--ink); font-weight: 500; }
.si-desc { margin-top: 4px; font-size: 12px; letter-spacing: 1px; color: var(--ink-3); }
.si-metrics { margin-top: 6px; font-family: var(--font-mono); font-size: 10px; letter-spacing: 1px; color: var(--ink-3); }
.si-metrics b { font-weight: 500; color: var(--accent); }

.verdict-grid { display: flex; flex-direction: column; gap: 16px; }

/* 放大镜面板：方幅居中，悬停即可查看细节 */
.lens-stage { border: 1px solid var(--ink-4); background: var(--bg-card); padding: 20px; display: grid; place-items: center; }
.lens-stage :deep(.base-svg) { display: grid; place-items: center; }
.lens-stage :deep(.base-svg svg) { width: min(420px, 100%); height: auto; }

/* 移动端适配：单列布局 + 字号收缩 */
@media (max-width: 640px) {
  .compare-view { padding: 24px 14px 48px; }

  .cp-head { margin-bottom: 24px; }
  .ch-title { font-size: clamp(18px, 5.6vw, 22px); letter-spacing: 6px; }
  .ch-sub { font-size: clamp(10px, 3vw, 12px); letter-spacing: 1px; }

  .phase { flex-wrap: wrap; gap: 8px 12px; padding: 12px 14px; }
  .pb { flex: 1 1 100%; order: 3; }
  .pd { font-size: 11px; }

  .sec { margin-top: 36px; }
  .sec-title { font-size: clamp(15px, 4.4vw, 18px); letter-spacing: 4px; }

  .slider-grid { grid-template-columns: 1fr; }
}
</style>
