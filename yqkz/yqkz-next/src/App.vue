<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'
import AppHeader from '@/components/layout/AppHeader.vue'
import BreadcrumbNav from '@/components/layout/BreadcrumbNav.vue'
import TextureOverlay from '@/components/layout/TextureOverlay.vue'

const route = useRoute()
const app = useAppStore()

/** 快捷键面板（demo 模式下按 ? 唤出） */
const hotkeysOpen = ref(false)
const HOTKEYS = [
  { keys: 'Ctrl + Shift + D', desc: '开关演示模式（大字号 + 预填数据）' },
  { keys: 'Ctrl + Shift + R', desc: '回到演示起点（重播刻制开场）' },
  { keys: '?', desc: '唤出 / 收起本面板' },
  { keys: '← / →', desc: '对比页拉杆微调' },
  { keys: '点击画幅', desc: '跳过刻制开场动画' },
]

function onKeydown(e: KeyboardEvent) {
  if (e.ctrlKey && e.shiftKey && e.code === 'KeyD') {
    e.preventDefault()
    app.toggleDemoMode()
    return
  }
  if (e.ctrlKey && e.shiftKey && e.code === 'KeyR') {
    // 回到演示起点：清开场标记后整页回到实验室，刻制开场重播
    e.preventDefault()
    sessionStorage.removeItem('yqkz-opening-played')
    window.location.href = import.meta.env.BASE_URL + (app.demoMode ? '?demo' : '')
    return
  }
  if (e.key === '?' && app.demoMode) {
    const t = e.target as HTMLElement | null
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA')) return
    e.preventDefault()
    hotkeysOpen.value = !hotkeysOpen.value
    return
  }
  if (e.key === 'Escape') hotkeysOpen.value = false
}

onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))

watch(() => route.name, (name) => {
  app.currentPage = (name as string) || 'lab'
  document.title = `${getPageTitle(name as string)} · 乐清细纹刻纸`
}, { immediate: true })

function getPageTitle(name: string): string {
  const map: Record<string, string> = {
    lab: '纹样语法实验室', repaint: 'AI 转绘',
    compare: '成果对比', about: '关于', hand: '掌上观纹',
  }
  return map[name] || '纹样语法实验室'
}
</script>

<template>
  <TextureOverlay />
  <!-- bare 路由（扫码落地页）不挂全站壳，进页即是内容 -->
  <AppHeader v-if="!route.meta.bare" />
  <BreadcrumbNav v-if="!route.meta.bare" />
  <main class="main-area">
    <router-view v-slot="{ Component }">
      <transition name="fade" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>
  </main>

  <!-- 快捷键面板：demo 模式下按 ? 唤出 -->
  <transition name="hk">
    <div v-if="hotkeysOpen" class="hotkeys-mask" @click.self="hotkeysOpen = false">
      <section class="hotkeys" role="dialog" aria-label="快捷键">
        <h2 class="hk-title">快捷键</h2>
        <dl class="hk-list">
          <template v-for="h in HOTKEYS" :key="h.keys">
            <dt class="hk-keys">{{ h.keys }}</dt>
            <dd class="hk-desc">{{ h.desc }}</dd>
          </template>
        </dl>
        <p class="hk-foot">ESC 或点击空白处关闭</p>
      </section>
    </div>
  </transition>
</template>

<style scoped>
.main-area {
  padding-top: 0;
  min-height: 100dvh;
  position: relative;
}

/* 快捷键面板：墨色细边框，mono 键位 */
.hotkeys-mask { position: fixed; inset: 0; z-index: 400; background: rgba(26, 24, 22, 0.35); display: grid; place-items: center; }
.hotkeys { width: min(420px, calc(100vw - 48px)); border: 1px solid var(--ink-4); background: var(--bg-card); padding: 22px 26px; box-shadow: var(--shadow-sm); }
.hk-title { font-family: var(--font-cn); font-size: 15px; letter-spacing: 4px; color: var(--ink); font-weight: 500; margin-bottom: 14px; }
.hk-list { display: grid; grid-template-columns: auto 1fr; gap: 8px 18px; align-items: baseline; }
.hk-keys { font-family: var(--font-mono); font-size: 10.5px; letter-spacing: 1px; color: var(--accent); white-space: nowrap; }
.hk-desc { font-size: 12px; letter-spacing: 1px; color: var(--ink-2); }
.hk-foot { margin-top: 14px; font-family: var(--font-mono); font-size: 9px; letter-spacing: 2px; color: var(--ink-3); text-align: right; }

.hk-enter-active, .hk-leave-active { transition: opacity 0.2s ease; }
.hk-enter-from, .hk-leave-to { opacity: 0; }
</style>
