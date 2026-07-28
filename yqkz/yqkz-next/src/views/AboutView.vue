<script setup lang="ts">
import { onMounted } from 'vue'
import { useAppStore } from '@/stores/app'

const app = useAppStore()

onMounted(() => {
  app.currentPage = 'about'
})
</script>

<template>
  <div class="page page-about">
    <h1>About</h1>
    <p>Coming soon — About page placeholder</p>
  </div>
</template>

<style scoped>
.page {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: var(--bg);
}
h1 {
  font-family: var(--font-cn);
  font-size: calc(2rem * var(--text-scale, 1));
  color: var(--ink);
  letter-spacing: 4px;
}
p {
  font-family: var(--font-en);
  font-style: italic;
  color: var(--ink-3);
  margin-top: 12px;
}
</style>
