<script setup lang="ts">
import { useAppStore } from '@/stores/app'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { CURRENT_PHASE } from '@/data/phases'

const app = useAppStore()
const { t, locale } = useI18n()
const router = useRouter()

/* 按叙事线排序：故事（为什么）→ 实验室（规矩）→ 转绘（学徒）→ 对比（出师）→ 关于 */
const navItems = [
  { page: 'story', key: 'story', path: '/story/' },
  { page: 'lab', key: 'lab', path: '/' },
  { page: 'repaint', key: 'repaint', path: '/repaint' },
  { page: 'compare', key: 'compare', path: '/compare' },
  { page: 'about', key: 'about', path: '/about' },
]

/* 全站进度锚点：与 AboutView 路线图 / ProjectFooter 同源（data/phases.ts） */
const phaseLabel = `第${CURRENT_PHASE.no}期 · ${CURRENT_PHASE.name}`

function go(path: string) {
  // 故事页是独立 HTML 叙事页（随发布包放在 /story/），不是 Vue 路由，直跳
  if (path.startsWith('/story')) {
    location.href = import.meta.env.BASE_URL + 'story/'
    return
  }
  router.push(path)
}
function toggleTheme() {
  const modes: Array<'light'|'dark'|'auto'> = ['light', 'dark', 'auto']
  const i = modes.indexOf(app.theme)
  app.setTheme(modes[(i + 1) % modes.length])
}
function cycleLocale() {
  const locales = ['zh-CN', 'en', 'ja']
  const i = locales.indexOf(locale.value)
  locale.value = locales[(i + 1) % locales.length]
  app.setLocale(locale.value)
}
</script>

<template>
  <header class="app-header">
    <div class="header-inner">
      <div class="header-logo" @click="go('/')">
        <span class="logo-cn">乐清细纹刻纸</span>
        <span class="logo-en">Fine-line Paper-cuts</span>
        <!-- 演示模式指示灯：朱砂圆点呼吸 -->
        <i v-if="app.demoMode" class="demo-dot" title="演示模式开启中 · Ctrl+Shift+D 关闭" />
      </div>
      <nav class="header-nav" aria-label="主导航">
        <button
          v-for="item in navItems"
          :key="item.page"
          class="nav-item"
          :class="{ active: app.currentPage === item.page, 'nav-story': item.page === 'story' }"
          @click="go(item.path)"
          :aria-current="app.currentPage === item.page ? 'page' : undefined"
        >
          {{ t(`nav.${item.key}`) }}
        </button>
        <div class="nav-sep" />
        <span class="nav-phase" aria-hidden="true">{{ phaseLabel }}</span>
        <button class="nav-ctrl" @click="cycleLocale" :aria-label="`Switch language, current: ${locale}`">
          {{ locale === 'zh-CN' ? '中' : locale === 'en' ? 'EN' : '日' }}
        </button>
        <button class="nav-ctrl" @click="toggleTheme" :aria-label="`Theme: ${app.theme}`">
          {{ app.theme === 'light' ? '☀' : app.theme === 'dark' ? '☽' : '◐' }}
        </button>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.app-header {
  position: fixed; top: 0; left: 0; right: 0; z-index: 100;
  display: flex; justify-content: center; padding-top: 12px;
  pointer-events: none;
}
.header-inner {
  pointer-events: auto;
  display: flex; align-items: center; justify-content: space-between;
  width: max-content; max-width: calc(100vw - 32px);
  padding: 6px 6px 6px 20px;
  background: var(--header-bg);
  border: 1px solid var(--header-br);
  border-radius: 2px;
  box-shadow: var(--shadow-sm);
}
.header-logo {
  display: flex; align-items: baseline; gap: 10px; cursor: pointer;
  white-space: nowrap;
}
.logo-cn {
  font-family: var(--font-cn);
  font-size: 16px; font-weight: 700; color: var(--ink);
  letter-spacing: 3px; line-height: 1;
}
.logo-en {
  font-family: var(--font-en);
  font-size: 11px; font-style: italic; color: var(--ink-3);
  letter-spacing: 1px; line-height: 1;
}
.demo-dot {
  width: 7px; height: 7px; border-radius: 50%;
  background: var(--red); align-self: center;
  animation: demo-breathe 1.6s ease-in-out infinite;
}
@keyframes demo-breathe {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.35; }
}
@media (prefers-reduced-motion: reduce) {
  .demo-dot { animation: none; }
}
.header-nav {
  display: flex; align-items: center; gap: 2px;
}
.nav-item {
  padding: 8px 14px; border-radius: 2px;
  font-family: var(--font-ui);
  font-size: 13px; color: var(--ink-2); letter-spacing: 0.5px;
  transition: all 0.2s var(--ease-out);
  white-space: nowrap;
}
/* 故事是阅读线入口，字重稍作区分（最克制的层级手段） */
.nav-story { font-weight: 600; }
.nav-item:hover { color: var(--ink); background: var(--hover-dim); }
.nav-item.active {
  color: var(--bg); background: var(--ink); font-weight: 500;
}
.nav-sep { width: 1px; height: 20px; background: var(--sep); margin: 0 4px; }
.nav-phase {
  font-family: var(--font-mono); font-size: 10px; letter-spacing: 1px;
  color: var(--accent); white-space: nowrap; padding: 0 6px;
}
.nav-ctrl {
  width: 32px; height: 32px; border-radius: 2px;
  display: flex; align-items: center; justify-content: center;
  font-size: 13px; color: var(--ink-2);
  transition: all 0.2s var(--ease-out);
}
.nav-ctrl:hover { background: var(--hover-dim); color: var(--ink); }

@media (max-width: 768px) {
  .header-inner { padding: 4px 4px 4px 14px; }
  .logo-en { display: none; }
  .nav-item { padding: 6px 10px; font-size: 11px; }
  .nav-sep { margin: 0 1px; }
  .nav-phase { display: none; }
  .nav-ctrl { width: 28px; height: 28px; font-size: 11px; }
}
</style>
