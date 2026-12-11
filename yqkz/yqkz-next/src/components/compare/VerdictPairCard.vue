<script setup lang="ts">
/* 合规 vs 违规并排卡：判定标记只用朱砂 var(--red)，进视口落章 */
import { ref } from 'vue'
import type { VerdictPair } from '@/types/work'
import SealStamp from '@/components/shared/SealStamp.vue'
import { useInView } from '@/composables/useInView'

const props = defineProps<{ pair: VerdictPair }>()

const root = ref<HTMLElement | null>(null)
const inView = useInView(root)

const levelMeta: Record<VerdictPair['level'], { tag: string; mark: string }> = {
  classic: { tag: '传统', mark: '正' },
  rare: { tag: '少见', mark: '偏' },
  avoid: { tag: '忌用', mark: '忌' },
}
</script>

<template>
  <article ref="root" class="verdict-pair" :class="{ 'in-view': inView }">
    <header class="vp-head">
      <h3 class="vp-title">{{ props.pair.title }}</h3>
      <span class="vp-level">
        <SealStamp v-if="inView" :level="props.pair.level" :mark="levelMeta[props.pair.level].mark" :delay="200" />
        {{ levelMeta[props.pair.level].tag }}
      </span>
    </header>

    <div class="vp-body">
      <figure class="side ok">
        <div class="art" v-html="props.pair.compliantSvg" />
        <figcaption class="cap"><i class="mk">✓</i>合规排法</figcaption>
      </figure>
      <figure class="side bad">
        <div class="art">
          <div class="vio-art" v-html="props.pair.violationSvg" />
          <!-- 违例圈注缩略：朱砂笔顺圈出问题区，与实验室圈注同一套笔迹语言 -->
          <svg v-if="props.pair.level === 'avoid'" class="vio-mini" viewBox="0 0 200 200" aria-hidden="true">
            <circle cx="100" cy="100" r="58" pathLength="100" transform="rotate(-80 100 100)" />
          </svg>
        </div>
        <figcaption class="cap"><i class="mk">✕</i>{{ props.pair.level === 'rare' ? '少见排法' : '违规排法' }}</figcaption>
      </figure>
    </div>

    <blockquote class="vp-quote">
      <p class="qt">「{{ props.pair.quote }}」</p>
      <cite class="qs">{{ props.pair.quoteSource }}</cite>
    </blockquote>
  </article>
</template>

<style scoped>
.verdict-pair { border: 1px solid var(--line); background: var(--bg-card); padding: 18px; }

.vp-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }
.vp-title { font-family: var(--font-cn); font-size: 15px; letter-spacing: 0.04em; color: var(--ink); font-weight: 500; }
/* 判定层专用朱砂 */
.vp-level { display: flex; align-items: center; gap: 6px; min-height: 26px; font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.04em; color: var(--red); }

.vp-body { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.side { margin: 0; }
.art { aspect-ratio: 1 / 1; background: var(--bg); position: relative; }
.art :deep(svg) { display: block; width: 100%; height: 100%; }
.side.ok .art { border: 1px solid var(--ink); }
.side.bad .art { border: 1px solid var(--red); transform: rotate(-0.6deg); background: var(--red-tint); }
.vio-art { position: absolute; inset: 0; }

/* 违例圈注缩略：进视口后朱砂笔顺画圈 */
.vio-mini { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }
.vio-mini circle { fill: none; stroke: var(--red); stroke-width: 2; stroke-linecap: round; stroke-dasharray: 100; stroke-dashoffset: 100; opacity: 0; }
.in-view .vio-mini circle { opacity: 0.8; }
@media (prefers-reduced-motion: no-preference) {
  .in-view .vio-mini circle { animation: vio-mini-draw 0.6s var(--ease-out) 0.55s both; }
}
@keyframes vio-mini-draw {
  from { stroke-dashoffset: 100; opacity: 0.9; }
  to { stroke-dashoffset: 0; opacity: 0.8; }
}
@media (prefers-reduced-motion: reduce) {
  .in-view .vio-mini circle { stroke-dashoffset: 0; }
}

.cap { margin-top: 8px; display: flex; align-items: center; gap: 6px; font-family: var(--font-cn); font-size: 12px; letter-spacing: 0.04em; color: var(--ink-2); }
.mk { font-style: normal; color: var(--red); }

.vp-quote { margin: 16px 0 0; border-top: 1px solid var(--line); padding-top: 12px; }
.qt { font-family: var(--font-cn); font-size: 13px; line-height: 1.9; letter-spacing: 1px; color: var(--ink); }
.qs { display: block; margin-top: 6px; font-family: var(--font-mono); font-style: normal; font-size: 9.5px; letter-spacing: 1.5px; color: var(--ink-3); }

/* 移动端：合规/违规并排改纵排 */
@media (max-width: 640px) {
  .verdict-pair { padding: 14px; }
  .vp-title { font-size: clamp(13px, 3.8vw, 15px); letter-spacing: 0.04em; }
  .vp-body { grid-template-columns: 1fr; gap: 14px; }
  .qt { font-size: clamp(12px, 3.4vw, 13px); }
}
</style>
