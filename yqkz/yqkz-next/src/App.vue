<script setup lang="ts">
import { watch } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'
import AppHeader from '@/components/layout/AppHeader.vue'
import BreadcrumbNav from '@/components/layout/BreadcrumbNav.vue'
import TextureOverlay from '@/components/layout/TextureOverlay.vue'

const route = useRoute()
const app = useAppStore()

watch(() => route.name, (name) => {
  app.currentPage = (name as string) || 'lab'
  document.title = `${getPageTitle(name as string)} · 乐清细纹刻纸`
}, { immediate: true })

function getPageTitle(name: string): string {
  const map: Record<string, string> = {
    lab: '纹样语法实验室', repaint: 'AI 转绘',
    compare: '成果对比', about: '关于',
  }
  return map[name] || '纹样语法实验室'
}
</script>

<template>
  <TextureOverlay />
  <AppHeader />
  <BreadcrumbNav />
  <main class="main-area">
    <router-view v-slot="{ Component }">
      <transition name="fade" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>
  </main>
</template>

<style scoped>
.main-area {
  padding-top: 0;
  height: 100dvh;
  position: relative;
}
</style>
