<script setup lang="ts">
/* 语法三步法引导（Linear 快捷键提示风格）：首次进实验室右下角浮出，
   墨色细边框 + mono 编号，三步做完自动消失 */
import { onMounted, ref, watch } from 'vue'
import { useLabStore } from '@/stores/lab'

const GUIDE_KEY = 'yqkz-guide-done'
const lab = useLabStore()

const visible = ref(false)
const step = ref(0)
const leaving = ref(false)

const STEPS = [
  { no: '01', label: '选单元', hint: '左侧纹样库里挑一个' },
  { no: '02', label: '标圈层', hint: '点外框 / 中圈 / 主体切换' },
  { no: '03', label: '看评判', hint: '右侧传承人评语落章' },
]

onMounted(() => {
  if (!localStorage.getItem(GUIDE_KEY)) visible.value = true
})

function finish() {
  if (leaving.value) return
  leaving.value = true
  localStorage.setItem(GUIDE_KEY, '1')
  window.setTimeout(() => (visible.value = false), 400)
}

/* 步骤侦测：选单元 → verdictGen 变化；标圈层 → activeSlot 变化；再动一步 → 完成 */
watch(
  () => lab.verdictGen,
  () => {
    if (!visible.value) return
    if (step.value === 0) step.value = 1
    else if (step.value === 2) finish()
  },
)
watch(
  () => lab.activeSlot,
  () => {
    if (!visible.value) return
    if (step.value === 1) step.value = 2
  },
)
</script>

<template>
  <transition name="guide">
    <aside v-if="visible" class="guide-steps" :class="{ leaving }" aria-label="语法三步法引导">
      <header class="gs-head">
        <span class="gs-title">三步上手</span>
        <button class="gs-close" aria-label="关闭引导" @click="finish">✕</button>
      </header>
      <ol class="gs-list">
        <li
          v-for="(s, i) in STEPS" :key="s.no"
          class="gs-item" :class="{ now: i === step, done: i < step }"
        >
          <b class="gn">{{ i < step ? '✓' : s.no }}</b>
          <span class="gl">{{ s.label }}</span>
          <span class="gh">{{ s.hint }}</span>
        </li>
      </ol>
    </aside>
  </transition>
</template>

<style scoped>
.guide-steps {
  position: fixed; right: 20px; bottom: 20px; z-index: 200;
  width: 240px; padding: 16px 18px;
  border: 1px solid var(--line); border-radius: var(--radius);
  background: var(--surface);
  box-shadow: var(--shadow);
}
.gs-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }
.gs-title { font-family: var(--font-sans); font-size: 13px; font-weight: 600; color: var(--ink); }
.gs-close { font-size: 11px; color: var(--ink-3); padding: 2px 4px; }
.gs-close:hover { color: var(--ink); }

.gs-list { list-style: none; display: flex; flex-direction: column; gap: 10px; }
.gs-item { display: flex; align-items: baseline; gap: 8px; opacity: 0.45; transition: opacity 0.25s var(--ease-out); }
.gs-item.now { opacity: 1; }
.gs-item.done { opacity: 0.7; }
.gn {
  flex: none; width: 20px; font-family: var(--font-mono); font-size: 10px;
  font-weight: 500; color: var(--ink-3); letter-spacing: 0.04em;
}
/* 当前步与完成步用墨色，不再用彩色 */
.gs-item.now .gn { color: var(--ink); }
.gs-item.done .gn { color: var(--ink-2); }
.gl { font-family: var(--font-sans); font-size: 13px; color: var(--ink); }
.gs-item.now .gl { border-bottom: 1px solid var(--ink); padding-bottom: 1px; }
.gh { font-size: 11px; color: var(--ink-3); }

.guide-enter-active { transition: all 0.4s var(--ease-out); }
.guide-leave-active { transition: all 0.35s ease-in; }
.guide-enter-from, .guide-leave-to { opacity: 0; transform: translateY(14px); }

@media (max-width: 640px) {
  .guide-steps { right: 12px; bottom: 12px; width: 210px; }
}
</style>
