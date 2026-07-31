<script setup lang="ts">
/* 关于页：项目简介 + 传承人 + 四阶段技术路线 + 项目链接（移动端扫码浏览落地页） */

import { onBeforeUnmount, onMounted, ref } from 'vue'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { PROJECT_URL } from '@/core/project-links'

/* 四阶段与 CompareView 期数保持一致 */
const phases = [
  { no: '一', name: '语法采集', desc: '纹样单元库 + 传承人访谈校对规则表', status: '进行中' },
  { no: '二', name: '数据构建', desc: '语法标注样本集 → LoRA 训练数据', status: '待开始' },
  { no: '三', name: '模型训练', desc: 'kohya_ss 训练 · 触发词 yueqing_xwkz', status: '待开始' },
  { no: '四', name: '效果对比', desc: '通用模型 vs 语法约束模型 拉杆对比', status: '待开始' },
]

/* 项目链接：地址统一取自 PROJECT_URL，部署 / 开源后只改那一处 */
const links = [
  { label: '开源仓库', note: 'GITHUB · 即将开源 · OPENING SOON', href: PROJECT_URL },
  { label: '联系我们', note: 'CONTACT · 即将开放 · OPENING SOON', href: PROJECT_URL },
]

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
      <p class="ah-sub">ABOUT · AI 语义操作视角下乐清细纹刻纸数字化保护与活化设计</p>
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
      </div>
    </section>
  </div>
</template>

<style scoped>
.about-view { max-width: 720px; margin: 0 auto; padding: 36px 24px 64px; }

.ab-head { text-align: center; margin-bottom: 36px; }
.ah-title { font-family: var(--font-cn); font-size: clamp(22px, 3.2vw, 30px); letter-spacing: 10px; color: var(--ink); font-weight: 500; }
.ah-sub { margin-top: 10px; font-size: 12px; letter-spacing: 2px; color: var(--ink-3); }

.sec { margin-top: 40px; }
.sec-title { font-family: var(--font-cn); font-size: 18px; letter-spacing: 6px; color: var(--ink); font-weight: 500; display: flex; align-items: center; gap: 14px; margin-bottom: 18px; }
.sec-title::after { content: ""; flex: 1; height: 1px; background: var(--ink-4); }

.intro { font-family: var(--font-cn); font-size: 14px; line-height: 2.1; letter-spacing: 1px; color: var(--ink-2); text-align: justify; }

/* 传承人占位卡 */
.master-card { border: 1px solid var(--ink-4); background: var(--bg-card); padding: 20px; display: grid; grid-template-columns: auto 1fr; gap: 8px 20px; align-items: center; }
.mc-avatar { width: 72px; height: 72px; display: grid; place-items: center; border: 1px solid var(--ink-4); background: var(--bg-2); font-family: var(--font-cn); font-size: 24px; color: var(--ink-4); }
.mc-fields { display: flex; flex-direction: column; gap: 8px; }
.mf { display: flex; gap: 14px; align-items: baseline; }
.mf dt { flex: none; font-family: var(--font-cn); font-size: 13px; letter-spacing: 3px; color: var(--ink-2); }
.mf dd { font-family: var(--font-cn); font-size: 13px; letter-spacing: 1px; color: var(--ink-3); }
.mc-note { grid-column: 1 / -1; margin-top: 4px; border-top: 1px solid var(--ink-4); padding-top: 10px; font-family: var(--font-mono); font-size: 9px; letter-spacing: 2px; color: var(--ink-3); text-transform: uppercase; }

/* 技术路线（与 CompareView 期数进度条同款） */
.phase-list { position: relative; display: flex; flex-direction: column; gap: 10px; padding-left: 16px; }
.phase-line { position: absolute; left: 0; top: 6px; bottom: 6px; width: 1px; background: var(--ink-2); }
.phase { display: flex; align-items: center; gap: 18px; border: 1px solid var(--ink-4); background: var(--bg-card); padding: 16px 20px; }
.phase.active { border-color: var(--red); }
.pn { font-family: var(--font-cn); font-size: 14px; letter-spacing: 2px; color: var(--ink-2); flex: none; }
.phase.active .pn { color: var(--red); }
.pb { flex: 1; }
.pt { font-family: var(--font-cn); font-size: 15px; letter-spacing: 3px; color: var(--ink); }
.pd { margin-top: 3px; font-size: 12px; letter-spacing: 1px; color: var(--ink-3); }
.ps { font-family: var(--font-mono); font-size: 10px; letter-spacing: 2px; color: var(--ink-3); border: 1px solid var(--ink-4); padding: 4px 10px; }
.phase.active .ps { color: var(--red); border-color: var(--red); background: var(--red-tint); }

/* 项目链接 */
.link-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.link-card { display: flex; flex-direction: column; gap: 6px; border: 1px solid var(--ink-4); background: var(--bg-card); padding: 16px 18px; text-decoration: none; transition: background 0.2s var(--ease-out); }
.link-card:hover { background: var(--bg-card-h); }
.lc-label { font-family: var(--font-cn); font-size: 14px; letter-spacing: 3px; color: var(--ink); }
.lc-note { font-family: var(--font-mono); font-size: 9px; letter-spacing: 1.5px; color: var(--ink-3); text-transform: uppercase; }

/* 移动端适配 */
@media (max-width: 640px) {
  .about-view { padding: 24px 14px 48px; }
  .ab-head { margin-bottom: 24px; }
  .ah-title { font-size: clamp(18px, 5.6vw, 22px); letter-spacing: 6px; }
  .ah-sub { font-size: clamp(10px, 3vw, 12px); letter-spacing: 1px; }

  .sec { margin-top: 32px; }
  .sec-title { font-size: clamp(15px, 4.4vw, 18px); letter-spacing: 4px; }
  .intro { font-size: clamp(13px, 3.6vw, 14px); }

  .master-card { grid-template-columns: 1fr; }
  .mc-avatar { width: 56px; height: 56px; font-size: 20px; }

  .phase { flex-wrap: wrap; gap: 8px 12px; padding: 12px 14px; }
  .pb { flex: 1 1 100%; order: 3; }
  .pd { font-size: 11px; }

  .link-grid { grid-template-columns: 1fr; }
}
</style>
