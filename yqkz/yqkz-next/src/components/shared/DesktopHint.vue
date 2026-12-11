<script setup lang="ts">
/* 电脑端提示层：仅 ≤640px 视口显示（CSS 控制），"仍要尝试"可关闭，不持久化 */
import { ref } from 'vue'

const dismissed = ref(false)
</script>

<template>
  <div v-if="!dismissed" class="desktop-hint" role="alertdialog" aria-label="电脑端体验提示">
    <div class="dh-box">
      <span class="dh-mark">◇</span>
      <p class="dh-text">此工具为电脑端设计<br>请用电脑打开以获得完整体验</p>
      <p class="dh-sub">DESIGNED FOR DESKTOP</p>
      <button class="dh-btn" @click="dismissed = true">仍要尝试</button>
    </div>
  </div>
</template>

<style scoped>
/* >640px 完全不渲染视觉 */
.desktop-hint { display: none; }

@media (max-width: 640px) {
  .desktop-hint {
    position: fixed;
    inset: 0;
    z-index: 200;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--bg);
    padding: 24px;
  }
}

.dh-box {
  max-width: 320px;
  border: 1px solid var(--line);
  background: var(--bg-card);
  padding: 36px 28px;
  text-align: center;
}
.dh-mark { display: block; font-size: 18px; color: var(--ink-3); margin-bottom: 16px; }
.dh-text {
  font-family: var(--font-cn);
  font-size: 15px;
  line-height: 2;
  letter-spacing: 0.04em;
  color: var(--ink);
}
.dh-sub {
  margin-top: 10px;
  font-family: var(--font-mono);
  font-size: 9px;
  letter-spacing: 0.04em;
  color: var(--ink-3);
  text-transform: uppercase;
}
.dh-btn {
  margin-top: 24px;
  font-family: var(--font-cn);
  font-size: 13px;
  letter-spacing: 0.04em;
  color: var(--ink);
  background: transparent;
  border: 1px solid var(--ink);
  padding: 9px 26px;
  cursor: pointer;
  transition: background 0.2s var(--ease-out), color 0.2s var(--ease-out);
}
.dh-btn:hover { background: var(--ink); color: var(--bg-card); }
</style>
