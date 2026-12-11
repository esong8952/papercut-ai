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
      <p class="lh-sub">拆解乐清细纹刻纸的构图规则，把老艺人的手上功夫写成可传承的语法</p>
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

.lab-view { max-width: 1440px; margin: 0 auto; padding: 96px 32px 64px; }

.lab-head { margin-bottom: 40px; }
.lh-title {
  font-family: var(--font-sans);
  font-size: var(--fs-display); line-height: var(--lh-display);
  font-weight: 600; letter-spacing: 0.01em; color: var(--ink);
}
.lh-sub {
  margin-top: 8px; max-width: 65ch;
  font-size: var(--fs-body); line-height: var(--lh-body); color: var(--ink-2);
}

.lab-grid {
  display: grid;
  grid-template-columns: 280px minmax(0, 1fr) 320px;
  gap: 48px;
  align-items: start;
}
.lab-center { display: flex; flex-direction: column; align-items: center; }

@media (max-width: 1080px) {
  .lab-view { padding: 88px 24px 48px; }
  .lab-grid { grid-template-columns: 1fr 1fr; gap: 32px; }
  .lab-center { order: -1; grid-column: 1 / -1; }
}
@media (max-width: 640px) {
  .lab-view { padding: 72px 16px 40px; }
  .lab-grid { grid-template-columns: 1fr; gap: 32px; }
}
</style>
