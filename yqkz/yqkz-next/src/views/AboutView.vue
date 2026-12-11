<script setup lang="ts">
/* 关于页：项目简介 + 传承人 + 四阶段技术路线 + 项目链接（移动端扫码浏览落地页） */

import { onBeforeUnmount, onMounted, ref } from 'vue'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { PROJECT_URL } from '@/core/project-links'
import { buildSummarySheet } from '@/core/summary-sheet'
import ProjectFooter from '@/components/shared/ProjectFooter.vue'
import { CLASSICS, UNITS } from '@/core/pattern-data'
import { GLOBAL_RULES, PAIR_RULES, SLOT_RULES } from '@/core/grammar-rules.data'

/* 研究基座：实时统计自语法引擎真实数据，规则表扩充后数字自动增长 */
const scale = [
  { n: UNITS.length, unit: '个', label: '纹样单元', en: 'PATTERN UNITS' },
  { n: SLOT_RULES.length + PAIR_RULES.length + GLOBAL_RULES.length, unit: '条', label: '语法规则', en: 'GRAMMAR RULES' },
  { n: CLASSICS.length, unit: '组', label: '经典组合', en: 'CLASSIC COMBOS' },
  { n: 3, unit: '层', label: '圈层结构', en: 'RING SLOTS' },
]

/* 创新点：与申报书口径一致，答辩可逐卡陈述 */
const innovations = [
  { no: '01', title: '可计算的纹样语法体系', desc: '把传承人口传的构图规矩整理成规则表驱动的语法引擎，外框—中圈—主体逐层校验，让规矩第一次变得可计算、可复用、可迭代。' },
  { no: '02', title: '圈层绑定的创作交互', desc: '纹样单元按语法标签自动归位圈层，违规组合实时弹出传承人评语——工具本身就是一部活的规矩教材。' },
  { no: '03', title: '传承人在环的评判闭环', desc: '语法标注数据集驱动 LoRA 训练，生成结果再交回传承人打分，FID / SSIM 与人工评分双轨量化，AI 先学规矩再动刀。' },
]

/* 四阶段与 CompareView 期数保持一致，每期标注可验收的产出物 */
const phases = [
  { no: '一', name: '语法采集', desc: '纹样单元库 + 传承人访谈校对规则表', out: '纹样单元库 · 语法规则表 · 语法实验室工具', status: '进行中' },
  { no: '二', name: '数据构建', desc: '语法标注样本集 → LoRA 训练数据', out: 'JSON 语法标注数据集', status: '待开始' },
  { no: '三', name: '模型训练', desc: 'kohya_ss 训练 · 触发词 yueqing_xwkz', out: '细纹刻纸 LoRA 模型权重', status: '待开始' },
  { no: '四', name: '效果对比', desc: '通用模型 vs 语法约束模型 拉杆对比', out: '量化评估报告（FID / SSIM / 传承人评分）', status: '待开始' },
]

/* 项目链接：地址统一取自 PROJECT_URL，部署 / 开源后只改那一处 */
const links = [
  { label: '开源仓库', note: 'GITHUB · 即将开源 · OPENING SOON', href: PROJECT_URL },
  { label: '联系我们', note: 'CONTACT · 即将开放 · OPENING SOON', href: PROJECT_URL },
]

/* 一页纸摘要：答辩后发给评委的留档物，A4 竖版 PNG 直接可打印 */
const sheetBusy = ref(false)

async function downloadSheet() {
  if (sheetBusy.value) return
  sheetBusy.value = true
  try {
    await document.fonts.ready // 自托管字体就绪后再上画布，避免回退字体入图
    const blob = await buildSummarySheet()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = '国创项目一页纸摘要·乐清细纹刻纸.png'
    a.click()
    URL.revokeObjectURL(url)
  } catch (e) {
    console.warn('[about] 一页纸摘要生成失败', e)
  } finally {
    sheetBusy.value = false
  }
}

/* 滚动叙事：区块进场 + 路线图刻线随滚动生长 + 四期逐段点亮（reduced-motion 跳过） */
const rootEl = ref<HTMLElement | null>(null)
let ctx: gsap.Context | null = null

