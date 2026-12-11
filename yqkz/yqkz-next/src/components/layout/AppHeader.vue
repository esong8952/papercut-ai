<script setup lang="ts">
import { useAppStore } from '@/stores/app'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'

const app = useAppStore()
const { t, locale } = useI18n()
const router = useRouter()

const navItems = [
  { page: 'lab', key: 'lab', path: '/lab' },
  { page: 'repaint', key: 'repaint', path: '/repaint' },
  { page: 'compare', key: 'compare', path: '/compare' },
  { page: 'story', key: 'story', path: '/story/' },
  { page: 'about', key: 'about', path: '/about' },
]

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
const themeLabel = () => (app.theme === 'light' ? '浅' : app.theme === 'dark' ? '深' : '自动')
</script>

<template>
  <header class="app-header">
    <div class="header-inner">
      <button class="brand" @click="go('/')" aria-label="回到纹样语法实验室">
        <span class="brand-cn">乐清细纹刻纸</span>
        <span class="brand-en">Fine-line Paper-cuts</span>
        <!-- 演示模式指示灯：朱砂圆点呼吸 -->
        <i v-if="app.demoMode" class="demo-dot" title="演示模式开启中 · Ctrl+Shift+D 关闭" />
      </button>

      <nav class="header-nav" aria-label="主导航">
        <button
          v-for="item in navItems"
          :key="item.page"
          class="nav-item"
          :class="{ active: app.currentPage === item.page }"
          @click="go(item.path)"
          :aria-current="app.currentPage === item.page ? 'page' : undefined"
        >
          {{ t(`nav.${item.key}`) }}
        </button>
      </nav>

      <div class="header-tools">
        <button class="tool" @click="cycleLocale" :aria-label="`Switch language, current: ${locale}`">
          {{ locale === 'zh-CN' ? '中' : locale === 'en' ? 'EN' : '日' }}
        </button>
        <button class="tool" @click="toggleTheme" :aria-label="`Theme: ${app.theme}`">
          {{ themeLabel() }}
        </button>
      </div>
    </div>
  </header>
</template>

<style scoped>
/* 冷调展陈：整条通栏、细底线、当前页用墨色下划线标识，不用悬浮胶囊 */
.app-header {
  position: fixed; top: 0; left: 0; right: 0; z-index: 100;
  height: 64px;
  background: var(--header-bg);
  border-bottom: 1px solid var(--header-br);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
}
.header-inner {
  max-width: 1440px; height: 100%; margin: 0 auto;
  padding: 0 var(--sp-6);
  display: flex; align-items: center; gap: 40px;
}
.brand {
  display: flex; align-items: baseline; gap: 10px;
  white-space: nowrap; text-align: left;
}
.brand-cn {
  font-family: var(--font-sans);
  font-size: 15px; font-weight: 600; color: var(--ink);
  letter-spacing: 0.02em; line-height: 1;
}
.brand-en {
  font-family: var(--font-mono);
  font-size: 10.5px; color: var(--ink-3);
  letter-spacing: 0.12em; text-transform: uppercase; line-height: 1;
}
.demo-dot {
  width: 6px; height: 6px; border-radius: 50%;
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

.header-nav { display: flex; align-items: center; gap: 2px; }
.nav-item {
  position: relative;
  padding: 8px 12px;
  border-radius: var(--radius);
  font-family: var(--font-sans);
  font-size: 14px; color: var(--ink-2); line-height: 1;
  white-space: nowrap;
  transition: color 0.2s var(--ease-out), background-color 0.2s var(--ease-out);
}
.nav-item:hover { color: var(--ink); background: var(--bg-2); }
.nav-item.active { color: var(--ink); font-weight: 600; }
.nav-item.active::after {
  content: "";
  position: absolute; left: 12px; right: 12px; bottom: -1px;
  height: 2px; background: var(--ink);
}

.header-tools { margin-left: auto; display: flex; align-items: center; gap: 8px; }
.tool {
  height: 30px; min-width: 30px; padding: 0 10px;
  display: inline-flex; align-items: center; justify-content: center;
  border: 1px solid var(--line); border-radius: var(--radius);
  font-family: var(--font-sans); font-size: 12px; color: var(--ink-2); line-height: 1;
  transition: color 0.2s var(--ease-out), border-color 0.2s var(--ease-out), background-color 0.2s var(--ease-out);
}
.tool:hover { color: var(--ink); border-color: var(--ink-4); background: var(--surface); }

@media (max-width: 768px) {
  .app-header { height: 56px; }
  .header-inner { padding: 0 var(--sp-4); gap: 16px; }
  .brand-en { display: none; }
  .nav-item { padding: 6px 8px; font-size: 13px; }
  .nav-item.active::after { left: 8px; right: 8px; }
  .tool { height: 28px; min-width: 28px; padding: 0 8px; font-size: 11px; }
}
</style>
