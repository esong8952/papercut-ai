<script setup lang="ts">
import { onMounted } from 'vue'
import { useLabStore } from '@/stores/lab'
import UnitLibrary from '@/components/lab/UnitLibrary.vue'
import PatternPreview from '@/components/lab/PatternPreview.vue'
import StatsBar from '@/components/lab/StatsBar.vue'
import GrammarPanel from '@/components/lab/GrammarPanel.vue'
import SampleDrawer from '@/components/lab/SampleDrawer.vue'
import DesktopHint from '@/components/shared/DesktopHint.vue'
import GuideSteps from '@/components/shared/GuideSteps.vue'

const lab = useLabStore()

onMounted(() => {
  void lab.hydrate()
})
</script>

<template>
  <div class="lab-view">
    <DesktopHint />
    <header class="lab-head">
      <h1 class="lh-title">纹样语法实验室</h1>
      <p class="lh-sub">CH.2 · 刀在规矩里 · PATTERN GRAMMAR LAB · 拆解乐清细纹刻纸的构图规则，把老艺人的手上功夫写成可传承的语法</p>
    </header>

    <div class="lab-grid">
      <UnitLibrary />
      <div class="lab-center">
        <PatternPreview />
        <StatsBar />
      </div>
      <GrammarPanel />
    </div>

    <SampleDrawer />
    <GuideSteps />
  </div>
</template>

<style scoped>
.lab-view { max-width: 1280px; margin: 0 auto; padding: 36px 24px 64px; }

.lab-head { text-align: center; margin-bottom: 32px; }
.lh-title { font-family: var(--font-cn); font-size: clamp(22px, 3.2vw, 30px); letter-spacing: 10px; color: var(--ink); font-weight: 500; }
.lh-sub { margin-top: 10px; font-size: 12px; letter-spacing: 2px; color: var(--ink-3); }

.lab-grid {
  display: grid;
  grid-template-columns: 300px minmax(0, 1fr) 300px;
  gap: 20px;
  align-items: start;
}
.lab-center { display: flex; flex-direction: column; align-items: center; }

@media (max-width: 1080px) {
  .lab-grid { grid-template-columns: 1fr 1fr; }
  .lab-center { order: -1; grid-column: 1 / -1; }
}
@media (max-width: 640px) {
  .lab-grid { grid-template-columns: 1fr; }
}
</style>
