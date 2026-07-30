<script setup lang="ts">
import { useAppStore } from '@/stores/app'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'

const app = useAppStore()
const router = useRouter()
const { t } = useI18n()

const pages = ['home', 'gallery', 'editor', 'education', 'patterns', 'about']

function go(page: string) {
  const path = page === 'home' ? '/' : `/${page}`
  router.push(path)
}
</script>

<template>
  <nav class="breadcrumb" aria-label="面包屑导航">
    <button
      v-for="page in pages" :key="page"
      class="breadcrumb-dot"
      :class="{ active: app.currentPage === page }"
      :data-label="t(`nav.${page}`)"
      @click="go(page)"
      :aria-label="`跳转到${t(`nav.${page}`)}`"
      :aria-current="app.currentPage === page ? 'page' : undefined"
    />
  </nav>
</template>

<style scoped>
.breadcrumb {
  position: fixed; right: 16px; top: 50%; transform: translateY(-50%);
  display: flex; flex-direction: column; gap: 12px; z-index: 90;
}
.breadcrumb-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--ink-4); border: 1px solid transparent;
  cursor: pointer; transition: all 0.3s var(--ease-out);
  position: relative;
}
.breadcrumb-dot:hover { background: var(--accent); transform: scale(1.3); }
.breadcrumb-dot.active { background: var(--accent-d); transform: scale(1.5); }
.breadcrumb-dot::after {
  content: attr(data-label);
  position: absolute; right: 16px; top: 50%; transform: translateY(-50%);
  font-family: var(--font-ui); font-size: 11px; color: var(--ink-2);
  white-space: nowrap; opacity: 0; transition: opacity 0.2s;
  pointer-events: none;
}
.breadcrumb-dot:hover::after { opacity: 1; }
</style>
