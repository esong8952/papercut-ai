<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import gsap from 'gsap'
import ParticleSystem from './ParticleSystem.vue'
import CornerDecorations from './CornerDecorations.vue'

const { t } = useI18n()
const router = useRouter()
const tl = ref<gsap.core.Timeline>()

onMounted(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  tl.value = gsap.timeline({ defaults: { ease: 'power2.out' } })
  tl.value
    .fromTo('.home-eyebrow', { autoAlpha: 0, y: 12 }, { autoAlpha: 1, y: 0, duration: 0.6 })
    .fromTo('.home-title', { autoAlpha: 0, filter: 'blur(8px)', letterSpacing: '-4px' }, { autoAlpha: 1, filter: 'blur(0px)', letterSpacing: '8px', duration: 1.2 }, '-=0.3')
    .fromTo('.home-subtitle', { autoAlpha: 0, y: 8 }, { autoAlpha: 1, y: 0, duration: 0.6 }, '-=0.5')
    .fromTo('.home-desc', { autoAlpha: 0, y: 12 }, { autoAlpha: 1, y: 0, duration: 0.7 }, '-=0.2')
    .fromTo('.home-ctas', { autoAlpha: 0, y: 16 }, { autoAlpha: 1, y: 0, duration: 0.7 }, '-=0.3')
    .fromTo('.corner-deco', { autoAlpha: 0, scale: 0.9 }, { autoAlpha: 1, scale: 1, duration: 1 })
})

function go(path: string) { router.push(path) }
</script>

<template>
  <div class="page-home">
    <ParticleSystem />
    <div class="corner-deco"><CornerDecorations /></div>

    <div class="home-content">
      <p class="home-eyebrow">{{ t('home.eyebrow') }}</p>
      <h1 class="home-title">{{ t('home.title') }}</h1>
      <p class="home-subtitle">{{ t('home.subtitle') }}</p>
      <p class="home-desc">{{ t('home.desc') }}</p>
      <div class="home-ctas">
        <button class="cta primary" @click="go('/gallery')">{{ t('home.ctaExplore') }}<span class="arrow">→</span></button>
        <button class="cta secondary" @click="go('/education')">{{ t('home.ctaLearn') }}</button>
        <button class="cta secondary" @click="go('/editor')">{{ t('home.ctaCreate') }}</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page-home {
  height: 100%; display: flex; align-items: center; justify-content: center;
  background: radial-gradient(ellipse at center, var(--bg-2) 0%, var(--bg) 70%);
  position: relative; overflow: hidden;
}
.home-content {
  text-align: center; position: relative; z-index: 2; max-width: 640px; padding: 0 24px;
}
.home-eyebrow {
  font-family: var(--font-en); font-style: italic; font-size: 14px;
  color: var(--ink-3); letter-spacing: 2px; margin-bottom: 16px;
}
.home-title {
  font-family: var(--font-cn); font-size: calc(48px * var(--text-scale, 1));
  font-weight: 700; color: var(--ink); letter-spacing: 8px;
  line-height: 1.2;
}
.home-subtitle {
  font-family: var(--font-en); font-style: italic; font-size: calc(15px * var(--text-scale, 1));
  color: var(--ink-2); letter-spacing: 3px; margin-top: 12px;
}
.home-desc {
  font-family: var(--font-cn); font-size: calc(14px * var(--text-scale, 1));
  color: var(--ink-3); letter-spacing: 1px; line-height: 2;
  margin-top: 28px; max-width: 480px; margin-left: auto; margin-right: auto;
}
.home-ctas {
  margin-top: 40px; display: flex; gap: 12px; justify-content: center; flex-wrap: wrap;
}
.cta {
  padding: 14px 32px; border-radius: 999px;
  font-family: var(--font-ui); font-size: 14px; letter-spacing: 1px;
  transition: all 0.35s var(--ease-out);
}
.cta.primary {
  background: var(--ink); color: var(--bg);
  display: flex; align-items: center; gap: 8px;
}
.cta.primary:hover { background: var(--accent); transform: scale(1.02); }
.cta.primary:active { transform: scale(0.98); }
.cta.primary .arrow {
  display: inline-flex; align-items: center; justify-content: center;
  width: 24px; height: 24px; border-radius: 50%;
  background: rgba(255,255,255,0.12);
  transition: transform 0.3s var(--ease-out);
}
.cta.primary:hover .arrow { transform: translateX(3px); }
.cta.secondary {
  background: transparent; color: var(--ink-2);
  border: 1px solid var(--sep);
}
.cta.secondary:hover { border-color: var(--accent); color: var(--accent); }

@media (max-width: 768px) {
  .home-title { font-size: calc(32px * var(--text-scale, 1)); letter-spacing: 4px; }
  .home-ctas { flex-direction: column; align-items: center; }
}
</style>
