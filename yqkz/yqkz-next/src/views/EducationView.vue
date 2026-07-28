<script setup lang="ts">
import { onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import gsap from 'gsap'

const { t } = useI18n()

const cards = [
  { id: 'origin', icon: '源', key: 'origin' },
  { id: 'region', icon: '域', key: 'region' },
  { id: 'craft', icon: '艺', key: 'craft' },
  { id: 'pattern', icon: '纹', key: 'pattern' },
  { id: 'heritage', icon: '承', key: 'heritage' },
]

const timelineNodes = [
  { era: '南宋', desc: '细纹刻纸起源，龙船灯装饰需求催生' },
  { era: '明代', desc: '技艺成熟，乐清刻纸行销浙南' },
  { era: '清代', desc: '鼎盛时期，纹样种类大幅扩展' },
  { era: '1950s', desc: '新中国成立后，传承人整理保护' },
  { era: '2006', desc: '列入首批国家级非物质文化遗产' },
  { era: '今日', desc: '数字化保护与创新传承并行' },
]

onMounted(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  const tl = gsap.timeline({ defaults: { ease: 'power2.out' } })
  tl.fromTo('.edu-title', { autoAlpha: 0, y: 16 }, { autoAlpha: 1, y: 0, duration: 0.5 })
    .fromTo('.edu-card', { autoAlpha: 0, y: 24 }, { autoAlpha: 1, y: 0, stagger: 0.08, duration: 0.55 }, '-=0.2')
    .fromTo('.timeline-dot', { autoAlpha: 0, scale: 0 }, { autoAlpha: 1, scale: 1, stagger: 0.1, duration: 0.4 }, '-=0.1')
})
</script>

<template>
  <div class="page-edu">
    <div class="edu-content">
      <h2 class="edu-title">{{ t('education.title') }}</h2>
      <div class="edu-cards">
        <div v-for="card in cards" :key="card.id" class="edu-card">
          <span class="card-icon">{{ card.icon }}</span>
          <h3>{{ t(`education.${card.key}`) }}</h3>
          <div class="card-bar" />
        </div>
      </div>
      <div class="edu-timeline">
        <h3>{{ t('education.timeline') }}</h3>
        <div class="timeline-line">
          <div v-for="(node, i) in timelineNodes" :key="i" class="timeline-node">
            <span class="timeline-dot" />
            <span class="node-era">{{ node.era }}</span>
            <span class="node-desc">{{ node.desc }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page-edu { height: 100%; overflow-y: auto; background: var(--bg); }
.edu-content { max-width: 960px; margin: 0 auto; padding: 72px 24px; }
.edu-title { font-family: var(--font-cn); font-size: calc(28px * var(--text-scale, 1)); color: var(--ink); letter-spacing: 4px; text-align: center; margin-bottom: 48px; }
.edu-cards { display: grid; grid-template-columns: repeat(5, 1fr); gap: 16px; margin-bottom: 56px; }
.edu-card { background: var(--bg-card); border: 1px solid var(--sep); border-radius: 8px; padding: 28px 16px; text-align: center; transition: all 0.25s var(--ease-out); }
.edu-card:hover { border-color: var(--accent); transform: translateY(-2px); }
.card-icon { font-family: var(--font-cn); font-size: 28px; color: var(--accent); display: block; margin-bottom: 12px; }
.edu-card h3 { font-family: var(--font-cn); font-size: calc(15px * var(--text-scale, 1)); color: var(--ink); letter-spacing: 2px; }
.card-bar { width: 32px; height: 2px; background: var(--accent); margin: 12px auto 0; border-radius: 1px; transition: width 0.3s var(--ease-out); }
.edu-card:hover .card-bar { width: 60%; }
.edu-timeline { text-align: center; }
.edu-timeline h3 { font-family: var(--font-cn); font-size: calc(18px * var(--text-scale, 1)); color: var(--ink); letter-spacing: 2px; margin-bottom: 32px; }
.timeline-line { display: flex; align-items: flex-start; justify-content: center; gap: 0; position: relative; padding: 0 20px; }
.timeline-line::before {
  content: ''; position: absolute; top: 8px; left: 10%; right: 10%; height: 1px; background: var(--sep);
}
.timeline-node { display: flex; flex-direction: column; align-items: center; gap: 8px; flex: 1; z-index: 1; }
.timeline-dot { width: 10px; height: 10px; border-radius: 50%; background: var(--accent); border: 2px solid var(--bg); }
.node-era { font-family: var(--font-ui); font-size: 11px; color: var(--accent); font-weight: 500; }
.node-desc { font-family: var(--font-cn); font-size: 11px; color: var(--ink-3); line-height: 1.5; max-width: 100px; }

@media (max-width: 900px) {
  .edu-cards { grid-template-columns: repeat(3, 1fr); }
  .timeline-line { flex-wrap: wrap; gap: 20px; }
  .timeline-line::before { display: none; }
}
@media (max-width: 600px) {
  .edu-cards { grid-template-columns: repeat(2, 1fr); }
}
</style>