onMounted(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  gsap.registerPlugin(ScrollTrigger)
  ctx = gsap.context(() => {
    /* 四大区块：滚动到场才上滑淡入（fromTo 显式终值，避免嵌套 autoAlpha 捕获到父层 hidden 态） */
    gsap.utils.toArray<HTMLElement>('.sec').forEach((sec) => {
      gsap.fromTo(sec, { autoAlpha: 0, y: 26 }, {
        autoAlpha: 1,
        y: 0,
        duration: 0.7,
        ease: 'power2.out',
        scrollTrigger: { trigger: sec, start: 'top 82%' },
      })
    })
    /* 路线图左侧刻线：与滚动进度绑定，自上而下"刻"出（end 用 bottom bottom 保证短页也能刻满） */
    gsap.fromTo('.phase-line', { scaleY: 0 }, {
      scaleY: 1,
      transformOrigin: 'top center',
      ease: 'none',
      scrollTrigger: { trigger: '.phase-list', start: 'top 78%', end: 'bottom bottom', scrub: 0.4 },
    })
    /* 四期卡片：逐段点亮（半透明沉睡态 → 到场唤醒） */
    gsap.utils.toArray<HTMLElement>('.phase').forEach((el) => {
      gsap.fromTo(el, { autoAlpha: 0.2, x: -16 }, {
        autoAlpha: 1,
        x: 0,
        duration: 0.55,
        ease: 'power2.out',
        scrollTrigger: { trigger: el, start: 'top 74%' },
      })
    })
  }, rootEl.value ?? undefined)
})

onBeforeUnmount(() => ctx?.revert())
</script>

<template>
  <div ref="rootEl" class="about-view">
    <header class="ab-head">
      <h1 class="ah-title">关于项目</h1>
      <p class="ah-sub">AI 语义操作视角下乐清细纹刻纸数字化保护与活化设计</p>
    </header>

    <!-- 项目简介 -->
    <section class="sec">
      <h2 class="sec-title">项目简介</h2>
      <p class="intro">
        本项目是国家级大学生创新创业训练计划项目「AI语义操作视角下乐清细纹刻纸数字化保护与活化设计」。
        乐清细纹刻纸的价值不只在图案，更在一套代代口传的构图规矩——外框、中圈、主体各有讲究，错一步就是另一张纸。
        我们把这套规矩整理成可计算的纹样语法体系，让 AI 先学会规矩、再动刀生成，实现语义驱动的非遗活化。
        从语法采集到模型训练，每一期成果都对着传承人的标准来量。
      </p>
    </section>

    <!-- 研究基座：数字实时统计自语法引擎数据文件 -->
    <section class="sec">
      <h2 class="sec-title">研究基座</h2>
      <div class="scale-grid" role="status">
        <div v-for="s in scale" :key="s.label" class="scale-card">
          <span class="sc-num">{{ s.n }}<i>{{ s.unit }}</i></span>
          <span class="sc-label">{{ s.label }}</span>
        </div>
      </div>
      <p class="scale-src">数据实时统计自语法引擎规则表与纹样单元库</p>
    </section>

    <!-- 创新点 -->
    <section class="sec">
      <h2 class="sec-title">创新点</h2>
      <div class="innov-list">
        <div v-for="i in innovations" :key="i.no" class="innov">
          <span class="in-no">{{ i.no }}</span>
          <div class="in-body">
            <h3 class="in-title">{{ i.title }}</h3>
            <p class="in-desc">{{ i.desc }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 传承人介绍 -->
    <section class="sec">
      <h2 class="sec-title">传承人</h2>
      <div class="master-card">
        <div class="mc-avatar">像</div>
        <dl class="mc-fields">
          <!-- TODO: 传承人访谈后填充以下字段 -->
          <div class="mf"><dt>姓名</dt><dd>待访谈后填充</dd></div>
          <div class="mf"><dt>刀龄</dt><dd>待访谈后填充</dd></div>
          <div class="mf"><dt>代表作</dt><dd>待访谈后填充</dd></div>
        </dl>
        <p class="mc-note">INTERVIEW PENDING · 访谈资料整理中</p>
      </div>
    </section>

    <!-- 四阶段技术路线 -->
    <section class="sec">
      <h2 class="sec-title">技术路线</h2>
      <div class="phase-list">
        <span class="phase-line" aria-hidden="true"></span>
        <div v-for="p in phases" :key="p.no" class="phase" :class="{ active: p.status === '进行中' }">
          <span class="pn">第{{ p.no }}期</span>
          <div class="pb">
            <h3 class="pt">{{ p.name }}</h3>
            <p class="pd">{{ p.desc }}</p>
            <p class="po">产出 · {{ p.out }}</p>
          </div>
          <span class="ps">{{ p.status }}</span>
        </div>
      </div>
    </section>

    <!-- 项目链接 -->
    <section class="sec">
      <h2 class="sec-title">项目链接</h2>
      <div class="link-grid">
        <a v-for="l in links" :key="l.label" class="link-card" :href="l.href" target="_blank" rel="noopener noreferrer">
          <span class="lc-label">{{ l.label }}</span>
          <span class="lc-note">{{ l.note }}</span>
        </a>
        <button class="link-card lc-action" :disabled="sheetBusy" @click="downloadSheet">
          <span class="lc-label">一页纸摘要</span>
          <span class="lc-note">{{ sheetBusy ? 'GENERATING…' : 'A4 PNG · 答辩留档物 · DOWNLOAD' }}</span>
        </button>
      </div>
    </section>

    <ProjectFooter />
  </div>
</template>

<style scoped>
.about-view { max-width: 760px; margin: 0 auto; padding: 96px 32px 64px; }

.ab-head { margin-bottom: 40px; }
.ah-title {
  font-family: var(--font-sans);
  font-size: var(--fs-display); line-height: var(--lh-display);
  font-weight: 600; letter-spacing: 0.01em; color: var(--ink);
}
.ah-sub {
  margin-top: 8px; max-width: 65ch;
  font-size: var(--fs-body); line-height: var(--lh-body); color: var(--ink-2);
}

.sec { margin-top: 48px; }
.sec-title {
  font-family: var(--font-sans); font-size: var(--fs-h2); line-height: var(--lh-h2);
  font-weight: 600; color: var(--ink);
  display: flex; align-items: center; gap: 14px; margin-bottom: 18px;
}
.sec-title::after { content: ""; flex: 1; height: 1px; background: var(--line); }

.intro { font-size: var(--fs-body); line-height: 1.9; color: var(--ink-2); }

/* 研究基座：四格统计，去框去格线，数字用等宽墨色 */
.scale-grid {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 24px;
  border-top: 1px solid var(--line); padding-top: 20px;
}
.scale-card { padding: 0; text-align: left; }
.sc-num {
  display: block; font-family: var(--font-mono); font-size: 30px; line-height: 1.2;
  color: var(--ink); font-variant-numeric: tabular-nums;
}
.sc-num i { font-style: normal; font-family: var(--font-sans); font-size: 12px; margin-left: 3px; color: var(--ink-3); }
.sc-label { display: block; margin-top: 6px; font-size: var(--fs-small); color: var(--ink-2); }
.scale-src { margin-top: 14px; font-size: 11px; color: var(--ink-3); }

/* 创新点：去框，靠细线分组 */
.innov-list { display: flex; flex-direction: column; border-top: 1px solid var(--line); }
.innov { display: flex; gap: 18px; padding: 18px 0; border-bottom: 1px solid var(--line); }
.in-no { flex: none; font-family: var(--font-mono); font-size: 14px; color: var(--ink-3); line-height: 1.7; }
.in-title { font-family: var(--font-sans); font-size: 15px; font-weight: 600; color: var(--ink); }
.in-desc { margin-top: 6px; font-size: var(--fs-small); line-height: 1.8; color: var(--ink-2); }

/* 传承人占位卡 */
.master-card { border: 1px solid var(--line); background: var(--bg-card); padding: 20px; display: grid; grid-template-columns: auto 1fr; gap: 8px 20px; align-items: center; }
.mc-avatar { width: 72px; height: 72px; display: grid; place-items: center; border: 1px solid var(--line); background: var(--bg-2); font-family: var(--font-cn); font-size: 24px; color: var(--ink-4); }
.mc-fields { display: flex; flex-direction: column; gap: 8px; }
.mf { display: flex; gap: 14px; align-items: baseline; }
.mf dt { flex: none; font-family: var(--font-cn); font-size: 13px; letter-spacing: 0.04em; color: var(--ink-2); }
.mf dd { font-family: var(--font-cn); font-size: 13px; letter-spacing: 1px; color: var(--ink-3); }
.mc-note { grid-column: 1 / -1; margin-top: 4px; border-top: 1px solid var(--line); padding-top: 10px; font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.04em; color: var(--ink-3); text-transform: uppercase; }

/* 技术路线：时间线脊线 + 细线分组（与 CompareView 期数列表同款） */
.phase-list { position: relative; display: flex; flex-direction: column; padding-left: 16px; border-top: 1px solid var(--line); }
.phase-line { position: absolute; left: 0; top: 6px; bottom: 6px; width: 1px; background: var(--line); }
.phase { display: flex; align-items: center; gap: 18px; padding: 16px 0; border-bottom: 1px solid var(--line); }
.pn { font-family: var(--font-mono); font-size: 12px; letter-spacing: 0.04em; color: var(--ink-3); flex: none; }
.phase.active .pn { color: var(--ink); }
.pb { flex: 1; }
.pt { font-family: var(--font-sans); font-size: 15px; font-weight: 500; color: var(--ink); }
.pd { margin-top: 3px; font-size: var(--fs-small); color: var(--ink-3); }
.po { margin-top: 6px; font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.04em; color: var(--ink-3); }
.ps {
  font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.08em; color: var(--ink-3);
  padding: 4px 10px; border: 1px solid var(--line); border-radius: var(--radius);
}
.phase.active .ps { color: var(--surface); background: var(--ink); border-color: var(--ink); }

/* 项目链接 */
.link-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.link-card { display: flex; flex-direction: column; gap: 6px; border: 1px solid var(--line); background: var(--bg-card); padding: 16px 18px; text-decoration: none; transition: background 0.2s var(--ease-out); }
.link-card:hover { background: var(--bg-card-h); }
.lc-label { font-family: var(--font-cn); font-size: 14px; letter-spacing: 0.04em; color: var(--ink); }
.lc-note { font-family: var(--font-mono); font-size: 9px; letter-spacing: 1.5px; color: var(--ink-3); text-transform: uppercase; }
/* 下载按钮复用链接卡观感，生成中置灰防重复点击 */
.lc-action { cursor: pointer; text-align: left; }
.lc-action:disabled { opacity: 0.55; cursor: wait; }

/* 移动端适配 */
@media (max-width: 640px) {
  .about-view { padding: 72px 14px 48px; }
  .ab-head { margin-bottom: 24px; }
  .ah-title { font-size: clamp(18px, 5.6vw, 22px); letter-spacing: 0.04em; }
  .ah-sub { font-size: clamp(10px, 3vw, 12px); letter-spacing: 1px; }

  .sec { margin-top: 32px; }
  .sec-title { font-size: clamp(15px, 4.4vw, 18px); letter-spacing: 0.04em; }
  .intro { font-size: clamp(13px, 3.6vw, 14px); }

  .master-card { grid-template-columns: 1fr; }
  .mc-avatar { width: 56px; height: 56px; font-size: 20px; }

  .scale-grid { grid-template-columns: 1fr 1fr; }
  .scale-card:nth-child(2n + 1) { border-left: none; }
  .scale-card:nth-child(n + 3) { border-top: 1px solid var(--line); }
  .sc-num { font-size: clamp(22px, 6.4vw, 30px); }

  .innov { gap: 12px; padding: 14px 14px; }

  .phase { flex-wrap: wrap; gap: 8px 12px; padding: 12px 14px; }
  .pb { flex: 1 1 100%; order: 3; }
  .pd { font-size: 11px; }

  .link-grid { grid-template-columns: 1fr; }
}
</style>
